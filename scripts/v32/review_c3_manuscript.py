"""Verify frozen C3 ledger bytes, text positions and saved JSON pointers only."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import csv
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v25', 'scripts/v24']
from account_pool import c1_guard

c1_guard()
assert shutil.disk_usage('.').free >= 50e9
PIN = '55ba3bf0fd6ce5548a575c630c6ebd332db2d218'
cache = {}


def blob(pin, path):
    key = (pin, path)
    if key not in cache:
        cache[key] = subprocess.check_output(['git', 'show', pin + ':' + path])
    return cache[key]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def obj(path):
    return json.loads(blob(PIN, path))


def pointer(value, path):
    assert path.startswith('/')
    for key in path[1:].split('/'):
        key = key.replace('~1', '/').replace('~0', '~')
        value = value[int(key)] if isinstance(value, list) else value[key]
    return value


ledger_path = 'docs/lanes/c3/CLAIMS_LEDGER.csv'
raw = blob(PIN, ledger_path)
rows = list(csv.DictReader(io.StringIO(raw.decode())))
initial = obj('outputs/lanes/c3/provenance/v1_initial_audit.json')
audit = obj('outputs/lanes/c3/provenance/manuscript_audit.json')
semantic = obj('outputs/lanes/c3/provenance/manuscript_semantic_claims.json')
assert not audit['official_peer_review'] and not audit['full_repository_reproduction_certified']
assert not audit['mock_reviews_opened'] and not semantic['scientific_recomputation']
assert len(rows) == len({r['claim_id'] for r in rows}) == 5268
counts = dict(Counter(r['status'] for r in rows))
assert counts == semantic['status_counts']
assert counts == dict(NOT_TRACEABLE=4454, MATCH_INDEPENDENT=771,
                     MATCH_WITHIN_MC=12, MISMATCH=5, PROVENANCE_OK=26)
number = re.compile(r'[-+−]?\d+(?:[.,]\d+)*%?')
expected_tokens = {}
documents = []
for record in initial['documents']:
    path = record['source_file']
    source = blob(initial['source_head'], path)
    assert sha(source) == record['source_sha256'], path
    count = 0
    for lineno, line in enumerate(source.decode().splitlines(), 1):
        if line.startswith('#'):
            continue
        visible = re.sub(r'\]\([^)]+\)', ']', line)
        visible = re.sub(r'`[^`]*`', lambda m: '' if '/' in m[0] or len(m[0]) > 34 else m[0], visible)
        visible = re.sub(r'\b[0-9a-f]{40,64}\b', '', visible)
        visible = re.sub(r'https?://\S+', '', visible)
        visible = re.sub(r'\b(?:v|H|K|PR|F|G|S|P)\d+[A-Za-z+]*', '', visible)
        for pos, match in enumerate(number.finditer(visible), 1):
            claim = f"C3-{path.replace('/', '_')}-L{lineno}-N{pos}"
            expected_tokens[claim] = (path, str(lineno), match.group())
            count += 1
    assert count == record['numeric_occurrences']
    documents.append(dict(path=path,sha256=sha(source),occurrences=count,
                          current_worktree_same_bytes=Path(path).read_bytes()==source))
assert len(documents) == 32 and set(expected_tokens) == {r['claim_id'] for r in rows}
evidence = {}
linked = []
for row in rows:
    assert expected_tokens[row['claim_id']] == (row['source_file'],row['source_line'],row['value'])
    if row['status'] == 'NOT_TRACEABLE':
        continue
    path = row['evidence_file']
    evidence_raw = blob(PIN, path)
    assert sha(evidence_raw) == row['expected_sha256'], path
    evidence[path] = dict(sha256=sha(evidence_raw),bytes=len(evidence_raw))
    value = pointer(json.loads(evidence_raw), row['evidence_pointer'])
    token = row['value'].replace('−', '-').lstrip('+').replace(',', '.')
    assert re.fullmatch(r'-?\d+(?:\.\d+)?',token), (row['claim_id'], token)
    # Presentation precision only: no estimator, metric or bootstrap execution.
    precision = len(token.split('.')[1]) if '.' in token else 0
    assert format(value, f".{precision}f") == token, row['claim_id']
    linked.append(row['claim_id'])
assert len(linked) == 814
assert len(semantic['reviewed_claim_ids']) == 128
assert set(semantic['reviewed_claim_ids']).issubset(linked)
for path, digest in audit['document_hashes'].items():
    assert sha(blob(audit['c1_pin'], path)) == digest, path
for path, digest in semantic['source_documents'].items():
    assert audit['document_hashes'][path] == digest
receipt = dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_FROZEN_LEDGER_BINDINGS',
    C3_commit=PIN,C1_manuscript_pin=audit['c1_pin'],ledger_path=ledger_path,ledger_sha256=sha(raw),
    inventory_occurrences=len(rows),status_counts=counts,documents=documents,
    manuscript_document_hashes=audit['document_hashes'],evidence_files=evidence,
    linked_saved_value_renderings_checked=len(linked),selected_manuscript_bindings_checked=128,
    current_manuscript_certified=False,full_paper_certified=False,official_peer_review=False,
    local_scientific_compute=False,display_rounding_only=True,lane_merged=False,
    review_script_sha256=sha(Path(__file__).read_bytes()),
    scope='Frozen source positions, hashes, JSON pointers and displayed rounding; C3 status labels retained without statistical rerun. NOT_TRACEABLE includes dates/configuration and does not mean false.')
out=Path('outputs/v32/provenance/c3_manuscript_intake.json')
with out.open('x') as f:
    f.write(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(dict(path=str(out),documents=len(documents),tokens=len(rows),bindings=len(linked),evidence_files=len(evidence))))
