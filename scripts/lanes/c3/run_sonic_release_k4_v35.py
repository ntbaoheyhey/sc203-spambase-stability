"""Recompute the C1-233 aggregate releases from their original private C3 inputs."""
import argparse
import ast
import base64
import csv
import hashlib
import io
import json
import subprocess
import zlib
from pathlib import Path
from tempfile import TemporaryDirectory

from guard_c3 import guard
from kaggle_access import authenticate, metadata_client
from kaggle_v34 import collect, program, submit
from live_capacity import read_only_retry


OWNER = 'cementtttt'
DECISION = 'be6151a813be0c5c879908c6deb6d12f1a72021e'
DECISION_SHA = '1ad187ebbb0510f5ce35a1a935d80aeac260f578757ce21d182a6792daa3ddc9'
ANALYSIS_SHA = '34339c5182903b701170f47dd0e2216e2a56cdaad34bab813b2a2552638f1b5d'
OUT = Path('outputs/lanes/c3/sonic_eval_v35')
WORKER = Path('src/lanes/c3/sonic_release_k4_v35.py')
PUBLISHED = {
    'vocal': (146959314, '052e531af2be501095eb7370dd970bedf8f4697d68dcd7a5c41908b8c5455e56'),
    'r11': (146960315, 'eb92605aed13ce90018cf44cba4306b4ca8280bf695c9c6b2c4380defd2d9bd5'),
}
PARENTS = {
    'vocal': ('sc203-c3-v34-val-tables-vocal-e001-e008-r1', 146799827,
              '83b767fa2644b9b57fe8170644e89b34f6eb8fc8769e2f30667fb5a66ab2cbd5',
              {'localisation.csv':'f88854624b29fe6a69b17811b114190751e2c799f0aed2a0c79c0a882b6c2a7a',
               'floors.csv':'01769c04f3c373dba1090ed11f52aca0ca4020dae53fd26714122738526b6ff2',
               'matched.csv':'7bb0f2270b21eea95e9ca6da22fab58e5937d710126d29b0261d63c66ff9e57a'}),
    'r11': ('sc203-c3-v34-val-tables-mix-e001-e012-r11', 146891935,
            'fafeaf987f71f0b559fc8bc7bac5249adb1b94bfe90735a4817b2632dda92e90',
            {'matched.csv':'4667940ef08814b558071e81763000438fcdcbf3a0015f8cf5c29497007b6e07'}),
}


def job_name(scope):
    return 'sc203-c3-v34-val-c1-233-' + scope + '-k4-r1'


def verify_published_job(scope):
    from account_pool_c3 import metadata
    ref = OWNER+'/'+job_name(scope)
    observed = read_only_retry(lambda: metadata(authenticate(OWNER),'kernel',ref))
    if (not observed['private'] or observed['version'] != 1
            or (observed['id'],observed['source_sha256']) != PUBLISHED[scope]):
        raise ValueError('The remote ref does not identify the published K4 version')


def package(scope):
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest, ApiGetKernelSessionStatusRequest

    name, kernel_id, code_sha, aggregate_hashes = PARENTS[scope]
    parent = OWNER + '/' + name
    guard(OWNER, parent)
    raw = subprocess.check_output(['git','show',DECISION+':docs/v35/sonic_val/selector_decision.json'])
    decision = json.loads(raw)
    if (hashlib.sha256(raw).hexdigest() != DECISION_SHA or decision['status'] != 'READY'
            or decision['input_separator'] != 'scnet_small'):
        raise ValueError('C1-233 release or decision identity differs')
    with metadata_client(authenticate(OWNER)) as client:
        kernels = client.kernels.kernels_api_client
        get, status = ApiGetKernelRequest(), ApiGetKernelSessionStatusRequest()
        for request in (get,status):
            request.user_name, request.kernel_slug = OWNER, name
        remote = read_only_retry(lambda: kernels.get_kernel(get))
        terminal = read_only_retry(lambda: kernels.get_kernel_session_status(status)).status.name
    meta, source = remote.metadata, remote.blob.source
    if (terminal != 'COMPLETE' or not meta.is_private or meta.id != kernel_id or meta.current_version_number != 1
            or meta.enable_gpu or hashlib.sha256(source.encode()).hexdigest() != code_sha):
        raise ValueError('The parent must be the original completed private v1')
    worker, entry = source.rsplit("\nif __name__ == '__main__':\n",1)
    entry_tree = ast.parse('if True:\n'+entry)
    payload, = [ast.literal_eval(n.args[0]) for n in ast.walk(entry_tree)
                if isinstance(n,ast.Call) and ast.unparse(n.func)=='base64.b64decode']
    original = json.loads(zlib.decompress(base64.b64decode(payload)))
    if (original['ref'] != parent or original['analysis_manifest_sha256'] != ANALYSIS_SHA
            or original['draws'] != 10000 or original['seed'] != 20261120):
        raise ValueError('The parent program does not contain the registered analysis')
    hashes = dict(aggregate_hashes)
    for filename in ('status.json','coverage.csv'):
        hashes[filename] = hashlib.sha256((OUT/name/filename).read_bytes()).hexdigest()
    spec = dict(ref=OWNER+'/'+job_name(scope),scope=scope,parent=parent,parent_source_sha256=code_sha,
                decision_commit=DECISION,parent_spec=original,parent_digests=hashes)
    joined = (worker+'\n\nfrozen_table_main = main\n\n'+WORKER.read_text()
              +'\n\ndef main(spec, out):\n    verify_release(spec, out, frozen_table_main, mounted)\n')
    fields = meta.to_dict()
    mounts = sorted({*fields['kernelDataSources'],parent})
    source = program(WORKER,spec,'val_release_check',worker_source=joined)
    return source,mounts,fields.get('datasetDataSources',[])


def released_csv(scope, filename, raw):
    if filename != 'matched.csv':
        return filename, raw
    if scope == 'r11':
        return 'mixture_matched_r11.csv', raw
    reader = csv.DictReader(io.StringIO(raw.decode(), newline=''))
    buffer = io.StringIO(newline='')
    writer = csv.DictWriter(buffer, fieldnames=reader.fieldnames, lineterminator='\n')
    writer.writeheader()
    methods = {'htdemucs','scnet_small','melband_kj'}
    rows = [r for r in reader if r['endpoint']=='d_to_C' and r['separator'] in methods]
    if len(rows) != 54:
        raise ValueError('Expected six E001 vocal panels for each model and weighting')
    writer.writerows(rows)
    return 'method_vocal_matched_e001.csv', buffer.getvalue().encode()


def release_tables(scope):
    name, _, code_sha, expected = PARENTS[scope]
    check = json.loads((OUT/job_name(scope)/'check.json').read_bytes())
    if (check['status'] != 'MATCH' or check['decision_commit'] != DECISION
            or check['ref'] != OWNER+'/'+job_name(scope) or check['parent'] != OWNER+'/'+name
            or check['parent_source_sha256'] != code_sha or check['parent_version'] != 1
            or check['analysis_manifest_sha256'] != ANALYSIS_SHA):
        raise ValueError('The numerical readback does not identify this C1-233 release')
    release = OUT/'c1_233_release'
    release.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=release) as temp:
        staged = Path(temp)
        _, fetched = collect(OWNER,name,set(expected),'val_tables',staged)
        if set(expected) != fetched:
            raise ValueError('Missing original aggregate CSV')
        outputs = []
        for filename, checksum in expected.items():
            raw = (staged/filename).read_bytes()
            verified = check['aggregate_tables'][Path(filename).stem]['parent_sha256']
            if hashlib.sha256(raw).hexdigest() != checksum or checksum != verified:
                raise ValueError(f'Original {filename} differs from the verified table')
            dest, body = released_csv(scope,filename,raw)
            if (release/dest).is_file() and (release/dest).read_bytes() != body:
                raise ValueError(f'Conflicting previously released {dest}')
            (staged/dest).write_bytes(body)
            outputs.append(dest)
        for dest in outputs:
            (staged/dest).replace(release/dest)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=('prepare','submit','collect','release'))
    cli.add_argument('scope',choices=tuple(PARENTS))
    args = cli.parse_args()
    name = job_name(args.scope)
    guard(OWNER,OWNER+'/'+name)
    if args.action in ('collect','release'):
        verify_published_job(args.scope)
    if args.action == 'release':
        release_tables(args.scope)
        return
    if args.action == 'collect':
        collect(OWNER,name,{'check.json'},'val_release_check',OUT/name)
        return
    source,mounts,datasets = package(args.scope)
    print(json.dumps(dict(ref=OWNER+'/'+name,prepared_source_sha256=hashlib.sha256(source.encode()).hexdigest(),
                          published_v1_sha256=PUBLISHED[args.scope][1],bytes=len(source.encode()),
                          kernel_sources=len(mounts))), flush=True)
    if args.action == 'submit':
        submit(OWNER,name,source,kernels=mounts,datasets=datasets,gpu=False,timeout=7200)


if __name__ == '__main__':
    main()
