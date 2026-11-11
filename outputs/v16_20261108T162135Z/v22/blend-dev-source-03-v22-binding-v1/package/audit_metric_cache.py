"""Metadata-only sealing and ownership audit for disjoint scoring jobs."""
import hashlib
import json
from pathlib import Path


ROOTS = ('metrics', 'alignment-metrics', 'visqol-metrics')


def snapshot(base=Path('.')):
    records = {}
    for name in ROOTS:
        root = Path(base)/name
        if not root.exists():
            continue
        for folder in sorted(root.iterdir()):
            assert folder.is_dir(), str(folder)
            paths = {n: folder/n for n in ('intent.json', 'result.json', 'complete.json')}
            assert all(p.is_file() for p in paths.values()), 'Unsealed request: '+str(folder)
            request = json.loads(paths['intent.json'].read_text())
            key = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
            assert key == folder.name, 'Request key mismatch: '+str(folder)
            raw = paths['result.json'].read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            assert digest == json.loads(paths['complete.json'].read_text())['result_sha256']
            result = json.loads(raw)
            if 'request' in result:
                assert result['request'] == request
            else:
                assert name == 'alignment-metrics' and {'aligned_ssim', 'lag_samples', 'frames'} <= set(result)
            records[name+'/'+key] = digest
    return records


def closeout(imported, base=Path('.')):
    final = snapshot(base)
    assert all(final.get(key) == digest for key, digest in imported.items()), 'Imported result changed'
    new = {key: digest for key, digest in final.items() if key not in imported}
    return dict(status='PASS', sealed_requests=len(final), imported_requests=len(imported),
                new_requests=len(new), new_request_results=new,
                pending_intents=0, changed_imported_results=0, metric_calls=0)
