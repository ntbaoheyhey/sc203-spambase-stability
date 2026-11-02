"""Compare all retrospective numeric tables and figure hashes, never change references."""
import csv
import hashlib
import json
import math
from pathlib import Path


def compare():
    original = Path('results/v2/pilot-reanalysis')
    rebuilt = Path('.qa/reproduced')
    checks = []
    for path in sorted(original.glob('*.csv')):
        with path.open() as a, (rebuilt / path.name).open() as b:
            left, right = list(csv.DictReader(a)), list(csv.DictReader(b))
        assert len(left) == len(right), path.name
        maximum = 0.0
        for aa, bb in zip(left, right):
            assert aa.keys() == bb.keys(), path.name
            for key in aa:
                try:
                    x, y = float(aa[key]), float(bb[key])
                except ValueError:
                    assert aa[key] == bb[key], (path.name, key)
                else:
                    assert math.isfinite(x) and math.isfinite(y), (path.name, key)
                    maximum = max(maximum, abs(x - y))
                    assert abs(x - y) < 1e-6, (path.name, key)
        checks.append({'file': path.name, 'rows': len(left), 'max_absolute_difference': maximum})
    figures = []
    for path in sorted(original.glob('*.png')):
        expected = hashlib.sha256(path.read_bytes()).hexdigest()
        actual = hashlib.sha256((rebuilt / path.name).read_bytes()).hexdigest()
        figures.append({'file': path.name, 'reference_sha256': expected, 'rebuilt_sha256': actual,
            'byte_identical': expected == actual,
            'note': 'PNG bytes can differ across OS/font/rendering libraries; source numeric CSV tolerance is authoritative.'})
    result = {'numeric_tables_pass': True, 'tables': checks, 'figures': figures,
              'scope': 'saved per-clip metric CSVs and measured spectra, not end-to-end raw inference'}
    Path('.qa/reproduction_check.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    compare()
