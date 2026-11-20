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
