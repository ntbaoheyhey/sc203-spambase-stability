"""Submit one private C3 exploration or collect its named tabular outputs."""
import argparse
import ast
import base64
import fcntl
import json
import re
import zlib
from pathlib import Path
from tempfile import TemporaryDirectory

from dispatch_io import exact_ref_before_submit
from guard_c3 import guard
from job_c3 import IMAGE
from kaggle_access import authenticate, output_pages, quota
from live_capacity import live_capacity, read_only_retry
from devfit32_inputs_v34 import E3_VISQOL_REF, cohort, e3_visqol_rows

OUTPUT = Path('outputs/lanes/c3/devfit32_v34')
TABLES = {'baseline_by_type.csv', 'source_arm_metric.csv', 'arm_summary.csv', 'e0_baseline_spread.csv'}
REFERENCE_VISQOL = 'vanthinhh/sc203-c3-v34-reference-visqol-resume-r1'


def program(worker, spec, destination='devfit32', *, worker_source=None):
    encoded = base64.b64encode(zlib.compress(json.dumps(spec, separators=(',', ':'), allow_nan=False).encode(), 9)).decode()
    source = worker.read_text() if worker_source is None else worker_source
    code = source + (
        "\nif __name__ == '__main__':\n"
        "    import base64,json,zlib\n"
        "    from pathlib import Path\n"
        "    assert (Path.cwd().parent / 'input').is_dir()\n"
        f"    spec=json.loads(zlib.decompress(base64.b64decode({encoded!r})))\n"
        f"    main(spec, Path({destination!r}))\n")
    ast.parse(code)
    if len(code.encode()) > 1_000_000:
        raise ValueError('Kernel source exceeds 1 MB')
    return code


def submit(owner, name, source, kernels=(), datasets=(), gpu=False, timeout=1800, internet=False):
    from kagglesdk.kernels.types.kernels_api_service import ApiSaveKernelRequest
    if not re.fullmatch(r'sc203-c3-v34-[a-z0-9-]+', name):
        raise ValueError('Unexpected C3 exploration ref')
    ref = owner + '/' + name
    guard(owner, ref)
    api = authenticate(owner)
    with Path('.qa/c3/submit-v34-' + owner + '.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state, _ = exact_ref_before_submit(owner, ref)
        if state is not None:
            print('Existing ref', ref, state, flush=True)
            return
        cap = live_capacity(owner, api)
        hours = quota(api)['available_hours']
        print('Live capacity', cap['cpu'], 'CPU', cap['gpu'], 'GPU', hours, 'quota hours', flush=True)
        if cap['gpu' if gpu else 'cpu'] >= (2 if gpu else 5) or (gpu and hours < timeout / 3600):
            raise RuntimeError('Insufficient current capacity')
        lease = guard(owner, ref)
        # Inputs produced on another C3 account need a private viewer before Kaggle can mount them.
        kernels = list(kernels)
        same_lane_inputs = []
        for input_ref in kernels:
            producer, _, slug = input_ref.partition('/')
            if producer != owner and producer in lease['leases']['C3'] and slug.startswith('sc203-c3-v34-'):
                same_lane_inputs.append(input_ref)
        if same_lane_inputs:
            from account_pool_c3 import grant_inputs
            grant_inputs([owner], kernels=same_lane_inputs)
            # grant_inputs authenticates the producer using the SDK's process-wide client.
            api = authenticate(owner)
            guard(owner, ref)
        req = ApiSaveKernelRequest()
        req.slug, req.new_title, req.text = ref, name.replace('-', ' '), source
        req.language, req.kernel_type = 'python', 'script'
        req.is_private, req.enable_gpu, req.enable_tpu = True, gpu, False
        req.enable_internet = internet
        req.session_timeout_seconds = timeout
        req.kernel_data_sources, req.dataset_data_sources = kernels, list(datasets)
        req.competition_data_sources = []
        req.docker_image, req.docker_image_pinning_type = IMAGE, 'original'
        if gpu:
            req.machine_shape = 'NvidiaTeslaT4'
        with api.build_kaggle_client() as client:
            out = client.kernels.kernels_api_client.save_kernel(req)
        if out.error or out.invalid_kernel_sources or out.invalid_dataset_sources:
            # Kaggle can allocate the requested ref even when it omits an invalid input.
            raise RuntimeError(f'Check exact ref {ref} after Kaggle save response: '
                               f'{out.error} {out.invalid_kernel_sources} {out.invalid_dataset_sources}')
        print('Submitted', out.ref, 'version', out.version_number, flush=True)


def collect(owner, name, files=TABLES, root='devfit32', target=OUTPUT, *, include_failed=False,
            optional_on_failure=(), allow_empty_failure=False):
    """Return the Kaggle state and the names actually collected on this call."""
    import requests
    ref = owner + '/' + name
    guard(owner, ref)
    api = authenticate(owner)
    state = read_only_retry(lambda:api.kernels_status(ref)).status.name
    print(ref,state,flush=True)
    terminal = {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'} if include_failed else {'COMPLETE'}
    if state not in terminal:
        return state, set()
    paths = {f'{root}/{f}':f for f in files}
    fetched = set()
    e3_scalar_only = False
    for page in output_pages(api,ref):
        if ref == E3_VISQOL_REF and state == 'ERROR':
            log = page.log or ''
            e3_scalar_only |= ("load_clap(checkpoint(predictor('clap')))" in log
                               and 'checkpoint() takes 0 positional arguments but 1 was given' in log)
        for entry in page.files:
            dest = paths.get(entry.file_name)
            if dest is None:
                continue
            if dest == 'scores.jsonl' and ref == REFERENCE_VISQOL and root == 'batch_v34':
                manifest = json.loads((target/'result.json').read_text())
                if manifest['run_components'] != ['visqol'] or manifest['status'] != 'COMPLETE':
                    raise ValueError('Expected the completed scalar-only reference ViSQOL checkpoint')
            elif dest == 'scores.jsonl' and ref == E3_VISQOL_REF and root == 'batch_v34':
                if not e3_scalar_only:
                    raise ValueError('E3 terminal log does not establish failure before CLAP scoring')
            elif Path(dest).name != dest or not (dest.endswith(('.csv','.json','.md')) or dest=='distances.jsonl'):
                raise ValueError('Only named result tables may be collected')
            try:
                data = requests.get(entry.url, timeout=90)
                data.raise_for_status()
            except requests.RequestException as error:
                status = getattr(getattr(error,'response',None),'status_code',None)
                raise RuntimeError(f'Cannot collect {dest} from {ref} ({type(error).__name__}, HTTP {status})') from None
            if dest == 'scores.jsonl' and ref == E3_VISQOL_REF:
                split_lock, members = cohort()
                manifest = json.loads((target/'result.json').read_text())
                rows = e3_visqol_rows(data.content.splitlines(),manifest,members,split_lock)
                print('Recovered',len(rows),'finite E3 ViSQOL rows',flush=True)
            target.mkdir(parents=True,exist_ok=True)
            with TemporaryDirectory(dir=target, prefix='.' + dest + '.') as staging:
                tmp = Path(staging) / dest
                tmp.write_bytes(data.content)
                tmp.replace(target / dest)
            fetched.add(dest)
        if fetched == set(files):
            break
    missing = set(files) - fetched
    if state != 'COMPLETE' and (fetched or allow_empty_failure):
        unavailable = missing.intersection(optional_on_failure)
        if unavailable:
            print('Unavailable after', state, sorted(unavailable), flush=True)
        missing -= unavailable
    if missing:
        raise RuntimeError('Missing output tables: ' + str(missing))
    print('Collected', sorted(fetched), flush=True)
    return state, fetched


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('submit','collect','collect-batch'))
    parser.add_argument('owner')
    parser.add_argument('name')
    args = parser.parse_args()
    if args.action == 'collect-batch':
        from recover_blend_scalars_v34 import REF as blend_recovery, main as recover_scalars
        if args.owner+'/'+args.name==blend_recovery and recover_scalars():
            raise SystemExit(0)
        files = {'result.json'}
        if args.name.startswith('sc203-c3-v34-post4-'):
            files.add('post_summary.csv')
        collect(args.owner, args.name, files, 'batch_v34', OUTPUT/args.name, include_failed=True)
        if args.owner+'/'+args.name == REFERENCE_VISQOL and (OUTPUT/args.name/'result.json').is_file():
            collect(args.owner,args.name,{'scores.jsonl'},'batch_v34',OUTPUT/args.name)
        if args.owner+'/'+args.name == E3_VISQOL_REF and (OUTPUT/args.name/'result.json').is_file():
            collect(args.owner,args.name,{'scores.jsonl'},'batch_v34',OUTPUT/args.name,include_failed=True)
    elif args.action == 'collect':
        collect(args.owner, args.name)
    else:
        from devfit32_inputs_v34 import load_scores
        source = program(Path('src/lanes/c3/devfit32_tables_v34.py'), load_scores())
        submit(args.owner,args.name,source)
