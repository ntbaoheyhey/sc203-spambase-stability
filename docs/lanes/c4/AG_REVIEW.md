# A4 import review — one correction round
All three delivery SHA256s match the actual files; exact originals retained in ag_import. Their claims are untrusted until individually checked. No numbers/configs copied into an execution gate.
## D1 — three claims checked
1. Resemble weights Apache-2.0: FAIL. Pinned official [model card](https://huggingface.co/ResembleAI/resemble-enhance/raw/4e3510ce4a8391159f665903544c5150bee7b2cb/README.md) says MIT and describes speech training.
2. Apollo weights MIT: FAIL. Official [pinned model card](https://huggingface.co/JusperLee/Apollo/raw/c68bd80fdd9c0d93d2f4a833cb154624f660a561/README.md) says CC-BY-SA-4.0; do not conflate source-code permissions and weights.
3. CUP weights/CLI unknown/generic inference command: FAIL. [README](https://github.com/xinghour/Music-source-restoration-CUPAudioGroup/tree/3f397ce126647abf25e55dc9f02b3c4fc9ddfe05) links BSRNN, BS-Roformer and MDX weights and named shell entrypoints. Top-level license remains absent in the observed tree.
Disposition: catalog quarantined; only independently pinned facts may be reused.
## D2 — three claims checked
1. Audiobox axes CE/PQ/CU/PS: FAIL. [Official model card](https://huggingface.co/facebook/audiobox-aesthetics) lists PC (Production Complexity), and PQ means Production Quality. Its HF namespace is facebook, distinct from the GitHub facebookresearch namespace.
2. MSR FAD-CLAP downmixed mono/Microsoft or alternate LAION weight: FAIL for official MSRKit implementation. [Pinned calculate_metrics.py](https://github.com/yongyizang/MSRKit/blob/70b715d9f543993d458a6f5fa1600c8b9b2b1c35/calculate_metrics.py) uses laion/clap-htsat-unfused through transformers and treats stereo channels as separate embeddings.
3. MMSNR alpha and three FFT/hop/mel triples: PASS against the same source. Exact f_max=24000 presumes 48 kHz; changing it is a distinct protocol.
Disposition: implementation table quarantined; no source replacement for C1 Mel-SSIM or CLAP.
## D3 — three claims checked
1. Claimed U-Former 0.83/0.38 in challenge summary Table1: FAIL. [Summary Table1](https://arxiv.org/html/2601.04343v1) assigns the 0.83/0.381 row to cp-jku, not a U-Former baseline.
2. CUP paper Table1/Table2 cited for challenge test numbers: FAIL attribution. [CUP paper Table1](https://arxiv.org/html/2603.16926v1) is validation, all eight stems; vocal EnsembleSep+BSRNN MMSNR=1.3298, FAD=0.2680. Test vocal1.36 belongs to challenge summary Table3.
3. xlancelab overall MMSNR4.4623/FAD0.1988 and rounded Zimt0.014: PASS as published challenge context against [official results](https://msrchallenge.com/); these are not expected values for a small validation subset.
Disposition: numbers quarantined. Reject A4's proposed Method B score targets and tune-to-match instructions; A4 supplies facts only. No official test executed or local scientific computation.
## Correction policy
A4R02 requests one corrected delivery per file. After that, C4 resolves remaining gaps independently; no further revision cycle.

## A4R02 final correction review — 2026-11-20
All three corrected files and the separate R01 delivery exist and match OUTBOX hashes; see a4_correction_import.json. This closes the single correction round. Retain exact originals; accept only the individually checked claims below.
### Corrected D1: three checks
1. Resemble weight card MIT: PASS against the pinned official model card linked above.
2. Apollo weight card CC-BY-SA-4.0: PASS against its pinned card linked above.
3. CUP README entrypoints start_script.sh / scripts/infer_vocal.sh: FAIL. The [pinned README](https://raw.githubusercontent.com/xinghour/Music-source-restoration-CUPAudioGroup/3f397ce126647abf25e55dc9f02b3c4fc9ddfe05/README.md) names AoMSS/BSRoformer_infer.sh and MSRKit/Baseline_infer.sh. Do not execute invented CLI paths.
Additional eligibility discrepancy: public_model_metadata.json pins the official AMAAI-Lab/SonicMaster model card to Apache-2.0; D1's CC-BY-NC assertion is not accepted.
### Corrected D2: three checks
1. MMSNR scaling and three FFT/hop/mel configurations: PASS against the pinned MSRKit function linked above.
2. FAD-CLAP model identity and stereo-channel embeddings: PASS; exact classes are ClapModel/ClapProcessor. The proposed AutoModel/AutoProcessor names are not a source-exact pin.
3. PyPI package named zimtohrli: FAIL. [Pinned setup.py](https://raw.githubusercontent.com/google/zimtohrli/bca3c9cdaa505b2c1c2c4ef083c514db9f5f1d94/setup.py) declares pyohrli 0.2.1. Challenge-era revision remains unknown.
### Corrected D3: three checks
1. CUP validation vocal MMSNR1.3298/FAD0.2680: PASS against [Table1/section3](https://arxiv.org/html/2603.16926v1).
2. cp-jku attribution of 0.83/0.381: PASS against the independently checked challenge summary Table1 linked in the initial review.
3. CUP validation overall2.41/Zimt0.015/FAD0.218 in section4: FAIL; section4 is the conclusion and the paper does not report that validation row. Do not use it as a reproduction target.
### R01: three checks
1. Official MSRKit FAD uses laion-clap music_speech checkpoint: FAIL against calculate_metrics.py; it uses transformers laion/clap-htsat-unfused.
2. CUP BSRNN checkpoint only Google Drive/Baidu with unknown official HF: FAIL; the pinned README links yongyizang/MSRChallengeBaseline.
3. CUP validation vocal1.42/Zimt0.015: FAIL against Table1; the vocal value is1.3298 and that table has no Zimtohrli column.
Disposition: R01 and all unchecked corrected rows remain quarantined. No further A4 revision round; C4 proceeds from source pins. Published challenge scores are context only, never SC203 selection targets.

## Additional source-license readback
Independent raw LICENSE reads at C1's pinned commits found Apollo CC-BY-SA-4.0 and Resemble MIT. A4's corrected D1 source-license assertions (MIT/Apache-2.0 respectively) are still wrong. Keep source and model permission pins separately; baseline_code_licenses.json records hashes. This is independent resolution after the one correction round, not another request to A4.
