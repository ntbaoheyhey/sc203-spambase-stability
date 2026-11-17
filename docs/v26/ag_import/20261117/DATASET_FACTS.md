# DATASET_FACTS — SonicMaster Dataset & Degradation Audit (AGR-03)

Audit date: 2026-11-17  
Hugging Face Dataset: [`amaai-lab/SonicMasterDataset`](https://huggingface.co/datasets/amaai-lab/SonicMasterDataset)  
Pinned revision SHA: `04cc0dd51ff748b41373308d9ee152796c840233`  
Provenance Audit: `outputs/v25/provenance/longform_metadata_audit.json`

---

## 1. Executive Summary & Core Questions

| Câu hỏi kiểm toán | Kết luận | Dẫn chứng chính |
|---|---|---|
| **1. Segments có mang song/track ID và time offset không?** | **CÓ (YES)** | HF Dataset Card `meta` dictionary: `source_id` (Jamendo track ID), `clip_start`, `clip_end`, `duration`. |
| **2. Có các đoạn 30 s liên tiếp thật của cùng một bài không?** | **KHÔNG (NO)** | `longform_metadata_audit.json`: 23.500 nguồn TRAIN đều có đúng 1 interval 30 s duy nhất (`intervals_per_source: {"1": 23500}`). 0 nguồn có chuỗi liên tục 90 s. |
| **3. Mã sinh degradation có public không? Nằm ở đâu?** | **CÓ (YES), nhưng thiếu tệp IR** | Public tại `ext/SonicMaster/dataset_scripts/degrade_final_chunks.py:44–520`, nhưng thiếu thư mục `mic_ir` và `rir` (phải lấy từ Issue #3 qua Google Drive). |
| **4. Kích thước và các trường Train / Val / Test là gì?** | Đầy đủ metadata | 175.000 hàng tổng cộng (25.000 nguồn sạch × 7 biến thể suy thoái). Train: 164.500 hàng (23.500 nguồn). Val/Test: 10.500 hàng (1.500 nguồn). |

---

## 2. Chi tiết Từng Dữ kiện Kiểm toán

### 2.1 Track ID và Time Offset
- **Bằng chứng:** Trích xuất từ Hugging Face Dataset Card `meta` schema (`amaai-lab/SonicMasterDataset@04cc0dd5`):
  ```yaml
  dataset_info:
    features:
    - name: id, dtype: string
    - name: input_flac, dtype: Audio
    - name: input_sr, dtype: int32
    - name: gt_flac, dtype: Audio
    - name: gt_sr, dtype: int32
    - name: meta, dtype: string
  ```
- **Nội dung trường `meta` (JSON dictionary):**
  - `source_id`: Mã định danh track gốc trên nền tảng Jamendo (ví dụ: `1115233`, `1464612`, `1807462`).
  - `clip_start`: Thời điểm bắt đầu của đoạn trích 30 s trong bài hát gốc (tính bằng giây).
  - `clip_end`: Thời điểm kết thúc của đoạn trích (`clip_start + 30.0`).
  - `duration`: Thời lượng đoạn audio (luôn là 30 s đối với các clip chuẩn).
  - `name`: Tên bài hát.
  - `genres` & `genre_group`: Thể loại nhạc (10 thể loại: rock, pop, electronic, hip-hop, jazz, classical, chill, v.v.).
  - `vocalinstrumental`: Gắn nhãn `"vocal"` hoặc `"instrumental"`.
  - `gender`: Giới tính giọng hát (`"male"`, `"female"`, hoặc `"none"`).

### 2.2 Thực tế về Tính Liên tục Long-Form (Consecutive Segments)
- **Bằng chứng:** `outputs/v25/provenance/longform_metadata_audit.json:8–17` (SHA256: `f655cff781623380f48e7b720903aaf2cef7f3f8c34531075d63e1820e7b7887`):
  ```json
  {
    "total_metadata_rows": 175000,
    "train_rows": 164500,
    "train_sources": 23500,
    "intervals_per_source": {"1": 23500},
    "interval_lengths_s": {"30": 23500},
    "sources_with_contiguous_90s": 0
  }
  ```
- **Phân tích:** 
  - Toàn bộ 23.500 nguồn sạch trong tập TRAIN chỉ được trích xuất **đúng một cửa sổ 30 s duy nhất** cho mỗi bài hát. Không có bài hát nào được cắt thành nhiều đoạn liên tiếp $[0, 30], [30, 60], [60, 90]$ s.
  - **Hệ quả nghiên cứu:** Không thể tạo ra tập benchmark long-form tự nhiên (real long-form audio 60–120 s) từ các tệp có sẵn trong SonicMasterDataset.
  - **Phương án khả thi cho Codex:**
    1. *Synthetic Proxy (đang dùng ở K1)*: Nối 3 biến thể suy thoái khác nhau của cùng 1 đoạn 30 s (`deg1 -> deg2 -> deg3`) thành chuỗi 90 s lặp nội dung để đo hình học lệch pha (phase lag drift $4 \times 2.040 = 8.160$ samples) tại các seam nối. Cần loại bỏ vùng $\pm 1$ s quanh điểm ghép thô [29, 31] s và [59, 61] s.
    2. *Tải track Jamendo gốc từ API*: Cần tải bài hát đầy đủ theo `source_id` qua Jamendo API nếu muốn kiểm tra nghe thực thụ, nhưng bị rào cản về bản quyền (GitHub Issue #6) và quy tắc không tải audio dataset bên ngoài vào môi trường local.

### 2.3 Mã nguồn Sinh Độ suy thoái (Degradation Generation Code)
- **Bằng chứng file:dòng:** `ext/SonicMaster/dataset_scripts/` (commit `ab32b2d`):
  - `dataset_scripts/degrade_final_chunks.py:44–520`: Pipeline tạo suy thoái chính theo chunk jsonl.
  - `dataset_scripts/degrade_final.py:1–480`: Pipeline tạo suy thoái trên tệp đơn.
  - `dataset_scripts/deg_functions.py:1–440`: 19 hàm suy thoái vật lý.
  - `dataset_scripts/prompt_functions.py:1–260`: Hàm sinh text prompt tương ứng cho từng nhóm suy thoái.
  - `dataset_scripts/compressor.py:1–150`: Bộ nén động học (dynamic range compressor).
- **19 Hàm suy thoái thuộc 5 nhóm:**
  1. *Equalization (EQ)*: `low_shelf`, `high_shelf`, `xband_eq`, `telephone_filter`, `microphone_ir` (mô phỏng micro điện thoại).
  2. *Dynamics*: `dynamic_compressor`, `hard_limiter`.
  3. *Reverb*: `small_room_reverb`, `large_hall_reverb`, `real_rir_convolution`, `mixed_reverb`.
  4. *Amplitude*: `clipping` (ngưỡng cắt biên độ), `low_volume` (giảm gain).
  5. *Stereo*: `stereo_narrowing`, `mono_mixdown`, `destereo_audio`.
- **Rào cản độc quyền / tệp bị thiếu (Issue #3):**
  - Tại `degrade_final_chunks.py:49–55`:
    ```python
    mic_ir_folder = '/smallpoli/irs'
    rir_folder = '/rirs'
    rirs = glob(rir_folder + '/*')
    ```
  - Hai thư mục đáp ứng xung lực này **hoàn toàn không có trong GitHub repo**.
  - Theo phản hồi của tác giả Ambuj Mehrish tại GitHub Issue #3:
    - Phone IRs được lấy từ tập dữ liệu POLIPHONE: [Google Drive Link](https://drive.google.com/file/d/1Qi95WgkNVA2p9M1O-koLotLvwJPrWzro/view?usp=sharing)
    - RIRs được lấy từ OpenAIR database: [Google Drive Link](https://drive.google.com/file/d/1oJ_oBcSJmMHNOpXVY8ESEMIsZaGXCN9y/view?usp=sharing)

### 2.4 Kích thước Tập dữ liệu & Phân chia (Splits & Fields)
- **Quy mô tổng thể:**
  - 25.000 bài hát Jamendo chất lượng cao (44.1 kHz, stereo, 30 s mỗi đoạn). Tổng thời lượng: 208,3 giờ.
  - Mỗi đoạn sạch được áp dụng 7 kịch bản suy thoái kết hợp khác nhau $\rightarrow$ Tổng cộng: $25.000 \times 7 = 175.000$ đoạn audio suy thoái kèm cặp nhãn sạch.
- **Phân chia Splits:**
  - **Train:** 23.500 nguồn sạch $\times$ 7 biến thể = **164.500 mẫu** (chiếm 94%).
  - **Validation & Test:** 1.500 nguồn sạch $\times$ 7 biến thể = **10.500 mẫu** (chiếm 6%).
  - Pinned metadata manifest: 1.894 tệp shards parquet/jsonl.
- **Các trường dữ liệu phục vụ huấn luyện (`train_ptload_inference.py:490`):**
  - `prompt`: Câu lệnh ngôn ngữ tự nhiên yêu cầu phục hồi (ví dụ: *"Remove the excessive reverberation and brighten the mix."*).
  - `alt_prompt`: Câu lệnh thay thế có ý nghĩa tương đương (dùng với xác suất 40% trong training).
  - `original_location`: Đường dẫn tệp `.pt` chứa latent sạch của ground-truth.
  - `location`: Đường dẫn tệp `.pt` chứa latent của âm thanh bị suy thoái.
  - `duration`: Thời lượng danh định (30 s).
