"""Stage locked pilot X on Kaggle using verified extension C mounts."""
import json
from pathlib import Path
import shutil
import time
from urllib.parse import urlencode, urlparse
import urllib.request
from train_stage_worker import retrieve, sha


def main(spec):
    assert Path('/kaggle/input').exists(), 'Audio stays on Kaggle'
    import numpy as np
    import soundfile as sf
    started = time.perf_counter()
    out = Path('fresh-stage')
    out.mkdir()
    cohort = spec['cohort']
    selected = spec['rows']
    phase = spec.get('phase', 'pilot')
    assert phase in ['pilot', 'long_proxy', 'scale', 'scale_proxy']
    if phase == 'scale_proxy':
        from k7_scale_plan import scale_plan
        plan = scale_plan(cohort, spec['pilot_gate_result'], spec['scale_part'])
        assert plan == spec['k7_scale_plan']
        expected_ids = plan['source_ids']
        expected = [r for r in cohort['long_proxy_rows'] if r['source_id'] in expected_ids]
    if phase=='scale':
        assert spec['scale_part'] in range(3)
        start=16+16*spec['scale_part'];expected=cohort['rows'][start:start+16]
        if cohort['item']=='k1plus':assert spec['pilot_gate']['next_action']=='SCALE_TO_64'
        else:
            from heldout_plan import scale_plan
            plan=scale_plan(cohort,spec['pilot_gate_result'],spec['scale_part'])
            assert plan==spec['heldout_plan'] and spec['pilot_gate']['next_action']==plan['next_action']
    elif phase != 'scale_proxy':
        expected = cohort['rows'][:16] if phase == 'pilot' else [r for r in cohort['long_proxy_rows'] if r['source_id'] in cohort['pilot_source_ids']]
    assert selected == expected and len(selected) == (48 if phase in ['long_proxy', 'scale_proxy'] else 16)
    if phase != 'scale_proxy':
        expected_ids=[r['source_id'] for r in expected] if phase=='scale' else cohort['pilot_source_ids']
    assert {r['source_id'] for r in selected} == set(expected_ids)
    if phase in ['scale', 'scale_proxy']:assert not set(expected_ids).intersection(cohort['pilot_source_ids'])
    assert all(r['official_split'] == 'train' for r in selected)
    clean_roots = {}
    restaged_clean = {}
    restored_metadata = []
    if spec.get('native_clean_restage'):
        assert cohort['item'] == 'k7'
        clean_result = json.loads(Path('train-stage/result.json').read_text())
        assert clean_result['status'] == 'COMPLETE_VERIFIED_TRAIN_C'
        assert clean_result['dataset_revision'] == cohort['dataset_revision']
        assert clean_result['pool_sha256'] == cohort['sampling_frame_sha256']
        assert clean_result['n_sources'] == len(expected_ids) == clean_result['n_eligible']
        restaged_clean = {r['source_id']: Path('train-stage') / r['C_file'] for r in clean_result['rows']}
        assert set(restaged_clean) == set(expected_ids)
        if spec.get('restore_peak_timestamps'):
            from restore_wav_container import restore_peak_timestamp
            expected_clean = {r['source_id']: r for r in spec['native_clean_restage']['items']}
            replicas = out/'clean-replicas'
            replicas.mkdir()
            for row in clean_result['rows']:
                sid = row['source_id']
                old = expected_clean[sid]
                assert row['flac_sha256'] == old['flac_sha256']
                assert all(row[k] == old[k] for k in ['frames', 'sample_rate', 'channels', 'original_subtype', 'export_subtype'])
                replica = replicas/(sid+'.wav')
                shutil.copyfile(restaged_clean[sid], replica)
                proof = restore_peak_timestamp(replica, old['C_sha256'], spec['restore_peak_timestamps'][sid])
                restored_metadata.append(dict(source_id=sid, **proof))
                restaged_clean[sid] = replica
                (out/'container-metadata-restoration.json').write_text(json.dumps(restored_metadata, indent=2)+'\n')
        for item in selected:
            assert sha(restaged_clean[item['source_id']]) == item['C_sha256'], 'Restaged clean hash differs'
    for pin in ([] if restaged_clean else spec['clean_stages']):
        hits = [p for p in Path('/kaggle/input').rglob('train-stage/result.json')
                if sha(p) == pin['sha256']]
        assert len(hits) == 1, 'C-stage mount missing or ambiguous'
        result = json.loads(hits[0].read_text())
        assert result['dataset_revision'] == cohort['dataset_revision']
        assert result['pool_sha256'] == cohort['sampling_frame_sha256']
        clean_roots[pin['sha256']] = hits[0].parent
    rows, transferred = [], 0
    dataset = 'amaai-lab/SonicMasterDataset'
    revision = cohort['dataset_revision']
    for item in selected:
        clean = (restaged_clean[item['source_id']] if restaged_clean else
                 clean_roots[item['clean_stage_sha256']] / item['C_file'])
        assert sha(clean) == item['C_sha256']
        query = urlencode(dict(dataset=dataset, config='default', split='train',
                               offset=item['global_index'], length=1))
        def metadata(_attempt):
            with urllib.request.urlopen('https://datasets-server.huggingface.co/rows?' + query,
                                        timeout=60) as response:
                return json.load(response)
        data = retrieve(metadata, out, item['id'], 'metadata')
        wrapped = data['rows'][0]
        raw = wrapped['row']
        meta = json.loads(raw['meta']) if isinstance(raw['meta'], str) else raw['meta']
        assert wrapped['row_idx'] == item['global_index'] and str(raw['id']) == item['id']
        assert str(meta['source_id']) == item['source_id'] and meta['split'] == 'train'
        assert all(meta[k] == item[k] for k in ['prompt', 'alt_prompt', 'clip_start', 'clip_end'])
        url = raw['input_flac'][0]['src']
        parsed = urlparse(url)
        prefix = f'/cached-assets/{dataset}/--/{revision}/--/default/train/{item["global_index"]}/input_flac/'
        assert parsed.scheme == 'https' and parsed.netloc == 'datasets-server.huggingface.co'
        assert parsed.path.startswith(prefix), 'Unpinned input URL; no fallback'
        folder = out / 'audio' / item['id']
        folder.mkdir(parents=True)
        def download(attempt):
            nonlocal transferred
            dest = folder / f'X-download-{attempt}.flac'
            with urllib.request.urlopen(url, timeout=120) as response, dest.open('wb') as stream:
                for block in iter(lambda: response.read(131072), b''):
                    transferred += len(block)
                    assert transferred <= spec['max_transfer_bytes']
                    stream.write(block)
            return dest
        flac = retrieve(download, out, item['id'], 'input_audio')
        info = sf.info(flac)
        assert (info.frames, info.samplerate, info.channels) == (1323000, 44100, 2)
        wave, rate = sf.read(flac, dtype='float32', always_2d=True)
        assert np.isfinite(wave).all()
        sf.write(folder / 'X.wav', wave, rate, subtype='FLOAT')
        shutil.copyfile(clean, folder / 'C.wav')
        row = dict(item, X_file=str((folder / 'X.wav').relative_to(out)),
                   X_sha256=sha(folder / 'X.wav'), X_flac_sha256=sha(flac),
                   C_file=str((folder / 'C.wav').relative_to(out)))
        assert sha(folder / 'C.wav') == item['C_sha256']
        rows.append(row)
        with (out / 'per_item.jsonl').open('a') as stream:
            stream.write(json.dumps(row) + '\n')
        print('FRESH_TRAIN_INPUT_STAGED', item['id'], len(rows), flush=True)
    result = dict(status='COMPLETE_FRESH_TRAIN_STAGING', item=cohort['item'],
                  phase=phase, rows=rows, n_items=len(rows), n_sources=len({r['source_id'] for r in rows}),
                  cohort_sha256=spec['cohort_sha256'], wall_s=time.perf_counter()-started,
                  gpu_h=0, transferred_bytes=transferred, metric_calls=0, model_calls=0)
    if restaged_clean:
        result['native_clean_restage'] = dict(result_sha256=sha('train-stage/result.json'),
            all_clean_hashes_match=True, source_count=len(restaged_clean), sharing_changed=False,
            route='Existing revision-pinned Hugging Face train_stage_worker',
            clean_transfer_bytes=clean_result['transfer_bytes'])
        if restored_metadata:
            result['native_clean_restage']['container_metadata_restoration'] = restored_metadata
    if phase in ['scale', 'scale_proxy']:
        result.update(scale_part=spec['scale_part'],pilot_gate_sha256=spec['pilot_gate']['sha256'])
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')

