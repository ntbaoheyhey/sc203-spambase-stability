"""Score all 64 verified T4 outputs on the locked CPU metric path, once."""
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path('scripts/v12').resolve()))
import independent_learned as old

spec = importlib.util.spec_from_file_location('v15_common', 'scripts/v15/common.py')
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
import io
import time
import zipfile
import numpy as np
import torch
import librosa
from threadpoolctl import threadpool_limits
sys.path.insert(0, str(Path('src').resolve()))
from sonic_panel.metrics import paired_metrics
spec = importlib.util.spec_from_file_location('hf_independent', 'scripts/v15/clap_independent_repair1.py')
hf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hf)


def main():
    ctx = c.launch('apollo-t4-cpu-scoring', 'scripts/v15/score_apollo_t4.py',
                   parameters={'sources':64, 'inference_device':'T4', 'metric_device':'cpu',
                               'new_inference':False, 'include_cpu_pilot':False})
    guard = c.mutex('second-model-run')
    slot = c.mutex('heavy-cpu-slot-2')
    limits = threadpool_limits(limits=1)
    torch.set_num_threads(2)
    torch.manual_seed(15007)
    folder = c.OUT/'second-model/gpu-attempt-a2'
    collected = c.read(c.read(folder/'collection-complete.json')['receipt'])
    assert collected['manifest_verified'] and collected['sources'] == 64
    root = Path(collected['output_root'])
    inference = c.read(root/'inference-result.json')
    assert inference['status'] == 'complete' and inference['sources'] == 64
    archive = root/'audio.zip'
    assert c.sha(archive) == inference['audio_archive_sha256']
    rows = sorted(c.read(c.V12/'pilot-rows.json'), key=lambda row:str(row['source_id']))
    expected = {row['id']:row for row in rows}
    receipts = {row['id']:row for row in inference['rows']}
    assert len(expected) == len(receipts) == 64 and set(expected) == set(receipts)
    target = c.OUT/'local-only/second-model/Apollo_T4'
    target.mkdir()
    dest = c.OUT/'second-model/apollo-t4-results'
    dest.mkdir()
    with zipfile.ZipFile(archive) as source:
        assert set(source.namelist()) == {row['waveform_file'] for row in receipts.values()}
        for row in rows:
            c.stop()
            receipt = receipts[row['id']]
            assert str(receipt['source_id']) == str(row['source_id'])
            name = Path(receipt['waveform_file'])
            assert name.name == row['id']+'.npy'
            data = source.read(str(name))
            assert len(data) == receipt['bytes'] and c.hashlib.sha256(data).hexdigest() == receipt['sha256']
            wave = np.load(io.BytesIO(data), allow_pickle=False)
            assert wave.dtype == np.float32 and wave.shape == (2,1320960) and np.isfinite(wave).all()
            with (target/name).open('xb') as stream:
                stream.write(data)
    pins = c.read(old.CONT/'metric-download-complete.json')['models']
    pqpin = next(pin for pin in pins if 'audiobox' in pin['repo'])
    clpin = next(pin for pin in pins if 'clap' in pin['repo'])
    for pin in (pqpin, clpin):
        assert c.sha(pin['data']['path']) == pin['expected_sha256']
    pq, _ = old.load_pq(Path(pqpin['data']['path']))
    clap, _ = old.load_clap(Path(clpin['data']['path']))
    independent, extractor, _ = hf.load_hf(Path(clpin['data']['path']))
    subset = set(c.read(c.OUT/'clap-v2/core-plan.json')['independent_sources'])
    embeds, checks, all_receipts = [], [], []
    for row in rows:
        c.stop()
        started = time.monotonic()
        inp, _, reference = old.waves(row)
        path = target/(row['id']+'.npy')
        wave = np.load(path, allow_pickle=False)
        assert wave.shape == inp.shape
        metrics = paired_metrics(wave, reference)
        mono = librosa.resample(wave.mean(0), orig_sr=44100, target_sr=48000, res_type='soxr_hq')
        metrics['pq'] = pq(mono)
        embedding = clap(mono)
        embeds.append(embedding)
        check = None
        if row['source_id'] in subset:
            other = hf.embedding(independent, extractor, wave)
            error = float(np.max(np.abs(other-embedding)))
            check = {'max_abs_error':error, 'tolerance':1e-4, 'pass':error<=1e-4}
            checks.append(other)
            assert check['pass'], 'Independent check failed; no tolerance changes'
        receipt = dest/('Apollo_T4-'+row['id']+'.json')
        c.put(receipt, {'utc':c.now(), 'source_id':row['source_id'], 'method':'Apollo_T4',
            'metrics':metrics, 'waveform':c.artifact(path), 'clap_check':check,
            'details':{'inference_device':'T4', 'metric_device':'CPU', 'full_file_inference':True,
                       'allocator_only_recovery':True, 'mixed_cpu_pilot':False},
            'wall_s':time.monotonic()-started})
        all_receipts.append(c.artifact(receipt))
        print('Apollo_T4 CPU metrics', len(embeds), '/64', row['id'], flush=True)
    ep = dest/'Apollo_T4-embeddings.npz'
    with ep.open('xb') as stream:
        np.savez_compressed(stream, embeddings=np.asarray(embeds), independent=np.asarray(checks),
            source_ids=np.array([row['source_id'] for row in rows]),
            independent_source_ids=np.array([row['source_id'] for row in rows if row['source_id'] in subset]))
    result = dest/'Apollo_T4-complete.json'
    c.put(result, {'utc':c.now(), 'status':'complete', 'sources':64, 'embedding':c.artifact(ep),
        'receipts':all_receipts, 'test_scored':False, 'inference_receipt':c.artifact(root/'inference-result.json')})
    c.record(ctx, 'v15_apollo_t4_cpu_scoring', [result, ep], metrics=[Path(row['path']) for row in all_receipts])


if __name__ == '__main__':
    main()
