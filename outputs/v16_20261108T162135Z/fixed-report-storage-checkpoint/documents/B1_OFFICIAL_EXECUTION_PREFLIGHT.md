# Official execution preflight — metadata only

All 1,400 official-test samples and 64 official-validation samples are joined to their original manifests, source IDs, prompts, attributes, split declarations and four waveform hashes. There is no source overlap. All 5,856 records agree with the prior verification receipts and current file sizes. No waveform payload or metric was read; current waveform hashes must be rechecked when a permitted executor reads each file.

The original lag, scalar-parity and PQ-parity failures remain. The amendment is pending, the fixed executor remains synthetic-only, and these manifests do not authorize rendering, scoring or selection.

## Storage and execution scaling

| Prospective storage, uncompressed float64 plus PCM16 | GiB |
|---|---:|
| Free at audit | 218.05 |
| Nine test branches using the fixture storage layout | 310.02 |
| Six new test branches, reusing original V/S and retaining trimmed X/unique C | 214.56 |
| Maximum 150 × 64 × two validation variants | 472.42 |
| Required free headroom | 15.00 |

Neither duplicating all fixture waveforms nor retaining every uncompressed selection candidate fits the current disk plan. Even baseline reuse must be checked against the headroom. This is a capacity estimate; no output was deleted and no compression ratio is assumed. A later executor should retain losslessly compressed pre-clamp values, reuse identical baseline bytes and reserve space before each atomic output. It must stop cleanly on insufficient space, with no skipped sample or replaced trial.

The synthetic fixture rechecks every input hash on each operation. Just one whole-test-inventory verification per scalar call would read 339.3 TiB, before the other verification calls. Do not scale that implementation literally: pin metadata/runtime once, verify each touched input before/after use, cache unchanged file identity within one locked process, and verify completed artifact hashes on resume. This is a necessary execution redesign, not a relaxation of scientific provenance.

The committed common-prefix rule remains 1,320,960 stereo frames at 44.1 kHz. Original baseline tables stay intact. Any canonical common-support baseline recomputation still requires the explicit protocol decision; the plan itself does not make it permissible.

Evidence: `outputs/v16_20261108T162135Z/official-execution-preflight-v2/test_manifest.json`, `val_manifest.json`, `storage_plan.json`, `gates.json`, `result.json`.
