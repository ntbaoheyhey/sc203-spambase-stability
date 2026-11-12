"""Prepare a report scaffold from committed protocol metadata, not scores."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/f0-report-preparation-v1'
assert not dest.exists()
report = Path('docs/v23/F0_RESULTS.md')
assert not report.exists()
progress('PRE-STEP v23/F0 reporting preparation: authority=sections 2,5d,5e,7/W.6; duplicate check=no F0_RESULTS report or sealed gate, existing final checkpoints and original 38 scorers retained; account=none/GPU=0. Copy committed protocol metadata only; no partial score aggregation, scientific analysis or local audio.')
pins = {}
configs = {}
for arm in ('fgd', 'dft'):
    folder = base / 'v20b' / (arm + '-f0-cpu-r1-v22') / 'collected-summary' / (arm + '-f0')
    for name in ('config.json', 'result.json'):
        path = folder / name
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
        pins[str(path)] = sha(path)
    configs[arm] = read(folder / 'config.json')
    value = read(folder / 'result.json')
    assert value['status'] == 'TRAINED_PENDING_F0_DEV_GATE'
    assert value['steps'] == 77 and value['fixed_steps_complete'] and value['t4_count'] == 0
    assert value['metric_calls'] == 0 and value['training_target'] == 'C'
assert configs['fgd']['training'] == configs['dft']['training']
assert configs['fgd']['matched_plans'] == configs['dft']['matched_plans']
plan = configs['fgd']['matched_plans']
assert sha(plan['path']) == plan['sha256']
pins[plan['path']] = plan['sha256']
dest.mkdir(parents=True)
report.write_text('''# F0 matched CPU pilot: result pending

Prepared before the full-support F0 gates. Neither pass nor fail is inferred from partial score collections. The final report will copy the original Kaggle gate JSON after its complete-support seal audit; it will not recompute metrics or bootstrap on the Mac.

## Fixed experiment and scope

Both arms completed the final step 77 on CPU under the same committed matched plan. Each uses seed 20261111, batch size 4, 64-frame latent windows, float32, learning rate 0.0001, the same frozen base decoder, and C as target. Both have 182,099 trainable parameters. FGD adds its degraded-input conditioning and prompt gate; DFT has no independent X input. This is a fixed small-adapter feasibility experiment, not a full-decoder AudioGAR reproduction or a convergence study.

Evidence: `outputs/v16_20261108T162135Z/v22/cpu-f0-launch-binding-v1/matched-plans.json` and the original `fgd-f0-cpu-r1-v22` / `dft-f0-cpu-r1-v22` collected-summary config/result receipts. Exact hashes are in the preparation receipt below. The failed CUDA attempts are retained separately and do not supply evaluated weights.

Full gate support is 64 official-train fgd-dev sources, seven variants each, owned by 19 original score partitions per arm. Statistics use the locked whole-source bootstrap (10,000 draws, seed 20261111), equal variant means within source, then equal sources. Original Cv seals are reused. No test or validation sample contributes.

## Locked results to fill after original gate collection

| Arm | Delta Mel-SSIM vs Cv [95% CI] | Delta ViSQOL vs Cv [95% CI] | F0.1 | F0.2 | F1 allowed |
|---|---|---|---|---|---|
| FGD | Pending full-support gate | Pending | Pending | Pending | No gate result yet |
| DFT | Pending full-support gate | Pending | Pending | Not applicable: no X | No gate result yet |

F0.1 requires Mel-SSIM gain >=0.05, lower confidence bound >0, and nonnegative ViSQOL delta. FGD also requires X=C Mel-SSIM >=0.90, matched-RMS-noise delta vs Cv >=-0.01, and bit-exact w=0. All thresholds remain unchanged.

## Interpretation fixed before reading the verdict

- A failed pilot blocks that arm's dependent F1 branch. It is evidence about this configuration and training schedule; it does not establish that every decoder adaptation or longer independently authorized schedule fails.
- No gate outcome licenses tuning on fgd-dev, replacing the final checkpoint, relaxing thresholds, or repeating an already sealed request. A new scientific experiment needs its own existing authorization and protocol.
- A DFT pass alone permits its F1 control branch under section 2; it does not switch the main method. V.6 still requires all paired, Pareto, seed, type-robustness and rubric evidence.
- F0 uses perturbed clean latents. Its outcome does not establish restoration quality on real predicted latents, G-F1, human preference, or performance beyond the X/S blend frontier.
- The exact sampler replay passed without a bounds violation. CUDA root cause remains unknown; a passing replay is not a hardware diagnosis. The evaluated CPU pair has matched device type and step count.

## Remaining evidence

Collect each original score partition once, audit its seals on Kaggle, and run each unchanged full-support gate once on sirvesta128 after incoming private-input verification. Preserve ongoing jobs and the existing blend chain. F1/G-F1 and F2 remain unopened until their prerequisites pass. Independent reporting and comparisons continue under section 5e if an arm fails.
''')
receipt = dict(utc=utc(), status='PREPARED_F0_REPORT_WITHOUT_PARTIAL_RESULTS', documents=documents,
               pins=pins, report=dict(path=str(report), sha256=sha(report)), metric_calls=0,
               statistical_calls=0, new_jobs=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/F0 reporting scope fixed before full gates; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare fixed F0 report interpretation before verdicts',
           'Finish original incoming gate permissions and scorer collections; after 19 complete partitions per arm, bind/verify/submit its unchanged CPU gate on sirvesta128 once. Preserve blend source 06 and all original jobs. F1/F2 remain gated.',
           [dest, report])
print(json.dumps(dict(status=receipt['status'], receipt=str(dest / 'receipt.json'))))
