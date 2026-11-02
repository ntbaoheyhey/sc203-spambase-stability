"""Offline pipeline integration with explicit fake models, never research results."""
import json
import sys
from types import SimpleNamespace

import numpy as np
import pytest
from msr_lab import analyze, calibrate, common, experiment, models, separate


class FakeStore:
    def __init__(self, *args, **kwargs):
        self.pins = {'xlance_checkpoint_revision': 'fixture'}

    def load(self, name):
        return None

    def run(self, name, data):
        return data * (.9 if name == 'denoise' else 1)

    def separator(self, stem, data):
        return self.run(stem, data)


@pytest.fixture
def setup_run(tmp_path, monkeypatch):
    root = tmp_path
    (root / 'configs').mkdir()
    (root / 'configs/artifact_pins.json').write_text('{}')
    data = np.random.default_rng(1).normal(0, .1, (2, 4096)).astype('float32')
    common.save_audio(root / 'mixture.wav', data)
    common.save_audio(root / 'target.wav', data + .01)
    row = {'clip_id': 'fixture', 'group_id': 'fixture', 'group_basis': 'fixture_only',
        'mixture': 'mixture.wav', 'target': 'target.wav', 'split': 'validation',
        'stem': 'vocals', 'condition': 'test-fixture', 'target_sha256': common.digest(root / 'target.wav')}
    manifest = root / 'manifest.jsonl'
    common.write_jsonl(manifest, [row])
    monkeypatch.setattr(experiment, 'ROOT', root)
    monkeypatch.setattr(experiment, 'ModelStore', FakeStore)
    import msr_lab.download as download
    monkeypatch.setattr(download, 'fetch', lambda url, path: path)
    return SimpleNamespace(root=root, row=row, manifest=manifest, data=data)


def test_full_pipeline_resume_and_settings_lock(setup_run):
    f = setup_run
    out = f.root / 'out'
    methods = ['mixture', 'base', 'pre', 'post', 'full', 'uformer']
    first = experiment.run(f.manifest, out, methods, 'cpu', 5, 1, False, True)
    assert len(first) == 6
    assert all(r['active'] for r in first)
    assert experiment.run(f.manifest, out, methods, 'cpu', 5, 1, False, True) == first
    with pytest.raises(ValueError, match='settings changed'):
        experiment.run(f.manifest, out, methods, 'cpu', 10, 1, False, True)
    assert (out / 'audio/fixture/target.wav').exists()
    analyze.analyze(out / 'scores.jsonl', f.root / 'analysis')
    assert (f.root / 'analysis/RESULTS.md').exists()


def test_reject_empty_duplicate_and_missing_uformer(setup_run):
    f = setup_run
    for rows in [[], [f.row, f.row]]:
        common.write_jsonl(f.manifest, rows)
        with pytest.raises(ValueError):
            experiment.run(f.manifest, f.root / 'bad', ['base'], 'cpu', 5, 1, False, False)
    common.write_jsonl(f.manifest, [f.row | {'stem': 'drums'}])
    with pytest.raises(ValueError, match='distinct drums'):
        experiment.run(f.manifest, f.root / 'drum', ['uformer'], 'cpu', 5, 1, False, False)


def test_nonvocal_post_is_explicit_noop(setup_run):
    f = setup_run
    common.write_jsonl(f.manifest, [f.row | {'stem': 'bass'}])
    rows = experiment.run(f.manifest, f.root / 'bass', ['base', 'post', 'pre', 'full'], 'cpu', 5, 1, False, False)
    lookup = {r['method']: r for r in rows}
    assert lookup['base']['si_sdr_db'] == lookup['post']['si_sdr_db']
    assert lookup['pre']['si_sdr_db'] == lookup['full']['si_sdr_db']


def test_calibration_validation_only_and_blend_leak_guard(setup_run, monkeypatch):
    f = setup_run
    run = f.root / 'run'
    experiment.run(f.manifest, run, ['base', 'full'], 'cpu', 5, 1, False, True)
    output = f.root / 'alpha.json'
    monkeypatch.setattr(calibrate, 'ROOT', f.root)
    monkeypatch.setattr(sys, 'argv', ['calibrate', '--run', str(run), '--out', str(output)])
    calibrate.main()
    assert json.loads(output.read_text())['selection_split'] == 'validation'
    with pytest.raises(ValueError, match='target overlap'):
        experiment.run(f.manifest, f.root / 'blendbad', ['blend'], 'cpu', 5, 1, False, False, output)
    config = json.loads(output.read_text()); config['target_hashes'] = []
    common.write_json(output, config)
    result = experiment.run(f.manifest, f.root / 'blend', ['blend'], 'cpu', 5, 1, False, False, output)
    assert result[0]['method'] == 'blend'
    common.write_jsonl(run / 'manifest.jsonl', [f.row | {'split': 'test'}])
    with pytest.raises(ValueError, match='validation'):
        calibrate.main()
    with pytest.raises(ValueError, match='needs --alpha'):
        experiment.run(f.manifest, f.root / 'missingalpha', ['blend'], 'cpu', 5, 1, False, False)


def test_demo_cli_relative_metadata_and_no_overwrite(setup_run, monkeypatch):
    f = setup_run
    monkeypatch.setattr(separate, 'ROOT', f.root)
    monkeypatch.setattr(separate, 'ModelStore', FakeStore)
    monkeypatch.setattr(sys, 'argv', ['separate', '--input', str(f.root / 'mixture.wav'),
        '--out', str(f.root / 'demo'), '--device', 'cpu'])
    separate.main()
    assert len(list((f.root / 'demo').glob('*.wav'))) == 8
    assert json.loads((f.root / 'demo/run.json').read_text())['input'] == 'mixture.wav'
    with pytest.raises(FileExistsError):
        separate.main()


def test_dereverb_guard_and_overlap_add_rejections():
    x = np.ones((2, 1024), dtype='float32')
    result, triggered = models.dereverb_with_guard(SimpleNamespace(run=lambda name, x: x * .01), x)
    assert triggered
    np.testing.assert_array_equal(result, x)
    for invalid in [np.zeros((1, 10)), np.zeros((2, 0))]:
        with pytest.raises(ValueError):
            models.overlap_add(lambda data: data, invalid)
    with pytest.raises(ValueError):
        models.overlap_add(lambda data: data, x, 1024, 2048)
    with pytest.raises(FloatingPointError):
        models.overlap_add(lambda data: data * np.nan, x, 1024, 512)
    with pytest.raises(ValueError):
        models.ModelStore(device='mps')


def test_audio_rejects_nonfinite_multichannel_and_empty(tmp_path):
    import soundfile as sf
    for name, data in [('empty', np.zeros((0, 2))), ('channels', np.zeros((100, 3))), ('nan', np.full((100, 2), np.nan))]:
        path = tmp_path / (name + '.wav'); sf.write(path, data, 44100, subtype='FLOAT')
        with pytest.raises(ValueError):
            common.load_audio(path)
    with pytest.raises(ValueError):
        common.save_audio(tmp_path / 'bad.wav', np.full((2, 100), np.nan))
