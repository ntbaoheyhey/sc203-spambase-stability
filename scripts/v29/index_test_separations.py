"""Seal exact verified inference jobs after all three fixed models complete."""
import argparse
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v29', 'scripts/v25']
from package_localisation import sha
from prepare_ear_pair import verified


def main():
    p = argparse.ArgumentParser(); p.add_argument('--htdemucs', required=True)
    p.add_argument('--scnet-small', required=True); p.add_argument('--melband-kj', required=True)
    args = p.parse_args(); target = Path('outputs/v29/provenance/test_inference_index.json')
    assert not target.exists(), 'Do not change the sealed exact-ref index'
    cp = Path('outputs/v29/cohorts/test60.json')
    sp = Path('outputs/v29/provenance/train_selection_residual_v29b.json')
    cohort = json.loads(cp.read_text()); selection = json.loads(sp.read_text())
    jobs = dict(htdemucs=args.htdemucs, scnet_small=args.scnet_small, melband_kj=args.melband_kj)
    pins = {}
    for model in selection['selected_models']:
        job = jobs[model]; rp, manifest, result = verified(job, 'v29-test-separation/result.json')
        proof = Path('outputs/v29/provenance') / (job + '_verified.json')
        assert json.loads(proof.read_text())['result_sha256'] == sha(rp)
        assert result['separator'] == model and result['source_ids'] == cohort['source_ids']
        assert result['residual_mode'] and result['selection_sha256'] == sha(sp)
        assert manifest['account'] == 'aajayagh'
        pins[model] = dict(result_path=str(rp), sha256=sha(rp), kernel_ref=manifest['kernel_ref'])
    target.write_text(json.dumps(dict(status='SEALED_VERIFIED_TEST60_INFERENCE', jobs=jobs, pins=pins,
        cohort_sha256=sha(cp), selection_sha256=sha(sp), source_ids=cohort['source_ids']), indent=2)+'\n')
    print(str(target))


if __name__ == '__main__':
    main()
