# AG_LEARNING_NOTES — SC203 Antigravity Research & Audit Foundations

## 1. Dự án SC203 trong 8 dòng
1. **Mục tiêu:** Tái hiện, kiểm định (audit) và cải tiến mô hình mastering âm nhạc **SonicMaster** (arXiv:2508.03448; code `AMAAI-Lab/SonicMaster` commit `ab32b2d`), viết bài báo khoa học.
2. **Phát hiện nền tảng (SkipChunk / K1):** Vòng lặp inference chính thức `while start < T` với chunk 30 s, stride 20 s khiến clip 30 s bị ép thêm chunk thứ hai (chứa 20 s đệm zero).
3. **Lệch pha VAE decode:** Oobleck VAE giải mã 645 frames × 2.048 hop = 1.320.960 mẫu, thiếu hụt 2.040 mẫu (≈ 46,26 ms ở 44.1 kHz) so với input 1.323.000 mẫu.
4. **Tổn thất định lượng:** Ghép crossfade 10 s theo index decoded bị lệch pha; trên 12 nguồn TRAIN, 10 s đuôi clip giảm nghiêm trọng: ΔPQ −0,293 [−0,469; −0,140], ΔViSQOL −0,166 [−0,227; −0,113].
5. **Chỉ đạo mentor (16/11/2026):** Tiếp tục tuyến SkipChunk, đọc sâu tài liệu liên quan, tìm các lỗi và mismatch train/inference khác "như SkipChunk" trong pipeline inference.
6. **Phân vai 2 tác tử:** Codex (GPT-6 Astra, max) phụ trách toàn bộ thực thi (Kaggle, engine, git, thống kê); Antigravity (Gemini 3.8 Flash-Lite) chỉ đọc và kiểm định.
7. **Nhiệm vụ Antigravity:** Audit mã nguồn chính thức và cross-repo, trích dẫn chính xác file:line, lập bản đồ tài liệu (literature map), kiểm tra tính nhất quán số liệu.
8. **Đích đến:** Đóng góp kỹ thuật vững chắc cho bài báo hội nghị (ISMIR/ICASSP/WASPAA 2027), chứng minh bằng khoảng tin cậy bootstrap cấp nguồn (source-level CI).

---

## 2. Vai trò Antigravity & Giao thức tệp (§5)
- **Ranh giới bất biến:** Antigravity chỉ ghi trong thư mục riêng `~/Documents/ChatGPT/sc203-ag-v26/`. Không bao giờ ghi, sửa, xóa, chạy lệnh git write trong repo Codex `~/Documents/ChatGPT/sc203/` hay bất kỳ thư mục nào khác. Tuyệt đối không chạm Kaggle, API keys, weights, audio datasets.
- **Quy tắc Single Writer:** Mỗi tệp chỉ có một bên ghi. Codex ghi yêu cầu tại `docs/v26/AG_REQUESTS.md` (hoặc AG tự chạy danh mục §6 nếu chưa có). Antigravity bàn giao kết quả qua `OUTBOX_AG.md`, `STATE_AG.md` (≤ 15 dòng) và `HANDOFF_AG.md` (≤ 1 trang).
- **Chống ảo giác (Anti-drift):** Chỉ tuyên bố đã đọc tệp nếu công cụ đã mở trong phiên hiện tại; ghi nhật ký `READ_LOG.md` kèm SHA256. Không bịa đặt đường dẫn tệp.

---

## 3. Chuẩn mực dẫn chứng (Evidence Format §4)
- **Mã nguồn:** `path:line-range` + trích dẫn verbatim từ output của công cụ (`sed -n` / `grep -n`) + commit hash của repo (`ab32b2d`).
- **Bài báo / Web:** URL hoặc arXiv ID + mục / số trang + trích dẫn verbatim ≤ 2 dòng.
- **Nhãn UNVERIFIED:** Mọi dữ kiện chưa kiểm tra tận mắt phải gắn nhãn **UNVERIFIED** độc lập.
- **Cấu trúc phát hiện:** Mỗi lỗi/mismatch phải nêu rõ: (1) Cơ chế xảy ra; (2) Vùng âm thanh / tần số / điều kiện chịu ảnh hưởng; (3) Phép thử ghép cặp (paired test) rẻ nhất cho Codex chạy.

---

## 4. Trả lời 6 câu hỏi kiểm tra (Quiz) với dẫn chứng file:line

### Câu 1: Tại sao clip 30 s lại nhận 2 chunks?
**Dẫn chứng:** `outputs/v25/provenance/upstream/infer_single.py:112–125` (commit `ab32b2d`):
```python
    fs = args.fs
    chunk_size = args.chunk_duration * fs
    overlap = args.overlap_duration * fs
    if overlap <= 0 or overlap >= chunk_size:
        raise ValueError("overlap_duration must be >0 and smaller than chunk_duration.")
    stride = chunk_size - overlap

    chunks = []
    start = 0
    T = audio.shape[1]
    while start < T:
        end = min(start + chunk_size, T)
        ch = audio[:, start:end]
        if ch.shape[1] < chunk_size:
            ch = torch.nn.functional.pad(ch, (0, chunk_size - ch.shape[1]))
        chunks.append(ch)
        start += stride
```
**Giải thích:** Với clip 30 s ở 44.1 kHz, $T = 1.323.000$ mẫu, `chunk_size` = $1.323.000$, `overlap` = $441.000$ (10 s), do đó `stride` = $882.000$ (20 s). 
- Bước 1: `start = 0 < T`, cắt đoạn $[0, 1.323.000]$ (đủ 30 s). Sau đó `start` tăng thành $882.000$.
- Bước 2: Điều kiện `while start < T` ($882.000 < 1.323.000$) **vẫn thỏa mãn**! Vòng lặp cắt tiếp đoạn $[882.000, 1.323.000]$ (chỉ có $441.000$ mẫu thật, tức 10 s cuối) và đệm zero $882.000$ mẫu còn lại (20 s zero) để đủ $1.323.000$ mẫu. Kết quả là tạo ra chunk thứ hai dư thừa.

### Câu 2: Decoder trả về bao nhiêu mẫu cho 30 s?
**Dẫn chứng:** `outputs/v25/provenance/upstream/infer_single.py:134,163` (commit `ab32b2d`):
```python
134:        z = vae.encode(batch).latent_dist.mode()  # [B, C, T']
...
163:        wav = vae.decode(result_latent.transpose(2, 1)).sample.cpu()  # [1, 2, T]
```
**Giải thích:** Với input 30 s ($1.323.000$ mẫu), VAE Oobleck mã hóa với tỷ lệ nén hop $2.048$ mẫu:
$\lfloor 1.323.000 / 2.048 \rfloor = 645$ khung latent ($T' = 645$).
Khi giải mã: $645 \times 2.048 = 1.320.960$ mẫu.
Thiếu hụt chính xác: $1.323.000 - 1.320.960 = 2.040$ mẫu (tương đương $2.040 / 44.100 \approx 46,26$ ms ở 44.1 kHz).

### Câu 3: Nhánh pooled audio nhận gì trong training vs inference?
**Dẫn chứng Training:** `outputs/v25/provenance/upstream/official_model.py:524–531` (commit `ab32b2d`):
```python
524:        audio_cond_input=latents[:,:audio_seq_length // 3,:]
525:
526:        pooled_projection_audio = self.audio_cond(audio_cond_input.transpose(1,2)) # audio part of pooling, input [B,64,T]
527:
528:
529:        if self.training: #75% to drop the audio condition - we want the model to work with text primarily so it can get the first prediction very accurate
530:            mask = (torch.rand(pooled_projection_audio.size(0), device=pooled_projection_audio.device) > 0.75).float().unsqueeze(1)
531:            pooled_projection_audio = pooled_projection_audio * mask
```
**Dẫn chứng Inference:** `outputs/v25/provenance/upstream/official_model.py:422–427` (commit `ab32b2d`):
```python
422:        if audiocond_latents==None:
423:            pooled_projection_audio=torch.zeros_like(pooled_projection_text)
424:        else:
425:            pooled_projection_audio = self.audio_cond(audiocond_latents[:,:audio_seq_length // 3,:].transpose(1,2)) # audio part of pooling, input [B,64,T]
426:            if classifier_free_guidance: #CFG stack zeros with condition
427:                pooled_projection_audio=torch.cat([torch.zeros_like(pooled_projection_audio),pooled_projection_audio],dim=0) #CFG
```
**Khác biệt:** Trong training, `audio_cond_input` là 1/3 đầu của latent **âm thanh sạch (clean target)**, bị dropout ngẫu nhiên 75% (chỉ giữ 25%). Trong inference, chunk 1 (hoặc single chunk) truyền `audiocond_latents=None` nên nhánh này nhận **vector zero**; chunk 2+ nhận **đuôi output của model từ chunk trước** (sau khi VAE encode lại), vốn là âm thanh phục hồi chưa hoàn hảo, không phải clean target!

### Câu 4: Entrypoint nào dùng 100 bước Euler và prompt rỗng?
**Dẫn chứng:** `outputs/v25/provenance/upstream/inference_ptload_batch.py:277–292` (commit `ab32b2d`):
```python
277:            text = [""]*len(text)
278:
279:            inferred_result = model.inference_flow(
280:                deg_audio_latent,
281:                text,
282:                # audiocond_latents=audio_latent,
283:                audiocond_latents=None,
284:                num_inference_steps=100,
285:                timesteps=None,
286:                guidance_scale=1,
287:                duration=duration,
288:                seed=0,
289:                disable_progress=False,
290:                num_samples_per_prompt=1,
291:                callback_on_step_end=None,
292:                solver="Euler", #Euler or rk4
293:            )
```
Entrypoint là: `inference_ptload_batch.py`.

### Câu 5: Vị trí clamp trước carry nằm ở đâu?
**Dẫn chứng:** `outputs/v25/provenance/upstream/infer_single.py:165–168` (commit `ab32b2d`):
```python
165:        # Safety clamp to [-1, 1]
166:        wav = torch.clamp(wav, -1.0, 1.0)
167:        decoded_chunks.append(wav)
168:
169:        # Carry last overlap as conditioning (back on device)
170:        last = wav[:, :, -overlap:].to(device)
171:        prev_cond = vae.encode(last).latent_dist.mode().transpose(1, 2)  # [1, T', C]
```
`torch.clamp(wav, -1.0, 1.0)` nằm tại dòng 166 ngay trước khi trích xuất đoạn `last` (dòng 170) để encode thành `prev_cond`. 
*(Lưu ý: trong `inference_fullsong.py:255–260` lại KHÔNG có dòng clamp này).*

### Câu 6: Dòng nào trong inference chú thích (comment out) random latent?
**Dẫn chứng:** `outputs/v25/provenance/upstream/official_model.py:452–453` (commit `ab32b2d`):
```python
452:        # latents = torch.randn(num_samples_per_prompt, self.audio_seq_len, 64)
453:        # weight_dtype = latents.dtype
```
Thay vì sinh random noise, hàm `inference_flow` lấy trực tiếp `latents` đầu vào (chính là degraded audio latent `z_in`).
