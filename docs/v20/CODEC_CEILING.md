# Descriptive clean codec reconstruction — v20c

All values use the pinned Kaggle CPU evaluator and common 1,320,960-frame support. Existing X/V/S scores are reused by request hash. The official-test table is descriptive only; the separate train ablation governs the prospective M1 decision tree.

## run1400: 200 sources, 1400 variants

| Branch | Mel-SSIM | PQ | KL×1000 | LSD | MR-STFT |
| --- | --- | --- | --- | --- | --- |
| clean | 1.000000000 | 7.892645969 | 0.000000000 | 0.000000000 | 0.000000000 |
| input | 0.779303128 | 7.016188383 | 5.191789088 | 14.742049224 | 1.135744655 |
| vae | 0.547498990 | 6.873514511 | 5.316543845 | 18.319757915 | 1.325603897 |
| sonicmaster | 0.611345263 | 7.693821689 | 0.886480526 | 13.980355374 | 0.903031296 |
| Cv | 0.657921085 | 7.808642063 | 0.314239953 | 13.195919133 | 0.733213194 |

| Alignment pair | Original Mel-SSIM | Aligned | Gain | Mean retained frames |
| --- | --- | --- | --- | --- |
| vae_input | 0.654758893 | 0.654763582 | 0.000004689 | 1320959.9 |
| Cv_clean | 0.657921085 | 0.657921598 | 0.000000513 | 1320960.0 |

Registered reconstruction-loss flag (Cv SSIM ≤0.70 or clean−Cv PQ ≥0.15): **True**. Registered codec-not-main-bottleneck flag (Cv SSIM ≥0.90): **False**. Clean−Cv PQ: 0.084003906.

## dev: 48 sources, 336 variants

| Branch | Mel-SSIM | PQ | KL×1000 | LSD | MR-STFT |
| --- | --- | --- | --- | --- | --- |
| clean | 1.000000000 | 7.870015075 | 0.000000000 | 0.000000000 | 0.000000000 |
| input | 0.764955928 | 6.994416175 | 5.500182484 | 16.159117105 | 1.202753433 |
| vae | 0.532682874 | 6.838327516 | 5.549274103 | 19.497927443 | 1.379518366 |
| sonicmaster | 0.609746026 | 7.707499334 | 0.676536425 | 14.290901344 | 0.875816269 |
| Cv | 0.651871564 | 7.806679447 | 0.334982963 | 13.805098797 | 0.766716838 |

| Alignment pair | Original Mel-SSIM | Aligned | Gain | Mean retained frames |
| --- | --- | --- | --- | --- |
| vae_input | 0.643291908 | 0.643168263 | -0.000123645 | 1320957.9 |
| Cv_clean | 0.651871564 | 0.651873541 | 0.000001976 | 1320960.0 |

Registered reconstruction-loss flag (Cv SSIM ≤0.70 or clean−Cv PQ ≥0.15): **True**. Registered codec-not-main-bottleneck flag (Cv SSIM ≥0.90): **False**. Clean−Cv PQ: 0.063335627.

These fixed descriptive flags characterize the measured clean roundtrip. A poor D(E(C)) alone does not prove a bound on every possible D(z). No choice, tuning or routing is made from the official-test table. Original timing remains official; alignment uses one shared L/R integer lag within ±2,048 samples. R0–R7 interventions, latent distances and codec comparisons are reported in CAUSAL_ABLATION.md.

Evidence: `outputs/v16_20261108T162135Z/v20b/codec-score-run1400-4part-1/collected/codec/result.json` (SHA256 `133c49f7299211e5e602edf5da650e1160edce608743cebd032bed09ffbdfc01`), `outputs/v16_20261108T162135Z/v20b/codec-score-run1400-4part-2/collected/codec/result.json` (SHA256 `412870292857ea0938e33809508aa1dcd32bfcdd7d418da0a00d717fc1fdd642`), `outputs/v16_20261108T162135Z/v20b/codec-score-run1400-4part-3/collected/codec/result.json` (SHA256 `6656cddacefeba2a03be9c2ee106fd4242dee6410846991fd620af5e9e9be088`), `outputs/v16_20261108T162135Z/v20b/codec-score-run1400-4part-4/collected/codec/result.json` (SHA256 `97c4084c8bb790db0ab2255082175f37cd1ece37390b27313804fddec9270ea2`), `outputs/v16_20261108T162135Z/v20b/codec-score-dev-1-4part-1/collected/codec/result.json` (SHA256 `11b8e69d15b4b03879906ae8f1d94f9f3d62da5a311746ba281a5e63a5aae43a`), `outputs/v16_20261108T162135Z/v20b/codec-dev1p2-aaj/collected/codec/result.json` (SHA256 `57a3e50937f3da1c7f0d681ddd7e6e1206f903e7c2ff91a15374b00391762548`), `outputs/v16_20261108T162135Z/v20b/codec-score-dev-1-4part-3/collected/codec/result.json` (SHA256 `0f6b8b7c2f8ee97ad172dcf0f3de7628f44274dd28e9b64a9a0db619c84c0ec4`), `outputs/v16_20261108T162135Z/v20b/codec-score-dev-1-4part-4/collected/codec/result.json` (SHA256 `4a386942b56242ded37e74a60782d437af7bd92d72c0b39f2cfec4e00d46b746`), `outputs/v16_20261108T162135Z/v20b/codec-score-dev-2/collected/codec/result.json` (SHA256 `6020c23d48f2e1966b995fab0880ffee64541c152fd5d4d32b96110b925b4301`).
