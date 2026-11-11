"""Bind remaining no-reuse partitions with the original certified audio worker."""
import copy
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'src']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import BASE, pack
from sonic_panel.fgd_train_shards import gated_partition


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    root = BASE.parent
    dest = root / 'v22/train-audio-no-reuse-preparation-v1'
    assert not dest.exists()
    original = BASE / 'train-audio-p21-v22'
    result_path = original / 'collected/train-audio-owner/result.json'
    result = read(result_path)
    assert result['status'] == 'COMPLETE_TRAIN_PARTITION_AUDIO' and result['tests'] == 24
    spec0 = read(original / 'inputs.json')
    meta0 = read(original / 'spec.json')
    assert result['source_hashes'] == spec0['source_hashes']
    package = root / 'v22/train-audio-part21-preparation-v2/package'
    files = {name: str(package / name) for name in spec0['source_hashes']}
    assert all(sha(path) == spec0['source_hashes'][name] for name, path in files.items())
    layout = read(spec0['cache']['layout']['path'])
    parts = [p for p in layout['partitions'] if not p['reuse_shards'] and p['index'] != 21]
    assert [p['index'] for p in parts] == [3, 4]
    progress('PRE-STEP v22/bind remaining no-reuse train partitions: authority=v22 section 2, amendment-2 and section 5e; duplicate check=frozen 21-part layout, original partition-21 result, absent partition-03/04 owners, disjoint complete source/shard ownership; account=lquangnhtt CPU/GPU=0. Reuse the exact remotely passing 24-test worker and private datasets; new pure-train shard transfers remain inside Kaggle, none to Mac.')
    dest.mkdir(parents=True, exist_ok=False)
    jobs = []
    for part in parts:
        name = 'train-audio-p%02d-v22' % part['index']
        assert not (BASE / name).exists()
        spec = copy.deepcopy(spec0)
        spec['cache']['partition'] = part['index']
        assert gated_partition(spec['cache'], {})['partition'] == part
        spec['expected_download_bytes'] = part['expected_new_download_bytes']
        spec['max_download_bytes'] = part['expected_new_download_bytes']
        scale = max(part['total_stored_bytes'] / spec0['expected_download_bytes'],
                    len(part['sample_ids']) / result['samples'])
        # Original end-to-end wall time is measured; retain ample setup/network headroom.
        bound = math.ceil(900 + 4 * scale * result['wall_seconds'])
        spec['max_worker_seconds'] = max(5400, bound)
        timeout = spec['max_worker_seconds'] + 1800
        assert timeout <= 43200
        entry = 'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nsys.path.insert(0,"tests/v21")\nfrom train_partition_audio_v22 import main\nmain(bundle["spec"])'
        folder = pack(name, meta0['account'], files, entry, spec, timeout=timeout,
                      datasets=meta0['datasets'])
        assert len(read(folder / 'spec.json')['title']) <= 50
        jobs.append(dict(account=meta0['account'], folder=str(folder), source_refs=[],
                         datasets=meta0['datasets'], partition=part['index'], sources=len(part['source_ids']),
                         samples=len(part['sample_ids']), expected_download_bytes=spec['expected_download_bytes'],
                         worker_seconds=spec['max_worker_seconds'], session_seconds=timeout,
                         measured_scaled_bound_seconds=bound))
    record = dict(utc=utc(), status='PREPARED_UNIQUE_NO_REUSE_PARTITIONS', jobs=jobs,
                  original_runtime=pin(result_path), original_collection=pin(original / 'metadata-collection.json'),
                  unchanged_worker_source_hashes=spec0['source_hashes'], new_jobs=0, metric_calls=0,
                  gpu_hours=0, mac_audio_download_bytes=0,
                  dataset_verification=pin(root / 'v22/binary-evidence-transport-v1/verified.json'),
                  mounted_byte_certification=pin(BASE / 'binary-evidence-v22/summary-collection.json'))
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/two unique no-reuse train owners prepared with unchanged certified worker; expected Kaggle-only transfer=' + str(sum(j['expected_download_bytes'] for j in jobs)) + ' bytes; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 prepare remaining no-reuse train cache owners',
               'Submit unique train-audio-p03-v22 and p04-v22 once; monitor EC/blend; extend original-mount reuse for remaining partitions and prepare matched GPU profile.',
               [dest, *[j['folder'] for j in jobs]])
    print(json.dumps({'status': record['status'], 'jobs': jobs}), flush=True)


if __name__ == '__main__':
    main()
