"""Independent spectral estimator and attested recompile, no scientific changes."""
from common import *
import math,re
import numpy as np
import soundfile as sf
from scipy.fft import rfft
ctx=launch('offline_audit','scripts/v12/audit_offline.py',300)
source=V11/'figures/F6_spectra.csv';rows=list(csv.DictReader(source.open()));spec=read('outputs/v7b_20261107T042646Z/blend-a1/spec.json');by={r['source_id']:r for r in spec['rows']};B1=P('outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel');checks=[];hashes=[]
known=read(V11/'pilot-inputs.json')['files'];pred={r['source_id']:float(r['alpha']) for r in csv.DictReader(P(read(V11/'pilot-hpo.json')['best']['prediction']['path']).open())}
for sid in sorted({r['source_id'] for r in rows}):
 key=by[sid]['id'];ip=B1/'audio'/key/'input.flac';bp=B1/'baseline'/key/'audio.npy'
 for p in [ip,bp]:assert sha(p)==known[str(p)];hashes.append(artifact(p))
 inp=sf.read(ip,dtype='float32',always_2d=True)[0].mean(1)[:1320960];base=np.load(bp,allow_pickle=False).mean(0);arm=inp+np.float32(pred[sid])*(base-inp)
 for name,a in [('Copy',inp),('Model',base),('ARM',arm)]:
  # Independent Welch construction: explicit overlapping segments, DC removal,
  # periodic Hann, FFT power, one-sided correction, frame arithmetic mean.
  frames=np.stack([a[i:i+2048] for i in range(0,len(a)-2048+1,1024)])
  frames=frames-frames.mean(axis=1,keepdims=True)
  w=(.5-.5*np.cos(2*np.pi*np.arange(2048)/2048)).astype(np.float32)
  z=rfft(frames*w,axis=1);power=(z.conj()*z).real;power*=1/(44100*(w*w).sum());power[:,1:-1]*=2
  psd=power.mean(axis=0);db=10*np.log10(psd+1e-12)
  rr=[r for r in rows if r['source_id']==sid and r['method']==name];error=max(abs(float(r['db'])-float(v)) for r,v in zip(rr,db));checks.append({'source_id':sid,'method':name,'count':len(rr),'max_abs_db_error':error})
report={'utc':now(),'status':'PASS' if max(x['max_abs_db_error'] for x in checks)<=1e-10 else 'H9_MISMATCH_UNRECOGNIZED','source':artifact(source),'checks':checks,'fraction':1,'tolerance':1e-10,'waveform_hashes':hashes,'method':'explicit frame FFT Welch independent of scipy.signal.welch; same float32 recipe','previous_checks':[artifact(V11/'independent-audit.json'),artifact(V11/'final-local-audit.json')],'limits':['learned PQ/CLAP scores are cache based; no independent model rescore','P13 cannot claim every phase model-level verification']}
put(OUT/'independent-f6-audit.json',report);record(ctx,'independent_f6',{'tolerance':1e-10,'fraction':1},[OUT/'independent-f6-audit.json'],status='complete' if report['status']=='PASS' else 'failed')
print(json.dumps({'spectral_status':report['status'],'max_error':max(x['max_abs_db_error'] for x in checks)}),flush=True)
# Attest a new run, never pretend the missing historical inline wrapper hash exists.
ctx=launch('attested_compile','scripts/v12/audit_offline.py',180)
source=P('paper/v11/render.tex');output=OUT/'attested-paper-build';output.mkdir();cmd=['xelatex','-interaction=nonstopmode','-halt-on-error','-output-directory='+str(output),str(source)]
r=subprocess.run(cmd,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
def scrub(s):return re.sub(r'/(?:Users|System|Library|usr|opt|private|var|tmp)/[^\s()<>\[\]]+','[system-path]',s)
(output/'compiler-output.txt').write_text(scrub(r.stdout))
for p in output.glob('*.log'):p.write_text(scrub(p.read_text(errors='replace')))
rec={'utc':now(),'exit_code':r.returncode,'command':cmd,'source':artifact(source),'launch':artifact(ctx['receipt']),'pdf':artifact(output/'render.pdf') if (output/'render.pdf').exists() else None,'history':'v11 inline-wrapper launch hash remains unknown; this is a new attested run','numeric_changes':False}
put(output/'compile-receipt.json',rec);record(ctx,'attested_compile',{'numeric_changes':False,'source':str(source)},[output/'compile-receipt.json']+([output/'render.pdf'] if r.returncode==0 else []),split='not_applicable',status='complete' if r.returncode==0 else 'failed')
print('compile rc',r.returncode)
