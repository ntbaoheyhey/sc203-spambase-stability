"""Inspect D3 waveform receipts, author invocation and fixed recipe; no audio IO."""
import argparse
import json
from pathlib import Path

from verify_job import verify
from package_c4 import unpack
from kaggle_access import authenticate
from intake_v33_dft0_renderer import remote_small


def main():
    parser=argparse.ArgumentParser();parser.add_argument('folder',type=Path)
    parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    assert args.output.parent==Path('outputs/lanes/c4/provenance') and not args.output.exists()
    proof=verify(args.folder);manifest=json.loads((args.folder/'manifest.json').read_text())
    assert manifest['authority']['phase']=='v33-dev-fit' and manifest['authority']['arm']=='D3'
    path=Path(proof['result_path']);result=json.loads(path.read_text())
    assert remote_small(authenticate(manifest['account']),manifest['kernel_ref'],manifest['result_path'],proof['result_sha256'])==path.read_bytes()
    payload=unpack(args.folder/'run.py');fit=payload['spec']['input_manifest']
    assert result['all_pass'] and result['split']=='DEV_FIT'
    assert result['variants']==['SEP_SM','SEP_SM_V'] and result['metric_calls']==result['clean_waveform_reads']==0
    assert result['separator_settings']==dict(shifts=1,split=True,overlap=0.25,segment='author_default',seed=0)
    assert result['separator_precision']==dict(dtype='float32',matmul_allow_tf32=False,cudnn_allow_tf32=True)
    assert len(result['rows'])==len(fit['rows'])==7
    for row,original in zip(result['rows'],fit['rows']):
        assert row['pair_id']==original['pair_id'] and row['source_id']==original['source_id']
        assert row['seed']==0 and row['prompt']==original['prompt']
        assert row['inference_frames']==1323000 and row['scoring_support']==[0,1320960]
        assert set(row['outputs'])=={'SEP_SM','SEP_SM_V'}
        for name in ['X','S']:
            observed=row['inputs'][name];expected=original['inputs'][name]
            assert observed['sha256']==expected['sha256']
            assert observed['pcm_float32_sha256']==expected['pcm_float32_sha256']
            assert observed['frames']==1323000 and observed['subtype']=='PCM_16'
        for observed in row['outputs'].values():
            assert observed['frames']==1320960 and observed['scoring_support']==[0,1320960]
            assert observed['subtype']=='FLOAT' and observed['channels']==2 and observed['sample_rate']==44100
        assert set(row['sm5'])=={'vocal','accompaniment'}
        for invocation in row['sm5'].values():
            binding=invocation['binding'];precision=invocation['precision']
            assert binding['source_file_unchanged'] and binding['executed_ast_unchanged'] and binding['overrides']=={}
            assert invocation['status']=='COMPLETE' and invocation['output_subtype']=='PCM_16'
            assert precision['dtype']=='float32' and not precision['autocast']
            assert precision['matmul_allow_tf32'] and precision['cudnn_allow_tf32']
    proof.update(n_pairs=7,n_sources=1,n_outputs=14,
        source_ids=list(dict.fromkeys(r['source_id'] for r in result['rows'])),variants=result['variants'],
        wall_s=result['wall_s'],separator_settings=result['separator_settings'],
        separator_precision=result['separator_precision'],sm5_author_ast_preserved=True,
        full_frames=1323000,score_support=[0,1320960],gpu_hours=None,
        gpu_hours_note='Worker uses one GPU; attributable allocation/runtime unknown',
        verdict='C3_SCORING_REQUIRED; one shard is not the complete vocal panel')
    args.output.write_text(json.dumps(proof,indent=2)+'\n')
    print(json.dumps({k:proof[k] for k in ['result_sha256','n_pairs','n_outputs','source_ids','wall_s']}))


if __name__=='__main__':
    main()
