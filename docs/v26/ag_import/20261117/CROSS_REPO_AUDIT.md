# CROSS_REPO_AUDIT — Cross-Repository Inference & Chunking Audit (AGR-02)

Audit date: 2026-11-17 | Scope: 8 open audio generative & restoration models

## 1. Executive Summary & Cross-Repo Patterns
Audit trên 8 mô hình âm thanh mã nguồn mở làm rõ một phát hiện quan trọng cho bài báo SC203:
1. **Lỗi vòng lặp chunk dư (Redundant chunk loop)** là một **bẫy phổ biến (common pitfall)** trong cộng đồng AI âm thanh khi chuyển từ xử lý fixed-length sang long-form. Cả SonicMaster, AudioSR và resemble-enhance đều dùng chung dạng lặp `while start < T` hoặc `range(0, T, hop)`, dẫn đến việc một clip có độ dài đúng bằng kích thước chunk vẫn bị sinh thêm một chunk thứ hai chứa đầy zero-padding.
2. **Tuy nhiên, các mô hình khác đã tự bảo vệ (mitigated) hoặc thiết kế chuẩn (correct)**:
   - **Apollo (`JusperLee/Apollo`)**: Nhận thức rõ ràng lỗi này và ghi rõ trong docstring `chunk_starts`: *"Return starts that cover the signal without a redundant final chunk"*, đồng thời cảnh báo *"padding with silence measurably degrades the output near it"*.
   - **Demucs (`facebookresearch/demucs`)**: Chuẩn mực vàng về overlap-add (OLA); chia stride chuẩn, gán trọng số tam giác và **chuẩn hóa chia cho `sum_weight`**, bảo toàn năng lượng và độ dài tuyệt đối.
   - **TangoFlux (`declare-lab/TangoFlux`)**: Model gốc của SonicMaster luôn **cắt đuôi (trim)** về đúng thời lượng yêu cầu (`waveform_end = int(duration * sr)`). SonicMaster đã loại bỏ dòng trim này trong quá trình chuyển hóa code!
   - **AudioSR**: Dù dính vòng lặp chunk dư, AudioSR lưu `original_lengths[i]` và cắt bỏ phần đệm zero sau khi giải mã, đồng thời chuẩn hóa loudness bằng `pyln.Meter`.
   - **resemble-enhance**: Dùng tương quan chéo (`compute_offset`) để căn chỉnh lệch pha động giữa 2 chunk trước khi fade, và cắt `signal = signal[:length]`.
3. **SonicMaster là mô hình duy nhất mắc cùng lúc TẤT CẢ các lỗi**: sinh chunk dư + đệm zero 20 s + decode thiếu 2.040 mẫu + không trim output + ghép crossfade lệch clock 46,26 ms + carry output lỗi sang chunk sau.

---

## 2. Bảng Ma trận So sánh Liên Repo (Cross-Repo Audit Matrix)

| Repo & Commit | Entrypoint (File:Line) | Chunk / Stride / Overlap | Last-chunk Padding | Decode-length Handling | Stitch Method & Alignment | Redundant Last Chunk? | Clamp / Normalise | Carry Conditioning | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| **SonicMaster** `ab32b2d` | `infer_single.py:112–183` | 30 s / 20 s / 10 s | Right zero-pad (20 s zero) | 645 frames × 2048 = 1.320.960 (-2.040 samples). Không trim. | Linear crossfade theo index decoded (lệch pha 46,26 ms) | **YES** (clip 30 s tạo 2 chunks) | `infer_single`: clamp [-1, 1]. `fullsong`: không clamp. | Carry 10 s đuôi output (re-encoded) | **DEFECT** (SkipChunk + lệch clock + carry drift) |
| **Demucs** `e976d93` | `demucs/apply.py:260–305` | Segment (8 s) / `(1-ovlp)*seg` / 25% | TensorChunk padding theo demand | Time-domain conv/U-Net giữ chính xác độ dài input | Trọng số tam giác, **chia chuẩn hóa `sum_weight`** | **NO** (`range(0, length, stride)`) | Chia cho `sum_weight` | Không (time-equivariant) | **CORRECT** (Reference chuẩn overlap-add) |
| **Apollo** `e84bca` | `inference.py:118–221` | Configurable (e.g. 10 s) / hop / ovlp 1.0 s | Đệm bằng audio xung quanh; cảnh báo đệm silence gây hỏng | Giữ `valid_samples = end - start`; kiểm tra shape | Overlap-add tuyến tính, **chia chuẩn hóa `weight_sum`** | **NO** (`while starts[-1] + chunk < T`) | Chia cho `weight_sum`; export FLOAT | Không (stateless restoration) | **CORRECT** (Đã chủ động chặn lỗi chunk dư) |
| **TangoFlux** `164420f` | `tangoflux/__init__.py:60–64` | Single-pass (10 s - 30 s). Không multi-chunk. | Không có chunk loop | **Trim về duration**: `wave[:, :waveform_end]` | N/A (đơn chunk) | **NO** (chỉ sinh 1 lần) | Không | Không | **CORRECT** (TangoFlux có trim, SonicMaster bỏ trim) |
| **stable-audio-tools** `3241adb` | `autoencoders.py:986–1040` | 128 latents / hop 96 / 32 latents overlap | Neo chunk cuối về đuôi signal: `total - chunk_size` (không pad zero) | Đơn vị latent frame đồng bộ với downsampling ratio | Cắt bỏ nửa overlap ở cạnh trong giữa các chunk | **NO** (Nếu audio < chunk thì không chia) | Pretransform scaling | Inpainting/masking prefix | **CORRECT** (Xử lý biên không cần zero-pad) |
| **AudioSR** `d312fba` | `inference.py:76–140` | 5.12 s hoặc 10.24 s / hop / 10% overlap | Zero-pad, nhưng lưu `original_lengths[i]` | **Trim phần zero-pad**: `out[:, :num_samples_to_keep]` | Fade in/out linear crossfade theo true length | **YES** (`while start < len(audio)` sinh chunk dư) | Chuẩn hóa loudness `pyln.Meter` trước/sau | Không | **PARTIAL DEFECT** (Vòng lặp lỗi nhưng trim đã cứu) |
| **resemble-enhance** `8e97814` | `inference.py:80–115, 147–156` | 30 s / 29 s hop / 1 s overlap | Zero-pad nếu chunk < chunk_length | **Trim cuối**: `signal = signal[:length]` | Crossfade tuyến tính + **tính offset xcorr căn chỉnh lag** | **YES** (`range(0, dwav.shape[-1], hop)` sinh chunk dư) | Dynamic xcorr offset alignment | Không | **PARTIAL DEFECT** (Chunk dư nhưng bù lag và trim) |
| **VoiceFixer** `aae2253` | `voicefixer/base.py:116–139` | 30 s / 30 s stride / 0 s overlap | Slices up to end | Nối tensor trực tiếp `torch.cat(res, -1)` | Nối thô (không crossfade, không overlap) | **NO** (Dừng đúng chu kỳ) | Không | Không | **CRUDE** (Không có chunk dư nhưng tạo click biên) |

---

## 3. Phân tích Chi tiết Từng Mô hình Điển hình

### 3.1 Apollo (`JusperLee/Apollo`): Bằng chứng tác giả khác đã phát hiện và chặn lỗi
Tại `ext/Apollo/inference.py:118–124`:
```python
def chunk_starts(total_samples, chunk_samples, overlap_samples):
    """Return starts that cover the signal without a redundant final chunk."""
    hop_samples = chunk_samples - overlap_samples
    starts = [0]
    while starts[-1] + chunk_samples < total_samples:
        starts.append(starts[-1] + hop_samples)
    return starts
```
Và tại dòng 174–177:
> *"padding with silence measurably degrades the output near it."*

Tác giả Apollo chứng minh độc lập hai nhận định cốt lõi của SC203:
1. Điều kiện dừng phải là `starts[-1] + chunk_samples < total_samples` để không tạo ra chunk cuối thừa thãi khi tín hiệu đã được bao phủ.
2. Việc đệm khoảng lặng (zero-padding) trực tiếp làm hỏng chất lượng âm thanh đầu ra của mô hình neural restoration.

### 3.2 Demucs (`facebookresearch/demucs`): Chuẩn mực Overlap-Add
Tại `ext/demucs/demucs/apply.py:273–304`:
Demucs sử dụng trọng số tam giác đối xứng:
```python
weight = th.cat([th.arange(1, segment_length // 2 + 1, device=device),
                 th.arange(segment_length - segment_length // 2, 0, -1, device=device)])
weight = (weight / weight.max())**transition_power
```
Cộng dồn vào `out` và `sum_weight`, sau đó chia: `out /= sum_weight`.
Cơ chế này đảm bảo tổng năng lượng tại mọi vị trí overlap luôn bằng 1.0, không xảy ra sụt giảm hay dội âm lượng như trong Issue #1 của SonicMaster.

### 3.3 TangoFlux (`declare-lab/TangoFlux`): Dòng code bị SonicMaster bỏ quên
Tại `ext/TangoFlux/tangoflux/__init__.py:62–64`:
```python
wave = self.vae.decode(latents.transpose(2, 1)).sample.cpu()[0]
waveform_end = int(duration * self.vae.config.sampling_rate)
wave = wave[:, :waveform_end]
return wave
```
TangoFlux (nền tảng của SonicMaster) luôn cắt chính xác độ dài waveform theo sample rate và duration. Khi nhóm tác giả SonicMaster viết `infer_single.py` và `inference_fullsong.py`, họ đã bỏ đoạn `waveform_end` này và ghép trực tiếp mảng decoded, khiến độ dài output bị phình ra 49.91 s.

### 3.4 resemble-enhance & AudioSR: Giải pháp bù đắp (Mitigation)
- **resemble-enhance (`resemble_enhance/inference.py:80–95`)**: Thừa nhận việc decode có thể gây sai lệch vị trí thời gian, họ viết hàm `compute_offset(pre_region, cur_region, sr)` sử dụng cross-correlation để tìm vị trí trùng khớp nhất giữa 2 chunk rồi dịch chuyển `start -= offset` trước khi cộng dồn.
- **AudioSR (`inference.py:119–122`)**: Cắt bỏ phần zero-pad bằng `out_chunk[:, :num_samples_to_keep]` và dùng ITU-R BS.1770 (`pyln.Meter`) để cân bằng loudness giữa trước và sau xử lý, tránh nhảy vọt âm lượng tại vết ghép.

---

## 4. Đề xuất ≤2 Phép thử Ghép cặp Rẻ nhất cho Codex (< 1 GPU-h)

### Phép thử 1: Kiểm chứng Cơ chế Neo Biên của Apollo vs SkipChunk của SonicMaster (Kaggle CPU / GPU T4, ~10 phút)
- **Mục tiêu:** Chứng minh việc loại bỏ chunk dư hoặc thay thế zero-padding bằng anchor padding như Apollo khôi phục lại chất lượng 10 s đuôi trên SonicMaster.
- **Thiết kế:**
  - Arm A (OFFICIAL): Chạy loop SonicMaster gốc (2 chunks, 20 s zero-padding).
  - Arm B (Apollo-style / S_off): Dừng khi $end \ge T$ (1 chunk duy nhất cho 30 s).
  - Arm C (Apollo-pad): Nếu chia chunk, neo chunk 2 về phía đuôi file thay vì đệm số 0.
- **Đo lường:** ViSQOL và PQ trên 16 nguồn TRAIN tại cửa sổ 20–30 s.
- **Ngân sách:** 16 clips × 10 Euler steps ≈ 160 forward passes ≈ 0.05 GPU-h trên Kaggle T4.

### Phép thử 2: Kiểm chứng Chuẩn hóa Trọng số Demucs (`sum_weight`) trên Seam (Kaggle CPU, ~5 phút)
- **Mục tiêu:** Đo lường độ phẳng biên độ và hiện tượng lọc lược (comb filtering / dip) tại vết nối crossfade 10 s.
- **Thiết kế:**
  - Arm A (OFFICIAL stitch): Ghép tuyến tính không chuẩn hóa theo index decoded.
  - Arm B (Demucs OLA stitch): Ghép theo sample timeline thực tế và chia chuẩn hóa cho `sum_weight`.
- **Đo lường:** Energy envelope variance qua seam, RMS deficit tại vùng $[19, 21]$ s, và phổ khác biệt phase cancellation.
- **Ngân sách:** Chỉ chạy phép toán ghép nối waveform trên CPU, 0 GPU-h.
