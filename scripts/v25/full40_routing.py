"""Route missing identities to existing private assets, never change measurement."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

OWNERS = {'aajayagh', 'lquangnhtt', 'sirvesta128', 'mnhcutephoomaique',
          'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def eligible_route(spec, assets, transfer, wheels):
    assert spec['code'] in [f'E{i}' for i in range(3, 10)], 'Stem codes stay on their origin owner'
    owner = transfer['owner']
    assert owner in OWNERS and wheels['owner'] == owner
    assert transfer['kind'] in ['basic', 'muted'] and transfer['state'] == 'PRIVATE_VERIFIED'
    assert transfer['private_verified'] and wheels['private_verified']
    assert not transfer['sharing_changes'] and not wheels['sharing_changes']
    assert transfer['mac_audio_bytes'] == transfer['mac_model_bytes'] == 0
    assert all(r.startswith(owner+'/sc203-') for r in [transfer['ref'], wheels['ref']])
    assert wheels['archive_sha256'] == spec['bootstrap']['archive_sha256']
    assert assets['n_sources'] == 40 and assets['cohort_sha256'] == spec['cohort_sha256']
    assert len({r['source_id'] for r in assets['rows']}) == len(assets['rows']) == 40
    pins = {r['path']: r['sha256'] for r in transfer['pins']}
    assert len(pins) == len(transfer['pins']), 'Duplicate asset path'
    assert pins['t5-assets/result.json'] == spec['assets_sha256']
    assert pins['visqol-build/visqol'] == spec['visqol']['binary_sha256']
    assert pins['visqol-build/libsvm_nu_svr_model.txt'] == spec['visqol']['model_sha256']
    ids = [row['source_id'] for row in assets['rows']
           if all(pins.get('t5-assets/'+row[role+'_file']) == row[role+'_sha256'] for role in ['C', 'Cv'])]
    return dict(account=owner, kind=transfer['kind'], source_ids=ids,
                dataset_sources=[wheels['ref'], transfer['ref']])


def plan_sources(spec, remaining, routes, max_sources=6):
    assert spec['code'] in [f'E{i}' for i in range(3, 10)]
    assert len(remaining) == len(set(remaining)) and remaining
    assert set(remaining) <= set(spec['source_ids']) and 1 <= max_sources <= 6
    pending = set(remaining); groups = []
    # Partial private mirrors first; full basic mirror covers residual identities.
    for route in sorted(routes, key=lambda r: (r['kind'] == 'basic', r['account'], r['dataset_sources'])):
        assert route['account'] in OWNERS
        assert len(route['source_ids']) == len(set(route['source_ids']))
        assert set(route['source_ids']) <= set(spec['source_ids'])
        ids = [sid for sid in remaining if sid in pending and sid in route['source_ids']]
        for start in range(0, len(ids), max_sources):
            chunk = ids[start:start+max_sources]
            groups.append(dict(route, source_ids=chunk))
            pending.difference_update(chunk)
    assert not pending, 'Existing private assets do not cover every missing source'
    flat = [sid for group in groups for sid in group['source_ids']]
    assert len(flat) == len(set(flat)) and set(flat) == set(remaining)
    return groups


def load_routes(spec, readback_path):
    readback_path = Path(readback_path)
    record = json.loads(readback_path.read_text())
    assert record['dataset_creates'] == 0 and not record['sharing_changes'] and record['audio_model_bytes'] == 0
    asset_path = Path('outputs/v25/jobs/t5-assets-r2/collected/t5-assets/result.json')
    assert sha(asset_path) == spec['assets_sha256']
    assets = json.loads(asset_path.read_text()); routes = []; inputs = [readback_path, asset_path]
    for row in record['routes']:
        observed = datetime.fromisoformat(row['observed_utc'])
        assert observed.tzinfo and 0 <= (datetime.now(timezone.utc)-observed).total_seconds() <= 3600
        assert row['private_verified']
        tp, wp = Path(row['receipt']), Path(row['wheels_receipt'])
        assert sha(tp) == row['receipt_sha256'] and sha(wp) == row['wheels_receipt_sha256']
        transfer, wheels = json.loads(tp.read_text()), json.loads(wp.read_text())
        assert transfer['owner'] == row['owner'] and transfer['ref'] == row['ref'] and wheels['ref'] == row['wheel_ref']
        routes.append(eligible_route(spec, assets, transfer, wheels)); inputs.extend([tp, wp])
    return routes, [dict(ref=str(p), sha256=sha(p)) for p in dict.fromkeys(inputs)]
