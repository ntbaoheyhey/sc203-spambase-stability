"""Verify complete POST shard coverage and unchanged science using metadata."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from guards import ROOT, check_local
from account_pool_c4 import metadata
from kaggle_access import authenticate
from intake_v33_dft0_renderer import remote_small


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    check_local(ROOT)
    destination = Path('outputs/lanes/c4/provenance/post_all4_verified_v33.json')
    assert not destination.exists()
    fit = json.loads(Path('outputs/lanes/c4/inputs/v33/devfit_p001.json').read_text())
    expected = {row['pair_id']: row for row in fit['rows']}
    assert len(expected) == 28
    folders = ['c4-v33-post-p001-r1', *[f'c4-v33-post-p{i:03d}-r2' for i in (2, 3, 4)]]
    rows = []
    shards = []
    shared = None
    api = authenticate('hoangan269')
    for name in folders:
        folder = Path('outputs/lanes/c4/jobs')/name
        manifest = json.loads((folder/'manifest.json').read_text())
        proof_path = Path('outputs/lanes/c4/provenance')/(name+'_verified.json')
        proof = json.loads(proof_path.read_text())
        path = folder/'collected'/manifest['result_path']
        result = json.loads(path.read_text())
        assert manifest['status'] == 'COMPLETE' and manifest['private_verified']
        assert manifest['account'] == 'hoangan269' and proof['all_pass'] and proof['private_verified']
        assert proof['kernel_ref'] == manifest['kernel_ref']
        assert proof['version'] == manifest['version']
        assert proof['result_sha256'] == sha(path)
        assert proof['script_sha256'] == manifest['script_sha256'] == sha(folder/'run.py')
        observed = metadata(api, 'kernel', manifest['kernel_ref'])
        assert observed['private'] and observed['version'] == manifest['version']
        assert observed['source_sha256'] == manifest['script_sha256']
        assert remote_small(api, manifest['kernel_ref'], manifest['result_path'], sha(path)) == path.read_bytes()
        assert result['status'] == 'COMPLETE_C4_V33_POST' and result['all_pass']
        assert result['split'] == 'DEV_FIT' and result['configuration'] == 2
        assert result['metric_calls'] == result['clean_waveform_reads'] == 0
        assert result['used_gpus'] == 1 and result['precision']['dtype'] == 'float32'
        assert result['source_hashes'] == proof['source_hashes'] == manifest['source_hashes']
        scientific = {key: result[key] for key in ('source_hashes','apollo_config','weight_sha256','precision')}
        if shared is None:
            shared = scientific
        assert scientific == shared
        assert len(result['rows']) == 7 and len({r['source_id'] for r in result['rows']}) == 1
        for row in result['rows']:
            original = expected[row['pair_id']]
            assert row['source_id'] == original['source_id']
            assert row['input'] == original['inputs']['S']
            assert row['inference_frames'] == 1323000 and row['scoring_support'] == [0, 1320960]
            output = row['output']
            assert output['frames'] == 1320960 and output['scoring_support'] == [0, 1320960]
            assert output['subtype'] == 'FLOAT' and output['channels'] == 2 and output['sample_rate'] == 44100
            assert len(output['sha256']) == len(output['pcm_float32_sha256']) == 64
            rows.append(dict(pair_id=row['pair_id'], source_id=row['source_id'], output=output))
        shards.append(dict(kernel_ref=manifest['kernel_ref'], version=manifest['version'],
            source_sha256=manifest['script_sha256'], result_sha256=sha(path),
            source_ids=sorted({r['source_id'] for r in result['rows']}), wall_s=result['wall_s']))
    assert [r['pair_id'] for r in rows] == [r['pair_id'] for r in fit['rows']]
    assert len(rows) == len({r['pair_id'] for r in rows}) == 28
    proof = dict(utc=datetime.now(timezone.utc).isoformat(), all_pass=True,
        n_pairs=28, n_sources=4, n_outputs=28, shards=shards,
        source_ids=list(dict.fromkeys(row['source_id'] for row in rows)),
        common_science=shared, exact_predeclared_coverage=True, rows=rows,
        full_frames=1323000, score_support=[0,1320960], local_audio_reads=0,
        numerical_aggregation_performed=False, gate_eligible=False,
        scope='POST configuration 2 rendered on all four released sources; C3 scores remain separate')
    destination.write_text(json.dumps(proof, indent=2)+'\n')
    print(json.dumps({k:proof[k] for k in ('all_pass','n_pairs','n_sources','n_outputs','source_ids')}))


if __name__ == '__main__':
    main()
