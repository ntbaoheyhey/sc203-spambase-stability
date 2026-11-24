"""Prepare, submit or selectively collect the C1-236 private CPU comparison."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from account_pool_c3 import metadata
from guard_c3 import guard
from kaggle_access import authenticate
from kaggle_v34 import collect, program, submit
from live_capacity import read_only_retry
from run_sonic_release_k4_v35 import OWNER, OUT, PARENTS, PUBLISHED, job_name, verify_published_job
from run_sonic_val_analysis_v35 import specification


REQUEST_PIN = '97e6cbd2be25d20f02e829d60a5a580cb510f2c7'
SOURCE_PIN = 'bddb2c93f77b9e5083073c95da7dcb06dc631a49'
NAME = 'sc203-c3-v34-val-c1-236-stage-floor-r1'
REF = OWNER+'/'+NAME
WORKER = Path('src/lanes/c3/sonic_floor_contrasts_v35.py')


def frozen(path):
    return subprocess.check_output(['git','show',SOURCE_PIN+':'+str(path)])


def package():
    name, kernel_id, parent_sha, csv_sha = PARENTS['vocal']
    parent_ref = OWNER+'/'+name
    k4_name = job_name('vocal')
    k4_raw = frozen(OUT/k4_name/'check.json')
    k4 = json.loads(k4_raw)
    support = json.loads(frozen(OUT/'sc203-c3-v34-val-tables-quartet-support-focus-r1'/'status.json'))
    parent_raw = frozen(OUT/name/'status.json')
    parent = json.loads(parent_raw)
    if (k4['status']!='MATCH' or k4['parent']!=parent_ref or k4['parent_source_sha256']!=parent_sha
            or k4['parent_status_sha256']!=hashlib.sha256(parent_raw).hexdigest()
            or support['source_table']['ref']!=parent_ref or support['source_table']['version']!=1):
        raise ValueError('Inconsistent pinned C1-233 inputs')
    sources = [s for s in parent['inputs'] if s['kind']=='localisation']
    args = SimpleNamespace(owner=OWNER,name=NAME,localisation=[s['ref'] for s in sources],vocal=[],mixture=[],native_x=[])
    spec, mounts = specification(args)
    if len(sources)!=3 or sources!=spec['streams'] or spec['analysis_manifest_sha256']!=k4['analysis_manifest_sha256']:
        raise ValueError('Unexpected localisation streams or analysis registration')
    for mod in (*spec['files'], 'sonic_release_k4_v35.py', 'sonic_val_private_tables_v35.py'):
        spec['files'][mod] = frozen(WORKER.parent/mod).decode()
    statuses = {ref:frozen(OUT/ref.split('/')[1]/'status.json') for ref in mounts}
    recipes = {json.loads(data)['recipe'] for data in statuses.values()}
    if len(recipes)!=1 or any(json.loads(data)['ref']!=ref or json.loads(data)['version']!=1 for ref,data in statuses.items()):
        raise ValueError('Quartet source recipe or version differs')
    spec.update(request='C1-236',decision_commit=REQUEST_PIN,recipe=recipes.pop(),
                parent=dict(ref=parent_ref,version=1,kernel_id=kernel_id,source_sha256=parent_sha),
                k4=dict(ref=OWNER+'/'+k4_name,version=1,kernel_id=PUBLISHED['vocal'][0],check_sha256=hashlib.sha256(k4_raw).hexdigest()),
                parent_files={'status.json':k4['parent_status_sha256'],'membership.csv':support['membership_sha256'],
                              'localisation.csv':csv_sha['localisation.csv'],'floors.csv':csv_sha['floors.csv']},
                stream_status={ref:hashlib.sha256(data).hexdigest() for ref,data in statuses.items()})
    return spec, sorted({*mounts,parent_ref,spec['k4']['ref']})


def verify_inputs(spec):
    api = authenticate(OWNER)
    parent = spec['parent']
    for ref in [parent['ref'], *spec['stream_status']]:
        observed = read_only_retry(lambda: metadata(api,'kernel',ref))
        if not observed['private'] or observed['version']!=1:
            raise ValueError('Expected a private version-one source: '+ref)
        if ref==parent['ref'] and (observed['id'],observed['source_sha256'])!=(parent['kernel_id'],parent['source_sha256']):
            raise ValueError('Unexpected original C1-233 table')
    verify_published_job('vocal')


def collect_results(spec, code_sha):
    api = authenticate(OWNER)
    state = read_only_retry(lambda: api.kernels_status(REF)).status.name
    observed = read_only_retry(lambda: metadata(api,'kernel',REF))
    print(REF, 'kernel', observed['id'], 'version', observed['version'], state, flush=True)
    if not observed['private'] or observed['version']!=1 or observed['source_sha256']!=code_sha:
        raise ValueError('The saved C1-236 job differs from the prepared private program')
    if state!='COMPLETE':
        return
    target = OUT/NAME
    target.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=target) as tmp:
        staged = Path(tmp)
        names = {'status.json','stage_minus_floor.csv'}
        _, fetched = collect(OWNER,NAME,names,'val_floor_contrasts',staged)
        status = json.loads((staged/'status.json').read_bytes())
        if (fetched!=names or status['status']!='MATCH' or status['ref']!=REF or status['rows']!=24
                or status['decision_commit']!=REQUEST_PIN or status['parent']!=spec['parent'] or status['k4']!=spec['k4']
                or status['result_sha256']!=hashlib.sha256((staged/'stage_minus_floor.csv').read_bytes()).hexdigest()):
            raise ValueError('Unverified floor contrast output')
        for name in names:
            if (target/name).is_file() and (target/name).read_bytes()!=(staged/name).read_bytes():
                raise ValueError('Conflicting collected C1-236 output')
        for name in ('stage_minus_floor.csv','status.json'):
            (staged/name).replace(target/name)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=('prepare','submit','collect'))
    args = cli.parse_args()
    guard(OWNER,REF)
    spec,mounts = package()
    source = program(WORKER,spec,'val_floor_contrasts')
    code_sha = hashlib.sha256(source.encode()).hexdigest()
    print(REF, 'CPU', len(mounts), 'private input refs', 'SHA-256', code_sha, flush=True)
    if args.action=='submit':
        verify_inputs(spec)
        submit(OWNER,NAME,source,kernels=mounts,gpu=False,timeout=1800)
    elif args.action=='collect':
        collect_results(spec,code_sha)
