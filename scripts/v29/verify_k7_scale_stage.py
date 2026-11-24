"""Verify staged K7 scale metadata and locked container hashes; no audio reads."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path[:0] = ['scripts/v25', 'scripts/v24', 'scripts/v28']
from prepare_t0 import unpack
from k7_scale_plan import scale_plan


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp = Path('outputs/v26/cohorts/k7_train64.json'); cohort = read(cp)
    pilot = read('outputs/v25/jobs/v26-k7-stage-long-proxy-r2/manifest.json')
    done = []
    for part in range(3):
        folder = Path(f'outputs/v25/jobs/v26-k7-stage-scale-p{part}-r1')
        mp = folder / 'manifest.json'
        if not mp.exists(): continue
        m = read(mp)
        if m['status'] != 'COMPLETE' or not m.get('end_utc'): continue
        target = Path(f'outputs/v29/provenance/k7_stage_scale_p{part}_verified.json')
        if target.exists(): continue
        assert m['private_verified'] and m['account'] == pilot['account']
        assert sha(folder / 'run.py') == m['script_sha256']
        assert hashlib.sha256(subprocess.check_output(['git', 'show', m['submission_commit'] + ':' + str(folder / 'run.py')])).hexdigest() == m['script_sha256']
        b = unpack(folder / 'run.py'); spec = b['spec']
        assert {n: hashlib.sha256(s.encode()).hexdigest() for n, s in b['files'].items()} == m['source_hashes']
        for name in ['fresh_stage_worker.py', 'train_stage_worker.py', 'restore_wav_container.py']:
            assert m['source_hashes'][name] == pilot['source_hashes'][name]
        for pin in m['inputs']:
            if sha(pin['ref']) == pin['sha256']: continue
            raw = subprocess.check_output(['git', 'show', m['submission_commit'] + ':' + pin['ref']])
            assert hashlib.sha256(raw).hexdigest() == pin['sha256'], pin['ref']
        for pin in m['outputs']:
            assert sha(pin['path']) == pin['sha256'] and Path(pin['path']).stat().st_size == pin['bytes']
        plan = scale_plan(cohort, spec['pilot_gate_result'], part)
        assert spec['k7_scale_plan'] == plan and m['source_ids'] == plan['source_ids']
        rp = folder / 'collected/fresh-stage/result.json'; r = read(rp)
        assert r['status'] == 'COMPLETE_FRESH_TRAIN_STAGING' and r['phase'] == 'scale_proxy'
        assert r['scale_part'] == part and r['item'] == 'k7'
        assert r['cohort_sha256'] == sha(cp) and r['pilot_gate_sha256'] == spec['pilot_gate']['sha256']
        assert r['n_sources'] == 16 and r['n_items'] == len(r['rows']) == 48
        assert r['metric_calls'] == r['model_calls'] == r['gpu_h'] == 0
        expected = spec['rows']; assert len(expected) == 48
        assert [x['id'] for x in r['rows']] == [x['id'] for x in expected]
        for row, old in zip(r['rows'], expected):
            assert all(row[k] == v for k, v in old.items() if k != 'C_file')
            assert row['official_split'] == 'train'
            assert row['C_file'] == 'audio/' + row['id'] + '/C.wav'
            assert row['X_file'] == 'audio/' + row['id'] + '/X.wav'
            assert len(row['X_sha256']) == len(row['X_flac_sha256']) == 64
        assert [json.loads(line) for line in (rp.parent / 'per_item.jsonl').read_text().splitlines()] == r['rows']
        clean_path = folder / 'collected/train-stage/result.json'; clean = read(clean_path)
        native = r['native_clean_restage']
        assert native['result_sha256'] == sha(clean_path) and native['all_clean_hashes_match']
        assert native['source_count'] == 16 and native['sharing_changed'] is False
        assert clean['status'] == 'COMPLETE_VERIFIED_TRAIN_C'
        assert clean['dataset_revision'] == cohort['dataset_revision'] and clean['pool_sha256'] == cohort['sampling_frame_sha256']
        originals = {v['source_id']: v for v in spec['native_clean_restage']['items']}
        assert set(originals) == set(plan['source_ids'])
        for row in clean['rows']:
            old = originals[row['source_id']]
            assert all(row[k] == old[k] for k in ['flac_sha256', 'frames', 'sample_rate', 'channels', 'original_subtype', 'export_subtype'])
        restored = native['container_metadata_restoration']
        assert {p['source_id'] for p in restored} == set(originals) and len(restored) == 16
        assert read(rp.parent / 'container-metadata-restoration.json') == restored
        for pin in restored:
            sid = pin['source_id']; assert pin['after_sha256'] == originals[sid]['C_sha256']
            if pin['changed_bytes'] == 0:
                assert pin['before_sha256'] == pin['after_sha256']
            else:
                assert 1 <= pin['changed_bytes'] <= 4 and pin['metadata_field'] == 'RIFF PEAK timestamp'
                assert pin['every_other_byte_unchanged'] and pin['data_and_format_unchanged']
                lo, hi = spec['restore_peak_timestamps'][sid]
                assert lo <= pin['restored_timestamp'] <= hi
        receipt = dict(utc=datetime.now(timezone.utc).isoformat(), status='VERIFIED_K7_SCALE_STAGE',
            ref=m['kernel_ref'], source_ids=plan['source_ids'], submission_commit=m['submission_commit'],
            result_sha256=sha(rp), cohort_sha256=sha(cp), output_hashes=len(m['outputs']),
            source_hashes=m['source_hashes'], clean_sources=16, locked_variant_bindings=48,
            container_restoration=restored, all_expected_whole_file_hashes_match=True,
            scientific_compute_local=False, audio_downloaded=False, metric_calls=0, model_calls=0)
        target.write_text(json.dumps(receipt, indent=2) + '\n'); done.append(folder.name)
    print(json.dumps(dict(newly_verified=done, scientific_compute_local=False)))


if __name__ == '__main__':
    main()
