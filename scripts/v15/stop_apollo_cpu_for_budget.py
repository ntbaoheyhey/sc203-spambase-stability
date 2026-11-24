"""Stop only the verified owned Apollo worker after measured infeasibility."""
from common import *
import signal

ctx = launch('apollo-cpu-runtime-stop','scripts/v15/stop_apollo_cpu_for_budget.py',device='local-control')
proof = read(OUT/'second-model-apollo-recovery1-launch.json')
pid = proof['pid']
assert proof['script'] == 'scripts/v15/second_model_apollo_recovery1.py'
assert sha(proof['script']) == proof['script_sha256_at_launch']
args = subprocess.check_output(['ps','-p',str(pid),'-o','args='],text=True).strip()
assert args.split()[-1] == proof['script'] and 'python' in args.split()[0].lower()
receipts = sorted((OUT/'second-model/results').glob('Apollo-*_deg*.json'))
assert receipts
durations = [read(p)['wall_s'] for p in receipts]
estimate = sum(durations)/len(durations)*64/3600
remaining = (dt.datetime(2026,11,9,tzinfo=dt.timezone.utc)-dt.datetime.now(dt.timezone.utc)).total_seconds()/3600
assert estimate > remaining
intent = OUT/'second-model/cpu-stop-intent.json'
put(intent,{'utc':now(),'pid':pid,'signal':'SIGTERM','process_script':artifact(proof['script']),
    'completed_sources':len(receipts),'completed_receipts':[artifact(p) for p in receipts],
    'measured_seconds_per_source':durations,'projected_full_hours_assuming_same_speed':estimate,
    'remaining_wall_hours':remaining,'reason':'Measured CPU route exceeds session; prepare independently authorized GPU WS4 route',
    'current_incomplete_source_will_not_be_claimed_complete':True,'delete_or_overwrite':False})
os.kill(pid,signal.SIGTERM)
deadline = time.monotonic()+30
while time.monotonic()<deadline:
    state = subprocess.run(['ps','-p',str(pid),'-o','stat='],text=True,capture_output=True)
    if state.returncode or 'Z' in state.stdout:break
    time.sleep(.2)
else:raise RuntimeError('Worker still active; do not launch another Apollo process')
result = OUT/'second-model/cpu-stop-result.json'
put(result,{'utc':now(),'pid':pid,'stopped':True,'completed_sources':len(receipts),
    'all_existing_outputs_preserved':True,'new_gpu_submissions':0,'full64_cpu_status':'unavailable_runtime_limit'})
record(ctx,'v15_apollo_cpu_runtime_stop',[intent,result],status='partial')
