"""Inspect only pinned metadata for genuine contiguous official-train intervals."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    root = Path('../sonicmaster-kaggle/.qa/sonic-metadata')
    receipt_path = root/'receipt.json'
    receipt = json.loads(receipt_path.read_text())
    pool = json.loads(Path('outputs/v25/cohorts/train_pool.json').read_text())
    assert sha(receipt_path) == pool['metadata_receipt_sha256']
    intervals = defaultdict(set); rows = 0; total_rows = 0
    for pin in receipt['files']:
        path = root/pin['path']; assert sha(path) == pin['sha256']
        lines = path.read_text().splitlines(); assert len(lines) == pin['rows']
        for line in lines:
            total_rows += 1
            raw = json.loads(line); meta = raw['meta']
            if isinstance(meta, str): meta = json.loads(meta)
            if meta['split'] != 'train': continue
            rows += 1
            intervals[str(meta['source_id'])].add((meta['clip_start'], meta['clip_end']))
    candidates = []
    for sid, values in intervals.items():
        ordered = sorted(values)
        chains = []
        for start, stop in ordered:
            if chains and chains[-1][1] == start:
                chains[-1][1] = stop
            else:
                chains.append([start, stop])
        if any(stop-start >= 90 for start, stop in chains):
            candidates.append(dict(source_id=sid, intervals=ordered, chains=chains))
    result = dict(status='COMPLETE_PINNED_TRAIN_INTERVAL_METADATA_AUDIT',
        observed_utc=datetime.now(timezone.utc).isoformat(), dataset=receipt['dataset'],
        revision=receipt['revision'], metadata_receipt_sha256=sha(receipt_path),
        metadata_files_verified=len(receipt['files']), total_metadata_rows=total_rows,
        train_rows=rows, train_sources=len(intervals),
        intervals_per_source=dict(sorted(Counter(len(v) for v in intervals.values()).items())),
        interval_lengths_s=dict(sorted(Counter(b-a for v in intervals.values() for a,b in v).items())),
        sources_with_contiguous_90s=len(candidates), candidates=candidates,
        audio_accessed=False, metric_calls=0,
        limitation='Pinned dataset metadata only; no claim about availability of original Jamendo tracks elsewhere.')
    out = Path('outputs/v25/provenance/longform_metadata_audit.json')
    assert not out.exists(), 'Retain the first audit; inspect before replacing'
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result))


if __name__ == '__main__': main()
