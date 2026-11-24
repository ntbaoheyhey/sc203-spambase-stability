"""Wait for the inherited reminder naturally; then cover the v15 endpoint."""
from common import *

ctx = launch('reminder-successor', 'scripts/v15/reminder_successor.py',device='local-supervisor')
guard = mutex('reminder-successor')
endpoint = dt.datetime(2026,11,9,tzinfo=dt.timezone.utc).timestamp()
script = 'tools/overnight_reminder_v15_endpointfix.sh'
pin = artifact(script)
put(OUT/'reminder-successor-plan.json',{'utc':now(),'pid':os.getpid(),'script':pin,
    'endpoint_utc':'2026-11-09T00:00:00Z','existing_reminder_is_not_signalled':True,
    'new_reminder_starts_only_after_old_singleton_owner_exits':True,
    'does_not_replace_semantic_handoff':True})
while time.time() < endpoint:
    stop()
    lock = DOCS/'handoff/.reminder.lock'
    owner = lock.read_text().strip() if lock.exists() else ''
    active = owner.isdigit() and subprocess.run(['ps','-p',owner],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode == 0
    if not active:
        assert sha(script) == pin['sha256']
        environment = dict(os.environ,REMINDER_VERSION='v15')
        process = subprocess.Popen(['caffeinate','-dimsu','bash',script],env=environment)
        put(OUT/'reminder-successor-started.json',{'utc':now(),'caffeinate_pid':process.pid,'script':pin,
            'previous_owner':owner,'version':'v15','endpoint_utc':'2026-11-09T00:00:00Z'})
        process.wait()
        break
    time.sleep(60)
put(OUT/'reminder-successor-finished.json',{'utc':now(),'final_z':False,'semantic_handoff_written':False})
