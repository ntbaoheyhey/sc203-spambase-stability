# Mac scaling estimate for 7,000 checkpoint clips

This is a projection from completed v15 receipts, not a new 7,000-clip run or a
training estimate. It addresses the user's earlier machine-capacity question
and the roadmap's uncompleted full-test reproduction. B1 remains the priority;
no large run or extra GPU allocation is launched by this analysis.

The current machine is an Apple M3 Pro with 36 GiB physical memory. Its existing
MPS pipeline completed **474 clips from 474 sources**, in two consecutive
237-clip shards. Every per-clip receipt hash and cohort identity was checked
against the completion receipts. Inference includes SonicMaster, the VAE
roundtrip, a prompt embedding and local array export. The two shards took
77.96 minutes total; the average per-clip loop was
9.756 seconds. The subsequent baseline CPU metric phase
took 44.11 minutes. No waveform was opened for this estimate.

| Projected work on 7,000 similar 30-second clips | Hours |
|---|---:|
| Existing MPS inference pipeline | 19.19 |
| Existing baseline CPU metric phase | 10.86 |
| Serial sum of those phases | 30.04 |

The estimate multiplies each observed phase's wall time by 7000/474. It is a
capacity planning number, not a confidence interval or a guaranteed completion
time. It excludes downloads, new inventory verification, full-corpus
distributional statistics, additional B1 branches, selection and interruptions.
Different prompts, concurrent work, cooling or power management may change it.
The inference log's maximum process RSS was
6.88 GiB; this is **not** the total
unified-memory/MPS allocation and does not justify increasing the batch size.

Four PCM16 audio branches at the observed supports require about
137.89 GiB of sample payload
without deduplicating clean audio. Keeping only S/V as the existing float32 NumPy
arrays instead takes about
137.79 GiB, before
inputs, references, models, headers and other outputs. These are alternative
storage descriptions, not two allocations to add automatically. Full B1 float
retention is substantially larger and needs its own capacity plan.

**Conclusion within the measured scope:** the machine has demonstrated that it
can process this checkpoint configuration clip by clip. Scaling the same code
to 7,000 is mainly a runtime/storage question, with roughly 19 hours inference
and 30 hours for inference plus the existing baseline metric phase under the
observed throughput. This does not mean 7,000 clips have been run, that training
from scratch is feasible, or that the official GPU experiment is reproduced
exactly. The Mac flow uses float16 autocast, while VAE/text/positional operations
use float32; run1400 uses float32 T4. Preserve the device/precision deviation.

Evidence: `outputs/v16_20261108T162135Z/mac7000-cost-projection/result.json` and `observed_clip_timings.csv`; source receipts are
pinned in the intent and result. All quantities above are measured historical
phases or explicitly labelled arithmetic projections.
