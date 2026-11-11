"""Repair an unsubmitted bundle's trailing blank line and exact task index."""
import fcntl
import json
from pathlib import Path
import subprocess
import sys
sys.path[:0] = ['scripts/v21']
from phase_r_step import _checkpoint, progress, utc

base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/f0-score-audit-preparation-v1'
folder = base / 'v20b/f0-score-audit-check-v23'
with (base / 'local-only/watch/v21-state.lock').open('a') as state_lock:
    fcntl.flock(state_lock, fcntl.LOCK_EX)
    with (base / 'local-only/watch/git-publication.lock').open('a') as publication:
        fcntl.flock(publication, fcntl.LOCK_EX)
        staged = subprocess.check_output(['git', 'diff', '--cached', '--name-only'], text=True).splitlines()
        allowed = ('docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md', 'docs/v20/PROGRESS.md')
        assert all(p in allowed or p.startswith(str(dest)+'/') or p.startswith(str(folder)+'/')
                   or p.startswith(str(base/'v21/state-checkpoints')+'/') for p in staged)
        original = subprocess.check_output(['git', 'show', ':' + str(folder / 'run.py')], text=True)
        assert original.rstrip() + '\n' == (folder / 'run.py').read_text()
        assert not (folder / 'submission-intent.json').exists()
        record = dict(utc=utc(), remedy='Remove only trailing blank line in never-submitted generated entry; update script hash',
                      original_index_script=original, original_index_spec=json.loads(subprocess.check_output(
                          ['git','show',':'+str(folder/'spec.json')],text=True)),
                      unstaged_exact_task_paths=staged, scientific_changes=0, remote_calls=0)
        (dest / 'local-format-remedy.json').write_text(json.dumps(record, indent=2)+'\n')
        subprocess.run(['git', 'reset', 'HEAD', '--', *staged], check=True, stdout=subprocess.DEVNULL)
    progress('RESULT v23/local code-format checkpoint repair: never-submitted audit bundle trailing blank line corrected; original indexed bytes preserved in '+str(dest/'local-format-remedy.json')+'; no remote action or scientific change.')
    _checkpoint('v23 prepare Kaggle F0 seal audit contracts',
                'Submit unique audit-only CPU contracts; preserve all original jobs, diagnose any local dispatch refusal and continue F0 score receipts.',
                [dest, folder, base/'v21/state-checkpoints/2026-11-11T215342.614675+0000/evidence.json'])
