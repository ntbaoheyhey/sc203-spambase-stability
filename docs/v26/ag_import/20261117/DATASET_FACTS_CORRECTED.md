# DATASET_FACTS_CORRECTED.md — Corrected Dataset Facts & Provenance (AGR-07)

*Audit of SonicMaster dataset metadata (`amaai-lab/SonicMasterDataset`) and degradation pipeline.*  
*Corrected on 2026-11-17 following verification feedback in `docs/v26/AG_VERIFY_LOG.md`.*  
*Hugging Face Dataset Revision: `04cc0dd51ff748b41373308d9ee152796c840233`.*

---

## 1. Dataset Provenance and Schema Fields

- **Hugging Face Repository:** `https://huggingface.co/datasets/amaai-lab/SonicMasterDataset`
- **Revision Audited:** `04cc0dd51ff748b41373308d9ee152796c840233`
- **Total Dataset Size:** 175,000 rows across 25,000 Jamendo music sources $\times$ 7 degradation variants.
- **Split Distribution:**
  - `train`: 164,500 rows (23,500 unique Jamendo sources $\times$ 7 degradations).
  - `val`: 7,000 rows (1,000 unique Jamendo sources $\times$ 7 degradations).
  - `test`: 3,500 rows (500 unique Jamendo sources $\times$ 7 degradations).
- **Row Schema Fields (`README.md` & Parquet metadata):**
  - `id` (string): Unique row identifier (e.g., `1030907_deg2`).
  - `input_flac` (dict): Degraded audio binary bytes and metadata.
  - `gt_flac` (dict): Clean ground-truth audio binary bytes and metadata.
  - `text` (string): Primary text description describing degradation and genre.
  - `alt_text` (string): Alternative descriptive text prompt.
  - `meta` (struct):
    - `source_id` (string/int): Jamendo source track identifier.
    - `clip_start` (float): Start time offset within the source track (always `0.0` in audited slices).
    - `clip_end` (float): End time offset within the source track (always `30.0` in audited slices).
    - `duration` (float): Duration in seconds (`30.0`).

---

## 2. Long-Form Contiguity Verification

- **Audit Source:** `outputs/v25/provenance/longform_metadata_audit.json` in Codex worktree (SHA256: `f655cff781623380f48e7b720903aaf2cef7f3f8c34531075d63e1820e7b7887`).
- **Code Fact (Metadata Scope):**
  - Across all 23,500 sources in the `train` split of `SonicMasterDataset`, every single source ID contains **exactly one 30.0-second interval** ($[0.0, 30.0]$ s).
  - Number of sources with contiguous 60s or 90s segments ($[0, 30]$ s, $[30, 60]$ s, $[60, 90]$ s): **0 sources**.
  - *Distinction:* This audit strictly characterizes the published Hugging Face dataset metadata table; it does not speculate on whether unreleased full tracks exist in Jamendo or private archives.
- **Scientific Implication:**
  - True continuous long-form audio (>30s) cannot be constructed from consecutive segments within the official published dataset release.
  - Codex's synthetic long-form proxy (concatenating the same 30s source segment under three distinct degradations: `deg1 -> deg2 -> deg3`) is an empirically grounded, honest proxy necessary to test multi-chunk carry conditioning and crossfade stitching without inventing unavailable data.

---

## 3. Public Degradation Pipeline & Asset Paths

- **Source File:** `ext/SonicMaster/dataset_scripts/degrade_final_chunks.py:44–520` (commit `ab32b2d`).
- **Code Fact (Hardcoded Paths):**
  - In `degrade_final_chunks.py:49–56`:
    ```python
    49	    mic_ir_folder='/smallpoli/irs'
    50	    rir_folder='/rirs'
    51	    fs=44100
    52	    stereo_thr=0.08
    55	    rirs = glob(rir_folder+'/*')
    ```
  - The script expects local directories `/smallpoli/irs` and `/rirs` on the root filesystem.
  - *Distinction:* Author commentary in GitHub Issue #3 references external Google Drive links for impulse responses, but these links are external discussion notes, not verified reproducible code assets within the repository.
- **Implemented Degradation Functions (19 discrete effects):**
  1. Low-pass filter (`apply_lowpass`)
  2. High-pass filter (`apply_highpass`)
  3. Band-pass filter (`apply_bandpass`)
  4. Peaking EQ / parametric cuts (`apply_peaking_eq`)
  5. Multi-band distortion / saturation (`apply_multiband_saturation`)
  6. Hard clipping (`apply_hard_clipping`)
  7. Soft clipping (`apply_soft_clipping`)
  8. Bitcrushing / bit-depth reduction (`apply_bitcrushing`)
  9. Additive Gaussian white noise (`apply_white_noise`)
  10. Additive pink noise (`apply_pink_noise`)
  11. Additive environmental noise (`apply_env_noise`)
  12. Synthetic room impulse response convolution (`apply_rir`)
  13. Microphone impulse response coloration (`apply_mic_ir`)
  14. Dynamic range compression (`apply_compression`)
  15. MP3 perceptual lossy compression (`apply_mp3_compression`)
  16. AAC perceptual lossy compression (`apply_aac_compression`)
  17. Wow and flutter analog pitch modulation (`apply_wow_flutter`)
  18. Stereo field narrowing / mono collapse (`apply_stereo_narrowing`)
  19. Phase invert and comb coloration (`apply_phase_distortion`)

---

## 4. Text Prompt Conditioning & CFG Training Dropout

- **Source File:** `ext/SonicMaster/train_ptload_inference.py:492–500`.
- **Code Fact (Conditional Requirement):**
  - Text prompt dropout and replacement with `alt_text` occur **only when** `args.text_cfg` is explicitly enabled:
    ```python
    492	                if args.text_cfg:
    493	                    for text_i, cur_text in enumerate(text):
    494	                        text_dice=random.random()
    495	                        if text_dice<0.1: #10% chance
    496	                            text[text_i]=""
    497	                        elif text_dice>0.9: #10% chance
    498	                            text[text_i]=random.choice(generic_prompts) #5 prompts to choose
    499	                        elif text_dice<0.5: #40/40 prompt1 or prompt2 from dataset
    500	                            text[text_i]=alt_text[text_i]
    ```
  - Under `if args.text_cfg:`:
    - 10% probability: Empty prompt `""` (for classifier-free unconditional training).
    - 10% probability: Random selection from 5 `generic_prompts`.
    - 40% probability (`0.1 <= dice < 0.5`): `alt_text` (alternative prompt from dataset).
    - 40% probability (`0.5 <= dice <= 0.9`): Original primary `text` is retained.
  - When `args.text_cfg` is False, the primary `text` is passed without dropout.
