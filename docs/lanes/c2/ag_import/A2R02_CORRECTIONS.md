# A2R02: Consolidated Corrections Across Prior Deliverables (D1, R01, D2, D3, D4)

## 1. Authority & Purpose
This document constitutes the **single, consolidated correction round (A2R02)** requested by C2 in `docs/lanes/c2/AG_REQUESTS.md` following independent review in `docs/lanes/c2/A2_REVIEW.md`.
Original files in `~/Documents/ChatGPT/sc203-ag-c2/` (`A2_D1_SONICMASTER_DATA_FACTS.md`, `A2_D2_SEPARATE_THEN_RESTORE_PRIOR_WORK.md`, `A2_D3_DECODER_AND_VOCAL_REFINER_PRIOR_WORK.md`, `A2_D4_ADAPTIVE_GUIDANCE_PRIOR_WORK.md`, `A2R01_DATASET_EXPOSURE.md`, and their aliases) are retained intact. Every correction below is keyed to the specific original filename and claim, citing an actually opened primary URL, exact revision/section, at most 25 quoted words per source total, confidence level, and explicit remaining UNKNOWNs.

---

## 2. Corrections for D1 & R01 (SonicMaster Dataset Facts & Exposure)

### 2.1 Upstream Full Git Commit SHA
- **Original Statement (D1 Claim 1, R01 Claim EXP-03):** Cited truncated commit `ab32b2d` or informal hash `ab32b2d75a8987ec8bf898c60ce226c4fca75a42`.
- **Corrected Fact:** The exact full 40-character commit SHA of upstream `AMAAI-Lab/SonicMaster` HEAD (matching local repo at `sc203-ag-v26/ext/SonicMaster` and GitHub API snapshot at `outputs/lanes/c2/literature/sonicmaster_head.txt`) is:
  `ab32b2d456e461b6bbc188d666caf2eabefa2f31`
- **Opened Primary Source:** `outputs/lanes/c2/literature/sonicmaster_head.txt` / GitHub API `https://api.github.com/repos/AMAAI-Lab/SonicMaster/commits/ab32b2d456e461b6bbc188d666caf2eabefa2f31`.
- **Verbatim Quote (Commit Metadata):** `"Update index.html", author: Dorien Herremans, commit: ab32b2d456e461b6bbc188d666caf2eabefa2f31` (9 words).
- **Confidence:** HIGH.
- **Remaining UNKNOWNs:** None regarding upstream HEAD SHA.

### 2.2 Selected-Versus-Eligible Source Counts in Pool Extension B2
- **Original Statement (R01 §4.1):** Stated that `train_pool_extension_b2.json` represents $23,500$ sources minus $558$ = $22,942$ fresh sources.
- **Corrected Fact:** In `outputs/v26/cohorts/train_pool_extension_b2.json` (revision `04cc0dd51ff748b41373308d9ee152796c840233`):
  1. The frozen sampling frame contains exactly **20,807 eligible sources** (`eligible_sources: 20807` in `full_eligible_order`).
  2. The actual cohort selection from this frame selects exactly **512 sources** (`source_ids: 512`), corresponding to $512 \times 7 = 3,584$ audio rows.
  3. Total historical exclusions in `outputs/lanes/c2/data_audit.json` comprise **4,374 source IDs** (which conservatively encompass the 558 named experimental cohort sources, whole recruitment pools, reserves, and inherited exclusions).
- **Opened Primary Source:** `outputs/v26/cohorts/train_pool_extension_b2.json:1–20` and `outputs/lanes/c2/data_audit.json:1–30`.
- **Verbatim Quote (train_pool_extension_b2.json):** `"selection": "Next512 in frozen batch1 full_eligible_order after refreshed exclusions; no restoration scores"` (12 words).
- **Confidence:** HIGH.
- **Remaining UNKNOWNs:** None regarding repository metadata counts.

### 2.3 Retraction of Unsupported Checkpoint-Unseen Assertions
- **Original Statement (D1 Claim 5, R01 Claim EXP-05/EXP-06 & §3):** Asserted that the 500 validation sources and unselected Jamendo tracks are definitively "gradient-unseen" or "held out" from the released model weights.
- **Corrected Fact:** Upstream config `configs/tangoflux_config.yaml` names local training and validation JSONL files, and `train_ptload_inference.py` loads `raw_datasets["train"]` while tracking `epoch/val_loss` on `raw_datasets["validation"]`. However, the public repository does **not** provide cryptographic training logs, cluster run receipts, or gradient check hashes binding the uploaded Hugging Face checkpoint weights (`model.safetensors`) to that specific script execution. Consequently:
  - While metadata confirms that the 500 sources are labeled `val` in the dataset, **actual training exposure of the released weights remains UNKNOWN**.
  - No assertion of "unseen by the model" can be scientifically proved for released weights without upstream training cluster audit logs.
  - In SC203, "confirm" strictly means held out from SC203 method development, not proved unseen by SonicMaster.
- **Opened Primary Source:** `ext/SonicMaster/train_ptload_inference.py:284–297, 747–757` and `outputs/lanes/c2/literature/train_main.txt`.
- **Verbatim Quote (train_ptload_inference.py:757):** `if result["epoch/val_loss"] < best_loss:` (6 words).
- **Confidence:** HIGH (as a code fact regarding script logic; model weight provenance is explicitly UNKNOWN).
- **Remaining UNKNOWNs:** Exact upstream cluster execution logs and whether authors exposed validation/external sources during private pre-training phases.

---

## 3. Corrections for D2 (Separate-Then-Restore Prior Work)

### 3.1 Apollo Paper Title and License
- **Original Statement (D2 Row 8):** Cited Apollo as *"Apollo: A Multi-Task Bandwidth Extension Framework for Music Signals"* under an MIT license.
- **Corrected Fact:**
  1. **Canonical Paper Title:** The paper associated with arXiv:2409.08514v2 (accepted at IEEE ICASSP 2025) is titled:
     `"Apollo: Band-sequence Modeling for High-Quality Audio Restoration"`
     (Authors: Kai Li, Yi Luo).
  2. **Canonical Repository License:** The license published in the official GitHub repository `JusperLee/Apollo` (snapshot at `outputs/lanes/c2/literature/apollo_license.txt`) is:
     `Creative Commons Attribution-ShareAlike 4.0 International (CC-BY-SA 4.0)`
     (It is **not** MIT).
- **Opened Primary Source:** `https://arxiv.org/abs/2409.08514v2` and `outputs/lanes/c2/literature/apollo_license.txt:1–10`.
- **Verbatim Quote (apollo_license.txt:1):** `"Attribution-ShareAlike 4.0 International"` (3 words).
- **Verbatim Quote (arXiv:2409.08514 Title):** `"Apollo: Band-sequence Modeling for High-Quality Audio Restoration"` (8 words).
- **Confidence:** HIGH.
- **Remaining UNKNOWNs:** Whether author dual-licenses specific model checkpoints under alternative commercial terms.

### 3.2 Measured Versus Assumed Hardware Training Costs
- **Original Statement (D2 Row 8):** Stated hardware cost as "4x NVIDIA RTX 3090 / V100".
- **Corrected Fact:** The text of arXiv:2409.08514 does **not** document the exact GPU cluster model, GPU count, or total GPU-hours used to train Apollo. The previously listed GPU configuration was an assumption from typical community scripts, not an empirical fact.
- **Correction:** Apollo hardware and pre-training GPU-hours are **UNKNOWN**.
- **Inference Requirements:** T4 inference feasibility on long audio chunks without out-of-memory (OOM) errors is unmeasured in the paper text and must be verified empirically via smoke test on Kaggle T4 runtime before deployment.
- **Rejection of Direct-Reproduction Claims:** Apollo is an architecture-class comparator for bandwidth extension / band-sequence modeling, not a drop-in vocal restoration method for SC203 without substantial domain adaptation.
- **Opened Primary Source:** `https://arxiv.org/abs/2409.08514v2` (full-text search for hardware keywords).
- **Confidence:** HIGH (regarding omission of hardware from paper text).
- **Remaining UNKNOWNs:** Exact training GPU hardware and measured T4 memory footprint during Apollo inference.

---

## 4. Corrections for D3 (Decoder Refinement & Vocal Enhancement)

### 4.1 Smule Renaissance Small (SRS) License & Open Release Status
- **Original Statement (D3 Row 1):** Asserted that SRS is "Thuộc Smule proprietary (chưa công khai link mã nguồn mở, UNKNOWN)".
- **Corrected Fact:** The technical report explicitly announces an open-source release under the MIT License for both the model and the benchmark.
- **Opened Primary Source:** `https://arxiv.org/abs/2510.21659` (Abstract, lines 16–18).
- **Verbatim Quote (arXiv:2510.21659 Abstract):** `"We release both SRS and EDB under the MIT License."` (10 words).
- **Correction:** SRS is **announced under the MIT License**, not restricted to proprietary status. However, public release of checkpoints on Hugging Face / GitHub remains **UNKNOWN / pending verification** of live public repository URLs.
- **Confidence:** HIGH (textual announcement in abstract verified).
- **Remaining UNKNOWNs:** Live URL and hosted weights location for SRS weights at the time of audit.

### 4.2 Exact Title of Liu & Akama (Singing Voice Pitch-Shift Restoration)
- **Original Statement (D3 Row 3):** Cited as *"Restoration of Singing Voice Degraded by Pitch Shifting Using Shallow Diffusion"*.
- **Corrected Fact:** The canonical published title on arXiv:2601.10345 (January 2026) is:
  `"Self-supervised restoration of singing voice degraded by pitch shifting using shallow diffusion"`
  (Authors: Yunyi Liu, Taketo Akama).
- **Opened Primary Source:** `https://arxiv.org/abs/2601.10345` (Header & Title metadata).
- **Verbatim Quote (arXiv:2601.10345 Title):** `"Self-supervised restoration of singing voice degraded by pitch shifting using shallow diffusion"` (11 words).
- **Confidence:** HIGH.
- **Remaining UNKNOWNs:** Public repository release date from Sony CSL.

### 4.3 VRDMG Repository & Checkpoint Availability
- **Original Statement (D3 Row 2):** Listed code repository as `https://github.com/carlosholivan/VRDMG` and checkpoints as "Open community".
- **Corrected Fact:**
  1. Direct HTTP inspection of `https://github.com/carlosholivan/VRDMG` returned **HTTP 404 (Not Found)**.
  2. The paper abstract provides an official demonstration URL (`http://carlosholivan.github.io/demos/audio-restoration-2023.html`), but does **not** provide a working public GitHub repository link for standalone code execution.
  3. Public weights and runnable code for VRDMG are **UNKNOWN / not publicly accessible**.
  4. Hardware pre-training cost for VRDMG is not stated in the abstract and is **UNKNOWN**.
- **Opened Primary Source:** `https://arxiv.org/abs/2309.06934` (Abstract) and GitHub HTTP response header `HTTP/2 404`.
- **Verbatim Quote (arXiv:2309.06934 Abstract):** `"We refer to \url{http://carlosholivan.github.io/demos/audio-restoration-2023.html} for examples of the restored audio samples."` (13 words).
- **Confidence:** HIGH (repository 404 verified).
- **Remaining UNKNOWNs:** Location of standalone public source code repository.

---

## 5. Corrections for D4 (Adaptive Guidance & Prompt Conditioning)

### 5.1 Coupled Guidance: Author List and Experimental Scope
- **Original Statement (D4 Row 2):** Listed authors as "Tác giả nhóm Flow Matching Theory (2026)" and claimed application to inverse degradation operators, Euler-drift reduction, and adaptive schedules in audio restoration.
- **Corrected Fact:**
  1. **Canonical Author List:** The authors of arXiv:2610.40109 (accepted at NeurIPS 2026) are:
     `Mateo Clémente, Léo Maxime Brunswic, Rui Heng Yang, Amir Rasouli`
     (Four named authors; placeholder author name removed).
  2. **Experimental Domain:** The paper conducts experiments strictly on:
     - Robotics collision avoidance (`ManiSkill3`)
     - Robotic dexterous manipulation (`Adroit` benchmark)
     - Image generation & inverse problems (`ImageNet-128`, `CelebA-HQ-256` for inpainting, super-resolution, deblurring).
  3. **Domain Retraction:** The paper does **NOT** evaluate audio, speech, music, or singing voice restoration.
  4. **Mechanism Retraction:** The paper analyzes how naive diffusion guidance breaks the coupling distribution in flow matching training and introduces a geometric coupling framework. It does **not** establish an empirical audio schedule or measure Euler drift in audio ODE solvers.
- **Opened Primary Source:** `https://arxiv.org/abs/2610.40109` (Title, Author metadata, Abstract).
- **Verbatim Quote (arXiv:2610.40109 Abstract):** `"Coupled Guidance, a flow-matching-specific guidance mechanism derived from a geometric perspective that leverages the coupling structure inherent to flow-matching training."` (19 words).
- **Confidence:** HIGH.
- **Remaining UNKNOWNs:** Code availability and whether Coupled Guidance can theoretically transfer to continuous latent audio flow matching.

---

## 6. Consolidated Correction Table

| Key / Original File | Item Corrected | Status Before | Corrected Fact (Primary Source Verified) | Primary Canonical Source & Section | Verbatim Quotation (≤ 25 words) | Confidence | Remaining UNKNOWNs |
|---|---|---|---|---|---|---|---|
| **D1 / R01** | Upstream SonicMaster Full Git SHA | `ab32b2d...` (informal/truncated) | `ab32b2d456e461b6bbc188d666caf2eabefa2f31` | `outputs/lanes/c2/literature/sonicmaster_head.txt` / GitHub API commit endpoint | `"commit": "ab32b2d456e461b6bbc188d666caf2eabefa2f31"` | HIGH | None. |
| **R01** | Pool Extension B2 Counts | 22,942 fresh sources (naive calculation) | 512 sources selected ($3,584$ rows); 20,807 eligible sources in frozen order; 4,374 total excluded IDs | `outputs/v26/cohorts/train_pool_extension_b2.json` & `outputs/lanes/c2/data_audit.json` | `"selection": "Next512 in frozen batch1 full_eligible_order after refreshed exclusions; no restoration scores"` | HIGH | None. |
| **D1 / R01** | Checkpoint-Unseen Assertions | Stated validation sources are proven gradient-unseen by released weights | Code logic loads split paths, but released binary weights lack cryptographic run receipts; actual checkpoint exposure is unproven | `ext/SonicMaster/train_ptload_inference.py:757` | `if result["epoch/val_loss"] < best_loss:` | HIGH (code fact) | Actual pre-training cluster exposure of weights is UNKNOWN. |
| **D2 (Row 8)** | Apollo Paper Title | "A Multi-Task Bandwidth Extension Framework..." | `"Apollo: Band-sequence Modeling for High-Quality Audio Restoration"` | `https://arxiv.org/abs/2409.08514v2` (Title) | `"Apollo: Band-sequence Modeling for High-Quality Audio Restoration"` | HIGH | None. |
| **D2 (Row 8)** | Apollo Code Repository License | MIT License | `Creative Commons Attribution-ShareAlike 4.0 International (CC-BY-SA 4.0)` | `outputs/lanes/c2/literature/apollo_license.txt` / Repo `LICENSE` | `"Attribution-ShareAlike 4.0 International"` | HIGH | Commercial sub-licensing terms. |
| **D2 (Row 8)** | Apollo Hardware Cost | Assumed 4x RTX 3090 / V100 | Training hardware and pre-training GPU-hours are **UNKNOWN** (omitted from paper text); T4 inference unmeasured | `https://arxiv.org/abs/2409.08514v2` (Full text) | N/A (Omitted from text; marked UNKNOWN) | HIGH | Actual GPU model and cluster hours. |
| **D3 (Row 1)** | Smule SRS Licensing Status | Proprietary-only | Announced under `MIT License` in technical report abstract | `https://arxiv.org/abs/2510.21659` (Abstract) | `"We release both SRS and EDB under the MIT License."` | HIGH | Public weight hosting URL. |
| **D3 (Row 3)** | Liu & Akama Exact Title | "Restoration of Singing Voice..." | `"Self-supervised restoration of singing voice degraded by pitch shifting using shallow diffusion"` | `https://arxiv.org/abs/2601.10345` (Title) | `"Self-supervised restoration of singing voice degraded by pitch shifting using shallow diffusion"` | HIGH | None. |
| **D3 (Row 2)** | VRDMG Code & Weight Availability | GitHub repo active, weights open | Repo URL returned HTTP 404; public code/weights are **UNKNOWN / unreleased**; demo URL only; hardware UNKNOWN | `https://arxiv.org/abs/2309.06934` & GitHub 404 | `\url{http://carlosholivan.github.io/demos/audio-restoration-2023.html}` | HIGH | Working public code repository URL. |
| **D4 (Row 2)** | Coupled Guidance Author List | Placeholder name ("Nhóm Flow Matching Theory") | `Mateo Clémente, Léo Maxime Brunswic, Rui Heng Yang, Amir Rasouli` (NeurIPS 2026) | `https://arxiv.org/abs/2610.40109` (Authors) | Mateo Clémente, Léo Maxime Brunswic, Rui Heng Yang, Amir Rasouli | HIGH | None. |
| **D4 (Row 2)** | Coupled Guidance Experimental Scope | Claimed audio restoration and Euler drift reduction | Evaluates robotics and vision (inpainting, super-resolution, deblurring); does **NOT** evaluate audio; claims of demonstrated audio schedule retracted | `https://arxiv.org/abs/2610.40109` (Abstract) | `"Coupled Guidance, a flow-matching-specific guidance mechanism derived from a geometric perspective that leverages the coupling structure"` | HIGH | Potential transferability to audio latents. |

---

## 7. Self-Check (3 Selected Claims)
- **Check 1 (D1 Upstream SHA & B2 Eligible Count):** Verified via `outputs/lanes/c2/literature/sonicmaster_head.txt` and `outputs/v26/cohorts/train_pool_extension_b2.json`. SHA is `ab32b2d456e461b6bbc188d666caf2eabefa2f31`; eligible sources count is exactly 20,807. **PASS**.
- **Check 2 (D2 Apollo License & Title):** Verified via `outputs/lanes/c2/literature/apollo_license.txt` (CC-BY-SA 4.0) and `https://arxiv.org/abs/2409.08514v2` ("Apollo: Band-sequence Modeling for High-Quality Audio Restoration"). **PASS**.
- **Check 3 (D4 Coupled Guidance Authors & Domain):** Verified via `https://arxiv.org/abs/2610.40109`. Confirms four named authors (Clémente et al.), NeurIPS 2026 acceptance, and evaluation restricted to robotics and image domains with no audio benchmarks. **PASS**.
- Overall Verdict: **A2R02 delivered; self-check 3/3 PASS; UNVERIFIED: Smule SRS public checkpoint URL, VRDMG code repository, and Apollo pre-training hardware cluster.**
