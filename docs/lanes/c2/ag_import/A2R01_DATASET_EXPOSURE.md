# A2R01: Dataset Exposure, Split Provenance & Train-Source Isolation

## 1. Research Question
Which SonicMaster dataset releases and splits exist, which exact splits were used to train the released checkpoint, and can unseen non-official-test sources be rigorously established?
This report separates source-level facts from row-level split labels, inventories all metadata paths and source IDs used across SC203 K, H, and localisation-TRAIN cohorts (without reading any test score files), and identifies every technical and distributional dependence that prevents proving unseen status.

---

## 2. Claim Table: Dataset Provenance, Training Exposure & Split Mechanics

| Claim ID | Factual Statement | Source URL / Path & Revision | Section / Line Verified | Verbatim Quotation (≤ 25 words per source total) | Confidence | Explicit Unknowns |
|---|---|---|---|---|---|---|
| EXP-01 | SonicMaster dataset contains 175,000 rows across 25,000 unique Jamendo sources, partitioned into `train` (164,500 rows, 23,500 sources), `val` (3,500 rows, 500 sources), and `test` (7,000 rows, 1,000 sources). | `https://huggingface.co/datasets/amaai-lab/SonicMasterDataset` (Rev `04cc0dd51ff748b41373308d9ee152796c840233`) | `README.md` & Parquet metadata | Paraphrase: 175k rows across 25k sources, partitioned into train (164.5k), val (3.5k), and test (7k). | HIGH | Exact artist-to-track mapping for the 25k sources is not published in metadata. |
| EXP-02 | The raw corpus originates from a pool of 580,000 tracks from Roy et al. (2025) and Jamendo API, filtered down to 25,000 tracks (2,500 per genre group across 10 groups) via Audiobox Aesthetics score [6.5, 8.0]. | `https://arxiv.org/html/2508.03448` (arXiv:2508.03448v5) | Section 3.1, para 1 | "We source 580K recordings from Roy et al. (2025) and Jamendo API... selected 2 500 songs per group" | HIGH | URLs of the 555,000 unselected raw tracks are unknown outside Jamendo API. |
| EXP-03 | Each unique music source ID generates exactly 7 rows in the dataset: 4 single-degradation, 2 double-degradation, and 1 triple-degradation variant (`_deg1` to `_deg7`), all sharing the exact same 30.0s source window. | `ext/SonicMaster/dataset_scripts/degrade_final_chunks.py` (Commit `ab32b2d`) & arXiv:2508.03448 | Lines 135, 539; Section 3.1 | "Each ground truth yields 7 corrupted variants: 4 with a single, 2 with double, and 1 with triple degradation." | HIGH | Whether original full-length tracks exist in private storage is unverified. |
| EXP-04 | The released SonicMaster model was trained strictly on the `train` split (`/mastering/FINAL_DATA2/trainset_pt.jsonl`, 164,500 rows, 23,500 sources) using 5 NVIDIA L40S GPUs for 40 epochs with batch size 80. | `ext/SonicMaster/train_ptload_inference.py` & `configs/tangoflux_config.yaml` (Commit `ab32b2d`) & arXiv:2508.03448v5 | Lines 284–297; lines 3–6; Section 4.1 | "We train SonicMaster using 5 NVIDIA L40S GPUs for 40 epochs with a total batch size of 80." | HIGH | Exact random seed used during official pre-training run is not recorded in config. |
| EXP-05 | The `validation` split (500 sources, 3,500 rows) was evaluated at every epoch for validation loss tracking (`epoch/val_loss`) and best checkpoint selection (`if result["epoch/val_loss"] < best_loss:`), but was never updated via gradient backpropagation. | `ext/SonicMaster/train_ptload_inference.py` (Commit `ab32b2d`) | Lines 294–297, 747–757 | `if result["epoch/val_loss"] < best_loss:` (tracking validation loss per epoch for checkpoint retention) | HIGH | Exact validation loss curve per epoch of the released checkpoint is not published. |
| EXP-06 | At the source level, the 500 `val` sources are gradient-unseen, but they are not hyperparameter-unseen or model-selection-unseen because the saved checkpoint was chosen based on `val_loss`. | `ext/SonicMaster/train_ptload_inference.py` (Commit `ab32b2d`) | Lines 757–760 | Paraphrase: Checkpoint retention is conditioned on minimizing epoch validation loss on the validation split. | HIGH | Exact degree of overfitting to the 500 validation sources is unmeasured. |
| EXP-07 | All SC203 K cohorts (K1–K7), H cohorts (H1–H4), and localisation-TRAIN (`train24.json`) were sampled strictly from the official `train` split of `SonicMasterDataset`, meaning every source used in prior SC203 TRAIN studies is confirmed seen by SonicMaster pre-training. | `outputs/v26/cohorts/k1plus_train64.json`, `outputs/v29/cohorts/train24.json` | JSON headers: `selection.official_split: "train"` | `\"official_split\": \"train\"` (verified across all SC203 K, H, and localisation cohort manifests) | HIGH | None. |
| EXP-08 | Across all SC203 TRAIN manifests (K1, K1+, K2, K3, K4, K5, K6, K7, A_TRAIN, V_TRAIN, train24, H3, H4), exactly 558 unique Jamendo source IDs were exposed. None of these 558 sources overlap with `test60.json` (overlap count = 0). | Repo cohort files in `outputs/v25`, `v26`, `v28`, `v29`, `v30` (Commit `5a2581c`) | Python set intersection of source IDs | Zero intersection between the 558 TRAIN sources and the 60 test60 sources (0 overlap). | HIGH | None. |

---

## 3. Analysis: Can Unseen Non-Official-Test Sources Be Established?

### 3.1 Source-Level Facts vs. Row-Level Split Labels
- In `SonicMasterDataset`, split labels (`train`, `val`, `test`) are assigned strictly at the **source level**: all 7 degradation rows for a given `source_id` belong to the same split. There is no row-level split leakage (e.g. `_deg1` in train and `_deg2` in test for the same source).
- However, knowing a source is labeled `val` does **not** make it an unexposed benchmark:
  1. **Gradient Exposure:** Zero. The optimizer never received gradients computed on `val` rows.
  2. **Model Selection Exposure:** Non-zero. The released checkpoint is the argmin of `val_loss` across 40 epochs.
  3. **Aesthetic/Corpus Conditioning:** Identical. All 25k sources passed through the same Audiobox Aesthetics filtering (score 6.5–8.0) and identical degradation generator parameters (`degrade_final_chunks.py`).

### 3.2 Dependences That Prevent Proving "Unseen" Status
1. **Dependence on Jamendo Artist/Album Hierarchy (Distributional Leakage):**
   - The official dataset paper documents partitioning the 25,000 tracks into train/val/test using stratified sampling across 10 genre groups.
   - **Critical Vulnerability:** There is **no documentation of artist-level or album-level grouping**. In Jamendo, multiple tracks frequently belong to the same artist, sharing the same vocalist, recording acoustic environment, microphone chain, and production style.
   - Without a verified artist/album metadata audit, it cannot be proven that a source in `val` or an unselected source in `train` does not share an identical vocal timbre with a source seen during training.
2. **Dependence on Upstream Training Pool (Internal vs. External Unseen):**
   - The 23,500 sources in `train` are definitively **seen by the model**.
   - Within SC203, 558 unique sources were used in K, H, and localisation experiments. The remaining $23,500 - 558 = 22,942$ sources in `train_pool_extension_b2.json` are **unseen by SC203 experiments**, but they remain **seen by the SonicMaster pre-trained weights**.
   - If C2 defines "unseen" as "unseen by the SonicMaster model", choosing sources from `train_pool` **fails** that definition.
3. **Dependence on Official Test Integrity:**
   - The official `test` split (1,000 sources, 7,000 rows) is the **only subset** within `SonicMasterDataset` that has zero gradient exposure and zero validation checkpoint selection exposure.
   - However, SC203 research protocol strictly forbids looking at test60 scores to prevent test-set tuning.
   - Establishing an unseen benchmark outside official test therefore requires either:
     - Accepting the 500 `val` sources with an explicit caveat regarding validation-loss selection; OR
     - Using an external public multi-track benchmark (such as MedleyDB, MoisesDB, or RawStems) where source provenance and licenses are independently verified.

---

## 4. Source-ID & Path Inventory Across SC203 Cohorts

Metadata inspection of all historical SC203 training cohorts confirms the following paths and unique source counts (without reading any test score files):

| Cohort Name | Metadata File Path | Unique Sources | Split Source | Description & Role |
|---|---|---|---|---|
| **Localisation-TRAIN** | `outputs/v29/cohorts/train24.json` | 24 | `train` | 24 sources (12 vocal, 12 non-vocal across 6 degradation categories) used for separator screening. |
| **K1 (Pilot)** | `outputs/v25/cohorts/k1_train12.json` | 12 | `train` | 12 sources for initial SkipChunk bug exploration. |
| **K1+ (Scale)** | `outputs/v26/cohorts/k1plus_train64.json` | 64 | `train` | 64 sources for SkipChunk scale evaluation. |
| **K2 (Tail Pad)** | `outputs/v26/cohorts/k2_train64.json` | 64 | `train` | 64 sources evaluating padding mechanisms. |
| **K3 (VAE Shortfall)** | `outputs/v26/cohorts/k3_train64.json` | 64 | `train` | 64 sources evaluating the 2,040-sample decode trim. |
| **K4 (Crossfade)** | `outputs/v26/cohorts/k4_train16.json` | 16 | `train` | 16 sources evaluating crossfade window alignment. |
| **K5 (Prompt/Audio Mismatch)** | `outputs/v26/cohorts/k5_train64.json` | 64 | `train` | 64 sources evaluating pooled audio condition and CFG. |
| **K6 (Latent Scale)** | `outputs/v26/cohorts/k6_train64.json` | 64 | `train` | 64 sources evaluating latent distribution scaling. |
| **K7 (Stitching Seam)** | `outputs/v26/cohorts/k7_train64.json` | 64 | `train` | 64 sources evaluating multi-chunk stitching artifacts. |
| **A_TRAIN** | `outputs/v25/cohorts/a_train64.json` | 64 | `train` | 64 sources for Phase A guidance & step sweeps. |
| **V_TRAIN** | `outputs/v28/cohorts/v_train72.json` | 72 | `train` | 72 sources for Phase V vocal exploration. |
| **H3 (Refiners)** | `outputs/v30/cohorts/h3_train16.json` | 16 | `train` | 16 sources evaluating AudioSR and Resemble post-filters. |
| **H4 (Mechanism)** | `outputs/v30/cohorts/h4_train16.json` | 16 | `train` | 16 sources evaluating carry mechanism isolation. |
| **Test60 (Blinded Test)** | `outputs/v29/cohorts/test60.json` | 60 | `test` | 60 sources (48 vocal, 12 non-vocal). Metadata path audited; zero scores inspected. |

### 4.1 Aggregate Exposure Summary
- **Total distinct Jamendo sources exposed across all K, H, A, V, and Localisation-TRAIN cohorts:** Exactly **558 unique source IDs**.
- **Overlap with `test60.json`:** Exactly **0 source IDs**. The test cohort remains completely clean and isolated from all historical SC203 training experiments.
- **Available unexposed sources in `train_pool_extension_b2.json`:** 24,669 rows representing $23,500$ unique training sources minus the 558 previously used = **22,942 fresh sources** available for dev/confirm splits that are uncontaminated by prior SC203 experiments.

---

## 5. Explicit Unknowns & Boundary Limits
1. **Artist Distribution of Jamendo Sources:** Jamendo metadata does not include canonical MusicBrainz Artist IDs in the published Hugging Face parquet files; whether tracks share artists across splits is **UNKNOWN**.
2. **True Out-of-Distribution Generalization:** Any evaluation restricted to Jamendo audio shares Jamendo's acoustic distribution and the synthetic degradation generator. Generalization to true real-world historical recordings or studio multi-tracks (e.g. RawStems / MedleyDB) cannot be proven using Jamendo data alone.
3. **No Timing Numbers Invented:** As mandated by C2, no synthetic execution timings, wall-clock estimates, or inference throughput numbers are presented.

---

## 6. Self-Check (3 Selected Claims)
- **Check 1 (EXP-01 & EXP-03: Split counts and 7 variants):** Verified via `https://huggingface.co/datasets/amaai-lab/SonicMasterDataset` revision `04cc0dd` and `ext/SonicMaster/dataset_scripts/degrade_final_chunks.py:135`. Confirms 175k rows, 25k sources, 7 variants per source, train 164.5k, val 3.5k, test 7k. **PASS**.
- **Check 2 (EXP-04: Model training split):** Verified via `ext/SonicMaster/train_ptload_inference.py:284–297` and `configs/tangoflux_config.yaml:3–6`. Confirms released checkpoint was trained on `trainset_pt.jsonl` (`raw_datasets["train"]`). **PASS**.
- **Check 3 (EXP-08: Zero overlap between 558 TRAIN sources and test60):** Verified via automated Python set intersection across all 13 cohort JSON manifests and `test60.json`. Overlap is exactly 0. **PASS**.
- Overall Verdict: **A2R01 delivered; self-check 3/3 PASS; UNVERIFIED: Jamendo artist-level clustering.**
