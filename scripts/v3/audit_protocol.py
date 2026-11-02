"""Audit the prospective protocol and preserved evidence without reading audio."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys

from msr_lab.provenance import run_directory, sha256


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True)
    parser.add_argument('--preserved', required=True)
    args = parser.parse_args()
    out = Path(args.out)
    with run_directory(out, ' '.join(sys.argv), kind='protocol_audit') as record:
        config = json.loads(Path('configs/research_v3.json').read_text())
        assert config['family_size'] == len(config['family']) * len(config['stems']) * len(config['separators']) == 16
        assert config['N_power'] is None
        assert all(config[key] is None for key in ['cohort_lock', 'gate_lock', 'metric_tool_lock', 'device_lock'])
        with Path(args.preserved).open() as stream:
            old = list(csv.DictReader(stream))
        assert all(sha256(row['path']) == row['sha256'] for row in old)
        result = subprocess.run([sys.executable, 'scripts/v3/check_literature.py'], text=True, capture_output=True)
        (out / 'literature.log').write_text(result.stdout + result.stderr)
        assert result.returncode == 0
        record.update(preserved_files=len(old), protocol_sha256=sha256('docs/PREREGISTRATION.md'),
                      config_sha256=sha256('configs/research_v3.json'), confirmation='CLOSED', checks_pass=True)
    print(out)


if __name__ == '__main__':
    main()
