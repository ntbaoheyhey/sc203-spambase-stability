"""The single v28a parity fixture, executed on one historical pilot source on Kaggle."""
import hashlib
import json
import time
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def differences(expected, observed, path=''):
    if expected == observed:
        return []
    if isinstance(expected, dict) and isinstance(observed, dict):
        rows=[]
        for key in sorted(set(expected)|set(observed)):
            if key not in expected or key not in observed:
                rows.append(dict(field=path+'/'+key,expected=expected.get(key),observed=observed.get(key),kind='metadata'))
            else:rows.extend(differences(expected[key],observed[key],path+'/'+key))
        return rows
    if isinstance(expected,list) and isinstance(observed,list) and len(expected)==len(observed):
        return [row for i,(a,b) in enumerate(zip(expected,observed)) for row in differences(a,b,path+'/'+str(i))]
    row=dict(field=path,expected=expected,observed=observed,kind='non_numeric')
    if isinstance(expected,(float,int)) and isinstance(observed,(float,int)) and not isinstance(expected,bool):
        row.update(kind='numeric',absolute_difference=abs(expected-observed))
    return [row]


def main(spec):
    assert Path('/kaggle/input').exists()
    assert spec['decision_parity'] and spec['scoring_profile'] == 'decision'
    assert spec['item'] == 'k1plus' and len(spec['source_ids']) == 1
    pin = spec['parity_baseline']
    hits = [p for p in Path('/kaggle/input').rglob('paired-score/result.json')
            if sha(p) == pin['result_sha256']]
    assert len(hits) == 1
    base = hits[0].parent
    historical = json.loads(hits[0].read_text())
    assert historical['cohort_sha256'] == spec['cohort_sha256']
    assert historical['status'] == 'COMPLETE_FRESH_PAIRED_SCORE_PART'
    assert spec['source_ids'][0] in historical['source_ids']
    for entry in historical['files']:
        assert sha(base/entry['path']) == entry['sha256']
    old_hashes = pin['source_hashes']
    new_hashes = {k: v for k, v in spec['source_hashes'].items()
                  if k != 'decision_profile_parity.py'}
    assert old_hashes.keys() == new_hashes.keys()
    assert [k for k in old_hashes if old_hashes[k] != new_hashes[k]] == ['paired_score_worker.py']
    started = time.perf_counter()
    if spec.get('parity_scored'):
        reuse = spec['parity_scored']
        if spec.get('parity_scored_payload'):
            assert reuse['reuse_route']=='hash_bound_same_owner_source_bundle'
            actual_root=Path('parity-scored');actual_root.mkdir(exist_ok=False)
            for name,content in spec['parity_scored_payload'].items():
                rel=Path(name)
                assert not rel.is_absolute() and '..' not in rel.parts
                dest=actual_root/rel;dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(content.encode('utf-8'))
            assert sha(actual_root/'result.json')==reuse['sha256']
        else:
            matches = [p for p in Path('/kaggle/input').rglob('paired-score/result.json')
                       if sha(p) == reuse['sha256']]
            assert len(matches) == 1
            actual_root = matches[0].parent
    else:
        from paired_score_worker import main as score
        score(spec)
        actual_root = Path('paired-score')
    actual = json.loads((actual_root/'result.json').read_text())
    for entry in actual['files']:assert sha(actual_root/entry['path']) == entry['sha256']
    assert actual['source_ids'] == spec['source_ids']
    assert {k:v for k,v in actual['source_hashes'].items() if k != 'decision_profile_parity.py'} == new_hashes
    assert actual['evaluator_binding'] == historical['evaluator_binding']
    assert actual['scoring_profile'] == 'decision'
    sid = spec['source_ids'][0]
    comparisons = []
    mismatches = []
    for directory in ['rows', 'embeddings']:
        for arm in spec['arms']:
            name = sid+'-'+arm+'.jsonl'
            previous = [json.loads(line) for line in (base/directory/name).read_text().splitlines()]
            expected = {(r['aligned'], r['region']): r for r in previous
                        if r['region'] in ['head', 'tail', 'whole']}
            current = [json.loads(line) for line in (actual_root/directory/name).read_text().splitlines()]
            observed = {(r['aligned'], r['region']): r for r in current}
            assert len(current) == len(observed) == 6
            assert observed.keys() == expected.keys()
            for key in expected:
                row = dict(observed[key])
                # Historical pilot predates the explicit common-support label.
                # Every scalar, embedding and numeric support field still matches exactly.
                if 'support_id' not in expected[key]:assert row.pop('support_id') == 'common'
                exact=row == expected[key]
                if spec.get('parity_audit_only'):
                    mismatches.extend(dict(directory=directory,arm=arm,aligned=key[0],region=key[1],**d)
                                      for d in differences(expected[key],row))
                else:assert exact, (directory, arm, key)
                comparisons.append(dict(directory=directory, arm=arm, aligned=key[0],
                                        region=key[1], exact_match=exact))
    assert not (actual_root/'phase').exists()
    assert json.loads((actual_root/'windows.json').read_text()) == [
        r for r in json.loads((base/'windows.json').read_text())
        if r['region'] in ['head', 'tail', 'whole']]
    result = dict(status='COMPLETE_DECISION_PROFILE_PARITY_AUDIT' if spec.get('parity_audit_only') else 'COMPLETE_DECISION_PROFILE_PARITY',
                  all_pass=not mismatches, tests=1,
                  source_ids=spec['source_ids'], cohort_sha256=spec['cohort_sha256'],
                  historical_ref=pin['kernel_ref'], historical_result_sha256=pin['result_sha256'],
                  evaluator_binding=actual['evaluator_binding'],
                  historical_score_source_hashes=old_hashes, decision_score_source_hashes=new_hashes,
                  comparisons=comparisons, tolerance=0, fixture_sources=1,
                  reused_score=spec.get('parity_scored'),metric_recomputed=not bool(spec.get('parity_scored')),
                  wall_s=time.perf_counter()-started, gpu_h=0,
                  fresh_test_accessed=False, new_inference_calls=0)
    if spec.get('parity_audit_only'):
        grouped={}
        for row in mismatches:
            key=row['directory']+':'+row['field'].split('/')[1]
            group=grouped.setdefault(key,dict(count=0,max_absolute_difference=0))
            group['count']+=1
            if row['kind']=='numeric':group['max_absolute_difference']=max(group['max_absolute_difference'],row['absolute_difference'])
        result.update(audit_only=True,mismatch_count=len(mismatches),mismatch_summary=grouped,
                      decision_profile_release_allowed=False,metric_recomputed=False)
    out = Path('decision-parity'); out.mkdir()
    if spec.get('parity_audit_only'):
        (out/'exact-differences.json').write_text(json.dumps(mismatches,indent=2,allow_nan=False)+'\n')
    (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
