"""Restart one reminder after the inherited processes have exited; no signals."""
from common import *

ctx = launch('reminder-restart-checkpoint3','scripts/v15/restart_reminder_checkpoint3.py',device='local-supervisor')
guard = mutex('reminder-restart')
assert dt.datetime.now(dt.timezone.utc) < dt.datetime(2026,11,9,tzinfo=dt.timezone.utc)
lock = DOCS/'handoff/.reminder.lock'
owner = lock.read_text().strip() if lock.exists() else ''
assert not (owner.isdigit() and subprocess.run(['ps','-p',owner],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0)
ps = subprocess.check_output(['ps','-axo','pid,command'],text=True)
assert not any(('bash tools/overnight_reminder_v15' in line or 'Python scripts/v15/reminder_successor.py' in line) for line in ps.splitlines())
script = 'tools/overnight_reminder_v15_endpointfix.sh'
log = OUT/'reminder-restart-checkpoint3.log'
with log.open('xb') as stream:
    process = subprocess.Popen(['caffeinate','-dimsu','bash',script],
        env=dict(os.environ,REMINDER_VERSION='v15'),stdin=subprocess.DEVNULL,
        stdout=stream,stderr=subprocess.STDOUT,start_new_session=True,close_fds=True)
time.sleep(1)
assert process.poll() is None
last = read(OUT/'checkpoint-20261108T020557Z/state.json')
elapsed = (dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(last['utc'])).total_seconds()/60
receipt = OUT/'reminder-restart-checkpoint3.json'
put(receipt,{'utc':now(),'caffeinate_pid':process.pid,'script':artifact(script),
    'previous_owner':owner,'no_other_reminder_process_observed':True,'signals_sent':False,
    'endpoint_utc':'2026-11-09T00:00:00Z','prior_semantic_handoff':artifact(OUT/'checkpoint-20261108T020557Z/state.json'),
    'elapsed_since_prior_semantic_handoff_minutes':elapsed,'cadence_75_minutes_pass':elapsed<=75,
    'note_vi':'Có khoảng gián đoạn trước yêu cầu tiếp tục; autosnapshot không thay handoff ngữ nghĩa. Không nhận đạt Z15 hoặc chạy liên tục chỉ từ tiến trình nhắc.',
    'final_z':False})
record(ctx,'v15_reminder_restart_checkpoint3',[receipt])
print(json.dumps({'pid':process.pid,'cadence_75_minutes_pass':elapsed<=75,'gap_minutes':round(elapsed,2)}))
