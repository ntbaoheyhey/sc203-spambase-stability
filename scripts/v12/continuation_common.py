"""Append-only operational receipts for the user-requested v12 continuation."""
from common import *
import fcntl,sys,traceback,re
CONT=P(P('docs/v12/CONTINUATION_OUTPUT').read_text().strip())
def begin(label,script,estimate):
 stop();ctx={'utc':now(),'pid':os.getpid(),'phase':'P13_'+label,'script':script,'script_sha256_at_launch':sha(script),'common_sha256':sha(__file__),'commit_sha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'device':'cpu','estimated_wall_s':estimate}
 p=CONT/(label+'-launch.json');put(p,ctx)
 return dict(ctx,receipt=p,start=time.monotonic(),cpu_start=time.process_time())
def guard():
 h=(OUT/'.cpu-worker.lock').open('a');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);return h
class SafeWriter:
 def __init__(self,path,original):self.file=P(path).open('x');self.original=original
 def write(self,s):
  s=re.sub(r'/(?:Users|home|private|tmp|kaggle|opt|Library|System)/[^\s\"\'<>\[\]]+','[system-path]',s)
  self.file.write(s);self.file.flush();self.original.write(s);self.original.flush()
  return len(s)
 def flush(self):self.file.flush();self.original.flush()
def logged(label):
 stream=SafeWriter(CONT/(label+'.log'),sys.stdout);sys.stdout=stream;sys.stderr=stream
 return stream
