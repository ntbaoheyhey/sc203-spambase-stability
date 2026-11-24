"""Prepare a single H4 TRAIN16 package from existing pinned K inputs."""
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v25','scripts/v30']
from prepare_t0 import unpack
from prepare_ear_pair import verified
from package_h4 import package, sha


def main():
    cp = Path('outputs/v30/cohorts/h4_train16.json'); cohort = json.loads(cp.read_text())
    sp, sm, stage = verified('v26-k1plus-stage-pilot-r1','fresh-stage/result.json')
    bp, bm, baseline = verified('v26-k1plus-inference-pilot-r1','k1plus-inference/result.json')
    rp, rm, runtime = verified('k0-stage-aajayagh-r1','k0-stage/result.json')
    assert [r['source_id'] for r in stage['rows']] == baseline['source_ids'] == cohort['source_ids']
    assert stage['cohort_sha256'] == baseline['cohort_sha256'] == cohort['parent_sha256']
    template_path = Path('outputs/v25/jobs/v26-k1plus-inference-pilot-r1/run.py')
    template = unpack(template_path); files = template['files'].copy(); del files['k1plus_inference_worker.py']
    paths = [Path('scripts/v30')/n for n in ['h4_inference_worker.py','h4_inference_entry.py']]
    files.update({p.name:p.read_text() for p in paths})
    spec = dict(source_ids=cohort['source_ids'],parent_cohort_sha256=cohort['parent_sha256'],
        stage_sha256=sha(sp),baseline_sha256=sha(bp),runtime_sha256=sha(rp),wheels=template['spec']['wheels'])
    package('v30-h4-infer-r2','inference','sonicmaster',files,spec,
        [cp,sp,bp,rp,template_path,*paths,Path('scripts/v30/prepare_h4_inference.py')],
        [sm['kernel_ref'],bm['kernel_ref'],rm['kernel_ref']],
        'h4-inference','h4_inference_entry',gpu=True)


if __name__ == '__main__': main()
