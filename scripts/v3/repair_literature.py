"""Fetch corrections into a fresh archive; retain the original erroneous records."""
import argparse
import concurrent.futures
from html import unescape
import hashlib
import json
from pathlib import Path
import re
import sys
import time

import requests

from msr_lab.provenance import run_directory, write_json

SOURCES = {
    'openunmix': 'https://joss.theoj.org/papers/10.21105/joss.01667',
    'openunmix_metadata': 'https://api.crossref.org/works/10.21105/joss.01667',
    'dfnettwo': 'https://arxiv.org/abs/2205.05474',
    'nara': 'https://ris.uni-paderborn.de/record/11873',
    'holm': 'https://www.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf',
}


def clean(text):
    text = re.sub(r'<(script|style)\b.*?</\1>', '', text, flags=re.S | re.I)
    return re.sub(r'\s+', ' ', unescape(re.sub('<[^>]+>', ' ', text))).strip()


def fetch(item, out):
    key, url = item
    start = time.perf_counter()
    record = {'key': key, 'url': url}
    try:
        response = requests.get(url, timeout=45)
        record.update(status=response.status_code, resolved_url=response.url,
                      sha256=hashlib.sha256(response.content).hexdigest())
        response.raise_for_status()
        suffix = '.pdf' if 'application/pdf' in response.headers.get('Content-Type', '') else '.html'
        (out / (key + suffix)).write_bytes(response.content)
        if 'api.crossref.org' in url:
            record['metadata'] = response.json()['message']
        elif suffix != '.pdf':
            record['text'] = clean(response.text)
            record['authors'] = re.findall(r'<meta name="citation_author" content="([^"]+)"', response.text)
            record['citation_title'] = re.findall(r'<meta name="citation_title" content="([^"]+)"', response.text)
            record['citation_date'] = re.findall(r'<meta name="citation_date" content="([^"]+)"', response.text)
        record['archive_path'] = str(out / (key + suffix))
    except requests.RequestException as exc:
        record['error'] = str(exc)
    record['elapsed_seconds'] = time.perf_counter() - start
    write_json(out / (key + '.json'), record)
    return record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    out = Path(args.out)
    with run_directory(out, ' '.join(sys.argv), kind='literature_fetch', packages=['requests']):
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            records = list(pool.map(lambda item: fetch(item, out), SOURCES.items()))
        write_json(out / 'index.json', records)
        print(json.dumps([{k: r[k] for k in ['key', 'status', 'error'] if k in r} for r in records]))
    return int(any('error' in r for r in records))


if __name__ == '__main__':
    raise SystemExit(main())
