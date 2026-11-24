"""Finalize the single K3 mount remedy without repeating a completed support."""
import ast, base64, hashlib, json, shutil, sys, zlib
from datetime import datetime, timezone
from pathlib import Path
sys.path[:0] = ['scripts/v25', 'scripts/v24', 'scripts/v28']
from prepare_t0 import unpack
from dispatch_io import write_json, exact_ref_before_submit, read_status
from decision_parity_acceptance import accepted_parity


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    target = Path('outputs/v28/provenance/k3_full_only_release.json')
    assert not target.exists(), 'One finalization; preserve prior receipts'
    accepted_parity(ruling_path='outputs/v28/provenance/decision_parity_v28b_ruling.json')
    origin = Path('outputs/v25/jobs/v26-k3-score-pilot-p0-r1')
    om = json.loads((origin/'manifest.json').read_text())
    common = origin/'collected/boundary-score/common/result.json'
    old = json.loads(common.read_text())
    assert om['status'] == 'ERROR' and old['status'] == 'COMPLETE_FRESH_PAIRED_SCORE_PART'
    for pin in om['outputs']:
        assert sha(pin['path']) == pin['sha256']
    for pin in old['files']:
        assert sha(common.parent/pin['path']) == pin['sha256']
    preserved = {k: old[k] for k in ['status','source_ids','cohort_sha256','support_id','support_frames']}
    preserved.update(path=str(common), sha256=sha(common), kernel_ref=om['kernel_ref'], recompute=False)
    worker = Path('scripts/v26/boundary_score_worker.py')
    plan = Path('docs/v28/K3_MOUNT_REMEDY_v28b.md')
    records = []
    for part in range(4):
        folder = Path(f'outputs/v25/jobs/v26-k3-score-pilot-p{part}-r2')
        m = json.loads((folder/'manifest.json').read_text())
        assert m['status'] == 'PREPARED' and not m.get('start_utc') and not m.get('submission_commit')
        state, absence = exact_ref_before_submit(m['account'], m['kernel_ref'])
        assert state is None
        body = unpack(folder/'run.py')
        original = ast.parse(body['files']['boundary_score_worker.py'])
        revised = ast.parse(worker.read_text())
        get_helper = lambda tree: ast.dump(next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'score_support'))
        assert get_helper(original) == get_helper(revised), 'Scoring/reuse implementation must be unchanged'
        backup = Path('outputs/v28/superseded_k3_recompute_candidate')/folder.name
        backup.mkdir(parents=True, exist_ok=True)
        for name in ['run.py','manifest.json','kernel-metadata.json']:
            if not (backup/name).exists(): shutil.copyfile(folder/name, backup/name)
            assert sha(folder/name) == sha(backup/name)
        body['files']['boundary_score_worker.py'] = worker.read_text()
        body['spec']['source_hashes']['boundary_score_worker.py'] = sha(worker)
        if part == 0:
            assert old['source_ids'] == body['spec']['source_ids'] and old['arms'] == body['spec']['arms']
            assert old['cohort_sha256'] == body['spec']['cohort_sha256']
            assert 'reuse_supports' not in body['spec']
            body['spec']['preserved_common'] = preserved
            m['recovery'].update(only_missing_full_support=True, restart_due_to_unmountable_partial_output=False)
            m['preserved_common'] = preserved
        meta = json.loads((folder/'kernel-metadata.json').read_text())
        assert om['kernel_ref'] not in meta['kernel_sources']
        for ref in meta['kernel_sources']:
            owner=ref.split('/')[0]
            assert owner in ['aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710']
            assert read_status(owner, ref) == 'COMPLETE'
        code = (folder/'run.py').read_text()
        begin = code.index('BLOB="')+6; end = code.index('"', begin)
        blob = base64.b64encode(zlib.compress(json.dumps(body).encode(),9)).decode()
        code = code[:begin]+blob+code[end:]
        ast.parse(code); assert len(code.encode()) < 1_000_000
        m['source_hashes'] = body['spec']['source_hashes']
        m['script_sha256'] = hashlib.sha256(code.encode()).hexdigest()
        for pin in m['inputs']:
            if pin['ref'] in [str(worker), str(plan)]: pin['sha256'] = sha(pin['ref'])
        for p in [worker, plan, Path('scripts/v28/finalize_k3_full_only.py')]:
            if not any(pin['ref'] == str(p) for pin in m['inputs']):
                m['inputs'].append(dict(ref=str(p),sha256=sha(p)))
        m['v28b_full_only_review'] = dict(plan=str(plan), plan_sha256=sha(plan), common_recomputed=False,
            exact_ref=absence, primary_support='full', common_aggregate_status='INCOMPLETE_COMMON_AGGREGATION')
        (folder/'run.py').write_text(code); write_json(folder/'manifest.json',m)
        records.append(dict(job=folder.name, script_sha256=m['script_sha256'], source_ids=m['source_ids'],
            expected_scored_supports=['full'] if part == 0 else ['common','full']))
    write_json(target,dict(utc=datetime.now(timezone.utc).isoformat(),jobs=records,preserved_common=preserved,
        submitted=False,common_recomputed=False,scientific_gate_changes=0,new_transport=False,
        score_support_ast_unchanged=True, common_aggregate_status='INCOMPLETE_COMMON_AGGREGATION'))
    print(json.dumps(dict(receipt=str(target),jobs=len(records),common_recomputed=False)))


if __name__ == '__main__': main()
