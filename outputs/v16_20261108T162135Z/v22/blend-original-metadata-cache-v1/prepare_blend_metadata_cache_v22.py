"""Prepare byte-identical original train-dev metadata, never score or download."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'src']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from sonic_panel.fgd_f0_bindings import verify_baseline_owner

BASE = Path('outputs/v16_20261108T162135Z/v20b')
DEST = BASE.parent/'v22/blend-original-metadata-cache-v1'
ARCHIVE = Path('.qa/v21/blend-original-metadata-v22.tar.gz')
MANIFEST = BASE.parent/'v21/fgd-data-v2/fgd-dev.json'


def main():
    docs = reenter()
    assert not DEST.exists() and not ARCHIVE.exists(), 'Preserve existing preparation'
    assert MANIFEST.is_file()
    progress('PRE-STEP v22/original blend metadata cache: authority=v22 V change 2, private SC203 asset scope and section 5e; duplicate check=all ten original baseline collections, no existing blend cache/score identity, original metrics reused only; account=none/GPU=0. Prepare hash-pinned metadata archive and deterministic complete-dev ownership; no audio/model transfer or scientific request.')
    paths = {MANIFEST}
    owners = []
    for folder in sorted(BASE.glob('baseline-score-dev*')):
        result_path = folder/'collected/fgd-baseline-scored/result.json'
        if not result_path.exists():
            continue
        binding = {key: dict(path=str(path), sha256=sha(path)) for key, path in dict(
            collection=folder/'metadata-collection.json', result=result_path,
            run_lock=result_path.with_name('run-lock.json'),
            metric_audit=result_path.with_name('metric-audit.json')).items()}
        result, lock, requests = verify_baseline_owner(binding)
        assert result['status'] == 'COMPLETE_FIXED_TRAIN_DEV_BASELINES'
        assert result['manifest_sha256'] == sha(MANIFEST)
        assert subprocess.check_output(['git','show','HEAD:'+str(folder/'metadata-collection.json')]) == (folder/'metadata-collection.json').read_bytes()
        for pin in read(folder/'metadata-collection.json')['files']:
            path = Path(pin['path'])
            assert not path.is_absolute() and '..' not in path.parts and path.suffix in {'.json','.jsonl','.txt','.log'}
            assert sha(path) == pin['sha256']
            paths.add(path)
        paths.add(folder/'metadata-collection.json')
        owners.append(dict(name=folder.name, account=read(folder/'spec.json')['account'],
            kernel_ref=read(folder/'submission.json')['ref'].removeprefix('/code/'),
            sources=sorted({r['source_id'] for r in result['rows']}),
            samples=result['samples'], wall_seconds=result['wall_s'], binding=binding))
    manifest = read(MANIFEST)
    assert len(owners) == 10 and sum(len(o['sources']) for o in owners) == manifest['sources'] == 64
    assert {s for o in owners for s in o['sources']} == {r['source_id'] for r in manifest['rows']}
    DEST.mkdir(parents=True, exist_ok=False)
    pins = [dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(paths)]
    with tarfile.open(ARCHIVE, 'x:gz', compresslevel=6) as archive:
        for pin in pins:
            path = Path(pin['path'])
            assert sha(path) == pin['sha256']
            info = tarfile.TarInfo(pin['path'])
            info.size, info.mode, info.mtime = pin['bytes'], 0o644, 0
            with path.open('rb') as stream:
                archive.addfile(info, stream)
    with tarfile.open(ARCHIVE, 'r:gz') as archive:
        actual = {}
        for member in archive:
            assert member.isfile()
            body = archive.extractfile(member).read()
            actual[member.name] = (len(body), hashlib.sha256(body).hexdigest())
        assert actual == {p['path']:(p['bytes'],p['sha256']) for p in pins}
    listing = dict(schema='sc203-original-train-dev-metadata-v22', files=pins,
        original_owners=owners, manifest=dict(path=str(MANIFEST),sha256=sha(MANIFEST)),
        scientific_metric_calls=0, audio_files=0, model_files=0)
    (DEST/'members.json').write_text(json.dumps(listing,indent=2)+'\n')
    record = dict(utc=utc(),status='VERIFIED_ORIGINAL_METADATA_ARCHIVE',
        owner='lquangnhtt',dataset='lquangnhtt/sc203-v22-original-dev-metadata-20261111',
        files=[dict(name=ARCHIVE.name,source=str(ARCHIVE),bytes=ARCHIVE.stat().st_size,sha256=sha(ARCHIVE))],
        members=dict(path=str(DEST/'members.json'),sha256=sha(DEST/'members.json')),
        metadata_files=len(pins),uncompressed_bytes=sum(p['bytes'] for p in pins),
        total_bytes=ARCHIVE.stat().st_size,reentry_documents=docs,
        sources=64,samples=448,new_jobs=0,metric_calls=0,gpu_hours=0,downloads=0)
    (DEST/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
    shutil.copyfile(__file__,DEST/Path(__file__).name)
    progress('RESULT v22/original metadata cache verified: '+str(len(pins))+' files from ten original baseline owners, byte-identical archive; evidence='+str(DEST/'manifest.json')+'; scientific calls=0.')
    checkpoint('v22 prepare original train-dev metadata cache',
        'Upload this committed metadata-only cache once as private under lquangnhtt, verify and grant only authorized SC203 consumers. Collect signed blend bootstrap; preserve original Phase R jobs.',[DEST])
    print(json.dumps(dict(status=record['status'],files=len(pins),archive_bytes=record['total_bytes'])),flush=True)


if __name__ == '__main__':
    main()
