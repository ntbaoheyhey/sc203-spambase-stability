"""Package hash-bound score tables; local work is metadata and AST checks only."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zlib
from prepare_t0 import unpack


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verified(job, relative):
    folder = Path('outputs/v25/jobs') / job; path = folder / 'collected' / relative
    manifest = json.loads((folder / 'manifest.json').read_text())
    assert manifest['status'] == 'COMPLETE'
    assert any(o['path'] == str(path) and o['sha256'] == sha(path) for o in manifest['outputs'])
    return path, manifest, json.loads(path.read_text()) if path.suffix == '.json' else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--label', required=True)
    parser.add_argument('--score-job', action='append', required=True)
    parser.add_argument('--metadata-receipt')
    parser.add_argument('--ofat',action='store_true')
    parser.add_argument('--stats-tests-job',default='a-stats-tests-r1')
    parser.add_argument('--fad-engine',choices=['thin_svd','pinned_reference'],default='thin_svd')
    parser.add_argument('--config',action='append')
    parser.add_argument('--timeout-s',type=int,default=3600)
    args = parser.parse_args()
    assert re.fullmatch('[a-z0-9-]+', args.label)
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert 0<args.timeout_s<=43200
    assert not args.ofat or (args.fad_engine=='thin_svd' and args.config is None)
    proof, test_manifest, tested = verified(args.stats_tests_job, 'a-stats-tests/result.json')
    assert tested['all_pass'] and tested['tests'] >= 6
    if args.fad_engine=='pinned_reference':
        assert tested['tests']>=9 and tested['actual_train_reference_probe']['passed']
    assert test_manifest['source_hashes']['a_chunk_stats.py'] == sha('scripts/v25/a_chunk_stats.py')
    old = unpack(Path('outputs/v25/jobs')/args.stats_tests_job/'run.py')
    files = {n: old['files'][n] for n in ['a_chunk_stats.py', 'pinned_fad.py', 'method_v25i_stats.py', 'runlog.py']}
    files['a_chunk_analysis_worker.py'] = Path('scripts/v25/a_chunk_analysis_worker.py').read_text()
    files['a_score_identity.py'] = Path('scripts/v25/a_score_identity.py').read_text()
    ofat_proof=None
    if args.ofat:
        ofat_proof,ofat_manifest,ofat_tests=verified('a-ofat-tests-r1','a-ofat-tests/result.json')
        assert ofat_tests['all_pass'] and ofat_tests['tests']==8
        for name in ['a_ofat_stats.py','a_importance_stats.py']:
            files[name]=Path('scripts/v25',name).read_text()
            assert hashlib.sha256(files[name].encode()).hexdigest()==ofat_manifest['source_hashes'][name]
        files['a_ofat_worker.py']=Path('scripts/v25/a_ofat_worker.py').read_text()
    identity_proof, identity_manifest, identity_tested = verified('a-identity-tests-r2','a-identity-tests/result.json')
    assert identity_tested['all_pass'] and identity_tested['tests']==8
    assert identity_manifest['source_hashes']['a_score_identity.py']==sha('scripts/v25/a_score_identity.py')
    for name, source in files.items():
        ast.parse(source, filename=name)
    owners = set(); pins = []; refs = []; inputs = [dict(ref=str(proof), sha256=sha(proof))]
    inputs.append(dict(ref=str(identity_proof),sha256=sha(identity_proof)))
    if ofat_proof:inputs.append(dict(ref=str(ofat_proof),sha256=sha(ofat_proof)))
    from a_score_identity import projection_aliases
    metadata = json.loads(Path(args.metadata_receipt).read_text()) if args.metadata_receipt else None
    datasets=[]
    if metadata:
        assert metadata['private_verified'] and not metadata['sharing_changes']
        assert metadata['audio_files']==metadata['model_files']==0
        assert metadata['jobs']==sorted(args.score_job)
        datasets=[metadata['ref']]
        inputs.append(dict(ref=args.metadata_receipt,sha256=sha(args.metadata_receipt)))
    entries = set()
    for job in args.score_job:
        result, manifest, data = verified(job, 'a-score/result.json')
        table, _, _ = verified(job, 'a-score/per_item.jsonl')
        bundle = unpack(result.parents[2] / 'run.py')
        owners.add(manifest['account']); refs.append(manifest['kernel_ref'])
        assert data['per_item_sha256'] == sha(table)
        aliases=[]
        if job=='a-score-pilot-r1':
            projection_path,_,projection=verified('a-projection-r1','a-projection/result.json')
            aliases=projection_aliases(bundle['spec']['entries'],projection)
            inputs.append(dict(ref=str(projection_path),sha256=sha(projection_path)))
        alias_map={(r['from_config_id'],r['item_id']):r['to_config_id'] for r in aliases}
        for row in bundle['spec']['entries']:
            key = (alias_map.get((row['config_id'],row['item_id']),row['config_id']), row['item_id'])
            assert key not in entries, 'Do not package duplicate scored outputs'
            entries.add(key)
        pin=dict(result_sha256=sha(result), table_sha256=sha(table), entries=bundle['spec']['entries'],aliases=aliases)
        if metadata:
            transported=next(p for p in metadata['pins'] if p['job']==job)
            assert transported['source_account']==manifest['account'] and transported['source_ref']==manifest['kernel_ref']
            for key,suffix,digest in [('result_filename','result.json',sha(result)),('table_filename','per_item.jsonl',sha(table))]:
                file=next(f for f in transported['files'] if f['filename']==job+'--'+suffix)
                assert file['sha256']==digest
                pin[key]=file['filename']
        pins.append(pin)
        inputs.extend(dict(ref=str(p), sha256=sha(p)) for p in [result, table])
    if metadata:
        account=metadata['owner'];refs=[]
    else:
        assert len(owners) == 1, 'Cross-owner analysis needs explicit private transport; do not assume access'
        account = owners.pop()
    assert account in ['aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710']
    if account not in ['aajayagh','lquangnhtt']:
        assert metadata and metadata['audio_files']==metadata['model_files']==0
    cohort = Path('outputs/v25/cohorts/a_train64.json'); matrix = Path('outputs/v25/cohorts/a_configs_requested.json')
    inputs.extend(dict(ref=str(p), sha256=sha(p)) for p in [cohort, matrix])
    if args.ofat:
        reference_items={item for cid,item in entries if cid=='O00'}
        assert reference_items=={r['id'] for r in json.loads(cohort.read_text())['rows']},'OFAT needs64 O00 reference items'
    job = ('a-ofat-' if args.ofat else 'a-analysis-') + args.label + '-r1'; ref = account + '/sc203-v25-' + job
    spec = dict(job=job, account=account, kernel_ref=ref,
        code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        cohort=json.loads(cohort.read_text()), matrix=json.loads(matrix.read_text()),
        cohort_sha256=sha(cohort), matrix_sha256=sha(matrix), score_pins=pins,
        binding='5084447f83e7c298bac97d0e425b90513f1f8c03c2bede18cc7315d7f4b62690',
        source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()})
    spec['fad_engine']=args.fad_engine
    if args.config:
        assert len(args.config)==len(set(args.config))
        expected={r['id'] for r in spec['cohort']['rows']}
        for cid in args.config:
            assert {item for config,item in entries if config==cid}==expected
        spec['analysis_configs']=sorted(args.config)
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = '''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from a_chunk_analysis_worker import main
    main(b['spec'])
'''.replace('__BLOB__', blob)
    if args.ofat:code=code.replace('from a_chunk_analysis_worker import main','from a_ofat_worker import main')
    ast.parse(code); assert len(code.encode()) < 1_000_000
    folder = Path('outputs/v25/jobs') / job; folder.mkdir(exist_ok=False)
    (folder / 'run.py').write_text(code)
    meta = dict(id=ref, title='SC203 v25 ' + job, code_file='run.py', language='python',
        kernel_type='script', is_private=True, enable_gpu=False, enable_internet=False,
        dataset_sources=datasets, kernel_sources=refs)
    manifest = dict(account=account, kernel_ref=ref, code_commit=spec['code_commit'],
        inputs=inputs, source_hashes=spec['source_hashes'], script_sha256=sha(folder / 'run.py'),
        outputs=[], start_utc=None, end_utc=None, gpu_hours=0, cpu_hours=0, status='PREPARED',
        failure_cause=None, timeout_s=args.timeout_s, attempt=1, created_utc=datetime.now(timezone.utc).isoformat(),
        result_path=('a-ofat' if args.ofat else 'a-analysis')+'/result.json', collect_roots=['a-ofat' if args.ofat else 'a-analysis'])
    manifest['fad_engine']=args.fad_engine
    if args.config:manifest['required_configs']=sorted(args.config)
    for name, value in [('manifest.json', manifest), ('kernel-metadata.json', meta)]:
        (folder / name).write_text(json.dumps(value, indent=2) + '\n')
    print(job, len(entries), 'scored outputs; no local scientific calls')


if __name__ == '__main__':
    main()
