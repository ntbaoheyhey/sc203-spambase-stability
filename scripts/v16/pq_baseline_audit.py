"""Baseline-only PQ audit: released direct resampling vs historical double resampling.

No new method is rendered. All 50 IDs are inherited from the parity preregistration.
Original reported scores stay unchanged; CPU/GPU differences are not fitted away.
"""
from common import *
import csv
import gc
import importlib.metadata
import sys
import traceback
import zipfile
import numpy as np
import soundfile as sf
import librosa
import torch
import torchaudio
from threadpoolctl import threadpool_limits


def prepare_model():
    assets = Path('outputs/v5_panel_20261106T025157Z/accounts/offline-download/outputs/v5_panel_20261106T025157Z/b1/offline-assets')
    wheel = next((assets/'wheelhouse').glob('audiobox_aesthetics-0.0.4-*.whl'))
    assert sha(wheel) == read(assets/'manifest.json')['files'][str(wheel.relative_to(assets))]['sha256']
    cont = Path(Path('docs/v12/CONTINUATION_OUTPUT').read_text().strip())
    pin = next(r for r in read(cont/'metric-download-complete.json')['models'] if r['repo'] == 'facebook/audiobox-aesthetics')
    path = Path(pin['data']['path']); assert sha(path) == pin['expected_sha256']
    sys.path.insert(0, str(wheel))
    from audiobox_aesthetics.infer import AesPredictor, AXES_NAME
    from audiobox_aesthetics.model.aes import AesMultiOutput, Normalize
    ckpt = torch.load(path, map_location='cpu', weights_only=False)
    keys = ['proj_num_layer','proj_ln','proj_act_fn','proj_dropout','nth_layer',
            'use_weighted_layer_sum','precision','normalize_embed','output_dim']
    configuration = {k: ckpt['model_cfg'][k] for k in keys}
    model = AesMultiOutput(**configuration, target_transform=ckpt['target_transform'])
    state = {re.sub('^model.', '', k): v for k,v in ckpt['state_dict'].items()}
    model.load_state_dict(state, strict=True)
    model.to('cpu').eval().requires_grad_(False)
    # Only construction is explicit, to avoid the released automatic MPS choice.
    # audio_resample_mono, segmentation, masking, forward and aggregation are released code.
    predictor = object.__new__(AesPredictor)
    predictor.device = torch.device('cpu'); predictor.model = model
    predictor.sample_rate = 16000; predictor.data_col = 'path'
    predictor.target_transform = {axis: Normalize(**{k: model.target_transform[axis][k]
        for k in ['mean','std']}) for axis in AXES_NAME}
    coverage = dict(checkpoint=artifact(path), wheel=artifact(wheel), model_configuration=configuration,
        target_transform=model.target_transform, strict_state_dict=True,
        parameter_elements=sum(p.numel() for p in model.parameters()),
        precision=str(model.precision), autocast=bool(model.enable_autocast), device='cpu',
        construction='Explicit CPU construction from verified checkpoint; unchanged released predictor methods',
        packages={k: importlib.metadata.version(k) for k in ['torch','torchaudio','numpy','librosa','soundfile']})
    assert model.precision == torch.float32 and not model.enable_autocast
    del ckpt, state; gc.collect()
    return predictor, coverage


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else 'pq-baseline-audit'
    if name not in ('pq-baseline-audit', 'pq-baseline-audit-v2'):
        raise ValueError('Only initial audit or documented dependency repair allowed')
    ctx = launch(name, __file__, parameters=dict(
        samples=50, branches=['input','vae','sonicmaster'], seed=20261108, threads=2,
        methods=['released_direct_44100_to_16000','historical_44100_to_48000_to_16000'],
        relative_tolerance=1e-6, absolute_floor=1e-12,
        real_B1_scored=False, recompute_baseline_for_audit_only=True, gpu=False))
    dest = OUT/name; dest.mkdir()
    lock = mutex('pq-baseline-audit'); limits = threadpool_limits(limits=2)
    torch.set_num_threads(2); torch.manual_seed(20261108); np.random.seed(20261108)
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    light = OUT/'local-only/run1400_handoff_light'
    manifest = {r['sample_id']:r for r in csv.DictReader((light/'manifest1400.csv').open())}
    inventory = {(r['sample_id'],r['branch']):r for r in csv.DictReader(
        (light/'sonicmaster_wav/audio_inventory.csv').open(encoding='utf-8-sig'))}
    expected = {(r['sample_id'],r['branch']):r['scores'] for r in (
        json.loads(line) for line in (light/'raw_metrics/fad_pq/pq_records.jsonl').read_text().splitlines())}
    selected = read(OUT/'step0/intent.json')['parity_ids']; assert len(selected) == 50
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'], sample_ids=selected,
        inputs=[artifact(light/'manifest1400.csv'), artifact(light/'sonicmaster_wav/audio_inventory.csv'),
                artifact(light/'raw_metrics/fad_pq/pq_records.jsonl'), artifact(OUT/'step0/intent.json')],
        hypothesis='Same-runtime controlled preprocessing contrast; external CPU/GPU parity is separately reported',
        support='Original per-branch lengths, no alignment, gain adjustment or common-prefix crop'))
    records=[]; controls=[]; result={}
    try:
        predictor, coverage = prepare_model(); put(dest/'model-coverage.json', coverage)
        for i, sid in enumerate(selected):
            for branch in ctx['parameters']['branches']:
                stop(); start=time.monotonic()
                path=OUT/f"local-only/run1400-wavs-sdkfix/k{int(manifest[sid]['execution_shard'])+1}/audio/{sid}_{branch}.wav"
                assert sha(path) == inventory[sid,branch]['sha256'], 'H9 baseline WAV hash mismatch'
                wave,sr=sf.read(path,dtype='float32',always_2d=True)
                assert sr == 44100 and wave.shape == (int(inventory[sid,branch]['frames']),2)
                # Released read_wav averages channels before resampling.
                mono=torch.from_numpy(wave.T).mean(0,keepdim=True)
                direct=predictor.forward([dict(path=mono,sample_rate=44100)])[0]
                mono48=librosa.resample(wave.mean(1),orig_sr=44100,target_sr=48000,res_type='soxr_hq')
                historical=predictor.forward([dict(path=torch.from_numpy(mono48).reshape(1,-1),sample_rate=48000)])[0]
                if i == 0 and branch in ['input','sonicmaster']:
                    repeated=predictor.forward([dict(path=mono,sample_rate=44100)])[0]
                    file_api=predictor.forward([dict(path=str(path))])[0]
                    controls.append(dict(sample_id=sid,branch=branch,
                        repeat_max_error=max(abs(direct[k]-repeated[k]) for k in direct),
                        tensor_vs_file_max_error=max(abs(direct[k]-file_api[k]) for k in direct)))
                wanted=expected[sid,branch]
                checks={k:dict(actual=float(direct[k]),expected=float(wanted[k]),
                    abs_error=abs(direct[k]-wanted[k]),tolerance=max(abs(wanted[k])*1e-6,1e-12),
                    passed=abs(direct[k]-wanted[k])<=max(abs(wanted[k])*1e-6,1e-12)) for k in direct}
                row=dict(utc=now(),sample_id=sid,source_id=manifest[sid]['source_id'],branch=branch,
                    audio=artifact(path),frames=len(wave),direct=direct,historical=historical,
                    preprocessing_delta={k:direct[k]-historical[k] for k in direct},
                    external_parity=checks,seconds=time.monotonic()-start)
                put(dest/(sid+'-'+branch+'.json'),row);records.append(row)
            print(json.dumps(dict(utc=now(),completed_samples=i+1,expected_samples=50,
                max_pq_external_error=max(r['external_parity']['PQ']['abs_error'] for r in records),
                max_preprocess_pq_delta=max(abs(r['preprocessing_delta']['PQ']) for r in records))),flush=True)
        failed=sum(not r['external_parity']['PQ']['passed'] for r in records)
        result=dict(status='PASS' if failed == 0 else 'EXTERNAL_PQ_PARITY_FAIL', samples=50, pairs=len(records),
            failed_pq_checks=failed, all_axis_failed_checks=sum(not c['passed'] for r in records for c in r['external_parity'].values()),
            maximum_pq_external_error=max(r['external_parity']['PQ']['abs_error'] for r in records),
            maximum_absolute_preprocessing_pq_delta=max(abs(r['preprocessing_delta']['PQ']) for r in records),
            mean_preprocessing_pq_delta=float(np.mean([r['preprocessing_delta']['PQ'] for r in records])),
            controls=controls, model=artifact(dest/'model-coverage.json'))
    except BaseException as exc:
        result=dict(status='AUDIT_FAILED',completed_pairs=len(records),error_type=type(exc).__name__,
            message=redact(str(exc)),traceback=redact(traceback.format_exc()))
    finally:
        result.update(utc=now(),new_method_scored=False,baseline_table_replaced=False,
            original_gates_unchanged=True,wall_s=time.monotonic()-ctx['start'])
        put(dest/'result.json',result)
        record(ctx,'v16_'+name.replace('-','_'),[dest/'intent.json',dest/'result.json',
            *sorted(dest.glob('*_deg*-*.json'))],status=result['status'],split='official_test_fixed_baseline_audit',seed=20261108)
    print(json.dumps(result),flush=True)


if __name__ == '__main__': main()
