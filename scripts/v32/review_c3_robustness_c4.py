"""C1 metadata/AST/hash intake of C3-013/014; no scientific execution."""
from pathlib import Path
from datetime import datetime, timezone
import shutil
import ast, base64, gzip, hashlib, json, subprocess, sys
sys.path[:0] = ['scripts/v25', 'scripts/v24']
from account_pool import c1_guard, metadata
from kaggle_access import authenticate
from dispatch_io import exact_ref_before_submit

c1_guard()
assert shutil.disk_usage(Path.cwd()).free >= 50e9, 'Disk hard stop'
ROOT = Path.cwd()
PIN = 'b4586170bac38bc645eaf8c0179eae9958782b9c'
C4 = '8c0027edf41313208c5c379edeabaf7f7b20fd73'
cache = {}
def blob(commit, path):
    key = commit, path
    if key not in cache:
        cache[key] = subprocess.check_output(['git', 'show', commit+':'+path])
    return cache[key]
def sha(raw): return hashlib.sha256(raw).hexdigest()
def obj(commit, path): return json.loads(blob(commit, path))

subprocess.run(['git', 'merge-base', '--is-ancestor', PIN, 'origin/lane/c3-verify'], check=True)
intakes = []
for label, proof_name in [('robustness', 'robustness_verified'), ('c4_raw_mel_kl', 'c4_scalar_verified')]:
    proof_path = 'outputs/lanes/c3/provenance/'+proof_name+'.json'
    proof = obj(PIN, proof_path)
    base = 'outputs/lanes/c3/jobs/'+proof['job']+'/'
    m = obj(PIN, base+'manifest.json')
    submission = proof['submission_commit']
    assert m['status'] == 'COMPLETE' and m['submission_commit'] == submission
    run = blob(PIN, base+'run.py')
    assert run == blob(submission, base+'run.py') and sha(run) == m['script_sha256']
    tree = ast.parse(run)
    actual_functions = {n.name: ast.dump(n) for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    source_revisions = []
    for path, digest in m['source_hashes'].items():
        source = blob(submission, path)
        assert sha(source) == digest, (submission, path)
        reviewed_source = blob(PIN, path)
        revision = dict(path=path, submission_sha256=digest, intake_revision_sha256=sha(reviewed_source))
        if source != reviewed_source:
            assert path == 'src/lanes/c3/verify_waveforms.py'
            revision['later_revision_diff'] = subprocess.check_output(
                ['git', 'diff', submission, PIN, '--', path], text=True)
            revision['interpretation'] = 'Later URL-only Armadillo build remedy is outside the frozen raw Mel/KL package; source and AST checks use the submission commit.'
        source_revisions.append(revision)
        source_tree = ast.parse(source)
        if path.startswith('src/'):
            for node in source_tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    assert actual_functions.get(node.name) == ast.dump(node), (path, node.name)
    for entry in m['inputs']:
        assert sha(blob(submission, entry['ref'])) == entry['sha256'], entry['ref']
        if '/lanes/c3/' not in entry['ref']:
            assert sha((ROOT/entry['ref']).read_bytes()) == entry['sha256'], entry['ref']
    assert len(m['inputs']) == proof['checked_inputs']
    for output in m['outputs']:
        raw = blob(PIN, output['path'])
        assert sha(raw) == output['sha256'] and len(raw) == output['bytes']
    raw = blob(PIN, proof['result_path'])
    assert sha(raw) == proof['result_sha256']
    result = json.loads(raw)
    assert result['compute_location'] == 'Kaggle'
    assignment = next(n for n in tree.body if isinstance(n, ast.Assign)
        and isinstance(n.targets[0], ast.Name) and n.targets[0].id == 'payload_bytes')
    payload_raw = gzip.decompress(base64.b85decode(ast.literal_eval(assignment.value.args[0].args[0])))
    assertion = next(n for n in tree.body if isinstance(n, ast.Assert) and 'payload_bytes' in ast.unparse(n))
    assert sha(payload_raw) == ast.literal_eval(assertion.test.comparators[0])
    payload = json.loads(payload_raw)
    scope = {}
    if label == 'robustness':
        assert result['status'] == 'COMPLETE_C3_POSTHOC_ROBUSTNESS' and result['post_hoc']
        assert len(result['vectors']) == len(payload['vectors']) == proof['vectors'] == 8
        assert result['seeds'] == dict(full=20263240, leave_one_out=20263241, adverse_deletion=20263242)
        assert result['draws'] == 10000
        assert not result['full_composite_win_robustness'] and not result['perceptual_noise_floor_established']
        keys = {(r['study'], r['mode'], r['metric']) for r in result['vectors']}
        assert keys == {(s, m, k) for s in ['k1', 'h1'] for m in ['raw', 'aligned'] for k in ['pq', 'visqol']}
        for r, entry in zip(result['vectors'], payload['vectors']):
            assert (r['study'], r['mode'], r['metric'], r['contrast']) == (entry['study'], entry['mode'], entry['metric'], entry['contrast'])
            assert r['original']['n'] == 64 and len(entry['source_ids']) == 64
            assert len(r['leave_one_out']) == 64 and {x['deleted_source'] for x in r['leave_one_out']} == set(entry['source_ids'])
            assert r['loo_all_lower_positive'] and all(x['positive_lower'] for x in r['leave_one_out'])
            assert [x['count'] for x in r['worst_case_deletion']] == [1, 2, 4, 8]
            assert all(x['positive_lower'] and len(x['deleted_sources']) == x['count'] for x in r['worst_case_deletion'])
        assert result['identity_audit'] == payload['identity_audit']
        assert len(result['design_power']) == 2 and all(x['n'] == 16 for x in result['design_power'])
        scope = dict(vectors=8, all_recorded_LOO_lower_positive=True,
            all_recorded_adverse_deletion_lower_positive=True, design_power_rows=2,
            interpretation='Descriptive post-hoc pointwise sensitivity only. Outcome-selected deletion intervals do not establish post-selection coverage. Gaussian paired-t design power is not observed/bootstrap/OR-NI-composite power.',
            identity_audit=result['identity_audit'], full_composite_win_robustness=False,
            perceptual_noise_floor_established=False)
    else:
        assert result['status'] == 'COMPLETE_C3_C4_ORIGINAL_RECIPE_CHECK'
        assert result['c4_pin'] == C4 and result['c1_merged_pin'] == '07ee6d87fb44b01ccc1d66aaf038aa7866607ef1'
        assert result['kl_direction'] == 'candidate_to_clean'
        assert not result['c1_c4_modules_imported'] and not result['aligned_verified']
        assert len(result['rows']) == 30
        assert {(r['source_id'], r['arm'], r['region']) for r in result['rows']} == {
            (s, a, r) for s in ['1430325', '1622914'] for a in ['C', 'X', 'S_off', 'S_on', 'P5'] for r in ['whole', 'head', 'tail']}
        for row in result['rows']:
            assert not row['aligned'] and set(row['comparisons']) == {'mel_ssim', 'kl'}
            assert all(x['status'] == 'MATCH_INDEPENDENT' for x in row['comparisons'].values())
            fixture = next(f for f in payload['fixtures'] if f['source_id'] == row['source_id'])
            expected = next(x for x in fixture['rows'] if x['arm'] == row['arm'] and x['region'] == row['region'])
            assert row['support'] == expected['support']
            assert all(v['expected'] == expected[k] for k, v in row['comparisons'].items())
        remote_rows_path = 'outputs/lanes/c3/provenance/c4_remote_rows.json'
        remote_rows = obj(PIN, remote_rows_path)
        row_hashes = []
        for index, fixture in enumerate(remote_rows['fixtures']):
            scorer_path = 'outputs/lanes/c4/jobs/c4-parity-p'+str(index)+'-r1/collected/c4-parity/scorer-result.json'
            scorer = obj(C4, scorer_path)
            pins = {x['path']: x['sha256'] for x in scorer['files']}
            assert len(fixture['rows_readback']) == 5
            for row in fixture['rows_readback']:
                raw_row = blob(PIN, row['local_path'])
                assert sha(raw_row) == row['sha256'] == pins['rows/'+Path(row['remote_path']).name]
                original = ROOT/'outputs/v25/jobs/v30-h1-score-p00-r1/collected/h1-score/rows'/Path(row['remote_path']).name
                assert raw_row == original.read_bytes()
                row_hashes.append(dict(path=row['local_path'], sha256=sha(raw_row)))
        assert result['waveform_proofs'] == proof['waveform_proofs'] and len(result['waveform_proofs']) == 10
        scope = dict(raw_rows=30, metric_comparisons={'mel_ssim':30, 'kl':30},
            status='MATCH_INDEPENDENT', c4_pin=C4,
            c1_merged_pin=result['c1_merged_pin'], remote_row_receipt_sha256=sha(blob(PIN, remote_rows_path)),
            remote_rows_match_C4_output_and_C1_original=row_hashes,
            kl_direction='candidate_to_clean', original_recipe=result['original_author_metric'],
            transport_change_disclosed='Python 3.13 wheel and KL argument direction corrected after initial independent source push; no tolerance change.',
            exclusions=['PQ','ViSQOL','aligned lag/support','FAD','vocal','full harness','FREEZE','confirm'])
    state, status_proof = exact_ref_before_submit(m['account'], m['kernel_ref'])
    assert state == 'COMPLETE'
    observed = metadata(authenticate(m['account']), 'kernel', m['kernel_ref'])
    assert observed['private'] and observed['version'] == 1 and observed['source_sha256'] == m['script_sha256']
    intakes.append(dict(label=label, source_receipt_path=proof_path,
        source_receipt_sha256=sha(blob(PIN, proof_path)), manifest_path=base+'manifest.json',
        manifest_sha256=sha(blob(PIN, base+'manifest.json')), result_path=proof['result_path'],
        result_sha256=sha(raw), submission_commit=submission, run_sha256=sha(run),
        source_functions_AST_equal=True, source_revisions=source_revisions, inputs_hash_verified=len(m['inputs']),
        payload_sha256=sha(payload_raw), remote_private_version_source=observed,
        exact_ref_proof=status_proof, scope=scope))
    print(json.dumps({'label':label,'inputs_verified':len(m['inputs']),'remote_complete_private_v1':True}), flush=True)

receipt = dict(utc=datetime.now(timezone.utc).isoformat(), status='PASS_C3_013_014_SCOPED_INTAKE',
    C3_commit=PIN, messages=['C3-013','C3-014'], intakes=intakes,
    local_scientific_compute=False, local_audio_reads=0, lane_merged=False,
    scientific_gate_changed=False, full_harness_admission=False,
    prior_C1_review_failure=dict(session=84338,exit_code=1,
        failed_condition='Source at intake revision required to equal source at earlier submission',
        path='src/lanes/c3/verify_waveforms.py',
        cause='Temporal provenance assertion was too strong; frozen package unchanged',
        original_review_sha256='b808ebf236acbb3041130a346db32525343df0cda35aaf194dfc80627f17ca5e'),
    review_script='scripts/v32/review_c3_robustness_c4.py',
    review_script_sha256=sha(Path(__file__).read_bytes()))
with (ROOT/'outputs/v32/provenance/c3_robustness_c4_intake.json').open('x') as stream:
    stream.write(json.dumps(receipt, indent=2)+'\n')
print('outputs/v32/provenance/c3_robustness_c4_intake.json', flush=True)
