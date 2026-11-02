"""Verify actual titles through arXiv pages or DOI registry metadata."""
import concurrent.futures
import hashlib
import html
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
import requests

ARXIV = ['2505.21827', '2602.09042', '2610.08284', '2510.10995', '2601.04343', '1811.02508', '2309.02612', '2211.08553', '2307.15913']
DOIS = ['10.1214/aos/1176344552', '10.2307/3001968', '10.2307/4615733', '10.1038/s41592-019-0686-2']


def verify(item):
    kind, identifier = item
    start = time.perf_counter()
    url = ('https://arxiv.org/abs/' if kind == 'arxiv' else 'https://doi.org/') + identifier
    fetch_url = url if kind == 'arxiv' else 'https://api.crossref.org/works/' + identifier
    result = {'id': identifier, 'url': url, 'metadata_url': fetch_url}
    try:
        response = requests.get(fetch_url, timeout=35)
        result['http_status'] = response.status_code
        response.raise_for_status()
        if kind == 'arxiv':
            match = re.search(r'<meta\s+name="citation_title"\s+content="([^"]+)"', response.text)
            if not match:
                match = re.search(r'<title>(.*?)</title>', response.text, re.S)
            result['title'] = html.unescape(match.group(1)).strip() if match else ''
        else:
            metadata = response.json()['message']
            result['title'] = metadata.get('title', [''])[0]
            result['authors'] = metadata.get('author', [])
        result['verified'] = bool(result['title'])
        result['response_sha256'] = hashlib.sha256(response.content).hexdigest()
    except Exception as error:
        result.update(verified=False, error=type(error).__name__)
    result['elapsed_seconds'] = time.perf_counter() - start
    result['checked_utc'] = datetime.now(timezone.utc).isoformat()
    return result


if __name__ == '__main__':
    out = Path('results/v2/reference-audit'); out.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(verify, [('arxiv', i) for i in ARXIV] + [('doi', i) for i in DOIS]))
    (out/'references.json').write_text(json.dumps(results, ensure_ascii=False, indent=2)+'\n')
    for row in results:
        print(row['id'], row['verified'], row.get('title', row.get('error')))
