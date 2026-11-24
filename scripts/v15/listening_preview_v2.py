"""Replace the task-owned preview with the versioned fixed package."""
from common import *
import signal
import http.server
from listening_server import handler_for

ctx=launch('listening-preview-v2','scripts/v15/listening_preview_v2.py',device='local-server')
old=read(OUT/'listening-preview-launch.json');pid=old['pid']
command=subprocess.check_output(['ps','-p',str(pid),'-o','command='],text=True).strip()
assert command.endswith(' scripts/v15/listening_preview.py')
assert sha(old['script'])==old['script_sha256_at_launch']
put(OUT/'listening/preview-replacement-intent.json',{'utc':now(),'pid':pid,'reason':'Serve versioned UI fixes; original package preserved','old_launch':artifact(OUT/'listening-preview-launch.json')})
os.kill(pid,signal.SIGTERM)
for _ in range(50):
    try:os.kill(pid,0)
    except ProcessLookupError:break
    time.sleep(.1)
else:raise RuntimeError('Old preview has not exited; do not start another')
guard=mutex('listening-preview')
root=OUT/'local-only/listening-kit-v2'
assert read(OUT/'listening/package-v2/result.json')['audio_sha256_unchanged']
put(OUT/'listening/preview-replacement-result.json',{'utc':now(),'old_pid':pid,'new_pid':os.getpid(),'port':8765,'collection':False})
server=http.server.ThreadingHTTPServer(('127.0.0.1',8765),handler_for(root/'public',root/'responses',False))
print('Preview v2: http://127.0.0.1:8765/?config=sc203_training_vi.yaml; no data collection',flush=True)
server.serve_forever(poll_interval=.5)
