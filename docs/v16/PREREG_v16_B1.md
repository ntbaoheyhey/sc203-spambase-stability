# PREREG v16 B1 — khóa trước kết quả mới

UTC: 20261108T162135Z

## Phạm vi và quyền

Chỉ SonicMaster official train/val/test. run1400 là baseline GPU chính; R2-alt474 là kiểm soát thiết bị. Toàn474 và P1-full329 đều thuộc official test, chỉ mô tả/thăm dò, cấm chọn/tune. Chọn tham số trên official val. WS5 cần Step0 PASS, WS4 và G-R đã commit. B1-0/B1-C là công thức cố định được cho phép chấm test trước freeze; các biến thể chọn tham số chỉ chấm một lần sau FROZEN_SELECTION_v16 commit. Không chạy PRE-COMP vì không tồn tại.

## WS3 verbatim

 B1 parameter-free on test, locked protocol (CPU, no selection)
**Primary data:** run1400 X, V, S, C.

**Fallback if F1 is blank:** cohort 474 R2-alt.
- S already exists (MPS). Compute **V = VAE roundtrip of X on the same device (MPS)** with the SonicMaster checkpoint's own autoencoder: encode → decode, no flow steps. Cost: Mac only, no T4.
- Label everything "MPS device; official test; parameter-free; no selection".

**Step 0, sanity checks (must pass before B1 numbers are computed; write `docs/v16/B1_STEP0_CHECKS.md`):**
1. X, V, S, C share the same sample rate, channel count and length. Report the lag between X↔V and V↔S by cross-correlation per file. A |lag| > 1 sample in more than 1% of files is a blocker: fix the alignment, documented, then continue.
2. **Is VAE encode stochastic?** Encode the same file twice (and with two seeds) and compare latents and decodes. Determine whether SonicMaster conditions on the mean or on a sample, and whether run1400's V used the same path. If they differ, note the expected residual error.
3. **Mechanism check:** report mel-SSIM(S,V), mel-SSIM(S,X) and mel-SSIM(V,X). The hypothesis "S carries the same codec error as V" predicts S is closer to V than to X.

**B1 variants (locked now, before any numbers are seen):**
- **STFT:** Hann window 2048, hop 512, at the native sample rate (44.1 kHz; confirm it). Per channel L/R, eps = 1e-8 × max|V|, ratio clamp [1/30, 30]. These constants are fixed a priori; do not change them after seeing results. If one is technically impossible, document it and choose the nearest value **before** computing metrics.
- **B1-0 (magnitude transfer):** |Y| = |X| · |S| / |V|, using the phase of X, then iSTFT and trim to the length of X.
- **B1-C (complex transfer):** Y = X · (S / V) in the complex STFT domain, with the same clamp on the magnitude of the ratio.
- Nothing else is scored on test in WS3.

**Comparators in the same tables:**
- copy-input X;
- VAE roundtrip V;
- SonicMaster S;
- **0.5·X + 0.5·S** waveform blend (trivial-blend control);
- the teammate's post-hoc comparators, with coefficients fixed from their validation (not re-tuned): **blend α=0.1**, **VRG-residual λ=0.25**, **VRG-residual λ=1** (the additive form of B1);
- **oracle-best-of {X, S, B1-0, B1-C} per sample by mel-SSIM to C**, labelled **upper bound, not a method**.

**Metrics:**
- Table 3: FAD-CLAP (CPU v2), KL, mel-SSIM, Audiobox PQ.
- Table 1/2 attributes with the **canonical unified evaluator**.
- Plus MR-STFT and LSD.

**Breakdowns:**
- All, single, double and triple degradations;
- **per degradation type**, using the prompt/specifics fields.

**Statistics:**
- Per-source bootstrap 95% CIs for Δ(B1 − S) and Δ(B1 − X), with Holm correction across the pre-registered comparisons;
- the Pareto plot of fidelity (mel-SSIM) vs PQ.

**Fidelity budget decomposition (new analysis, valuable even if B1 loses):** per degradation type, report:
- Δ mel-SSIM from the codec: X → V;
- Δ from restoration relative to V: V → S;
- Δ recovered by B1.

Write `docs/v16/FIDELITY_BUDGET.md`.

**Write:**
- `docs/v16/PREREG_v16_B1.md`, committed **before** any metric is computed. Commit-SHA ordering must prove it.
- `docs/v16/B1_TEST_REPORT.md`, with the verdict against Section 7.


## Locked success criteria (copy into PREREG_v16_B1.md unchanged)
A B-variant **beats SonicMaster** on a test set if **all** hold:
1. mel-SSIM(B) − mel-SSIM(S): per-source bootstrap 95% CI lower bound > 0.
2. PQ(B) − PQ(S) ≥ −0.10 (point estimate). Also report the CI.
3. KL(B) ≤ 1.05 × KL(S).
4. B beats **both** copy-input X and the 0.5 blend on at least one fidelity metric among mel-SSIM, MR-STFT and LSD (CI-supported).
5. Reported for All **and** per degradation type, with no cherry-picking: every pre-registered breakdown is shown.
6. **Target-degradation guard** (the teammate's definition from VRG_PILOT_REPORT.md): mean normalized worsening of the degradation-specific attributes vs S is ≤ 0.02. Per-attribute worsening is ≤ 0.05 wherever the attribute has ≥10 samples and ≥5 sources; smaller groups are reported. Clip stays excluded until WS1 unifies the clipping evaluator.
7. B must beat **VRG-residual λ=1** on mel-SSIM or on the target guard without losing on the other. This is the proof that B1 is not just the additive residual.

Outcomes:
- **Partial win:** criteria 1–4 hold for a pre-registered subset of degradation types. This justifies B1-route, which must then be selected on val.
- **Stop B1 → B2/C:** mel-SSIM gain < 0.02 in every type, **or** PQ drop > 0.10 everywhere. The Fidelity Budget analysis is still delivered.


## Chi tiết triển khai tiền định

- STFT scipy/librosa Hann periodic, n_fft=win_length=2048, hop=512, center=True, pad_mode=constant; xử lý riêng L/R. eps theo max magnitude V của từng kênh/file; nếu V toàn0 dùng floor machine tiny và ghi cảnh báo. Complex division dùng phase(S)-phase(V), denominator max(abs(V),eps), clamp magnitude [1/30,30]; không sửa các hằng sau kết quả.
- Audio mới xuất clamp[-1,1] PCM16 như run1400, ghi tỷ lệ vượt biên trước clamp; không cân gain cho metric. Giữ float locally để audit. Nhánh B1-0 dùng phase X. Lưu mọi điều chỉnh alignment thành phiên bản mới, không ghi đè WAV gốc, không dùng C để căn chỉnh.
- Step0 lag: tương quan chéo normalized của mono trung bình và từng kênh, cửa sổ hoạt động, ghi đầy đủ phân bố/correlation/confidence; ngưỡng user |lag|>1 ở >1% là blocker, không nới gate. Sửa delay chỉ theo X/V/S, trước B1 metric.
- Seed thống kê 20261108, 1000 bootstrap source với mọi variants đi cùng nguồn. Holm trên so sánh B1-0/B1-C với S/X/blend0.5/residual1 cho từng metric và nhóm đã đăng ký; báo cả p thô và đã hiệu chỉnh, CI percentile và N nguồn. Không chọn phương pháp theo test.
- Guard target: trên mỗi thuộc tính lấy phần dương của chênh lỗi trung bình B-S, chia lỗi X trung bình; mean các thuộc tính hiện diện; guard riêng khi >=10 mẫu và >=5 nguồn. Mẫu số chọn ở official val và khóa cho selected-test; bảng parameter-free test báo thêm mẫu số test mô tả như định nghĩa, không tune. Clip chỉ đưa vào sau thống nhất evaluator.
- FAD n source-group: nominal100/200/400/700/1000/1400 không luôn chia hết7. Giữ nguyên nhóm7, dùng actual98/203/399/700/1001/1400 (14/29/57/100/143/200 nguồn), 5 seed cố định20261108..20261112. Báo cả nominal và actual, fit trên 1/actual_n, không ép intercept dương. Tái sử dụng embeddings run1400; chỉ gọi CPU-v2 nếu encoder/preprocess/device thật sự khớp v15, ngược lại giữ nhãn cache teammate và tách khỏi CPU-v2.
- Baseline evaluator parity >=50 mẫu, chọn50 đầu theo SHA256(sample_id+v16-parity); relative tolerance1e-6 như user, near-zero abs tolerance1e-12. Không chấm nhánh mới khi parity chưa đạt.
- Listening dùng B1-0 mặc định đã khóa trước test (không chọn best theo test); có thể bổ sung cả hai để nghe thăm dò.

## Verified / Assumed

Verified: protocol được người dùng cấp; dữ liệu light tìm thấy, chưa audit đầy đủ; chưa có metric B1v16. Assumed: cancellation của sai số codec và tính hiệu quả B1 chưa được chứng minh.
