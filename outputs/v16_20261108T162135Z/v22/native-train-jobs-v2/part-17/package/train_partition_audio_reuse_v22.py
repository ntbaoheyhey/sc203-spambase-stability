"""Reuse original pinned shards and fetch only uniquely owned new train shards."""
import io
import json
from pathlib import Path
import re
import shutil
import time
import unittest
import urllib.request
from urllib.parse import urlsplit


def write_new(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def download_new_shard(expected, pin, store, deadline, opener=urllib.request.urlopen):
    from sonic_panel.fgd_contracts import sha256_file, verify_stored_shard
    name = pin['path']
    if (not re.fullmatch(r'data/[0-9]+\.parquet', name)
        or not re.fullmatch('[a-f0-9]{40}', expected['dataset_revision'])
        or expected['dataset'] != 'amaai-lab/SonicMasterDataset'
        or not pin['whole_shard_download_allowed']
        or set(pin['stored_shard_official_rows']) != {'train'}):
        raise ValueError('Only pinned whole train shards are downloadable')
    url = 'https://huggingface.co/datasets/'+expected['dataset']+'/resolve/'+expected['dataset_revision']+'/'+name
    for attempt in (1,2):
        if Path('STOP').exists() or time.monotonic() >= deadline:
            raise RuntimeError('STOP or worker deadline before transfer')
        path = Path(store)/(Path(name).stem+'-attempt-'+str(attempt)+'.parquet')
        partial = path.with_suffix('.parquet.partial')
        intent = path.with_suffix('.intent.json')
        write_new(intent, dict(shard=name, attempt=attempt, expected_sha256=pin['expected_sha256'],
            expected_bytes=pin['size'], revision=expected['dataset_revision'], network_retry=False))
        with opener(url, timeout=180) as response:
            final = urlsplit(response.geturl())
            if (response.status != 200 or final.scheme != 'https'
                or not (final.hostname == 'huggingface.co'
                        or final.hostname.endswith(('.huggingface.co','.hf.co','.cloudfront.net')))):
                raise ValueError('Unexpected pinned-file response origin/status')
            with partial.open('xb') as stream:
                count = 0
                while True:
                    block = response.read(1024*1024)
                    if not block:
                        break
                    stream.write(block)
                    count += len(block)
                    if Path('STOP').exists() or time.monotonic() >= deadline:
                        raise RuntimeError('STOP or worker deadline during transfer')
                    if count > pin['size']+1024*1024:
                        raise ValueError('Stored transfer exceeds expected size bound')
        partial.rename(path)
        observed = dict(bytes=path.stat().st_size,sha256=sha256_file(path))
        try:
            checked = verify_stored_shard(path,pin)
        except ValueError:
            write_new(path.with_suffix('.mismatch.json'), dict(status='HASH_MISMATCH',attempt=attempt,
                expected=pin,observed=observed,one_redownload_allowed=attempt==1))
            if attempt==2:
                raise
            continue
        checked.update(shard=name,path=str(path),attempt=attempt,revision=expected['dataset_revision'])
        write_new(path.with_suffix('.verified.json'),checked)
        return str(path),checked
    raise AssertionError('Unreachable transfer state')



def original_mounts(layout, partition, input_root):
    """Resolve only exact original result identities; never replace a missing mount."""
    from sonic_panel.fgd_contracts import sha256_file
    from sonic_panel.fgd_train_shards import within
    owners = {owner['name']: owner for owner in layout['retained_owners']}
    if len(owners) != len(layout['retained_owners']):
        raise ValueError('Duplicate original owner identity')
    needed = sorted({layout['reuse_shards'][name]['owner'] for name in partition['reuse_shards']})
    roots = {}
    for name in needed:
        owner = owners[name]
        candidates = []
        for candidate in Path(input_root).rglob('fgd-audio/result.json'):
            relative = str(candidate.relative_to(input_root))
            checked = within(input_root, relative)
            if checked.is_file() and sha256_file(checked) == owner['result']['sha256']:
                candidates.append(checked)
        if len(candidates) != 1:
            raise ValueError('Missing or ambiguous original train-shard owner: ' + name)
        roots[name] = str(candidates[0].parent.parent)
    return roots

def main(spec):
    started=time.monotonic()
    from stage_original_metadata_v22 import restore,sha
    from sonic_panel.fgd_contracts import pinned_json, require_codec_branch
    from sonic_panel.fgd_train_shards import gated_partition, validate_partition
    from sonic_panel.fgd_train_audio import extract_partition
    for name,digest in spec['source_hashes'].items():
        if sha(name)!=digest:
            raise ValueError('Changed worker or certified contract')
    runtime=json.loads(Path('offline-bootstrap/result.json').read_text())
    if runtime['status']!='PASS_OFFLINE_PINNED_BOOTSTRAP' or runtime['target_account']!=spec['account']:
        raise ValueError('Account pinned runtime not established')
    out=Path('train-audio-owner')
    out.mkdir(exist_ok=False)
    try:
        test_output=io.StringIO()
        suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in spec['test_modules'])
        tested=unittest.TextTestRunner(stream=test_output,verbosity=2).run(suite)
        (out/'tests.log').write_text(test_output.getvalue())
        if not tested.wasSuccessful() or tested.testsRun!=spec['expected_tests']:
            raise ValueError('Pinned train extraction contracts failed')
        ap,lp=spec['gate_archive'],spec['gate_members']
        candidates=[p for p in Path('/kaggle/input').rglob(ap['name'])
            if p.is_file() and p.stat().st_size==ap['bytes'] and sha(p)==ap['sha256']]
        if len(candidates)!=1:
            raise ValueError('Missing/ambiguous original causal evidence mount')
        staged=restore(candidates[0],ap,candidates[0].parent/lp['name'],lp,Path('.'))
        cache=spec['cache']
        require_codec_branch(cache['phase_r_audit'], cache['phase_r_analysis'])
        expected=pinned_json(cache['expected_lfs'])
        layout=pinned_json(cache['layout'])
        partition, _=validate_partition(layout, pinned_json(cache['manifest']), expected, cache['partition'])
        mounts=original_mounts(layout, partition, '/kaggle/input')
        resolved=gated_partition(cache,mounts)
        pins={p['path']:p for p in expected['files']}
        total=sum(pins[name]['size'] for name in resolved['new_shards'])
        if total!=spec['expected_download_bytes'] or total>spec['max_download_bytes']:
            raise ValueError('Changed transfer ownership or byte bound')
        if shutil.disk_usage('.').free<resolved['partition']['prospective_workspace_bytes']:
            raise ValueError('Insufficient remote workspace')
        store=out/'verified-shards'
        store.mkdir()
        write_new(out/'intent.json',dict(spec=spec,runtime=runtime,gate_stage=staged,partition=resolved['partition'],
            metric_calls=0,model_calls=0,gpu_hours=0))
        paths,transfers={},[]
        deadline=started+spec['max_worker_seconds']
        for name in resolved['new_shards']:
            path,transfer=download_new_shard(expected,pins[name],store,deadline)
            paths[name]=path
            transfers.append(transfer)
            print(json.dumps(dict(verified_shards=len(transfers),expected=len(resolved['new_shards']))),flush=True)
        result=extract_partition(cache,mounts,paths,Path('train-audio'))
        write_new(out/'result.json',dict(status='COMPLETE_TRAIN_PARTITION_AUDIO',partition=cache['partition'],
            sources=result['sources'],samples=result['samples'],transfers=transfers,
            original_mounts=mounts, reused_shards=resolved['reused'],
            audio_result=dict(path='train-audio/result.json',sha256=sha('train-audio/result.json')),
            source_hashes=spec['source_hashes'],runtime=runtime['runtime'],tests=tested.testsRun,
            metric_calls=0,model_calls=0,gpu_hours=0,training_steps=0,wall_seconds=time.monotonic()-started))
        print(json.dumps(dict(status='COMPLETE_TRAIN_PARTITION_AUDIO',sources=result['sources'],samples=result['samples'])),flush=True)
    except BaseException as exc:
        write_new(out/'failure.json',dict(status='PARKED_PRESERVE_ORIGINAL_BYTES',error_type=type(exc).__name__,
            metric_calls=0,model_calls=0,gpu_hours=0,wall_seconds=time.monotonic()-started))
        raise RuntimeError('Train cache owner parked; inspect preserved typed evidence') from None
