"""Intake immutable C3 IAD/DFT0 fast scores on the original baseline cohort."""
import argparse
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess

from guards import ROOT, check_local
from account_pool_c4 import metadata
from kaggle_access import authenticate
from intake_v33_dft0_renderer import remote_small

SCORER = 'aa1b21ce3106d75e6d771af9cf671dc9d2008ecc'
CONFIG = {
    'IAD': dict(job='c3-v33-iad-e2-fast-r1', request='iad_e2_p001_fast_v33.json',
        request_sha256='d13065e7cc3356013d125bb925efacff0d113afef56655276f7efff33277b050',
        result_sha256='89d3512110dc2abb2f3932ffb0695a87d0b78a5c6575900faa32e9f4df4f8bb2',
        arms=['C_ORACLE_ROUNDTRIP', 'IAD_ORACLE_w0250', 'IAD_ORACLE_w0500',
              'IAD_ORACLE_w0750', 'IAD_ORACLE_w1000']),
    'DFT0': dict(job='c3-v33-dft0-e2-fast-r1', request='v33_dft0_render_e2_p001_fast.json',
        request_sha256='e67da5107de8ec8718a139f8cdf48c69de5f7660928b17ab3163017a23e17c0e',
        result_sha256='713a97170b03a44a44e6bb126b3b9ed6d6e5ee25d6ebd27d39db5e5d4e6e3a67',
        arms=['DFT0_ORACLE']),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, name):
    return subprocess.check_output(['git', 'show', pin+':'+name], cwd=ROOT)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--c3-commit', required=True)
    parser.add_argument('--arm', choices=CONFIG, required=True)
    args = parser.parse_args()
    check_local(ROOT)
    pin = args.c3_commit
    assert re.fullmatch(r'[0-9a-f]{40}', pin)
    remote = subprocess.check_output(['git', 'ls-remote', 'origin',
        'refs/heads/lane/c3-verify'], text=True).split()[0]
    subprocess.run(['git', 'merge-base', '--is-ancestor', pin, remote], check=True)
    cfg = CONFIG[args.arm]
    dest = Path('outputs/lanes/c4/scores')/('v33_'+args.arm.lower()+'_e2_fast_p001')
    assert not dest.exists(), 'Preserve the prior intake'
    folder = 'outputs/lanes/c3/jobs/'+cfg['job']+'/'
    manifest = json.loads(read(pin, folder+'manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['version'] == 1 and manifest['private_verified']
    assert manifest['account'] == 'vanthinhh'
    assert sha(read(manifest['submission_commit'], folder+'run.py')) == manifest['script_sha256']
    path = folder+'collected/'+manifest['result_path']
    output = next(o for o in manifest['outputs'] if o['path'] == path)
    raw = read(pin, path)
    assert sha(raw) == output['sha256'] == cfg['result_sha256']
    assert len(raw) == output['bytes'] < 5_000_000
    request_path = 'outputs/lanes/c3/requests/'+cfg['request']
    request_raw = read(pin, request_path)
    assert sha(request_raw) == cfg['request_sha256']
    request = json.loads(request_raw)
    assert request['candidate_arms'] == cfg['arms'] and request['profile'] == 'fast'
    assert request['requested_harness_commit'] == SCORER
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and result['profile'] == 'fast' and not result['failures']
    assert result['n_score_rows'] == result['n_score_rows_requested'] == len(result['rows']) == 28*len(cfg['arms'])
    assert result['n_sources'] == 4 and result['n_pairs_requested'] == 28 and not result['gate_eligible']
    assert result['request_sha256'] == cfg['request_sha256']
    assert sha(''.join(json.dumps(r, allow_nan=False)+'\n' for r in result['rows']).encode()) == result['rows_sha256']
    baseline = json.loads(Path('outputs/lanes/c4/scores/v33_blend_m1_fast_p001/intake.json').read_text())
    baseline_request = json.loads(Path(baseline['request_path']).read_text())
    assert sha(Path(baseline['request_path']).read_bytes()) == baseline['request_sha256']
    items = {r['row_id']: r for r in request['items']}
    assert list(items) == [r['row_id'] for r in baseline_request['items']]
    for item, base in zip(request['items'], baseline_request['items']):
        for field in ['source_id', 'row_id', 'types', 'groups', 'vocal_label', 'split', 'reference_record']:
            assert item[field] == base[field]
        # Staging and latent mounts contain the same C/X bytes at different paths.
        for role in ['C', 'X']:
            for field in ['sha256', 'pcm_float32_sha256']:
                assert item['arms'][role][field] == base['arms'][role][field]
    pairs = set()
    bindings = []
    for row in result['rows']:
        item = items[row['row_id']]
        assert row['audio_pins'] == item['arms'] and row['reference_record'] == item['reference_record']
        for field in ['source_id', 'row_id', 'types', 'groups', 'vocal_label', 'split']:
            assert row[field] == item[field]
        assert row['split'] == 'DEV_FIT' and row['profile'] == 'fast' and not row['gate_eligible']
        assert row['request_sha256'] == result['request_sha256']
        assert row['split_lock_sha256'] == result['split_lock_sha256'] == request['split_lock_sha256']
        assert row['score_support'] == [0, 1320960] and row['sample_rate'] == 44100
        assert row['alignment'] == 'raw' and row['gain_fit'] is False
        assert row['audiobox'] is None and row['visqol'] is None and row['clap_embedding'] is None
        assert row['vocal']['status'] == 'NOT_REQUESTED_FAST'
        for name, digest in row['source_hashes'].items():
            assert manifest['source_hashes'][name] == digest == sha(read(manifest['submission_commit'], name))
        scorer_path = 'src/lanes/c3/eval/scorer_v33.py'
        assert row['source_hashes'][scorer_path] == sha(read(SCORER, scorer_path))
        pair = (row['row_id'], row['arm'])
        assert pair not in pairs
        pairs.add(pair)
        bindings.append(dict(row_id=row['row_id'], arm=row['arm'],
            row_sha256=sha(json.dumps(row, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())))
    assert pairs == {(r, arm) for r in items for arm in cfg['arms']}
    api = authenticate(manifest['account'])
    source = metadata(api, 'kernel', manifest['kernel_ref'])
    assert source['private'] and source['version'] == 1 and source['source_sha256'] == manifest['script_sha256']
    assert remote_small(api, source['ref'], manifest['result_path'], output['sha256']) == raw
    portable = ''.join(json.dumps({k: v for k, v in r.items()
        if k not in {'audio_pins', 'reference_record', 'source_hashes'}},
        ensure_ascii=False, allow_nan=False)+'\n' for r in result['rows'])
    dest.mkdir(parents=True)
    (dest/'rows.jsonl').write_text(portable)
    proof = dict(utc=datetime.now(timezone.utc).isoformat(), c3_commit=pin,
        private_source=source, result_path=path, result_sha256=output['sha256'],
        result_bytes=len(raw), rows_sha256=result['rows_sha256'],
        request_path=request_path, request_sha256=cfg['request_sha256'],
        source_hashes=manifest['source_hashes'], row_bindings=bindings,
        portable_rows_sha256=sha(portable.encode()), n_sources=4, n_pairs=28,
        n_score_rows=len(result['rows']), arms=cfg['arms'],
        source_ids=list(dict.fromkeys(r['source_id'] for r in request['items'])),
        numerical_scorer_commit=SCORER, same_cohort_and_reference_bindings_as_baseline=True,
        baseline_input_location_scope='C/X file and PCM hashes match; staging/latent mount paths differ',
        baseline_result_sha256=baseline['result_sha256'],
        available=['Mel-SSIM', 'Multi-Mel-SNR', 'LSD', 'KL', 'per-type attribute proxies'],
        unavailable=['Audiobox PQ', 'ViSQOL', 'vocal metrics', 'FAD-CLAP', 'source-bootstrap summary'],
        numerical_aggregation_performed=False, local_audio_reads=0, gate_eligible=False,
        scope='Raw fast scores copied from C3; no alpha/w selection, Pareto or efficacy conclusion')
    (dest/'intake.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({k: proof[k] for k in ['c3_commit', 'result_sha256', 'n_sources', 'n_pairs', 'n_score_rows']}))


if __name__ == '__main__':
    main()
