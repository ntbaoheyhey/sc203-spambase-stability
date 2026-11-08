"""Verify the inherited locks and delivery without rerunning experiments."""
from common import *


ctx = launch('resume-checkpoint2-audit', 'scripts/v15/resume_checkpoint2_audit.py', device='local-audit')
head = subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip()
assert subprocess.check_output(['git','branch','--show-current'], text=True).strip() == 'research-v5-panel'
subprocess.run(['git','merge-base','--is-ancestor','6f1df45',head], check=True)
gate = read(OUT/'run-gate-20261107T234821Z.json')
locks = []
for pin in gate['locks']:
    actual = sha(pin['path'])
    locks.append({'path':pin['path'], 'sha256':actual, 'pass':actual==pin['expected']})
assert all(row['pass'] for row in locks)
paths = subprocess.check_output(['git','ls-tree','-r','--name-only','6f1df45','docs/v14/monday','output/pdf/sc203_monday_v14_final.pdf'], text=True).splitlines()
monday = []
for path in paths:
    expected = hashlib.sha256(subprocess.check_output(['git','show','6f1df45:'+path])).hexdigest()
    monday.append({'path':path, 'sha256':sha(path), 'baseline_sha256':expected, 'pass':sha(path)==expected})
assert monday and all(row['pass'] for row in monday)
rows = [json.loads(line) for line in REGISTRY.read_text().splitlines() if line.strip()]
superseded = {(row['supersedes'], pin['path']) for row in rows if row.get('supersedes') for pin in row.get('superseded_artifacts', [])}
checked = 0
errors = []
cache = {}
for row in rows:
    for pin in row.get('artifacts', [])+row.get('metrics', []):
        if (row['run_id'],pin['path']) in superseded:
            continue
        path = Path(pin['path'])
        if str(path) not in cache:
            cache[str(path)] = sha(path) if path.is_file() else None
        checked += 1
        if cache[str(path)] != pin['sha256']:
            errors.append({'run_id':row['run_id'], 'path':str(path), 'actual':cache[str(path)], 'expected':pin['sha256']})
put(OUT/'resume-checkpoint2-audit.json', {'utc':now(), 'head':head, 'ancestor_6f1df45':True,
    'stop':False, 'locks':locks, 'monday_preserved':monday,
    'registry_pins_checked':checked, 'registry_errors':errors,
    'new_permissions':False, 'existing_intents_replayed':False,
    'local_environment_probe_failure':{'command':'KAGGLE_CONFIG_DIR=<HOME>/.config/sc203 .qa/v14-device/bin/python scripts/v15/reconcile_apollo_allocator.py',
        'error':'ModuleNotFoundError: kagglesdk before launch/authentication', 'network_calls':0,
        'resolution':'Use existing .qa/v15-remote/bin/python with the installed typed SDK'},
    'apollo_a2_already_submitted':artifact(OUT/'second-model/gpu-attempt-a2/submission.json'),
    'listening_delivery':artifact(OUT/'listening/delivery-qa.json'),
    'status':'PASS' if not errors else 'FAIL', 'final_z':False})
record(ctx, 'v15_resume_checkpoint2_audit', [OUT/'resume-checkpoint2-audit.json'], status='complete' if not errors else 'failed')
print(json.dumps({'pins_checked':checked, 'errors':errors, 'monday_files':len(monday)}))
