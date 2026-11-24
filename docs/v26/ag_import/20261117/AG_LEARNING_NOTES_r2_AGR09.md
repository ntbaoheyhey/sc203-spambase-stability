# AG_LEARNING_NOTES_r2.md — Revised Foundation Notes (AGR-05)

*Revised on 2026-11-17 following verification feedback in `docs/v26/AG_VERIFY_LOG.md` (addressing line citation shifts in Q3, Q5 and adding architectural trace for Q2).*
*Reference commit for upstream code: `ab32b2d` (identical to HEAD).*
*Source path shorthand: `U/` = `outputs/v25/provenance/upstream/` in Codex worktree `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/`.*

---

## 1. Project in 8 Lines

1. **Project Identity:** SC203 investigates music restoration and mastering via the open flow-matching model SonicMaster (arXiv:2508.03448).
2. **Core Discovery ("SkipChunk"):** The official chunking loop (`while start < T`) redundantly processes an extra zero-padded chunk on 30s clips.
3. **Seam Alignment Defect:** AutoencoderOobleck downsamples by 2,048, yielding 645 frames ($1,320,960$ samples), falling short of $1,323,000$ by 2,040 samples (46.26 ms).
4. **Perceptual Degradation:** Misaligned crossfade stitching degrades audio tail quality on 12 TRAIN sources (PQ −0.2931, ViSQOL −0.1660).
5. **Research Agenda:** Discover inference and pipeline defects "like SkipChunk" across official and related codebases without retraining weights.
6. **Scientific Rigor:** Hypotheses are evaluated via paired arms, bootstrap confidence intervals, and clean experimental protocols.
7. **Role of Antigravity:** Read-only auditor of code, configurations, datasets, and literature; no execution, training, or git writing in the main worktree.
8. **Deliverables:** Verified factual audits, cross-model comparison matrices, dataset provenance, and literature drafts.

---

## 2. Antigravity Role and File Protocol (§5)

- **Execution Boundary:** Antigravity operates strictly within `~/Documents/ChatGPT/sc203-ag-v26/`. Main worktree is strictly read-only.
- **Single-Writer Protocol:** Codex writes instructions in `docs/v26/AG_REQUESTS.md`. Antigravity posts results in `OUTBOX_AG.md`, `STATE_AG.md`, and `HANDOFF_AG.md`.
- **Spot-Check Standard:** Every claim requires exact `file:line` citations verified by `nl -ba` on disk, verbatim code snippets, and repo commits.
- **Verification Labeling:** Claims lacking empirical/trace verification are labeled **UNVERIFIED**.

---

## 3. Evidence and Citation Standard (§4)

- **Code Evidence:** Exact `nl -ba` line ranges, verbatim code snippets from local clones, and pinned git SHA (`ab32b2d`).
- **Paper Evidence:** Canonical URL/arXiv ID, specific section/page, verbatim quotes $\le 2$ lines.
- **Reporting Format:** Description of mechanism, affected audio region/condition, and cheapest paired test (<1 GPU-h).

---

## 4. Foundation Quiz (6 Core Questions with Exact `nl -ba` Verification)

### Q1: Why does a 30s clip get two chunks?
- **File & Lines:** `U/infer_single.py:110–125` (also `U/inference_fullsong.py:173–188`).
- **Exact Verbatim Code (`nl -ba`):**
```python
   110	    overlap = args.overlap_duration * fs
   111	    if overlap <= 0 or overlap >= chunk_size:
   112	        raise ValueError("overlap_duration must be >0 and smaller than chunk_duration.")
   113	    stride = chunk_size - overlap
   114	
   115	    chunks = []
   116	    start = 0
   117	    T = audio.shape[1]
   118	    while start < T:
   119	        end = min(start + chunk_size, T)
   120	        ch = audio[:, start:end]
   121	        if ch.shape[1] < chunk_size:
   122	            ch = torch.nn.functional.pad(ch, (0, chunk_size - ch.shape[1]))
   123	        chunks.append(ch)
   124	        start += stride
```
- **Mechanism:** For a 30s audio at $f_s = 44,100$ Hz, $T = 1,323,000$ samples. With `chunk_size = 1,323,000` (30s) and `overlap = 441,000` (10s), `stride = 882,000` (20s).
  - Iteration 1: `start = 0 < 1,323,000`. `ch = audio[:, 0:1,323,000]`. Full chunk appended. `start` advances to $0 + 882,000 = 882,000$.
  - Iteration 2: `start = 882,000 < 1,323,000` is **True**. `ch = audio[:, 882,000:1,323,000]` has 441,000 samples (10s). It is zero-padded with 882,000 zeros (20s) up to `chunk_size`.
  - Iteration 3: `start` becomes $882,000 + 882,000 = 1,764,000 \ge 1,323,000$, terminating the loop.
  - Result: Exactly 2 chunks generated instead of 1.

---

### Q2: How many samples does the decoder return for 30s, and why?
- **File & Lines:** `U/infer_single.py:163` (decode call) and `tangoflux_config.yaml:29–30`.
- **Architectural Config Trace:** `stable_audio_tools/configs/model_configs/autoencoders/stable_audio_2_0_vae.json:13,24,34` (Oobleck autoencoder).
- **Exact Verbatim Code (`nl -ba`):**
```python
   163	        wav = vae.decode(result_latent.transpose(2, 1)).sample.cpu()  # [1, 2, T]
```
Config in `tangoflux_config.yaml:29–30`:
```yaml
    audio_seq_len: 645
    max_duration: 30
```
VAE Architecture Config in `stable_audio_2_0_vae.json:13,24,34`:
```json
    "strides": [2, 4, 4, 8, 8],
    "downsampling_ratio": 2048,
```
- **Mechanism:**
  - Autoencoder downsampling ratio is product of convolutional strides: $2 \times 4 \times 4 \times 8 \times 8 = 2,048$.
  - For a 30s signal ($1,323,000$ samples), integer frame length is $\lfloor 1,323,000 / 2,048 \rfloor = 645$ frames.
  - The latent space sequence length is fixed at `audio_seq_len = 645`.
  - Upon decoding, each latent frame expands by the upsampling factor 2,048:
    $$\text{Decoded samples} = 645 \times 2,048 = 1,320,960 \text{ samples}$$
  - Shortfall: $1,323,000 - 1,320,960 = 2,040$ samples.
  - At 44.1 kHz, $2,040 / 44,100 \text{ s} \approx 0.0462585 \text{ s} \approx 46.26 \text{ ms}$.

---

### Q3: What does the pooled audio branch receive in training vs inference?
- **File & Lines:**
  - Inference: `U/official_model.py:421–426`.
  - Training: `U/official_model.py:524–531`.
- **Exact Verbatim Code (`nl -ba`):**
Inference (`U/official_model.py:421–426`):
```python
   421	        if audiocond_latents==None:
   422	            pooled_projection_audio=torch.zeros_like(pooled_projection_text)
   423	        else:
   424	            pooled_projection_audio = self.audio_cond(audiocond_latents[:,:audio_seq_length // 3,:].transpose(1,2)) # audio part of pooling, input [B,64,T]
   425	            if classifier_free_guidance: #CFG stack zeros with condition
   426	                pooled_projection_audio=torch.cat([torch.zeros_like(pooled_projection_audio),pooled_projection_audio],dim=0) #CFG
```
Training (`U/official_model.py:524–531`):
```python
   524	        audio_cond_input=latents[:,:audio_seq_length // 3,:]
   525	
   526	        pooled_projection_audio = self.audio_cond(audio_cond_input.transpose(1,2)) # audio part of pooling, input [B,64,T]
   527	
   528	
   529	        if self.training: #75% to drop the audio condition - we want the model to work with text primarily so it can get the first prediction very accurate
   530	            mask = (torch.rand(pooled_projection_audio.size(0), device=pooled_projection_audio.device) > 0.75).float().unsqueeze(1)
   531	            pooled_projection_audio = pooled_projection_audio * mask
```
- **Discrepancy:**
  - Training feeds `latents` (the ground-truth **clean** target latent), taking the first third ($645 // 3 = 215$ frames, ~10s). With probability 0.75, it drops it to zero (only 25% kept).
  - Inference chunk 1 passes `audiocond_latents=None`, generating all zeros.
  - Inference chunk 2+ passes `prev_cond`, which is the **tail** (last 10s) of previous decoded output, re-encoded.

---

### Q4: Which entrypoint uses 100 Euler steps and an empty prompt?
- **File & Lines:** `U/inference_ptload_batch.py:277–293`.
- **Exact Verbatim Code (`nl -ba`):**
```python
   277	            text = [""]*len(text)
   278	
   279	            inferred_result = model.inference_flow(
   280	                deg_audio_latent,
   281	                text,
   282	                # audiocond_latents=audio_latent,
   283	                audiocond_latents=None,
   284	                num_inference_steps=100,
   285	                timesteps=None,
   286	                guidance_scale=1,
   287	                duration=duration,
   288	                seed=0,
   289	                disable_progress=False,
   290	                num_samples_per_prompt=1,
   291	                callback_on_step_end=None,
   292	                solver="Euler", #Euler or rk4
   293	            )
```
- **Discrepancy:** Overrides prompt with empty string `[""]`, sets `num_inference_steps=100` (paper default is 10 steps), and omits carry conditioning entirely (`audiocond_latents=None`).

---

### Q5: Where is the clamp before carry?
- **File & Lines:** `U/infer_single.py:163–171` (clamped) vs `U/inference_fullsong.py:255–261` (unclamped).
- **Exact Verbatim Code (`nl -ba`):**
`U/infer_single.py:163–171`:
```python
   163	        wav = vae.decode(result_latent.transpose(2, 1)).sample.cpu()  # [1, 2, T]
   164	        # Safety clamp to [-1, 1]
   165	        wav = torch.clamp(wav, -1.0, 1.0)
   166	        decoded_chunks.append(wav)
   167	
   168	        # Carry last overlap as conditioning (back on device)
   169	        last = wav[:, :, -overlap:].to(device)
   170	        prev_cond = vae.encode(last).latent_dist.mode().transpose(1, 2)  # [1, T', C]
   171	
```
`U/inference_fullsong.py:255–261`:
```python
   255	                decoded_wave = vae.decode(result_latent.transpose(2, 1)).sample.cpu()  # [1, 2, T]
   256	                decoded_chunks.append(decoded_wave)
   257	
   258	                # Get last 10 seconds of waveform → re-encode as latent
   259	                last_10_sec = decoded_wave[:, :, -overlap_size:].to(device)
   260	                prev_cond_latent = vae.encode(last_10_sec).latent_dist.mode().transpose(1,2)  # [1, C, T'] ->[1, T', C] 
   261	
```
- **Discrepancy:** `infer_single.py` applies `torch.clamp(wav, -1.0, 1.0)` at line 165 before slicing the tail for carry re-encoding at lines 169–170. `inference_fullsong.py` completely lacks clamping before carry and before FLAC export, allowing out-of-range floats to distort latents.

---

### Q6: Which inference line comments out the random latent?
- **File & Lines:** `U/official_model.py:452–453`.
- **Exact Verbatim Code (`nl -ba`):**
```python
   452	        # latents = torch.randn(num_samples_per_prompt, self.audio_seq_len, 64)
   453	        # weight_dtype = latents.dtype
```
- **Mechanism:** In `official_model.py:356`, `latents` is the formal parameter passed into `inference_flow` (representing `chunk_latent` in `infer_single.py:141` or `deg_audio_latent` in `inference_ptload_batch.py:280`). Lines 452–453 comment out Gaussian noise latent initialization (`# latents = torch.randn(...)`). Consequently, the flow trajectory starts directly from the caller's input latent (transferred to device at line 467: `latents = latents.to(device)`). Under deterministic ODE solvers (Euler) and VAE `mode()`, inference across random seeds produces identical output (zero seed variance).

---

## 5. Summary of Citation Revisions (AGR-05 Compliance)

| Item | Previous Citation (`AG_LEARNING_NOTES.md`) | Verified Citation (`AG_LEARNING_NOTES_r2.md`) | Correction Applied |
|---|---|---|---|
| Q1 | `infer_single.py:112–125` | `U/infer_single.py:110–125` | Includes full stride and while condition definition |
| Q2 | `infer_single.py:134,163` | `U/infer_single.py:163` + config trace | Added `stable_audio_2_0_vae.json` strides `[2,4,4,8,8]` downsampling ratio 2048 & `tangoflux_config.yaml:29–30` |
| Q3 | `official_model.py:422–427` vs `524–531` | `U/official_model.py:421–426` vs `524–531` | Fixed line offset (lines 421–426) |
| Q4 | `inference_ptload_batch.py:277–292` | `U/inference_ptload_batch.py:277–293` | Verified exact line bounds (277 empty text, 284 steps, 292 solver) |
| Q5 | `infer_single.py:165–168` | `U/infer_single.py:163–171` vs `fullsong:255–261` | Clarified line 165 clamp, line 169 slice, line 170 encode |
| Q6 | `official_model.py:452–453` | `U/official_model.py:452–453` | Verified exact line numbers |
