"""Insert orchestration into the exact frozen worker; do not replace measurements."""
import ast
import hashlib

FROZEN_WORKER = '2ef722a03a7da794daff6ea7c2921086dc3da4b9ce841a97a6f397d5e1945fa1'


def rewrite_worker(source):
    assert hashlib.sha256(source.encode()).hexdigest() == FROZEN_WORKER
    changes = [
        ('assert len(items) == len(spec[\'source_ids\']) == 40',
         'assert len(items) == len(spec[\'source_ids\']) and 0 < len(items) <= 40'),
        ('    records, timings = [], []\n',
         '    from ear_full40_resume import key as measurement_key, load_resume, retained_matches, verify_retained\n'
         '    records, reused, completed, timings = load_resume(spec, out)\n'),
        ('            began = time.perf_counter()\n            scores, features = measure',
         '            began = time.perf_counter()\n'
         '            identity = dict(source_id=sid, substrate=substrate, case=case, injection_code=injection_code,\n'
         '                            level=level, view=\'whole\', swapped=bool(swapped))\n'
         '            retained = reused.get(measurement_key(identity))\n'
         '            if retained is not None:\n'
         '                retained_matches(retained, slot, min(len(a), len(b)), transport)\n'
         '                continue\n'
         '            scores, features = measure'),
        ('    for item in items:\n        reference_profiles.clear()',
         '    for item in items:\n        if item[\'source_id\'] in completed:\n            continue\n        reference_profiles.clear()'),
        ('    ears = {}\n', '    verify_retained(records, reused)\n    ears = {}\n'),
        ("phase='validation')", "phase='continuation_shard')"),
        ("status='COMPLETE_EAR_PAIR_VALIDATION'", "status='COMPLETE_EAR_PAIR_CONTINUATION_PART'"),
        ("pair_eligible=(len(passed)==2 and code!='E7')", 'pair_eligible=False'),
        ("        official_split='train', fresh_test_accessed=False, training_steps=0,",
         "        retained_pairs=len(reused), new_pairs=len(records)-len(reused), source_ids=spec['source_ids'],\n"
         "        resume_origin=spec['resume']['origin']['job'], contract_sha256=spec['resume']['contract_sha256'],\n"
         "        cohort_kind=spec.get('cohort_kind', 'vocal'), frozen_worker_sha256='"+FROZEN_WORKER+"',\n"
         "        official_split='train', fresh_test_accessed=False, training_steps=0,")]
    original = source
    for before, after in changes:
        assert source.count(before) == 1, before
        source = source.replace(before, after)
    ast.parse(source)
    before_tree, after_tree = ast.parse(original), ast.parse(source)
    measure = lambda tree: next(node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == 'measure')
    assert ast.dump(measure(before_tree)) == ast.dump(measure(after_tree)), 'Scientific measurement changed'
    # Verify that only the enumerated orchestration replacements were made.
    restored = source
    for before, after in reversed(changes):
        assert restored.count(after) == 1
        restored = restored.replace(after, before)
    assert restored == original
    return source
