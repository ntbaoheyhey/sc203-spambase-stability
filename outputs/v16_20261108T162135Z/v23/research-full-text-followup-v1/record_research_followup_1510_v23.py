"""Record newly read primary literature; no scientific execution."""
import json
from pathlib import Path
import shutil
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/research-full-text-followup-v1'
assert not dest.exists()
research = Path('docs/v23/RESEARCH_v23.md')
outline = Path('docs/v21/PAPER_OUTLINE.md')
marker = 'Full-text follow-up: LOUDAR and NPU-ASLP'
assert marker not in research.read_text()
progress('PRE-STEP v23/remaining full-text research closeout: authority=V.5/5d/W.3/W.6; duplicate check=two prior abstract-only entries and absent follow-up; account=none/GPU=0. Main text, methods, results and limitations opened through primary arXiv HTML; documentation only, no metric, pilot or direction switch.')
before = {str(p): sha(p) for p in (research, outline)}
review = '''

## Full-text follow-up: LOUDAR and NPU-ASLP

Accessed and read 2026-11-12 UTC. This upgrades the two historical abstract-only entries above; it does not replace their original access record. Verified means stated in the paper, not reproduced by SC203.

- [LOUDAR, 2608.01972v1](https://arxiv.org/html/2608.01972v1), **verified (full text)**: freezes Music2Latent and alternates clean-latent inference with fitting a small distortion operator; it does not adapt the codec decoder. Its 300 reverse steps each include ten operator updates, so it is not a measured cheap substitute for this pilot. The paper reports objective/listening disagreement and discusses codec reconstruction limits, prior mismatch and noise sensitivity. It therefore narrows any broad bottleneck/metric-disagreement novelty claim. It does not report our registered SonicMaster component-share analysis. Its different codec, unconditional prior, domains and data prevent direct transfer of quality or T4 cost. No pilot is proposed without pinned SonicMaster-only feasibility and unchanged gates.
- [NPU-ASLP, 2610.15464v1](https://arxiv.org/html/2610.15464v1), **verified (full text)**: trains a TF-MoE system from scratch with band-energy features and direct complex-spectrum output for 16-kHz mono recordings. It is not frozen-codec decoder adaptation. The output-head ablation trades ViSQOL/spectral gains against FAD; the combined loss ablation changes multiple terms and cannot isolate their individual effects. Its alignment concerns are relevant evaluation context, but do not establish timing error in SC203. Different data, tasks and training prohibit importing its scores or cost into our gate evidence. Retain matched losses and the full Pareto report.

Inference for SC203: these texts strengthen the existing controls and scoped related-work discussion. They supply no paired FGD/DFT superiority, no V.6 pass and no permission to alter the frozen recipe. FGD remains the gated main arm, with DFT mandatory.
'''
with research.open('a') as stream:
    stream.write(review)
with outline.open('a') as stream:
    stream.write('\n\n## 2026-11-12 primary-literature update\n\n'
        'The full-text follow-up in `docs/v23/RESEARCH_v23.md` adds LOUDAR as prior work on '
        'codec-limited restoration and objective/listening disagreement, and NPU-ASLP as a '
        'distinct spectral restoration comparison. Neither is an identical FGD method. '
        'Keep the component-share claim specific to the registered SonicMaster intervention '
        'and preserve the matched decoder, copying and listening controls. No new experiment or switch follows.\n')
dest.mkdir(parents=True)
record = dict(utc=utc(), status='RECORDED_PRIMARY_FULL_TEXT_FOLLOWUP', documents=documents,
    sources=[dict(url='https://arxiv.org/html/2608.01972v1', evidence='verified_full_text',
                  read_sections='Abstract; introduction; methods 2.1-2.5; experiments 3.1-3.5; conclusions/limitations; ethics; reference context'),
             dict(url='https://arxiv.org/html/2610.15464v1', evidence='verified_full_text',
                  read_sections='Abstract; introduction; method 2.1-2.2; experiments 3.1-3.4; conclusion; reference context')],
    previous_hashes=before, resulting_hashes={str(p):sha(p) for p in (research,outline)},
    source_access='Primary arXiv HTML opened in connected web tool on 2026-11-12 UTC; no local paper download',
    metric_calls=0, statistical_calls=0, new_jobs=0, local_tests=0, gpu_hours=0,
    direction_switch=False)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
progress('RESULT v23/LOUDAR and NPU-ASLP full-text follow-up recorded; evidence='+str(dest/'receipt.json'))
checkpoint('v23 extend primary-source review for restoration controls',
    'Collect terminal original Pareto scores and seal exports; remaining owners are already submitted. Preserve original F0 gates and prepare final reporting only on complete certified evidence.',
    [research, outline, dest])
print(json.dumps(dict(receipt=str(dest/'receipt.json'), status=record['status'])),flush=True)
