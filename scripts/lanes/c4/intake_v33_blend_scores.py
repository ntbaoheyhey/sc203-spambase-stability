"""Read C3's immutable fast baseline scores and retain portable metadata only."""
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess

from guards import ROOT, check_local
from account_pool_c4 import metadata
from kaggle_access import authenticate
from intake_v33_dft0_renderer import remote_small

PIN = '10ec3eafa325fbe298697853ed1d8f2a55cf1dad'
FOLDER = 'outputs/lanes/c3/jobs/c3-v33-blend-m1-fast-r1/'
RESULT_SHA = '17385e3efe62466c27a9ee781b84ee2a7d95fb0e005d2afd809e8b60dda0b7e5'


@lru_cache(maxsize=None)
def read(name):
    return subprocess.check_output(['git', 'show', PIN+':'+name])


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    check_local(ROOT)
    dest = Path('outputs/lanes/c4/scores/v33_blend_m1_fast_p001')
    assert not dest.exists(), 'Preserve prior score intake'
    manifest = json.loads(read(FOLDER+'manifest.json'))
    raw = read(FOLDER+'collected/'+manifest['result_path'])
    assert sha(raw) == RESULT_SHA and len(raw) < 5_000_000
    assert manifest['status'] == 'COMPLETE' and manifest['version'] == 1
    api = authenticate('vanthinhh')
    source = metadata(api, 'kernel', manifest['kernel_ref'])
    assert source['private'] and source['version'] == 1
    assert source['source_sha256'] == manifest['script_sha256']
    assert remote_small(api, source['ref'], manifest['result_path'], RESULT_SHA) == raw
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and result['profile'] == 'fast' and not result['failures']
    assert result['n_score_rows'] == result['n_score_rows_requested'] == len(result['rows']) == 336
    assert result['n_sources'] == 4 and result['n_pairs_requested'] == 28 and not result['gate_eligible']
    request_path = Path('outputs/lanes/c4/scoring_requests/v33_blend_m1_p001_fast.json')
    if not request_path.exists():
        candidates = list(Path('outputs/lanes/c4').rglob('v33_blend_m1_p001_fast.json'))
        assert len(candidates) == 1
        request_path = candidates[0]
    request = json.loads(request_path.read_text())
    assert sha(request_path.read_bytes()) == result['request_sha256']
    items = {r['row_id']:r for r in request['items']}
    assert len(items) == 28
    serialized_rows = ''.join(json.dumps(row,allow_nan=False)+'\n' for row in result['rows'])
    assert sha(serialized_rows.encode()) == result['rows_sha256']
    keys = ['api_version','profile','source_id','row_id','split','types','groups','vocal_label',
            'sample_rate','score_support','alignment','gain_fit','mel_ssim','kl','kl_x1000',
            'mmsnr','lsd','attributes','hidden_clipping','secondary_clip','audiobox','visqol',
            'clap_embedding','clap_recipe','vocal','gate_eligible','coverage_status','arm',
            'scorer_binding','request_sha256']
    pairs = set(); arms = set(); sources = set(); bindings = []
    for row in result['rows']:
        item = items[row['row_id']]
        assert row['audio_pins'] == item['arms'] and row['reference_record'] == item['reference_record']
        for key in ['source_id','types','groups','vocal_label','split']:
            assert row[key] == item[key]
        assert row['split'] == 'DEV_FIT' and row['profile'] == 'fast' and not row['gate_eligible']
        assert row['request_sha256'] == result['request_sha256']
        assert row['score_support'] == [0,1320960] and row['sample_rate'] == 44100
        assert row['alignment'] == 'raw' and row['gain_fit'] is False
        assert row['audiobox'] is None and row['visqol'] is None and row['clap_embedding'] is None
        assert row['vocal']['status'] == 'NOT_REQUESTED_FAST'
        for name, digest in row['source_hashes'].items():
            assert manifest['source_hashes'][name] == digest == sha(read(name))
        pair = (row['row_id'], row['arm']); assert pair not in pairs; pairs.add(pair)
        arms.add(row['arm']); sources.add(row['source_id'])
        bindings.append(dict(row_id=row['row_id'],arm=row['arm'],
            row_sha256=sha(json.dumps(row,sort_keys=True,separators=(',',':'),allow_nan=False).encode())))
    expected_arms = {'S','X','M1'} | {f'BLEND_{i:02}' for i in range(1,10)}
    assert arms == expected_arms and len(sources) == 4
    assert len({row for row,arm in pairs}) == 28
    assert all(sum(row['row_id']==pair_id for row in result['rows']) == 12 for pair_id,_ in pairs)
    dest.mkdir(parents=True)
    reduced = '\n'.join(json.dumps({k:r[k] for k in keys},ensure_ascii=False,allow_nan=False)
                        for r in result['rows'])+'\n'
    (dest/'rows.jsonl').write_text(reduced)
    proof = dict(utc=datetime.now(timezone.utc).isoformat(),c3_commit=PIN,private_source=source,
        result_path=FOLDER+'collected/'+manifest['result_path'],result_sha256=RESULT_SHA,
        result_bytes=len(raw),request_path=str(request_path),request_sha256=result['request_sha256'],
        rows_sha256=result['rows_sha256'],source_hashes=manifest['source_hashes'],
        portable_rows_sha256=sha(reduced.encode()),row_bindings=bindings,
        n_sources=4,n_pairs=28,n_score_rows=336,arms=sorted(arms),source_ids=sorted(sources),
        available=['Mel-SSIM','Multi-Mel-SNR','LSD','KL','per-type attribute proxies'],
        unavailable=['Audiobox PQ','ViSQOL','vocal metrics','FAD-CLAP'],
        numerical_aggregation_performed=False,local_audio_reads=0,gate_eligible=False,
        all_rows_bound_to_exact_request_items=True,
        scope='C3 fast scores copied without numerical recomputation; no full Pareto or gate conclusion')
    (dest/'intake.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:proof[k] for k in ['c3_commit','result_sha256','n_sources','n_pairs','n_score_rows']}))


if __name__ == '__main__':
    main()
