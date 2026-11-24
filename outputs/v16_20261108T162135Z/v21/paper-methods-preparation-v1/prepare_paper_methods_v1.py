"""Draft methods from committed protocols without reading incomplete outcomes."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base/'v21/paper-methods-preparation-v1'
doc = Path('docs/v21/PAPER_METHODS.md')
assert not dest.exists() and not doc.exists()
paths = [Path('docs/v20/CAUSAL_ABLATION.md'), Path('docs/v20/METRIC_VALIDITY.md'),
    Path('docs/v20/PREREG_M1.md'), Path('docs/v21/FGD_DESIGN.md'),
    Path('scripts/v20/analyze_ablation.py'), Path('src/sonic_panel/fgd.py'),
    base/'v20c/ablation-manifest.json', base/'v20c/r3-seed-metadata.json',
    base/'v21/fgd-data-v2/audit.json', base/'v21/fgd-lfs-v2/expected.json',
    base/'v21/fgd-f0-preparation-v2/spec.json',
    base/'v21/fgd-integration-runtime-closure-v1/receipt.json',
    base/'v21/fgd-evidence-stage-preparation-v1/receipt.json']
for path in paths:
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes(), path
spec = read(base/'v21/fgd-f0-preparation-v2/spec.json')
audit = read(base/'v21/fgd-data-v2/audit.json')
assert audit['status'] == 'PASS_METADATA_ONLY_NOT_AUDIO'
assert spec['status'] == 'PREPARED_GATED_NOT_SUBMITTED'
train, dev, select = [read(spec[role+'_manifest']['path']) for role in ['train','dev','select']]
assert [x['sources'] for x in [train,dev,select]] == [570,64,32]
assert all(len(x['rows']) == 7*x['sources'] for x in [train,dev,select])
progress('PRE-STEP 5e/paper methods draft: authority=AUTHORIZATION.md fix-3 research/report queue; duplicate check=absent methods artifact and committed protocol/preparation receipts, no incomplete outcome reads or analysis; account=none/GPU=0. Separate registered Phase R, executed software preparation and conditional unrun FGD.')
dest.mkdir()
body = '''# Paper methods draft — protocol, not an efficacy result

Prepared before the full Phase R analysis. This draft translates the locked protocol and implementation into methods prose. It adds no hypothesis, threshold, cohort or scientific claim. Completed software checks are distinguished from conditional experiments. Result sections remain blank until original complete-support receipts are audited.

## Dataset and separation of roles

All research audio comes from SonicMaster. The dataset revision is `REVISION`; the metadata audit covers 1,894 verified sidecars. Phase R uses 40 sources selected by metadata-only multilabel stratification from the previously frozen 48 official-train sources, retaining all seven degraded variants per source. Its eight score owners have disjoint source sets. The separate descriptive train codec table covers all 48 sources; the historical 200-source/1,400-variant official-test codec table is reported separately and cannot select or tune a method.

The prospective FGD cohorts contain TRAIN_SOURCES training, DEV_SOURCES development and SELECT_SOURCES selection sources, each with seven variants. Seed 20261111, all 19 degradation types and source exclusion are committed before retrieval. Development gates evaluate a fixed recipe; configuration choices belong to the selection cohort. No fresh-test score is authorized. The v1 cohort remains preserved but unused because its stored shards mix official splits. The v2 eligibility restriction requires every needed shard to contain only official-train rows, introducing a documented sampling restriction rather than an outcome-based change. Do not claim representativeness beyond that eligible population.

Expected stored-file paths, sizes and LFS SHA256 values are pinned at the dataset revision before transfer. Whole-shard bytes must match; decoded clips receive immutable first-seen identities checked on reuse. A metadata audit alone does not verify audio. No new test/validation audio or full-corpus Mac download is required.

## Registered intervention chain

Let C denote clean audio, X its degraded variant, E and D the frozen Oobleck encoder/decoder, V=D(E(X)), S the fixed SonicMaster restoration and Cv=D(E(C)). Original encoder input has 1,323,000 stereo frames at 44,100 Hz; evaluation uses the shared 1,320,960-frame prefix. SonicMaster generation is pinned to commit `ab32b2d456e461b6bbc188d666caf2eabefa2f31`, Euler 10, guidance 1, fp32 and encoder mode, except the declared side interventions.

| Row | Signal or intervention | Within-source observations |
|---|---|---|
| R0 | C on common support | 1 |
| R1 | Common-support C through the original PCM16 exporter | 1 |
| R2 | Cv, original stored CPU render | 1 |
| R3 | SonicMaster(C, empty prompt) | Registered seeds 0, 1, 2 |
| R4 | SonicMaster(C, each degraded variant's prompt) | 7 |
| R5 | X | 7 |
| R6 | V | 7 |
| R7 | S with the correct prompt | 7 |

The stored R3 latent-array and PCM16 hashes are identical across the three seed arguments for every source. The pinned implementation starts from the supplied mode latent; these are deterministic repetitions, not independent stochastic trials. Retain the registered rows and cluster inference by source. R7 latent-saving rerenders are checked against the existing S waveform, reusing matching sealed requests. The Euler-25 side contrast uses R3 seed 0 as its comparator, not the three-seed average.

Additional registered controls distinguish float export from clamped PCM16, latent distances from waveform quality, CPU M/S from CPU L/R, and GPU M/S from CPU M/S. Public pinned SAME-L, DAC and EnCodec outputs are descriptive codec reconstructions; they are not substituted into SonicMaster's latent interface. Reusing existing results does not imply compatibility between codecs.

## Metrics and uncertainty

All scientific comparisons retain the pinned Phase B metric runtime, original Mel-SSIM recipe and common frame support. Metrics include Mel-SSIM, KL times 1,000, PQ, LSD, multiresolution STFT, CLAP-based FAD and the applicable restoration attributes. Greater Mel-SSIM/PQ/ViSQOL and lower LSD/MR-STFT indicate improvement. FAD is an aggregate distribution comparison; per-clip observations are not invented for it.

ViSQOLAudio 3.3.3 uses mono channel means resampled with soxr_hq to 48 kHz, its pinned audio-mode model, and the average of three disjoint crops covering the common support. Its internal alignment differs from uncorrected Mel-SSIM. A separate registered Mel-SSIM supplement uses a single stereo-shared cross-correlation lag within plus/minus 2,048 samples and scores only the overlap, recording retained length. It does not replace the official uncorrected measure.

Fourteen controlled clean-source perturbations cover positive 1/5/20 ms delays, gains of plus/minus 1 and 3 dB, MP3/AAC at 128 kbps, low/high shelves at plus/minus 1 dB and deterministic 40 dB-SNR white noise. Clipping, export and resampling are recorded. Small perturbations are not presumed inaudible. Spearman coefficients across primary records, source/row means and row-pair contrasts are descriptive; repeated rows from a source do not constitute independent listeners. Constant or unavailable quantities remain explicitly undefined.

For Phase R, average registered variants/seeds within each source and row, then weight sources equally. Use 1,000 paired source-bootstrap resamples, seed 20261110, with percentile 95% intervals. H1-H4 use one-sided source-level t tests against zero and Holm correction; support requires the registered effect threshold, the directional confidence interval and Holm rejection, each reported separately.

| Hypothesis | Registered point-effect threshold |
|---|---|
| H1 | Mel-SSIM(R2)-Mel-SSIM(R5) <= -0.10 |
| H2 | Mel-SSIM(R3)-Mel-SSIM(R2) <= -0.02 |
| H3 | Equal-row mean lag-correction gain across R0-R7 >= 0.02 |
| H4 | Mel-SSIM(R4)-Mel-SSIM(R3) <= -0.02 |

With T=Mel-SSIM(R0)-Mel-SSIM(R3), report codec share (R0-R2)/T, generation share (R2-R3)/T and R3 lag-correction gain/T, bootstrapping ratios without clipping. Nonpositive bootstrap denominators make a share nonestimable. Before branch selection, a train R6-R5 drop differing by more than 0.05 from the preregistered historical -0.2318 pattern triggers measurement diagnosis, not tuning on test. An H1-H4 estimate within 0.01 of its threshold triggers the single registered train extension. Timing share above 0.5 takes priority; otherwise codec share at least 0.70 opens the codec branch, generation share at least 0.50 motivates only the registered alternative proposal, and unresolved cases remain gated. Complete support and all diagnosis/extension requirements precede any FGD launch.

Cv is a measured reconstruction point, not the supremum over all decoder inputs. A codec-attributed Mel-SSIM deficit alone does not establish audible damage. The report must compare full-support R0/R2 ViSQOL and sensitivity evidence before making perceptual claims; neither PQ agreement nor cross-metric correlation substitutes for listening validation.

## Conditional frozen-decoder method

FGD is preparatory until the registered codec branch opens. The frozen decoder receives a residual after each upsampling block:

`F_m = F_d + w * g(prompt) * A_m(X, F_d)`.

Each scale pools the original degraded stereo waveform to that decoder resolution, extracts waveform and decoder features and maps their concatenation through a zero-initialized output convolution. A fixed text-clause table maps prompts to degradation families; sigmoid family gates are combined by their minimum. Unknown prompts disable the residual, and ambiguous clauses retain all candidate families. Strength w=0 directly calls the original decoder, with bit-pattern equality checked rather than numerical tolerance. No clean metadata enters inference routing.

The architecture credits the already-reviewed StableSR/PGSR decoder-conditioning precedents; the claim map and exact opened links are in FGD_NOVELTY.md and RELATED_WORK.md. Generic decoder feature injection is not claimed as new. Frozen weights remain in the gradient graph so gradients reach the adapters. Zero initialization is a controlled starting point, not a guarantee that trained residuals will preserve restoration.

The prospective oracle experiment trains only toward C using E(C) plus Gaussian latent noise. Sigma is the square root of the equal-source mean squared coordinate error from verified stored R7-versus-E(C) train latents, checked against the audited distances. Gaussian energy matching does not reproduce structured generator error. The committed recipe uses AdamW, learning rate 0.0001, batch size 4, width 32, 64-latent-frame crops, and equally weighted MR-STFT, log-mel L1 and waveform L1 losses, with no adversarial term. Condition augmentation uses X/C/RMS-matched noise with probabilities 0.8/0.1/0.1 on training sources only. Exact values remain governed by the referenced immutable preparation spec; duration and actual device allocation are not yet bound.

F0 costs at most four allocated T4-hours including failed attempts, setup, checkpoints and other outstanding F0 reservations. All allocated devices count even if computation uses only one. Profiled session feasibility and current account quota must be bound before launch. The final training checkpoint, not a dev-selected checkpoint, feeds evaluation. Fixed baseline Cv scores are inherited from original owners rather than requested again. Each of the degraded, clean and matched-RMS-noise arms shares the same perturbed clean latent and unchanged prompt for a sample.

F0.1 requires mean Mel-SSIM improvement over Cv of at least 0.05, a strictly positive lower source-bootstrap 95% bound and nonnegative mean ViSQOL change on all 64 development sources. Its bootstrap has 10,000 draws and seed 20261111. F0.2 separately requires clean-conditioned Mel-SSIM at least 0.90, noise-conditioned Mel-SSIM at least Cv-0.01 and exact off behavior. Both gates precede F1. A failed or unresolved scientific gate parks that branch; it never becomes an implicit pass.

F1 remains unrun: it would train on stored real SonicMaster latents, with the specified development quality/attribute gates and choices confined to fgd-select. No F1 efficacy, hyperparameter decomposition, final freeze or fresh-test result is claimed here. M1/B1-0 train-dev baseline jobs are independent fixed-recipe comparisons; their outcomes do not retrospectively modify the oracle recipe or establish a G2/G3 pass.

## Reproducibility and reporting limits

Every remote bundle, original owner identity, collected member, model asset and metric seal retains its hash and receipt. Read-only transport recovery is distinguished from recomputation; missing or conflicting evidence blocks only the affected action. Report CPU work, allocated-GPU estimates, quota reservations and measured terminal usage separately. Preserve failed attempts and negative results. Software unit-test passes establish implementation contracts, not scientific feasibility or quality. Full Phase R, F0 and F1 values must be inserted only from their completed audited owners. F2, if reached, freezes preregistration and stops before fresh-test scoring.

## Evidence bound to this draft

The accompanying receipt records the Git-committed source bytes reviewed for this version. Earlier protocols and completed documents are preserved; this draft does not supersede them.
'''
for key,value in [('REVISION',audit['dataset_revision']),('TRAIN_SOURCES',train['sources']),('DEV_SOURCES',dev['sources']),('SELECT_SOURCES',select['sources'])]:
    body = body.replace(key,str(value))
for path in paths:
    body += '\n- `'+str(path)+'` — SHA256 `'+sha(path)+'`.\n'
doc.write_text(body)
receipt = dict(utc=utc(),status='DRAFT_METHODS_FROM_REGISTERED_PROTOCOL_NO_RESULTS',
    document=dict(path=str(doc),sha256=sha(doc)),sources=[dict(path=str(p),sha256=sha(p)) for p in paths],
    partial_group_statistics=0,metric_calls=0,model_calls=0,remote_calls=0,gpu_hours=0,
    scientific_gates_opened=False,prior_documents_rewritten=False)
(dest/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT 5e/paper methods draft: locked intervention/statistical protocol and conditional unrun FGD separated; no incomplete outcome analysis; evidence='+str(dest/'receipt.json'))
checkpoint('v21 draft paper methods from immutable protocol evidence',
    'Collect the original metadata recovery when terminal; keep Phase R/baseline polling within nine minutes and complete guarded reports only after original owner audits.',[dest,doc])
print(json.dumps(dict(status=receipt['status'],document=str(doc))),flush=True)
