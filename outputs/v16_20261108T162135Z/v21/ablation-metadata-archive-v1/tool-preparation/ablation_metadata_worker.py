"""Copy exact metadata from original completed outputs; never run a scorer."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile

SUFFIXES={'.json','.jsonl','.txt','.log'}


def sha(path):
    digest=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
    return digest.hexdigest()


def safe_relative(value):
    path=PurePosixPath(value)
    if not value or path.is_absolute() or '..' in path.parts or '\\' in value or str(path)!=value:
        raise ValueError('Unsafe original metadata path')
    return path


def export_one(job,input_root,output):
    name=job['name']
    if name not in {'ablation-score-1-'+str(i) for i in range(1, 5)} or '/' in name or '\\' in name:
        raise ValueError('Unsupported original owner')
    expected={row['path'] for row in job['files']}
    if len(expected)!=len(job['files']) or 'ablation-scored/result.json' not in expected:
        raise ValueError('Incomplete or duplicated original inventory')
    for value in expected:
        if safe_relative(value).suffix not in SUFFIXES:raise ValueError('Non-metadata file forbidden')
    candidates=[p for p in Path(input_root).rglob('ablation-scored/result.json')
                if sha(p)==job['original_result']['sha256']]
    if len(candidates)!=1:raise ValueError('Unique original mounted summary required')
    mount=candidates[0].parent.parent
    actual={p.relative_to(mount).as_posix() for p in mount.rglob('*') if p.is_file() and p.suffix in SUFFIXES}
    # The prior codec transport diagnosed the platform-only __output__.json member.
    # This new transport accepts its presence or absence, records its exact bytes
    # by hash, and still requires every original terminal-listing member.
    # Its bytes remain in the read-only mount; preserve its hash separately and
    # export exactly the unchanged original terminal inventory.
    extra = actual - expected
    allowed_extra = set(job.get('diagnosed_mount_extras', []))
    if allowed_extra not in (set(), {'__output__.json'}):
        raise ValueError('Unsupported diagnosed inventory exception')
    if expected - actual or not extra.issubset(allowed_extra):
        raise ValueError('Mounted metadata inventory differs from diagnosed terminal listing')
    auxiliary = []
    for relative in sorted(extra):
        source = mount / relative
        if source.is_symlink() or not source.is_file():
            raise ValueError('Unsafe mounted auxiliary metadata')
        source.resolve().relative_to(mount.resolve())
        auxiliary.append(dict(path=relative, sha256=sha(source), bytes=source.stat().st_size,
                              role='MOUNT_AUXILIARY_NOT_ORIGINAL_TERMINAL_OUTPUT'))
    files=[]
    archive=Path(output)/(name+'.metadata.tar.gz')
    with archive.open('xb') as raw:
        with tarfile.open(fileobj=raw,mode='w:gz') as tar:
            for relative in sorted(expected):
                if Path('STOP').exists():raise RuntimeError('Root STOP')
                source=mount/relative
                source.resolve().relative_to(mount.resolve())
                if source.is_symlink() or not source.is_file():raise ValueError('Original metadata is not a regular file')
                digest=sha(source)
                size=source.stat().st_size
                with source.open('rb') as stream:
                    info=tarfile.TarInfo(name+'/'+relative)
                    info.size=size;info.mode=0o644;info.mtime=0
                    tar.addfile(info,stream)
                if sha(source)!=digest:raise ValueError('Original bytes changed during metadata export')
                files.append(dict(path=relative,sha256=digest,bytes=size))
    return dict(name=name,original_ref=job['ref'],original_kernel_id=job['kernel_id'],
        original_version=job['version'],source_receipt_sha256=job['source_receipt']['sha256'],
        original_result_sha256=job['original_result']['sha256'],files=files,
        archive=dict(path=archive.name,sha256=sha(archive),bytes=archive.stat().st_size),
        metric_calls=0,inference_calls=0,audio_files_copied=0,
        mounted_auxiliary=auxiliary, inventory_diagnosis=job.get('inventory_diagnosis'))


def main(spec,input_root='/kaggle/input',output='ablation-metadata-export'):
    if Path('STOP').exists():raise RuntimeError('Root STOP')
    if spec['purpose']!='EXACT_ORIGINAL_METADATA_EXPORT' or spec['gpu'] is not False:
        raise ValueError('Metadata-only CPU contract required')
    output=Path(output);output.mkdir(exist_ok=False)
    records=[]
    try:
        for job in spec['jobs']:
            record=export_one(job,input_root,output)
            with (output/(job['name']+'.manifest.json')).open('x') as stream:
                json.dump(record,stream,indent=2);stream.write('\n')
            records.append(record)
        result=dict(status='EXACT_ORIGINAL_METADATA_ARCHIVES',jobs=records,
                    metric_calls=0,inference_calls=0,audio_files_copied=0,gpu_hours=0,selection=False)
        with (output/'result.json').open('x') as stream:
            json.dump(result,stream,indent=2);stream.write('\n')
        print(json.dumps(dict(status=result['status'],jobs=len(records),
                             metadata_files=sum(len(r['files']) for r in records),metric_calls=0)),flush=True)
        return result
    except Exception as exc:
        with (output/'failure.json').open('x') as stream:
            json.dump(dict(status='PARTIAL_ARCHIVE_PRESERVED',error_type=type(exc).__name__,
                           completed_jobs=len(records),metric_calls=0),stream,indent=2)
        raise
