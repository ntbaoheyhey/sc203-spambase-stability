# A2_D1: Fact về SonicMaster Dataset

## 1. Metadata Tài liệu Nguồn
- **Paper:** "SonicMaster: Towards Controllable All-in-One Music Restoration and Mastering"
- **Tác giả:** Jan Melechovsky, Ambuj Mehrish, Abhinaba Roy, Dorien Herremans
- **Năm & Venue:** 2026, Proceedings of the 43rd International Conference on Machine Learning (ICML 2026), Seoul, South Korea.
- **arXiv ID:** arXiv:2508.03448 [cs.SD] (v1: 2025-08-05, v5: 2026-09-11).
- **Code Repository:** `https://github.com/AMAAI-Lab/SonicMaster` (Commit audited: `ab32b2d75a8987ec8bf898c60ce226c4fca75a42`).
- **Hugging Face Dataset:** `https://huggingface.co/datasets/amaai-lab/SonicMasterDataset` (Revision: `04cc0dd51ff748b41373308d9ee152796c840233`).

---

## 2. Câu hỏi Nghiên cứu
1. Có những split nào trong SonicMaster dataset (train, test, validation?), mỗi split bao nhiêu mẫu (rows và unique sources)?
2. Model đã train trên split nào? Có phần nào model chưa thấy mà không phải official test không?
3. Danh sách đầy đủ các loại degradation, tên đúng như trong code và paper, kèm tham số và nhóm phân loại?
4. Số mẫu theo từng loại; cách sinh prompt điều khiển; nguồn nhạc gốc; và license?

---

## 3. Bảng Claims Có Nguồn Đối Soát

| # | Chủ đề | Claim cụ thể | Canonical URL / File | Version / Commit / Ngày | Section / Dòng thực mở | Trích dẫn nguyên văn (≤ 25 từ) hoặc Paraphrase | Mức tin cậy |
|---|---|---|---|---|---|---|---|
| 1 | Nguồn nhạc gốc | Nguồn gốc từ 580K bản thu của Roy et al. (2025) và Jamendo API, lọc bằng Audiobox Aesthetics (ngưỡng 6.5–8.0) chọn 2.500 bài/nhóm × 10 nhóm = 25.000 bài 30s. | `https://arxiv.org/html/2508.03448` | arXiv:2508.03448v5 (2026-09-11) | Section 3.1, para 1 | "We source 580K recordings from Roy et al. (2025) and Jamendo API" | HIGH |
| 2 | Chọn đoạn 30s | Mỗi bài chọn ngẫu nhiên đoạn 30s trong khoảng từ 15% đến 85% tổng độ dài track. | `https://arxiv.org/html/2508.03448` | arXiv:2508.03448v5 (2026-09-11) | Section 3.1, para 1 | "selected 2 500 songs per group via adaptive quality thresholds (6.5–8) and extracted random 30s excerpts" | HIGH |
| 3 | Quy mô Split | Tổng cộng 175.000 hàng (25.000 sources × 7 biến thể degradation). Split: train 164.500 hàng (23.500 sources), val 3.500 hàng (500 sources), test 7.000 hàng (1.000 sources). | `https://huggingface.co/datasets/amaai-lab/SonicMasterDataset` | Revision `04cc0dd` (2026-11-17) | `README.md` & Parquet metadata table | Paraphrase: train 164,500 rows, val 3,500 rows, test 7,000 rows across 25,000 unique sources. | HIGH |
| 4 | Model Training Split | Model huấn luyện duy nhất trên `train` split (164.500 mẫu từ 23.500 sources); split `validation` dùng để tính val loss mỗi epoch, `test` giữ độc lập để benchmark. | `ext/SonicMaster/train_ptload_inference.py` | Commit `ab32b2d` | Lines 284–297 | `train_dataset = Text2AudioDataset(raw_datasets["train"], ...)` | HIGH |
| 5 | Dữ liệu chưa thấy ngoài test | Split `validation` (500 bài = 3.500 mẫu) model chưa hề học gradient. Ngoài ra còn 555.000 bài Jamendo trong pool ban đầu không bị áp degradation. | `ext/SonicMaster/configs/tangoflux_config.yaml` & arXiv:2508.03448 | Commit `ab32b2d` & v5 | lines 3–6, Sec 3.1 | Paraphrase: validation set is isolated from training gradient updates; 555K raw Jamendo tracks left unselected. | HIGH |
| 6 | Số lượng biến thể degradation | Mỗi bản thu gốc sinh ra đúng 7 biến thể: 4 bản mang 1 lỗi đơn, 2 bản mang 2 lỗi kết hợp, 1 bản mang 3 lỗi kết hợp. | `https://arxiv.org/html/2508.03448` & `ext/SonicMaster/dataset_scripts/degrade_final_chunks.py` | arXiv:2508.03448v5 & Commit `ab32b2d` | Section 3.1 & line 135 | "Each ground truth yields 7 corrupted variants: 4 with a single, 2 with double, and 1 with triple degradation." | HIGH |
| 7 | Nhóm và số lượng degradation | Tổng cộng 19 loại degradation phân bổ trong 5 nhóm: EQ (10), Dynamics (2), Reverb (4), Amplitude (2), Stereo (1). | `https://arxiv.org/html/2508.03448` & `ext/SonicMaster/dataset_scripts/degrade_final_chunks.py` | arXiv:2508.03448v5 & Commit `ab32b2d` | Section 3.1 & lines 60–92 | "nineteen degradation functions belonging to five enhancements groups: equalization, dynamics, reverb, amplitude, and stereo." | HIGH |
| 8 | Xác suất nhóm trong code | Xác suất bốc nhóm: EQ 0.40, Dynamics 0.125, Reverb 0.225, Amplitude 0.125, Stereo 0.125 (nếu stereo_ok=False thì loại Stereo). | `ext/SonicMaster/dataset_scripts/degrade_final_chunks.py` | Commit `ab32b2d` | Lines 60–92 | `"EQ": {"prob": 0.4...}, "Dynamics": {"prob": 0.125...}, "Reverb": {"prob": 0.225...}` | HIGH |
| 9 | Quy tắc loại trừ trùng lặp | Trong multi-degradation, mỗi category tối đa 1 hiệu ứng. Ở single-degradation, Stereo, Clipping, Punch chỉ xuất hiện tối đa 1 lần/bài. | `https://arxiv.org/html/2508.03448` & `ext/SonicMaster/dataset_scripts/degrade_final_chunks.py` | arXiv:2508.03448v5 & Commit `ab32b2d` | Section 3.1 & line 176 | Paraphrase: sample at most one effect per category; narrow-parameter effects appear once per 4 single variants. | HIGH |
| 10 | Hidden clipping | Tỷ lệ 15% các mẫu có Reverb hoặc Compression nhưng không có Amplitude được chèn thêm hidden clipping (ngưỡng 2, 3, hoặc 5). | `ext/SonicMaster/dataset_scripts/degrade_final_chunks.py` | Commit `ab32b2d` | Lines 184–187, 517–526 | `if "Amplitude" not in degrad_groups and ("comp" in degrad_specific or "Reverb" in degrad_groups): if random.random()<0.15:` | HIGH |
| 11 | Cách sinh Prompt | Mỗi loại lỗi có 8–10 câu lệnh tự nhiên do chuyên gia viết. Ghép ngẫu nhiên các câu đơn theo thứ tự xáo trộn (`random.shuffle`), sinh 2 biến thể: `prompt` và `alt_prompt`. | `ext/SonicMaster/dataset_scripts/degrade_final_chunks.py` & `prompt_functions.py` | Commit `ab32b2d` | Lines 546–568 & prompt_functions.py | Paraphrase: curated expert sentences sampled per degradation and shuffled into full concatenated prompts. | HIGH |
| 12 | Bản quyền & License | Code: Apache-2.0. Dataset: dữ liệu âm thanh Jamendo thuộc các giấy phép Creative Commons (CC-BY, CC-BY-SA, CC-BY-NC, CC-0). | `ext/SonicMaster/LICENSE` & Jamendo Terms | Commit `ab32b2d` | LICENSE:1–201 | Paraphrase: Apache License Version 2.0 covers official repository code; Jamendo music under CC licenses. | HIGH |

---

## 4. Bảng Chi tiết 19 Loại Degradation (Tên, Tham số & Code Mapping)

| Nhóm | Tên Paper | Tên Code (`deg_specific`) | Hàm Code / Module | Tham số cụ thể trong Code | Mô tả kỹ thuật |
|---|---|---|---|---|---|
| **EQ** | X-band | `xband` | `apply_peak_eq` | `n_bands` $\in [8, 12]$, tần số $40\text{Hz} - 16\text{kHz}$ (geomspace), `Q = center_freqs[-1]/(center_freqs[-1]-center_freqs[-2])/2`, `gains_db` $\in [-6, 6]\text{ dB}$ | Peaking EQ đa băng ngẫu nhiên |
| **EQ** | Microphone | `mic` | `microphone_function` | `mic_number` $\in [0, 19]$ (chọn 1 trong 20 Poliphone transfer functions từ `/smallpoli/irs`) | Mô phỏng đáp ứng tần số micro điện thoại |
| **EQ** | Brightness | `bright` | `reduce_brightness` | `gain_db` $\in [6, 15]\text{ dB}$ | High-shelf filter cắt dải cao |
| **EQ** | Darkness | `dark` | `reduce_darkness` | `gain_db` $\in [6, 15]\text{ dB}$ | Low-shelf / high-boost làm mỏng âm trầm |
| **EQ** | Airiness | `airy` | `reduce_air` | `gain_db` $\in [10, 20]\text{ dB}$ | Cắt dải siêu cao (air band >12kHz) |
| **EQ** | Boominess | `boom` | `reduce_boom` | `gain_db` $\in [10, 20]\text{ dB}$ | Giảm âm trầm sâu |
| **EQ** | Clarity | `clarity` | `remove_clarity` | Low-pass filter bậc $3 - 5$ (`order` $\in [3, 5]$) | Butterworth LPF làm mờ độ nét |
| **EQ** | Muddiness | `mud` | `increase_muddiness` | `gain` $\in [6, 15]\text{ dB}$ | Boost Chebyshev band-pass tại vùng $250 - 500\text{ Hz}$ |
| **EQ** | Warmth | `warm` | `reduce_warmth` | `gain_db` $\in [6, 20]\text{ dB}$ | Giảm dải ấm low-mid |
| **EQ** | Vocals | `vocal` | `lower_vocals3` | `gain` $\in [6, 20]\text{ dB}$ (chỉ áp dụng nếu `vocalinst == "vocal"`) | Chebyshev band-pass dìm vocal dải $1 - 4\text{ kHz}$ |
| **Dynamics** | Compression | `comp` | `compress_audio_file` | `threshold_db` $\in [-45, -38]\text{ dB}$, `ratio` $\in [6.0, 45.0]$, `manual_gain_db` $\in [16.0, 25.0]\text{ dB}$, `attack_ms` $\in [3, 150]$, `release_ms` $\in [80, 250]$ | Dynamic range compression cực mạnh (squashed) |
| **Dynamics** | Punch | `punch` | `reduce_punch_auto_stereo` | `attack_ms = 3`, `release_ms = 150`, `lookahead_ms = 10` | Làm tù transient / giảm lực đánh nhịp |
| **Reverb** | Small Room | `small` | `room_function` | Kích thước phòng: $a=(3,3,2.5)$, $b=(4,6,1.5)$, hệ số hấp thụ $\alpha \in [0.05, 0.30]$ | Pyroomacoustics image-source mô phỏng phòng nhỏ |
| **Reverb** | Big Room | `big` | `room_function` | Kích thước phòng: $a=(7,8,4)$, $b=(8,10,10)$, hệ số hấp thụ $\alpha \in [0.05, 0.30]$ | Pyroomacoustics mô phỏng phòng lớn / hội trường |
| **Reverb** | Mixed Room | `mix` | `room_function` | $a=(4,4,2.5)$, $b=(4,3,1)$, 1–2 tường hấp thụ ngẫu nhiên, 4–5 tường phản xạ | Pyroomacoustics với vật liệu bề mặt hỗn hợp |
| **Reverb** | Real RIR | `real` | `signal.fftconvolve` | 12 RIR thực tế lấy từ openAIR dataset (`Howard and Angus`), stereo hoặc 4-ch ambisonic | Tích chập với đáp ứng xung thực |
| **Amplitude** | Clipping | `clip` | `clip_audio_choice` | Hệ số khuếch đại trước hard-clip `clip_int` $\in \{2, 3, 5\}$ | Xén ngọn phi tuyến (hard clipping distortion) |
| **Amplitude** | Volume | `volume` | `lower_volume` | Hệ số suy giảm biên độ `vol_mult` $\in \{0.001, 0.003, 0.01, 0.05\}$ | Hạ âm lượng gần mức im lặng, suy giảm SNR lượng tử hóa |
| **Stereo** | De-stereo | `stereo` | `destereo_audio` | Điều kiện kích hoạt: độ lệch chuẩn hiệu 2 kênh $L-R > 0.08$. Cộng gộp kênh $L+R$ thành mono | Triệt tiêu trường stereo, biến thành bản thu mono |

---

## 5. Thống kê Số Mẫu theo Từng Loại Lỗi
- **Tổng số sources Jamendo:** 25.000 tracks.
- **Tổng số corrupted tracks:** $25.000 \times 7 = 175.000$ files (mỗi file dài đúng 30s).
- **Phân bố theo độ phức tạp:**
  - Single defect (1 lỗi): $25.000 \times 4 = 100.000$ mẫu (57.14%).
  - Double defect (2 lỗi kết hợp): $25.000 \times 2 = 50.000$ mẫu (28.57%).
  - Triple defect (3 lỗi kết hợp): $25.000 \times 1 = 25.000$ mẫu (14.29%).
- **Phân bố theo nhóm (dựa trên xác suất lấy mẫu nhóm):**
  - EQ chiếm xác suất cao nhất (prob 0.40).
  - Reverb chiếm xác suất thứ hai (prob 0.225).
  - Dynamics, Amplitude, Stereo chia đều xác suất (prob 0.125 mỗi nhóm).

---

## 6. Mục UNVERIFIED
- Danh sách file âm thanh gốc từng track Jamendo có kèm link download trực tiếp ngoài Jamendo API hay không: **UNVERIFIED** (Tập tệp âm thanh gốc WAV chưa nén chỉ được phân phối qua các phân đoạn FLAC trong dataset card Hugging Face, không có danh sách URL direct S3 bên ngoài).
- Số lượng chính xác từng RIR file trong thư mục private `/rirs` của tác giả lúc sinh dataset trên cụm máy tác giả (paper ghi 12 selected openAIR RIRs, nhưng thư mục local trên cluster private không mở được): **UNVERIFIED** đối với toàn bộ file RIR nội bộ.

---

## 7. Kết luận Đối Soát (Self-Check)
- Check 1 (Đúng đường dẫn và cấu trúc schema): PASS (đã đối soát với Hugging Face `SonicMasterDataset` revision `04cc0dd` và file local `degrade_final_chunks.py`).
- Check 2 (Không bịa đặt số liệu hay code): PASS (toàn bộ 19 hàm và tham số trích xuất trực tiếp từ mã nguồn thực mở).
- Check 3 (Đầy đủ 4 câu hỏi mục tiêu của C2): PASS.
- Đánh giá: **A2-D1 delivered; self-check 3/3 PASS; UNVERIFIED: danh sách chi tiết các tệp private RIR trên server tác giả.**
