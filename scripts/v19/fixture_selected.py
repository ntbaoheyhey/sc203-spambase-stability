"""Unchanged selected scorer on invented audio, with fixture learned models.

The real transform, PCM exporter, lossless archive, cache, metric-request seals
and sample provenance checks run. No official waveform or learned model is read.
"""
from contextlib import ExitStack
import json
from pathlib import Path
import tempfile
import time
import traceback
from unittest.mock import patch
from common import OUT, artifact, now, read, redact
from metadata import fresh


def main():
    import torch  # canonical import order
    import numpy as np
    import soundfile as sf
    from threadpoolctl import threadpool_limits
    import b1_official_freeze as freeze_module
    import b1_official_analysis as fixed_entry
    import b1_selected_execution as entry
    import b1_streaming_render as render_module
    import b1_streaming_scores as scores_module
    import pq_baseline_audit as pq_module
    import b1_clap_runtime as clap_module
    from b1_official_controller import atomic_document
    root = OUT / 'v19/selected-fixtures'
    root.mkdir(exist_ok=True)
    dest = root / f'{len(list(root.iterdir())):04d}'
    dest.mkdir()
    start = time.monotonic()
    fresh(dest / 'intent.json', dict(utc=now(), source=artifact(__file__), scope='synthetic',
        official_audio_read=False, learned_models_loaded=False))
    temp = Path(tempfile.mkdtemp(prefix='selected-fixture-', dir='.qa'))
    try:
        support = 8192
        rng = np.random.default_rng(19)
        rows = []
        for i in range(2):
            row = dict(sample_id=f'synthetic-{i}', source_id=f'synthetic-source-{i}',
                scope='synthetic', group='Single', attributes=['comp'], audio={})
            signal = rng.normal(size=(support+1024,2)) * .04
            for b, scale in [('input',1),('vae',.8),('sonicmaster',.9),('clean',.95)]:
                path = temp / f'{i}-{b}.wav'
                sf.write(path, signal*scale, 44100, subtype='PCM_16')
                row['audio'][b] = dict(**artifact(path), original_frames=len(signal))
            rows.append(row)
        fixed = temp / 'local-only/b1-official-fixed'
        frozen_path = temp / 'freeze.json'
        atomic_document(frozen_path, dict(scope='synthetic', fixture=True))
        fixed_runtime = temp / 'b1-official-fixed/runtime.json'
        fixed_runtime.parent.mkdir()
        class Predictor:
            def forward(self, batch):
                assert all(Path(item['path']).resolve().is_relative_to(temp.resolve()) for item in batch)
                return [dict(PQ=7.5) for item in batch]
        predictor = Predictor()
        clap = lambda wave: np.ones(512)/np.sqrt(512)
        pq = dict(fixture='invented-pq')
        clap_pin = dict(fixture='invented-clap')
        limits = threadpool_limits(limits=2)
        torch.set_num_threads(2)
        torch.manual_seed(20261108)
        renderer = render_module.StreamingFixedRender(fixed/'renders', manifest=rows,
            support_frames=support, scope='synthetic')
        for row in rows:
            for desc in row['audio'].values():
                renderer.reference(desc, renderer.load(desc))
        scorer = scores_module.StreamingScores(fixed/'scores', renderer=renderer,
            predictor=predictor, pq_coverage=pq, clap=clap, clap_coverage=clap_pin)
        atomic_document(fixed_runtime, dict(scorer=scorer.binding))
        canonical_path = temp / 'canonical.json'
        atomic_document(canonical_path, dict(numeric=scores_module.numeric_runtime(), pq=pq, clap=clap_pin))
        scorer.close()
        renderer.close()
        class FixtureFreeze:
            def __init__(self):
                self.rows = rows
                self.pin = artifact(frozen_path)
                self.commit = 'synthetic-fixture'
                self.value = dict(config=dict(alpha=.7985620064527081, clamp_factor=30,
                    frequency_width=5, time_width=3, transfer='B1-0'), routes={},
                    implementations=[], support_frames=support, canonical_runtime=artifact(canonical_path),
                    test_manifest_sha256=entry.__dict__.get('unused','synthetic-only'))
            def verify(self):
                assert artifact(frozen_path) == self.pin
        original_init = render_module.StreamingFixedRender.__init__
        def synthetic_init(self, directory, **kwargs):
            assert Path(directory).resolve().is_relative_to(temp.resolve())
            kwargs['scope'] = 'synthetic'
            return original_init(self, directory, **kwargs)
        def fixture_committed(path):
            assert Path(path) == frozen_path
            return read(path), artifact(path)
        with ExitStack() as stack:
            for obj, name, value in [
                (freeze_module,'FREEZE',frozen_path), (freeze_module,'OfficialFreeze',FixtureFreeze),
                (entry,'OfficialFreeze',FixtureFreeze), (entry,'OUT',temp),
                (entry,'ROOT',temp/'selected'), (entry,'LOCAL',temp/'local-selected'),
                (entry,'committed_json',fixture_committed),
                (entry,'launch',lambda *a,**kw: dict(start=time.monotonic(),commit_sha='synthetic',parameters=kw.get('parameters'))),
                (entry,'record',lambda *a,**kw: None),
                (fixed_entry,'prepare_analysis',lambda: (dict(plan=dict(rows=rows)),[],None,[])),
                (render_module.StreamingFixedRender,'__init__',synthetic_init),
                (pq_module,'prepare_model',lambda: (predictor,pq)),
                (clap_module,'load_clap_v2',lambda: (clap,clap_pin))]:
                stack.enter_context(patch.object(obj,name,value))
            result = entry.run()
            assert result['metric_calls'] == dict(scalar_pq=2,supplementary=2,embedding=2)
            assert len(list((temp/'local-selected/samples').glob('*-complete.json'))) == 2
            reused = entry.run()
            assert reused['metric_calls'] == dict(scalar_pq=0,supplementary=0,embedding=0)
        limits.restore_original_limits()
        outcome = dict(status='PASS',synthetic_samples=2, official_audio_read=False,
            learned_models_loaded=False, real_transform_cache_and_evidence=True,
            complete_requests_reused_without_repeat=True, fixture_directory=str(temp),
            entrypoint=artifact('scripts/v16/b1_selected_execution.py'),
            fixture_adaptations=['invented freeze and plan', 'synthetic scope and paths',
                'constant fixture PQ/CLAP providers', 'fixture launch and registry'],
            scientific_formula_changes=False, new_gpu_hours=0)
    except BaseException as exc:
        outcome = dict(status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),
            fixture_directory=str(temp), official_audio_read=False, new_gpu_hours=0)
    outcome.update(utc=now(),wall_seconds=time.monotonic()-start)
    fresh(dest/'result.json',outcome)
    print(json.dumps(outcome),flush=True)
    if outcome['status'] != 'PASS':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
