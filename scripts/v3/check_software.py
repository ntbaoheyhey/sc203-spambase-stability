"""Run offline software checks and preserve logs in an exclusive run directory."""
import argparse
from pathlib import Path
import subprocess
import sys

from msr_lab.provenance import run_directory


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--out', required=True)
    args = parser.parse_args(); out = Path(args.out)
    failed = False
    with run_directory(out, ' '.join(sys.argv), kind='software_verification', packages=['pytest', 'pytest-cov', 'ruff']) as record:
        commands = [('tests', [sys.executable, '-m', 'pytest', '-q', '--cov=msr_lab', '--cov-report=term-missing', '--cov-report=json:.qa/coverage.json', '--cov-fail-under=90']),
                    ('lint', [sys.executable, '-m', 'ruff', 'check', 'src', 'tests', 'scripts', 'tools', '--select', 'E9,F']),
                    ('pilot', [sys.executable, 'tools/verify_pilot.py']),
                    ('literature', [sys.executable, 'scripts/v3/check_literature.py'])]
        Path('.qa').mkdir(exist_ok=True)
        for name, command in commands:
            with (out / (name + '.log')).open('w') as log:
                result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
            record[name + '_exit_code'] = result.returncode
            failed |= result.returncode != 0
            print(name, result.returncode, flush=True)
        record['checks_pass'] = not failed
        (out / 'coverage.json').write_bytes(Path('.qa/coverage.json').read_bytes())
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
