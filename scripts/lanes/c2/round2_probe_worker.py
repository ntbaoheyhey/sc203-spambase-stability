"""Run the fixed TRAIN probe comparison from the three workers' small result files."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def main_round2_probes(spec, files):
    output = Path.cwd() / 'round2-train-probes'
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root = Path(tmp)
        for name, body in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body)
        results = [root / (name + '.json') for name in ('prompt-vocal', 'no-prompt', 'no-vocal')]
        tables = root / 'tables'
        subprocess.run([sys.executable, root / 'scripts/lanes/c2/compare_e3_training_losses.py',
                        '--c3-root', root, '--round2-results', *results, '--output-dir', tables], check=True)
        with (tables / 'paired_train_probes.csv').open(newline='') as stream:
            rows = list(csv.DictReader(stream))
        n = spec['probe_sources']
        if any(int(row['n_sources']) != n or int(row['n_windows']) != n for row in rows):
            raise ValueError('Expected one fixed window for each TRAIN probe source')
        losses = {row['reference']: float(row['mean_delta']) for row in rows if row['metric'] == 'loss'}
        if set(losses) != {'no-prompt', 'no-vocal'}:
            raise ValueError('Missing a planned TRAIN loss contrast')
        result = dict(status='COMPLETE_ROUND2_TRAIN_PROBES', n_sources=n, step=2000,
                      full_minus_control_loss=losses, training=spec['training'], stats_commit=spec['stats_commit'])
        (tables / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
        tables.rename(output)
