"""Independently resolve every reported numeric claim against its original source."""
from common import *
import csv
import math


def resolve(source, selector):
    source = Path(source)
    if source.suffix == '.csv':
        with source.open() as stream:
            rows = list(csv.DictReader(stream))
        keys = selector.split('/')
        rows = [row for row in rows if row['method'] == keys[0]]
        if len(keys) >= 3:
            rows = [row for row in rows if row['metric'] == keys[1]]
        if len(keys) == 4:
            rows = [row for row in rows if row['baseline'] == keys[2]]
        assert len(rows) == 1, (str(source), selector)
        return float(rows[0][keys[-1]])
    value = read(source)
    if selector.startswith('len('):
        return len(value[selector[4:-1]])
    for part in selector.split('/'):
        value = value[part]
    return value


def main():
    ctx = launch('addendum-numeric-qa', 'scripts/v15/verify_addendum_numbers.py', device='local-audit')
    dest = DOCS/'monday_addendum'
    plan = read(dest/'QA_NUMBERS.json')
    assert sha(plan['source']['path']) == plan['source']['sha256']
    text = Path(plan['source']['path']).read_text()
    checks = []
    for claim in plan['claims']:
        pin = claim['source']
        assert sha(pin['path']) == pin['sha256']
        value = resolve(pin['path'], claim['field'])
        exact = value == claim['value']
        assert exact and claim['rendered'] in text, claim['key']
        assert math.isfinite(float(value))
        checks.append({'key':claim['key'], 'resolved_value':value, 'pass':exact})
    stripped = re.sub(r'\[[^\]]+\]\([^)]*\)', '', text)
    stripped = re.sub(r'`[^`]*`', '', stripped)
    for name in sorted(plan['non_empirical_identifiers'], key=len, reverse=True):
        stripped = stripped.replace(name, '')
    tokens = re.findall(r'(?<![\w.])[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?(?![\w.])', stripped, flags=re.I)
    allowed = {claim['rendered'] for claim in plan['claims']}
    uncovered = sorted(set(tokens)-allowed)
    assert not uncovered, uncovered
    receipt = dest/'QA_NUMBERS_VERIFIED.json'
    put(receipt, {'utc':now(), 'status':'PASS', 'source':artifact(dest/'ADDENDUM.md'),
        'claims_manifest':artifact(dest/'QA_NUMBERS.json'), 'checks':checks,
        'numeric_tokens':tokens, 'uncovered_numeric_tokens':uncovered,
        'independent_source_resolution':True, 'visual_qa_pending':True})
    record(ctx, 'v15_addendum_numeric_qa', [receipt])
    print(json.dumps({'status':'PASS', 'claims':len(checks),'numeric_tokens':len(tokens)}))


if __name__ == '__main__':
    main()
