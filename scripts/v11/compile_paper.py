"""Compile an immutable rendering copy using installed fonts; CPU repair 1/2."""
import re, subprocess, time
from common import *

def scrub(text):
    text = text.replace(str(P.cwd()), '[worktree]')
    return re.sub(r'/(?:Users|System|Library|usr|opt|private|var|tmp)/[^\s()<>\[\]]+', '[system-path]', text)

def main():
    ctx = launch('paper_font_repair', 'scripts/v11/compile_paper.py', 120)
    source = P('paper/v11/main.tex')
    original = source.read_text()
    rendered = original.replace('TeX Gyre Termes', 'Times New Roman').replace('TeX Gyre Heros', 'Arial')
    assert original != rendered
    render_source = P('paper/v11/render.tex')
    with render_source.open('x') as stream:
        stream.write(rendered)
    output = OUT / 'paper-build-font-repair1'
    output.mkdir()
    command = ['xelatex', '-interaction=nonstopmode', '-halt-on-error', '-output-directory='+str(output), str(render_source)]
    run = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (output/'compiler-output.txt').write_text(scrub(run.stdout))
    for path in output.glob('*.log'):
        path.write_text(scrub(path.read_text(errors='replace')))
    receipt = {'utc':now(), 'repair_number':1, 'repair_limit':2, 'reason':'TeX Gyre font absent; installed system Times New Roman/Arial only', 'original_source':artifact(source), 'render_source':artifact(render_source), 'command':command, 'exit_code':run.returncode, 'pdf':artifact(output/'render.pdf') if (output/'render.pdf').exists() else None, 'wall_s':time.monotonic()-ctx['start'], 'cpu_s':time.process_time()-ctx['cpu_start'], 'cpu_scope':'parent Python only, excludes compiler child', 'compiler_output':artifact(output/'compiler-output.txt')}
    put(output/'compile-receipt.json',receipt)
    record(ctx,'paper_render_font_repair1','stat',{'repair':1,'scientific_change':False},[output/'compile-receipt.json',render_source]+([output/'render.pdf'] if run.returncode==0 else []),parent='paper_scaffold',status_value='complete' if run.returncode==0 else 'failed')
    print('compile exit',run.returncode)
    raise SystemExit(run.returncode)

if __name__=='__main__':
    main()
