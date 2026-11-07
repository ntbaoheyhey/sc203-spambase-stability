"""Attest compiler child; preserve source and scrub system paths from new logs."""
from common import *
import re
ctx=launch('P7_compile','scripts/v12/compile_paper.py',180)
paper=P('paper/v12/main.tex');out=OUT/'paper-build';out.mkdir()
cmd=['xelatex','-interaction=nonstopmode','-halt-on-error','-output-directory='+str(out),str(paper)]
r=subprocess.run(cmd,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
def scrub(s):return re.sub(r'/(?:Users|System|Library|usr|opt|private|var|tmp)/[^\s()<>\[\]]+','[system-path]',s)
(out/'compiler-output.txt').write_text(scrub(r.stdout))
for p in out.glob('*.log'):p.write_text(scrub(p.read_text(errors='replace')))
pdf=out/'main.pdf';put(out/'compile-receipt.json',{'utc':now(),'exit_code':r.returncode,'command':cmd,'source':artifact(paper),'launch':artifact(ctx['receipt']),'pdf':artifact(pdf) if pdf.exists() else None,'compiler_version':subprocess.check_output(['xelatex','--version'],text=True).splitlines()[0],'warnings':[l for l in scrub(r.stdout).splitlines() if any(w in l for w in ['Overfull','Missing character','Warning'])],'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'child_user_s':resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime,'child_system_s':resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime})
record(ctx,'paper_compile',{'command':cmd,'no_numeric_changes':True},[out/'compile-receipt.json']+([pdf] if pdf.exists() else []),status='complete' if r.returncode==0 else 'failed',split='not_applicable',parent='v12_paper');print('compile exit',r.returncode);raise SystemExit(r.returncode)
