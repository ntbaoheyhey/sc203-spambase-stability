"""Join verified official metadata and estimate execution resources; no audio IO.

This is a prospective manifest, not an authorization or a scoring entry point.
Download receipts establish historical hashes. A later permitted executor must
recheck each waveform hash when reading it, and must retain the technical gates.
"""
from common import *
from collections import Counter
import csv
import shutil

BRANCHES = ('input', 'vae', 'sonicmaster', 'clean')
FRAMES = dict(input=1323000, clean=1323000, vae=1320960, sonicmaster=1320960)
SUPPORT = 1320960
PHASE = 'official-execution-preflight-v2'
ATTRS = {'clarity','boom','airy','bright','dark','mud','warm','vocal','mic','xband',
         'comp','punch','small','big','mix','real','volume','stereo','clip'}


def rows_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def index(rows, fields):
    result = {}
    for row in rows:
        key = tuple(str(row[f]) for f in fields)
        if key in result: raise ValueError('Duplicate input metadata identity: '+repr(key))
        result[key] = row
    return result


def pin_check(pin):
    if artifact(pin['path']) != pin: raise ValueError('Metadata receipt hash changed')


def file_description(row, expected, *, header_frames):
    path = Path(row['path'])
    if path.is_absolute() or '..' in path.parts or path.is_symlink():
        raise ValueError('Relative regular input file required')
    if row['sha256'] != expected or not re.fullmatch('[0-9a-f]{64}', expected):
        raise ValueError('Historical waveform pins disagree')
    info = path.stat()
    # The inventory describes ordinary PCM16 WAV: expected payload + header.
    if info.st_size < header_frames * 4 or info.st_size > header_frames * 4 + 4096:
        raise ValueError('Waveform size is inconsistent with pinned PCM16 metadata')
    return dict(path=path.as_posix(), sha256=expected, bytes=info.st_size,
        original_frames=header_frames, common_prefix_frames=SUPPORT,
        sample_rate=44100, channels=2, subtype='PCM_16',
        hash_validation='prior verified download/generation receipt; recheck on future read',
        observed_stat=dict(size=info.st_size, mtime_ns=info.st_mtime_ns))


def main():
    ctx = launch(PHASE, __file__, parameters=dict(
        metadata_only=True, waveform_reads=0, model_calls=0, new_methods_scored=False,
        scope='fixed test plus prospective validation; no training/selection'))
    dest = OUT/PHASE; dest.mkdir()
    light = OUT/'local-only/run1400_handoff_light'
    paths = [light/'manifest1400.csv', light/'sonicmaster_wav/audio_inventory.csv',
        OUT/'run1400_download_parallel_receipt.json', OUT/'val64-verification/result.json',
        OUT/'val64-verification/verified_files.json', OUT/'selection-folds-prospective/folds.json',
        OUT/'step0-summary/result.json', OUT/'pq-baseline-audit-v2/result.json',
        DOCS/'PREREG_v16_B1.md', DOCS/'PREREG_v16_B1_SUPPORT_AMENDMENT.md',
        DOCS/'PROPOSED_GATE_AMENDMENT.md']
    pins = [artifact(p) for p in paths]
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'], inputs=pins,
        waveform_payload_reads=False, previous_receipts_reused=True))
    download = read(paths[2]); assert download['all_hashes_verified'] and download['verified'] == 5600
    downloaded = []
    for pin in download['kernel_receipts']:
        pin_check(pin); shard = read(pin['path'])
        assert shard['status'] == 'complete_verified' and shard['verified'] == 1400
        downloaded.extend(shard['files'])
    by_download = index(downloaded, ('sample_id','branch'))
    inventory = index(rows_csv(paths[1]), ('sample_id','branch'))
    assert len(inventory) == len(by_download) == 5600 and set(inventory) == set(by_download)
    test = rows_csv(paths[0]); assert len(index(test, ('sample_id',))) == 1400
    assert all(r['split'] == 'test' for r in test)
    assert len(set(r['source_id'] for r in test)) == 200
    assert set(Counter(r['source_id'] for r in test).values()) == {7}
    rows = []; clean_hashes = {}
    for row in test:
        stop()
        sid = row['sample_id']; source = row['source_id']
        attrs = row['degradations_specifics'].split(';')
        assert attrs and len(attrs) == len(set(attrs)) and set(attrs) <= ATTRS
        assert row['degradation_group'] == {1:'Single',2:'Double',3:'Triple'}[int(row['num_degradations'])]
        assert len(attrs) == int(row['num_degradations'])
        audio = {}
        for branch in BRANCHES:
            inv = inventory[sid,branch]; receipt = by_download[sid,branch]
            assert receipt['status'] in ('downloaded_verified','existing_verified')
            assert int(inv['frames']) == FRAMES[branch] and inv['subtype'] == 'PCM_16'
            assert Path(receipt['path']).parent.parent.name == 'k'+str(int(row['execution_shard'])+1)
            audio[branch] = file_description(receipt, inv['sha256'], header_frames=FRAMES[branch])
        if source in clean_hashes: assert clean_hashes[source] == audio['clean']['sha256']
        clean_hashes[source] = audio['clean']['sha256']
        rows.append(dict(sample_id=sid, source_id=source, variant=row['variant'],
            official_split='test', scope='official_test', group=row['degradation_group'],
            attributes=attrs, prompt=row['prompt'], audio=audio))
    assert Counter(r['group'] for r in rows) == {'Single':800,'Double':400,'Triple':200}
    valcheck = read(paths[3]); assert valcheck['status'] == 'PASS' and valcheck['verified_wavs'] == 256
    pin_check(valcheck['result_artifact']); pin_check(valcheck['run_lock_artifact'])
    generated = read(valcheck['result_artifact']['path'])['rows']
    valfiles = index(read(paths[4]), ('sample_id','branch'))
    folded = index(read(paths[5])['rows'], ('sample_id',))
    assert len(generated) == len(folded) == 64 and len(valfiles) == 256
    valrows = []
    for row in generated:
        sid = row['sample_id']; fold = folded[sid,]
        assert row['official_split'] == fold['official_split'] == 'val'
        assert row['source_id'] == fold['source_id'] and row['prompt'] == fold['prompt']
        assert row['specifics'] == fold['specifics'] and set(row['specifics']) <= ATTRS
        assert len(row['specifics']) == len(set(row['specifics'])) == 1
        audio = {}
        for branch in BRANCHES:
            rec = valfiles[sid,branch]
            assert rec['frames'] == FRAMES[branch] and rec['samplerate'] == 44100
            assert rec['subtype'] == 'PCM_16'
            audio[branch] = file_description(rec, row['hashes'][branch], header_frames=FRAMES[branch])
        valrows.append(dict(sample_id=sid,source_id=row['source_id'],official_split='val',
            scope='official_val',group='Single',generation_stratum=fold['group'],
            attributes=row['specifics'],prompt=row['prompt'],outer_fold=fold['outer_fold'],audio=audio))
    assert len(index(valrows, ('sample_id',))) == len(set(r['source_id'] for r in valrows)) == 64
    assert {r['source_id'] for r in rows}.isdisjoint(r['source_id'] for r in valrows)
    put(dest/'test_manifest.json', dict(rows=rows, new_method_scoring_allowed=False,
        provenance=pins, waveform_payloads_read=False))
    put(dest/'val_manifest.json', dict(rows=valrows, selection_allowed=False,
        provenance=pins, waveform_payloads_read=False))
    free = shutil.disk_usage('.').free; gib = 2**30
    float_bytes = SUPPORT * 2 * 8 + 128
    pcm_bytes = SUPPORT * 2 * 2 + 44
    naive_test = 1400 * 9 * (float_bytes + pcm_bytes)
    # Baselines can retain their source bytes. Only X and the 200 unique clean
    # sources need a trimmed PCM reference; V/S already have the common length.
    six_new = 1400 * 6 * (float_bytes + pcm_bytes)
    prefix = (1400 + len(clean_hashes)) * pcm_bytes
    selection = 150 * 64 * 2 * (float_bytes + pcm_bytes)
    headroom = 15*gib
    total_existing = sum(a['bytes'] for r in rows for a in r['audio'].values())
    storage = dict(utc=now(), free_bytes=free, retained_headroom_bytes=headroom,
        naive_nine_branch_test_bytes=naive_test,
        six_new_test_branches_bytes=six_new, trimmed_X_unique_C_bytes=prefix,
        baseline_reuse_test_bytes=six_new+prefix,
        maximum_selection_two_variants_150_by_64_bytes=selection,
        conservative_test_fits=six_new+prefix+headroom<=free,
        naive_test_fits=naive_test+headroom<=free,
        selected_test_and_all_validation_renders_fit=six_new+prefix+selection+headroom<=free,
        compression_factor_assumed=None, output_deletion_permitted=False,
        full_inventory_verification_once_per_scalar_bytes=total_existing*1400*9,
        interpretation='Payload/header calculation, not a measured compressed output size or runtime')
    put(dest/'storage_plan.json', storage)
    step = read(paths[6]); pq = read(paths[7])
    gates = dict(lag_status=step['status'],lag_files=step['lag_flags'],
        lag_limit=step['gate_allowed_files'],scalar_parity=step['parity'],
        pq_status=pq['status'],pq_failed_checks=pq['failed_pq_checks'],
        amendment_status='PENDING_UNAUTHORIZED', new_scoring_permitted=False,
        prepared_adapter_is_not_authorization=True)
    put(dest/'gates.json', gates)
    for pin in pins: pin_check(pin)
    result = dict(utc=now(),status='METADATA_READY_EXECUTION_BLOCKED',
        test_samples=len(rows),test_sources=200,val_samples=len(valrows),val_sources=64,
        files_joined=5600+256,source_overlap=0,metadata_identity_checks='PASS',
        historical_wav_hashes_agree=True,current_file_sizes_checked=True,
        current_wav_hashes_recomputed=False,waveform_payload_reads=0,model_calls=0,
        new_method_scores=0,selection_trials=0,new_gpu_hours=0,
        fixed_test_storage_fits_with_baseline_reuse=storage['conservative_test_fits'],
        original_scientific_gates_unchanged=True)
    put(dest/'result.json', result)
    doc = ['# Official execution preflight — metadata only','',
        'All 1,400 official-test samples and 64 official-validation samples are joined to their original manifests, source IDs, prompts, attributes, split declarations and four waveform hashes. There is no source overlap. All 5,856 records agree with the prior verification receipts and current file sizes. No waveform payload or metric was read; current waveform hashes must be rechecked when a permitted executor reads each file.','',
        'The original lag, scalar-parity and PQ-parity failures remain. The amendment is pending, the fixed executor remains synthetic-only, and these manifests do not authorize rendering, scoring or selection.','',
        '## Storage and execution scaling','',
        '| Prospective storage, uncompressed float64 plus PCM16 | GiB |',
        '|---|---:|',f'| Free at audit | {free/gib:.2f} |',
        f'| Nine test branches using the fixture storage layout | {naive_test/gib:.2f} |',
        f'| Six new test branches, reusing original V/S and retaining trimmed X/unique C | {(six_new+prefix)/gib:.2f} |',
        f'| Maximum 150 × 64 × two validation variants | {selection/gib:.2f} |',
        f'| Required free headroom | {headroom/gib:.2f} |','',
        'Neither duplicating all fixture waveforms nor retaining every uncompressed selection candidate fits the current disk plan. Even baseline reuse must be checked against the headroom. This is a capacity estimate; no output was deleted and no compression ratio is assumed. A later executor should retain losslessly compressed pre-clamp values, reuse identical baseline bytes and reserve space before each atomic output. It must stop cleanly on insufficient space, with no skipped sample or replaced trial.','',
        f"The synthetic fixture rechecks every input hash on each operation. Just one whole-test-inventory verification per scalar call would read {total_existing*1400*9/2**40:.1f} TiB, before the other verification calls. Do not scale that implementation literally: pin metadata/runtime once, verify each touched input before/after use, cache unchanged file identity within one locked process, and verify completed artifact hashes on resume. This is a necessary execution redesign, not a relaxation of scientific provenance.",'',
        'The committed common-prefix rule remains 1,320,960 stereo frames at 44.1 kHz. Original baseline tables stay intact. Any canonical common-support baseline recomputation still requires the explicit protocol decision; the plan itself does not make it permissible.','',
        f'Evidence: `{dest}/test_manifest.json`, `val_manifest.json`, `storage_plan.json`, `gates.json`, `result.json`.']
    (DOCS/'B1_OFFICIAL_EXECUTION_PREFLIGHT.md').write_text('\n'.join(doc)+'\n')
    record(ctx,'v16_official_execution_preflight_v2',sorted(p for p in dest.iterdir() if p.is_file()),
        status=result['status'],split='metadata_only_official_test_and_val')
    print(json.dumps(result))


if __name__ == '__main__':
    try:
        main()
    except BaseException as exc:
        root = OUT/PHASE
        launch_path = OUT/(PHASE+'-launch.json')
        if launch_path.exists() and root.exists() and not (root/'result.json').exists():
            original = read(launch_path)
            snapshot = root/'source_at_failed_launch.py'
            snapshot.write_bytes(Path(__file__).read_bytes())
            put(root/'result.json',dict(utc=now(),status='FAIL',error=redact(str(exc)),
                error_type=type(exc).__name__,waveform_payload_reads=0,model_calls=0))
            ctx = dict(original,receipt=str(launch_path),start=time.monotonic(),cpu_start=time.process_time())
            record(ctx,'v16_'+PHASE.replace('-','_'),sorted(p for p in root.iterdir() if p.is_file()),
                status='FAIL',wall_s=None,cpu_s=None,split='metadata_only')
        raise
