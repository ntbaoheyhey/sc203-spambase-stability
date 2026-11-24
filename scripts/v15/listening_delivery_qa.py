"""Check packaged audio/configs independently; require browser evidence to deliver."""
from common import *
import argparse
import numpy as np
import soundfile as sf
import pyloudnorm as pyln
import yaml
from scipy.signal import resample_poly
from threadpoolctl import threadpool_limits


def verify(pin):
    assert sha(pin['path']) == pin['sha256'], pin['path']
    return Path(pin['path'])


def audio_qa():
    ctx = launch('listening-audio-qa', 'scripts/v15/listening_delivery_qa.py')
    guard = mutex('listening-preparation'); slot = mutex('heavy-cpu-slot-1')
    limits = threadpool_limits(limits=1)
    root = OUT/'local-only/listening-kit'
    public = root/'public'
    manifest = read(OUT/'listening/package/manifest.json')
    mapping = read(verify(manifest['private_mapping']))['trials']
    loudness = read(verify(manifest['private_loudness']))['records']
    selection = read(OUT/'listening/selection.json')['rows']
    expected_ids = {str(r['source_id']) for r in selection}
    assert len(mapping) == 26 and len(expected_ids) == 26
    assert {str(m['source_id']) for m in mapping} == expected_ids
    assert sum(m['role'] == 'main' for m in mapping) == 24
    assert read(OUT/'listening/identity/result.json')['status'] == 'PASS'
    assert not (public/'admin').exists() and not (public/'mapping.json').exists()
    assert not any(p.is_symlink() for p in public.rglob('*'))
    assert not (root/'responses').exists(), 'No human collection during preparation'
    by_file = {r['file']:r for r in manifest['audio_files']}
    assert len(by_file) == 26*6
    meter = pyln.Meter(44100)
    checks = []
    duplicates = []
    for m in mapping:
        stop(); clips = {}; values = []; peaks = []
        assert set(m['conditions']) == {'reference','C1','C2','C3','C4','C5'}
        for condition, name in m['files'].items():
            path = public/name
            entry = by_file[name]
            assert sha(path) == entry['sha256']
            info = sf.info(path)
            wave, sr = sf.read(path, dtype='float64', always_2d=True)
            assert sr == 44100 and wave.shape == (441000,2)
            assert info.subtype == 'PCM_24' and np.isfinite(wave).all()
            assert np.count_nonzero(wave) > 0
            peak = max(np.abs(wave).max(), np.abs(resample_poly(wave,4,1,axis=0)).max())
            lufs = float(meter.integrated_loudness(wave))
            receipt = next(r for r in loudness if r['file'] == name)
            assert abs(lufs-receipt['pcm_lufs']) < 1e-10
            assert peak <= 10**(-1/20)+1e-6
            values.append(lufs); peaks.append(float(peak)); clips[condition] = wave
        spread = max(values)-min(values)
        assert spread < .005
        delta_fixed = float(np.max(np.abs(clips['Copy']-clips['FixedBlend'])))
        delta_dsp = float(np.max(np.abs(clips['Copy']-clips['Loudness_DSP'])))
        assert delta_fixed == 0, 'Locked alpha0 must remain the duplicate control'
        assert delta_dsp <= 2**-22, 'Linear-gain control should cancel within PCM precision'
        duplicates.append({'trial_id':m['trial_id'],'fixed_max_abs':delta_fixed,'dsp_max_abs':delta_dsp})
        checks.append({'trial_id':m['trial_id'],'files':6,'loudness_spread_lu':spread,'max_true_peak':max(peaks),'pass':True})
    configs = []
    for pin in manifest['configs']:
        cfg_path = verify(pin); cfg = yaml.safe_load(cfg_path.read_text())
        assert cfg['remoteService'] == '/collect' and cfg['stopOnErrors']
        block = next(b for b in ['training','block1','block2'] if b in cfg_path.name)
        pages = cfg['pages'][1]
        assert pages[0] == 'random'
        trials = pages[1:]
        expected = [m for m in mapping if m['block'] == block]
        assert len(trials) == (2 if block == 'training' else 12)
        assert {p['id'] for p in trials} == {m['trial_id'] for m in expected}
        for page in trials:
            m = next(m for m in expected if m['trial_id'] == page['id'])
            assert page['reference'] == m['files']['HiddenReference']
            assert set(page['stimuli']) == {'C1','C2','C3','C4','C5'}
            for label, path in page['stimuli'].items():
                assert path == m['files'][m['conditions'][label]]
            assert page['randomize'] and not page['showConditionNames']
            assert not page['createAnchor35'] and not page['createAnchor70']
        configs.append({'file':cfg_path.name,'trials':len(trials),'pass':True})
    assert len(configs) == 6
    assert {m['trial_id'] for m in mapping if m['block']=='block1'}.isdisjoint(
        {m['trial_id'] for m in mapping if m['block']=='block2'})
    report = OUT/'listening/package/audio-qa.json'
    put(report,{'utc':now(),'status':'PASS','sources':26,'main':24,'training':2,'audio_files':len(by_file),
        'checks':checks,'configs':configs,'duplicate_controls':duplicates,'human_scores':0,
        'private_mapping_not_served':True,'browser_pending':True,
        'max_loudness_spread_lu':max(r['loudness_spread_lu'] for r in checks),
        'max_true_peak':max(r['max_true_peak'] for r in checks)})
    record(ctx,'v15_listening_audio_qa',[report])
    print('Audio/config QA PASS; browser QA still required')


def finalize():
    ctx = launch('listening-delivery-qa', 'scripts/v15/listening_delivery_qa.py',device='local-audit')
    files = [OUT/'listening/package/audio-qa.json',OUT/'listening/package/browser-qa.json',
             OUT/'listening/synthetic-qa/result.json']
    receipts = [read(p) for p in files]
    assert all(r['status'] == 'PASS' for r in receipts)
    assert set(receipts[1]['configs_checked']) == {f'sc203_{b}_{lang}.yaml'
        for b in ['training','block1','block2'] for lang in ['vi','en']}
    assert receipts[1]['playback_verified'] and receipts[1]['preview_collection_rejected']
    result = OUT/'listening/delivery-qa.json'
    put(result,{'utc':now(),'status':'PASS','scope':'ready for operator-led internal variance pilot; no human data or locked N',
        'main_sources':24,'training_sources':2,'conditions':6,'audio_files':156,
        'evidence':[artifact(p) for p in files],'human_responses':0,'N_locked':False,'public_deployment':False,
        'limits':['R2 unavailable; listening source outputs are separate',
                  'FixedBlend alpha0 is an exact duplicate control; DSP nearly duplicates after loudness matching',
                  'M3 omitted without deployable gate; Apollo not included',
                  'Operator must obtain consent and enable collection for actual pilot']})
    record(ctx,'v15_listening_delivery_qa',[result])
    print(str(result))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['audio','finalize'])
    args = parser.parse_args()
    audio_qa() if args.mode == 'audio' else finalize()
