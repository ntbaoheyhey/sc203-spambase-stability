# AUDIT_SONICMASTER — Official SonicMaster Codebase Audit (AGR-01)

Audit date: 2026-11-17 | Commit audited: `ab32b2d` (identical to `origin/main` HEAD)
Comparison `git log ab32b2d..HEAD`: 0 commits ahead/behind, `git diff --stat`: identical.

## 1. Executive Summary
Audit toàn diện mã nguồn chính thức `AMAAI-Lab/SonicMaster` xác nhận:
1. **Lỗi SkipChunk (K1)** và **lệch pha VAE decode (2.040 mẫu ≈ 46,26 ms)** tồn tại đồng thời trong cả `infer_single.py` và `inference_fullsong.py`, đã được người dùng độc lập báo cáo tại GitHub Issue #5.
2. **Không đồng nhất sâu sắc giữa 3 script inference**: `infer_single.py` có clamp [-1, 1], trong khi `inference_fullsong.py` và `inference_ptload_batch.py` hoàn toàn không clamp; `inference_ptload_batch.py` chạy 100 bước Euler với prompt rỗng (`text=[""]`), xóa bỏ điều khiển ngôn ngữ.
3. **Mâu thuẫn train vs inference (Train/Inference Mismatches)**:
   - Audio condition: Training dùng clean latent 1/3 đầu (giữ 25%), inference chunk 1 dùng zero, chunk 2+ dùng đuôi generated output.
   - CFG & Prompt: Training rụng prompt 10% để học unconditional, nhưng inference mặc định `guidance_scale=1.0` (tắt hoàn toàn CFG).
   - Timestep schedule: Code inference có comment nhầm lẫn khi cắt linspace, bỏ qua timestep 0.0 thay vì 1.0.

---

## 2. Checklist 16 Hạng mục Kiểm toán (Audited Items)

### Item 1: Chunk loop, chunk length, stride, overlap & stop condition (SkipChunk)
- **Trạng thái:** FOUND (Defect)
- **Bằng chứng:** `infer_single.py:112–125` & `inference_fullsong.py:173–187` (`ab32b2d`):
  ```python
  stride = chunk_size - overlap # 1,323,000 - 441,000 = 882,000
  while start < T:
      end = min(start + chunk_size, T)
      ch = audio[:, start:end]
      if ch.shape[1] < chunk_size: ch = torch.nn.functional.pad(ch, (0, chunk_size - ch.shape[1]))
      chunks.append(ch); start += stride
  ```
- **Cơ chế:** Với clip 30 s ($T = 1.323.000$), sau chunk 1 ($[0, T]$), `start` tăng lên $882.000 < T$. Vòng lặp ép thêm chunk 2 gồm 10 s audio thật ($441.000$ mẫu) và 20 s zero padding ($882.000$ mẫu).
- **Hệ quả:** 10 s đuôi clip bị xử lý lần hai với 2/3 context là số 0; kéo dài thời gian suy luận và làm suy giảm chất lượng âm thanh đuôi.
- **Phép thử rẻ nhất cho Codex:** Chạy paired inference trên 16 nguồn TRAIN giữa `OFFICIAL` (2 chunks) và `S_off` (dừng khi $end \ge T$, 1 chunk). Đo ViSQOL/PQ ở vùng $[20, 30]$ s.

### Item 2: Padding của chunk cuối (zeros vs reflect) và phân bố lúc train
- **Trạng thái:** FOUND (Defect & Mismatch)
- **Bằng chứng:** `infer_single.py:122–123`, `preencode_latents_acce2.py:27–29`, `utils.py:63–66` (`ab32b2d`):
  ```python
  if ch.shape[1] < chunk_size: ch = torch.nn.functional.pad(ch, (0, chunk_size - ch.shape[1]))
  ```
- **Cơ chế:** Đệm zero bên phải (`pad` với 0.0). Trong training (`preencode_latents_acce2.py:40`), dữ liệu là các đoạn Jamendo 30 s hoàn chỉnh; mô hình không được huấn luyện trên các đoạn chứa 20 s khoảng lặng liên tục.
- **Hệ quả:** Mô hình gặp phân bố dị thường (out-of-distribution), sinh nhiễu hoặc sụt giảm năng lượng âm thanh ở vùng đệm.
- **Phép thử rẻ nhất:** So sánh padding zero vs reflect padding hoặc loại bỏ hoàn toàn chunk đệm (SkipChunk).

### Item 3: Độ dài latent VAE vs input length & cắt output (Trim)
- **Trạng thái:** FOUND (Defect)
- **Bằng chứng:** `infer_single.py:134,163,185–197` (`ab32b2d`):
  ```python
  z = vae.encode(batch).latent_dist.mode() # hop 2048: 1,323,000 // 2048 = 645 frames
  wav = vae.decode(result_latent.transpose(2, 1)).sample.cpu() # 645 * 2048 = 1,320,960 samples
  ```
- **Cơ chế:** Thiếu hụt $1.323.000 - 1.320.960 = 2.040$ mẫu (≈ 46,26 ms ở 44.1 kHz). Cả `infer_single.py` và `inference_fullsong.py` đều **không trim** output về độ dài $T$ ban đầu. Output của 1 clip 30 s bị kéo dài thành $2.200.920$ mẫu (≈ 49,91 s).
- **Hệ quả:** Lệch clock $46,26$ ms tích lũy qua mỗi seam; file xuất dài hơn file gốc.
- **Phép thử rẻ nhất:** Đo độ dài waveform thực tế của output và kiểm tra lag xcorr qua các seam.

### Item 4: Crossfade / Stitching: hình dạng cửa sổ và căn chỉnh thời gian
- **Trạng thái:** FOUND (Defect)
- **Bằng chứng:** `infer_single.py:172–183` & `inference_fullsong.py:265–276` (`ab32b2d`):
  ```python
  alpha = torch.linspace(1.0, 0.0, steps=overlap).view(1, 1, -1)
  blended = prev * alpha + curr * (1.0 - alpha)
  ```
- **Cơ chế:** Ghép nối bằng linear crossfade theo chỉ mục mảng decoded (`-overlap:`, `:overlap`), không theo timeline thực của input. Vì decoded chunk thiếu 2.040 mẫu, điểm bắt đầu overlap bị kéo sớm 46,26 ms, trộn 2 tín hiệu lệch pha.
- **Hệ quả:** Hiện tượng lọc lược (comb filtering) và triệt tiêu pha tại vùng chuyển tiếp 10 s.
- **Phép thử rẻ nhất:** Paired test giữa ghép tuyến tính theo decoded index vs đặt chunk theo true input sample clock (`stitch=fix`).

### Item 5: Clamp và chuẩn hóa trước export và trước carry
- **Trạng thái:** FOUND (Inconsistency)
- **Bằng chứng:** `infer_single.py:166` vs `inference_fullsong.py:255–262` (`ab32b2d`):
  - `infer_single.py`: `wav = torch.clamp(wav, -1.0, 1.0)` trước khi carry và trước khi append.
  - `inference_fullsong.py`: Không có clamp. Tín hiệu vượt ngưỡng $[-1, 1]$ đi thẳng vào carry latent và xuất FLAC.
  - `utils.py:50`: `normalize_wav` được định nghĩa nhưng không script nào gọi.
- **Cơ chế:** Giá trị ngoại lai (outliers) trong `inference_fullsong.py` làm méo mó điều kiện carry chunk sau và gây clipping bão hòa khi ghi file.
- **Hệ quả:** Kết quả giữa `infer_single` và `inference_fullsong` sai khác nhau trên cùng một bài hát nếu có sample vượt 1.0.
- **Phép thử rẻ nhất:** Đếm số điểm chạm ngưỡng ($|x| > 1.0$) trước clamp trên TRAIN cohort; so sánh output khi có và không có clamp.

### Item 6: Điều kiện tiếp nối (Carry conditioning)
- **Trạng thái:** FOUND (Mechanism)
- **Bằng chứng:** `infer_single.py:170–171` (`ab32b2d`):
  ```python
  last = wav[:, :, -overlap:].to(device)
  prev_cond = vae.encode(last).latent_dist.mode().transpose(1, 2)
  ```
- **Cơ chế:** Trích 10 s đuôi của waveform vừa giải mã từ chunk trước, mã hóa lại thành 215 khung latent để làm condition cho chunk sau.
- **Hệ quả:** Dùng âm thanh đã qua xử lý (restored audio) thay vì clean reference; nếu chunk trước bị lỗi/lệch pha, lỗi sẽ lan truyền sang chunk tiếp theo.
- **Phép thử rẻ nhất:** Ablation carry: so sánh giữa carry output tail vs carry degraded input vs zero conditioning.

### Item 7: Nhánh Pooled Audio: Train vs Inference mismatch
- **Trạng thái:** FOUND (Mismatch)
- **Bằng chứng:** `model.py:524–531` (Train) vs `model.py:422–427` (Infer) (`ab32b2d`):
  - Train: `audio_cond_input = latents[:,:audio_seq_length // 3,:]` (1/3 đầu của clean target latent), dropout 75% (`mask = (torch.rand(...) > 0.75)`).
  - Infer: Chunk 1 nhận `torch.zeros_like(...)`; Chunk 2+ nhận encode từ đuôi output của mô hình.
- **Cơ chế:** Mô hình được huấn luyện để nhận điều kiện từ âm thanh sạch, nhưng khi inference chunk 1 không có điều kiện (zeros), còn chunk 2+ nhận âm thanh tự hồi quy từ mô hình.
- **Hệ quả:** Mismatch phân bố điều kiện giữa train và inference.
- **Phép thử rẻ nhất:** Thử nghiệm đưa 1/3 đầu của degraded input audio vào pooled audio branch tại chunk 1.

### Item 8: Text prompts: train dropout vs inference prompts rỗng
- **Trạng thái:** FOUND (Mismatch & Inconsistency)
- **Bằng chứng:** `train_ptload_inference.py:494–500` vs `inference_ptload_batch.py:277` (`ab32b2d`):
  - Train: 10% prompt rỗng `""`, 10% generic prompt, 40% `alt_text`, 40% primary `text`.
  - `inference_ptload_batch.py`: Ép cứng `text = [""]*len(text)` (100% prompt rỗng).
  - `infer_single.py`: Mặc định `"Improve the sound of this music."`.
- **Cơ chế:** `inference_ptload_batch.py` vô hiệu hóa hoàn toàn nhánh text conditioning của FLAN-T5.
- **Hệ quả:** Chất lượng phục hồi và độ bám sát yêu cầu suy giảm khi inference bằng prompt rỗng.
- **Phép thử rẻ nhất:** Chạy paired test giữa empty prompt `""` vs generic prompt vs specific text prompt trên cùng một tập dữ liệu.

### Item 9: Giá trị Duration conditioning lúc train vs inference
- **Trạng thái:** FOUND (Mismatch)
- **Bằng chứng:** `train_ptload_inference.py:524–526` vs `infer_single.py:149` (`ab32b2d`):
  - Trong `infer_single.py`, `duration=args.chunk_duration` (luôn là 30 s).
- **Cơ chế:** Ở chunk 2 bị pad (chỉ có 10 s audio thật), mô hình vẫn nhận điều kiện `duration=30`.
- **Hệ quả:** Embedding duration không phản ánh độ dài thực của tín hiệu hữu ích trong chunk.
- **Phép thử rẻ nhất:** Truyền `duration=10` cho chunk 2 (với độ dài thật 10 s) và kiểm tra output.

### Item 10: Timestep schedule & hướng tích phân Euler
- **Trạng thái:** FOUND (Bug in code / Schedule discrepancy)
- **Bằng chứng:** `model.py:443–448` (`ab32b2d`):
  ```python
  timesteps = torch.linspace(1.0, 0.0, num_inference_steps+1)
  dt = timesteps[0] - timesteps[1] # dt > 0
  timesteps = timesteps[:-1] #so that we avoid taking a timestep of 1.0
  ```
- **Cơ chế:** Comment ghi tránh bước 1.0, nhưng lát cắt `timesteps[:-1]` trên dải từ 1.0 về 0.0 thực chất lại **bỏ qua giá trị 0.0**, giữ lại giá trị 1.0! Tích phân Euler đi từ $t=1.0$ đến $t=dt$, cộng dồn $dt \times v$.
- **Hệ quả:** Điểm kết thúc của quỹ đạo flow không chạm tới $t=0.0$ tuyệt đối.
- **Phép thử rẻ nhất:** Thử nghiệm schedule chuẩn `torch.linspace(1.0, 0.0, num_steps)` bao gồm cả điểm mút 0.0 hoặc dịch schedule.

### Item 11: Classifier-Free Guidance (CFG): mặc định tắt
- **Trạng thái:** FOUND (Configuration Defect)
- **Bằng chứng:** `infer_single.py:46`, `model.py:354` (`ab32b2d`):
  ```python
  classifier_free_guidance = guidance_scale > 1.0
  ```
- **Cơ chế:** `guidance_scale` mặc định là `1.0`. Khi đó `classifier_free_guidance = False`, nhánh unconditional bị bỏ qua hoàn toàn, CFG không hoạt động.
- **Hệ quả:** Mô hình không tận dụng được năng lực tách biệt text/audio mà nó đã học được từ 10% prompt dropout trong quá trình training.
- **Phép thử rẻ nhất:** Thử nghiệm quét `guidance_scale` từ 1.0, 1.5, 2.0, 3.0 trên TRAIN cohort.

### Item 12: VAE mode() vs sample() & Scaling constants
- **Trạng thái:** FOUND (Verified Fact)
- **Bằng chứng:** `preencode_latents_acce2.py:70` & `infer_single.py:134` (`ab32b2d`):
  Cả train và inference đều sử dụng `latent_dist.mode()`. Không có scaling constant bổ sung nào cho AutoencoderOobleck.
- **Cơ chế:** Quá trình mã hóa hoàn toàn tất định (deterministic), không có nhiễu lấy mẫu từ phân bố hậu nghiệm.
- **Hệ quả:** `mode()` đảm bảo tính lặp lại tốt, nhưng triệt tiêu tính ngẫu nhiên của generative model.
- **Phép thử rẻ nhất:** Thử nghiệm `latent_dist.sample()` với fixed seeds.

### Item 13: Input loading & normalisation (normalize_wav không được dùng)
- **Trạng thái:** FOUND (Defect)
- **Bằng chứng:** `infer_single.py:93–105` vs `utils.py:50–53` (`ab32b2d`):
  Hàm `normalize_wav` định nghĩa bỏ DC và peak về 0.5, nhưng hoàn toàn không được gọi trong loader.
- **Cơ chế:** Đầu vào được giữ nguyên biên độ gốc từ file. Nếu đầu vào có gain quá nhỏ hoặc quá lớn, mô hình xử lý không đúng dải động tối ưu.
- **Hệ quả:** Output có thể bị sụt giảm độ lớn hoặc bị méo clipping.
- **Phép thử rẻ nhất:** Paired test giữa raw input vs peak normalization về -1 dBFS vs LUFS normalization (-14 LUFS).

### Item 14: Precision (FP32/TF32) và tính tất định (Seed vô hiệu)
- **Trạng thái:** FOUND (Verified Defect)
- **Bằng chứng:** `model.py:452–453` (`ab32b2d`):
  ```python
  # latents = torch.randn(num_samples_per_prompt, self.audio_seq_len, 64)
  # weight_dtype = latents.dtype
  ```
- **Cơ chế:** Dòng sinh nhiễu Gaussian ngẫu nhiên bị comment out; `latents` khởi đầu trực tiếp bằng `z_in` (degraded latent). Do đó, với `mode()` và Euler solver, thay đổi `seed` hoàn toàn không làm đổi kết quả!
- **Hệ quả:** Phân tích độ nhạy theo seed (seed floor) cho phương sai xấp xỉ 0.
- **Phép thử rẻ nhất:** Chạy 2 lần cùng input với seed 0 vs seed 42, kiểm tra diff SHA256 hoặc RMSE (sẽ bằng 0).

### Item 15: Export format, subtype và clipping
- **Trạng thái:** FOUND (Defect)
- **Bằng chứng:** `infer_single.py:189–197` vs `inference_fullsong.py:280` (`ab32b2d`):
  Không chỉ định `subtype` trong `sf.write`. Trên FLAC hoặc WAV không subtype, dữ liệu float có thể bị ép kiểu PCM_16 hoặc gây clipping.
- **Cơ chế:** Trong `inference_fullsong.py`, do không có clamp trước khi save, mọi giá trị ngoài $[-1, 1]$ bị wrap/clip tùy thuộc backend libsndfile.
- **Hệ quả:** Méo phi tuyến nghiêm trọng tại các đỉnh biên độ cao.
- **Phép thử rẻ nhất:** Kiểm tra subtype header thực tế và kiểm tra bit-depth/clipping trên file xuất.

### Item 16: Số bước giải Euler: 10 bước vs 100 bước
- **Trạng thái:** FOUND (Inconsistency)
- **Bằng chứng:** `infer_single.py:44` (default 10) vs `inference_ptload_batch.py:284` (`num_inference_steps=100`) (`ab32b2d`).
- **Cơ chế:** Hai script chính thức dùng số bước solver chênh lệch gấp 10 lần (10 bước vs 100 bước).
- **Hệ quả:** Sai số tích phân Euler ở 10 bước lớn hơn 100 bước; thời gian tính toán chênh lệch 10x.
- **Phép thử rẻ nhất:** Thử nghiệm quét số bước Euler: 10, 20, 50, 100 bước trên TRAIN cohort.
