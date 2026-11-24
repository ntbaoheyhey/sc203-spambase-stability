"""Intake C3 reference full endpoints; preserve missing vocal/FAD and avoid recomputation."""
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

PIN = '7ceeee11df694a0f063aae94d6a9c64e5d22cd66'
FOLDER = 'outputs/lanes/c3/jobs/c3-v33-reference28-full-r3/'
RESULT_SHA = 'eb5a058571c903109227de027f3d902540fe09bb4478292dabfe4908881ca628'


@lru_cache(maxsize=None)
def read(name):
    return subprocess.check_output(['git', 'show', PIN+':'+name])


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    check_local(ROOT)
    dest = Path('outputs/lanes/c4/scores/v33_reference_full_p001')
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
    assert result['status'] == 'COMPLETE' and result['profile'] == 'full' and not result['failures']
    assert result['n_score_rows'] == result['n_score_rows_requested'] == len(result['rows']) == 84
    assert result['n_sources'] == 4 and result['n_pairs_requested'] == 28 and not result['gate_eligible']
    request_path = Path('outputs/lanes/c3/requests/reference28-full-r3.json')
    request_raw = read(str(request_path))
    request = json.loads(request_raw)
    assert sha(request_raw) == result['request_sha256']
    items = {r['row_id']:r for r in request['items']}
    assert len(items) == 28
    serialized_rows = ''.join(json.dumps(row,allow_nan=False)+'\n' for row in result['rows'])
    assert sha(serialized_rows.encode()) == result['rows_sha256']
    keys = ['api_version','profile','source_id','row_id','split','types','groups','vocal_label',
            'sample_rate','score_support','alignment','gain_fit','mel_ssim','kl','kl_x1000',
            'mmsnr','lsd','attributes','hidden_clipping','secondary_clip','audiobox','visqol',
            'clap_recipe','vocal','gate_eligible','coverage_status','arm',
            'scorer_binding','request_sha256']
    pairs = set(); arms = set(); sources = set(); bindings = []
    for row in result['rows']:
        item = items[row['row_id']]
        assert row['audio_pins'] == item['arms'] and row['reference_record'] == item['reference_record']
        for key in ['source_id','types','groups','vocal_label','split']:
            assert row[key] == item[key]
        assert row['split'] == 'DEV_FIT' and row['profile'] == 'full' and not row['gate_eligible']
        assert row['request_sha256'] == result['request_sha256']
        assert row['score_support'] == [0,1320960] and row['sample_rate'] == 44100
        assert row['alignment'] == 'raw' and row['gain_fit'] is False
        assert set(row['audiobox']) == {'PQ','CE','CU','PC'} and row['visqol'] is not None and row['clap_embedding'] is not None
        assert row['coverage_status'] == 'FULL_INCOMPLETE' and row['vocal']['status'] == 'MISSING_PINNED_SEPARATOR'
        for name, digest in row['source_hashes'].items():
            assert manifest['source_hashes'][name] == digest == sha(read(name))
        pair = (row['row_id'], row['arm']); assert pair not in pairs; pairs.add(pair)
        arms.add(row['arm']); sources.add(row['source_id'])
        bindings.append(dict(row_id=row['row_id'],arm=row['arm'],
            row_sha256=sha(json.dumps(row,sort_keys=True,separators=(',',':'),allow_nan=False).encode())))
    expected_arms = {'S','X','Cv_FLOAT'}
    assert arms == expected_arms and sources == {'1184762','1290444','1492585','1683638'}
    assert len({row for row,arm in pairs}) == 28
    assert all(sum(row['row_id']==pair_id for row in result['rows']) == 3 for pair_id,_ in pairs)
    dest.mkdir(parents=True)
    reduced = '\n'.join(json.dumps({k:r[k] for k in keys},ensure_ascii=False,allow_nan=False)
                        for r in result['rows'])+'\n'
    (dest/'rows.jsonl').write_text(reduced)
    proof = dict(utc=datetime.now(timezone.utc).isoformat(),c3_commit=PIN,private_source=source,
        result_path=FOLDER+'collected/'+manifest['result_path'],result_sha256=RESULT_SHA,
        result_bytes=len(raw),request_path=str(request_path),request_sha256=result['request_sha256'],
        rows_sha256=result['rows_sha256'],source_hashes=manifest['source_hashes'],
        portable_rows_sha256=sha(reduced.encode()),row_bindings=bindings,
        n_sources=4,n_pairs=28,n_score_rows=84,arms=sorted(arms),source_ids=sorted(sources),
        available=['Mel-SSIM','Multi-Mel-SNR','LSD','KL','per-type attribute proxies','Audiobox PQ/CE/CU/PC','ViSQOL'],
        unavailable=['joined vocal metrics','whole-cohort FAD-CLAP'],
        embedding_values_retained_locally=False,coverage_status='FULL_INCOMPLETE',
        numerical_aggregation_performed=False,local_audio_reads=0,gate_eligible=False,
        all_rows_bound_to_exact_request_items=True,
        scope='C3 full reference endpoints copied without aggregation; separate vocal not joined; no FAD or Pareto conclusion')
    (dest/'intake.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:proof[k] for k in ['c3_commit','result_sha256','n_sources','n_pairs','n_score_rows']}))


if __name__ == '__main__':
    main()
