"""Commit inherited W.3 review and current metadata-only continuation state."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
progress('PRE-STEP v23/W.3 review closeout and state tracking: authority=v23 W.3, W.6 and 5b; duplicate check=original research draft, submission identities and unchanged Phase R receipts; account=none/quota=0 GPU. Preserve all experiments and inherited code; correct missing sampler tracking and obsolete handoff account count.')
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/research-closeout' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
paths = [Path('docs/v23/RESEARCH_v23.md'), Path('docs/v21/PAPER_OUTLINE.md'), Path('scripts/v21/state_checkpoint.py')]
jobs = {}
for name in ('fgd-f0-cpu-r1-v22', 'dft-f0-cpu-r1-v22', 'f0-sampler-v23', 'blend-dev-source-03-v22'):
    folder = base / 'v20b' / name
    jobs[name] = {n: read(folder/n) for n in ('submission.json', 'latest-status.json') if (folder/n).exists()}
    for n in ('spec.json', 'submission.json'):
        p = folder / n
        assert subprocess.check_output(['git', 'show', 'HEAD:'+str(p)]) == p.read_bytes()
record = dict(utc=utc(), documents=docs, source_hashes={str(p):sha(p) for p in paths},
              jobs=jobs, source_review='Inherited full-text review and targeted primary-source recheck; no new experiment',
              source_urls=['https://arxiv.org/html/2502.12759v1', 'https://arxiv.org/pdf/2511.01773',
                           'https://arxiv.org/html/2603.04032v1'],
              new_jobs=0, metric_calls=0, local_scientific_compute=0, gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
reconcile = Path('docs/v23/RECONCILE_v23.md')
with reconcile.open('a') as stream:
    stream.write('\n## '+record['utc']+' — W.3 review complete; original dry-run submitted\n\n'
                 'W.3 research and paper-outline correction are DONE. The mandatory frozen-encoder-X F1 ablation is specified; implementation and remote tests remain NOT STARTED, and F1 remains gated. W.1 is IN PROGRESS with the original submitted f0-sampler-v23; W.2 export runs in that same CPU job and private dataset creation remains pending. No repeat submission or quality verdict. STATE now tracks the sampler identity and the handoff restates the latest eight-profile scope. Evidence: `'+str(dest/'receipt.json')+'`.\n')
progress('RESULT v23/W.3: narrowed DisCoder claim and F1 encoder-X design recorded; original jobs preserved; evidence='+str(dest/'receipt.json'))
checkpoint('v23 finish DisCoder review and track original sampler',
           'Collect original f0-sampler-v23 when complete; W.1 PASS precedes GPU recovery. Reuse its Kaggle prepared windows for W.2 private dataset. Preserve CPU pilots and Pareto collector; finish native evaluation IO preparation without local compute.',
           [dest, reconcile, *paths])
print(json.dumps(dict(receipt=str(dest/'receipt.json'), original_jobs=jobs)), flush=True)
