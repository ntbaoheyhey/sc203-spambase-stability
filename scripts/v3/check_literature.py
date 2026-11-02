"""Offline citation/reading-log audit against reviewed, archived primary sources."""
import argparse
import json
from pathlib import Path
import re

from msr_lab.provenance import sha256


def audit(root=Path('.')):
    bib = (root / 'refs.bib').read_text()
    keys = re.findall(r'@\w+\{([^,]+),', bib)
    log = (root / 'docs/LIT_LOG.md').read_text()
    entries = re.split(r'(?=@\w+\{)', bib)
    problems = []
    if len(keys) < 25 or len(keys) != len(set(keys)):
        problems.append('Need at least 25 unique bibliography entries')
    for entry in entries:
        if entry.strip() and not re.search(r'\b(doi|url|eprint)\s*=', entry):
            problems.append('Missing reference locator')
    texts = [(root / 'paper/related_work.md').read_text()]
    texts += [p.read_text() for p in (root / 'paper').glob('*.tex')]
    cited = {key.strip() for text in texts for group in re.findall(r'\\cite\w*\{([^}]+)\}', text) for key in group.split(',')}
    for key in set(keys) | cited:
        if key not in keys or f'## `{key}`' not in log:
            problems.append('Citation missing bibliography/reading log: ' + key)
    reviews = sorted((root / 'results/v3').glob('literature-review-*/reviewed_sources.json'))
    if not reviews:
        problems.append('Missing reviewed source manifest')
    else:
        records = json.loads(reviews[-1].read_text())
        if {r['key'] for r in records} != set(keys):
            problems.append('Bibliography differs from reviewed sources')
        for r in records:
            path = root / r['source']
            if not path.is_file() or sha256(path) != r['source_sha256'] or r.get('status') != 200:
                problems.append('Missing/changed successful source: ' + r['key'])
            if not r.get('read_scope') or not r.get('finding'):
                problems.append('Missing reading scope: ' + r['key'])
    return {'pass': not problems, 'references': len(keys), 'cited': len(cited), 'problems': problems}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--out'); args = parser.parse_args()
    result = audit()
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['pass'] else 1)
