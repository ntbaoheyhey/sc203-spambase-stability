"""Launch a singleton local preview; never accepts participant data."""
from common import *
import http.server
from listening_server import handler_for

ctx = launch('listening-preview', 'scripts/v15/listening_preview.py',device='local-server',
             parameters={'host':'127.0.0.1','port':8765,'collection':False})
guard = mutex('listening-preview')
package = OUT/'local-only/listening-kit'
assert read(OUT/'listening/package/result.json')['audio_files'] == 156
server = http.server.ThreadingHTTPServer(('127.0.0.1',8765),handler_for(package/'public',package/'responses',False))
print('Preview at http://127.0.0.1:8765/?config=sc203_training_vi.yaml; collection disabled',flush=True)
server.serve_forever(poll_interval=.5)
