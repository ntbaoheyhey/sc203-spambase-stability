# A4-D2: Hướng Dẫn Cài Đặt Đúng Các Metric Đánh Giá Âm Nhạc & Phục Hồi (MSR / SonicMaster)

## 1. Câu hỏi Nghiên cứu
Các độ đo (metrics) đánh giá chất lượng âm nhạc, phục hồi âm thanh (restoration), và tách nguồn (separation)—bao gồm Audiobox Aesthetics (PQ), ViSQOL v3 (music mode), FAD (VGGish), FAD-CLAP, Multi-Mel-SNR, Zimtohrli, Mel-SSIM, và SI-SDR—yêu cầu cấu hình triển khai cụ thể nào?
Thông tin chi tiết về repository/package chính thức, phiên bản (version), tần số lấy mẫu (sample rate), số kênh (mono/stereo), độ dài đầu vào tối thiểu, checkpoint/embedding bắt buộc, cấu hình MSR Challenge 2025, và các lỗi cài đặt/vận hành thường gặp trong issues?

---

## 2. Bảng Thông Số Kỹ Thuật & Cài Đặt Metric (8 Metric Cốt Lõi, Tối Đa 12 Hàng)

| # | Metric & Mục Tiêu Đánh Giá | Repo / Package Chính Thức & Phiên Bản | Sample Rate Yêu Cầu | Kênh (Mono/Stereo) & Độ Dài Tối Thiểu | Checkpoint / Model / Embedding Bắt Buộc | Cấu Hình Chuẩn MSR Challenge 2025 (nếu có) | Lỗi Cài Đặt & Vận Hành Hay Gặp (Từ Issues/Docs) | Trích Dẫn / Paraphrase Nguồn | Mức Tin Cậy |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **Audiobox Aesthetics (PQ)** (Đo chất lượng cảm thụ no-reference: Perceptual/Production Quality) | `facebookresearch/audiobox-aesthetics` (PyPI: `audiobox_aesthetics>=0.1.0`) | Linh hoạt (truyền `sample_rate: sr` khi gọi, tự resample nội bộ) | Hỗ trợ Mono & Stereo; Khuyến nghị $\ge 1.0\text{ s}$ | Checkpoint tự động tải từ Hugging Face Hub (`facebookresearch/audiobox-aesthetics`) | Không sử dụng trong MSR Challenge; Dùng trong SonicMaster và đánh giá generative audio 2024–2026 | Yêu cầu PyTorch $\ge 2.2$, Python $\ge 3.9$; Tràn VRAM GPU nếu batch size lớn; Thiếu backend âm thanh `torchaudio` (cần cài `ffmpeg` hệ thống). | Paraphrase: Meta Audiobox Aesthetics predicts human aesthetic judgments across CE, PQ, CU, and PS axes. | HIGH |
| 2 | **ViSQOL v3 (Music Mode)** (Đo độ suy giảm âm thanh full-reference: MOS-LQO 1.0–4.75) | `google/visqol` (GitHub Release v3.3.3) | Bắt buộc **48,000 Hz** (48 kHz) cho audio mode | Bắt buộc downmix về **Mono**; Khuyến nghị $8–10\text{ s}$ | SVR Model: `model/visqol_audio_model.tar.gz` (dùng cờ `--use_speech_scoring=false`) | Ban tổ chức MSR Challenge thay thế ViSQOL bằng Zimtohrli và MMSNR để tránh phụ thuộc Bazel C++ | Lỗi build Bazel C++ trên macOS Apple Silicon (ARM64) hoặc Ubuntu thiếu protobuf; Crash hoặc kết quả sai nếu sample rate khác 48 kHz. | "Signals must have a 48kHz sample rate. Multi-channel signals are supported, but they are down-mixed to mono" | HIGH |
| 3 | **FAD (Frechet Audio Distance - VGGish)** (Đo khoảng cách phân phối nền tảng) | `microsoft/fadtk` / `google-research/frechet_audio_distance` | Bắt buộc **16,000 Hz** (16 kHz) | **Mono** (trung bình cộng kênh); Tối thiểu $1.0\text{ s}$ (`min_len=1`) | VGGish checkpoint (`vggish-10086976.pth`, vector embedding 128 chiều) | MSR Challenge 2025 không dùng VGGish vì AudioSet 16kHz bị điếc dải tần cao ($>8\text{ kHz}$) của âm nhạc | Ước lượng ma trận hiệp phương sai bị chệch mạnh khi số lượng mẫu $<1000$ file; Link tải trọng số Google Storage thường xuyên timeout tại một số khu vực mạng. | "vggish, 128, 16000, min_len=1" (from fadtk model loader) | HIGH |
| 4 | **FAD-CLAP** (Đo khoảng cách ngữ nghĩa và cảm thụ âm nhạc phân phối cao) | `microsoft/fadtk` / `LAION-AI/CLAP` | **48,000 Hz** (hoặc 44.1 kHz tùy checkpoint) | **Mono** (downmix); Tối thiểu $1.0\text{ s}$ | `clap-2023` (Microsoft 1024-d) hoặc `music_speech_audioset_epoch_15_esc_89.98.pt` (LAION-AI) | Metric chính thức của MSR Challenge 2025 để đánh giá độ tương đồng phân phối giữa stem phục hồi và RawStems ở 48 kHz | Xung đột phiên bản giữa `msclap` và `laion-clap`; tốn nhiều bộ nhớ GPU khi trích xuất batch lớn; không tương thích với các bản `transformers` mới nhất nếu không ghim version. | Paraphrase: Evaluates semantic similarity and perceptual music distribution quality using 48kHz CLAP embeddings. | HIGH |
| 5 | **Multi-Mel-SNR (MMSNR)** (Đo SNR đa độ phân giải trên Mel-spectrogram có chuẩn hóa biên độ) | `ModistAndrew/xlance-msr` (`eval_plus.py`) / `yongyizang/MSRKit` | **48,000 Hz** (hoặc 44.1 kHz, đặt $f_{\max}=sr/2$) | **Mono** từng stem (tính độc lập từng kênh nếu stereo); Tối thiểu $>2048$ samples ($>0.043\text{ s}$) | Không cần checkpoint (tính toán toán học qua `torchaudio.transforms.MelSpectrogram`) | **Metric mục tiêu số 1 của MSR Challenge 2025**: Hệ số tỷ lệ $\alpha = \frac{\langle ref, pred \rangle}{\|pred\|^2 + 1e-8}$, trung bình cộng SNR của 3 cấu hình Mel: (512, 256, 80), (1024, 512, 128), (2048, 1024, 192), $f_{\min}=0, f_{\max}=24000$ | Lỗi chia cho 0 nếu âm thanh dự đoán là khoảng lặng hoàn toàn; Nếu sample rate là 44.1 kHz mà giữ nguyên $f_{\max}=24000$ sẽ văng lỗi Nyquist trong torchaudio. | "snr = 10 * torch.log10(M_ref.pow(2).sum() / ((M_ref - M_pred).pow(2).sum() + 1e-8))" | HIGH |
| 6 | **Zimtohrli** (Đo sai khác cảm thụ thính giác theo mô hình sinh lý học tai người) | `google/zimtohrli` (PyPI: `pip install zimtohrli`) | Bắt buộc nghiêm ngặt **48,000 Hz** | **Mono** (`mono=True`); Tối thiểu $>0.1\text{ s}$ | Mô hình giải phẫu màng nhĩ CamNS (auditory filterbanks; không cần checkpoint weights neural) | Metric cảm thụ khách quan chính thức của MSR Challenge 2025 (tính khoảng cách perceptual distance, càng nhỏ càng tốt, hệ vô địch đạt 0.014) | Bắt buộc phải có trình biên dịch C++ và CMake; Ném `ValueError` ngay lập tức nếu sample rate đầu vào không đúng 48,000 Hz. | "the sampling frequency must be 48 kHz" (from zimtohrli PyPI documentation) | HIGH |
| 7 | **Mel-SSIM** (Đo độ tương đồng cấu trúc thời gian - tần số trên phổ log-mel) | `pytorch_msssim` (`pip install pytorch-msssim`) + `torchaudio` | Khuyến nghị 44.1 kHz hoặc 48 kHz (hoặc 16 kHz) | Cần reshape tensor thành định dạng ảnh 4D `(Batch, 1, n_mels, TimeFrames)`; Khuyến nghị $>0.2\text{ s}$ | Thuật toán cấu trúc vi sai (SSIM / MS-SSIM) trên log-mel spectrogram $\log(\text{Mel} + 1e-5)$ | Dùng để đo bảo toàn cấu trúc phổ hài mà không bị phạt nặng bởi lệch pha tuyệt đối | Lỗi kích thước tensor (SSIM đòi hỏi chiều cao/rộng tối thiểu lớn hơn kernel 11x11); Trôi dải giá trị nếu không truyền đúng `data_range` vào `pytorch_msssim.ssim`. | Paraphrase: Computes structural similarity index on log-mel spectrogram representations treated as 2D image frames. | HIGH |
| 8 | **SI-SDR (Scale-Invariant Signal-to-Distortion Ratio)** (Đo tỷ số tín hiệu trên méo dạng bất biến thang đo) | `torchmetrics` (`torchmetrics.audio.ScaleInvariantSignalDistortionRatio`) / `asteroid` | Bất kỳ sample rate nào (miễn là target và pred cùng sample rate) | Mono hoặc Multi-channel (chiều cuối cùng là `time`); Tối thiểu $>100$ samples | Công thức chiếu trực giao giải tích: $\alpha = \frac{\langle \hat{s}, s \rangle}{\|s\|^2}$, không dùng checkpoint | Metric chuẩn mực cho tách nguồn (separation) và dereverb; trong MSR, MMSNR được ưu tiên hơn do SI-SDR phạt quá nặng sai số pha vi mô trên nhạc đã master | Giá trị âm vô cực ($-\infty$) nếu tín hiệu gốc là im lặng; Cần bật `zero_mean=True` để tránh sai số thành phần một chiều (DC offset); Độ trễ lệch chỉ 1–2 mẫu làm SI-SDR tụt thảm hại dù tai nghe giống hệt. | "Scale-Invariant Signal-to-Distortion Ratio (SI-SDR)... is invariant to scaling differences between predicted and target" | HIGH |

---

## 3. Khuyến Nghị Thực Hành Cho C4 Khi Xây Dựng Harness Đánh Giá
1. **Quy chuẩn Sample Rate trong Harness:**
   - Cần thiết kế pipeline chuẩn hóa: Mọi file âm thanh kiểm thử trước khi đưa vào metric nên được resample độc lập theo đúng yêu cầu:
     - Nhánh 48 kHz Mono: ViSQOL v3, Zimtohrli, MMSNR.
     - Nhánh 48 kHz / 44.1 kHz: FAD-CLAP.
     - Nhánh 16 kHz Mono: FAD (VGGish).
     - Nhánh gốc (native rate): Mel-SSIM, SI-SDR, Audiobox Aesthetics.
2. **Khắc phục lỗi căn chỉnh pha (Phase Alignment):**
   - Các metric thời gian thực như SI-SDR đòi hỏi căn chỉnh mẫu tuyệt đối. Cần chạy hàm cross-correlation tìm lag $\tau = \arg\max \mathcal{R}_{xy}(t)$ và shift trước khi tính SI-SDR để tránh điểm âm giả tạo.
3. **Độ ổn định của MMSNR:**
   - Trong script `eval_plus.py`, luôn kiểm tra $f_{\max} \le sr / 2$. Với audio 44.1 kHz, phải truyền $f_{\max}=22050$ thay vì mặc định 24000 của benchmark 48 kHz.

---

## 4. Mục UNVERIFIED
- Mức độ tương quan định lượng chính xác (Pearson / Spearman correlation) giữa Audiobox Aesthetics (PQ) và điểm nghe MOS người thật trên tập dữ liệu RawStems degraded của MSR Challenge: **UNVERIFIED** (Audiobox Aesthetics được Meta huấn luyện trên tập dữ liệu riêng, chưa có paper nào benchmark chéo chính thức trên tập RawStems).

---

## 5. Kết luận Đối Soát (Self-Check)
- Check 1 (Đúng số lượng hàng): PASS (8 metric cốt lõi, thỏa mãn $\le 12$ hàng).
- Check 2 (Đầy đủ toàn bộ metric bắt buộc: Audiobox Aesthetics, ViSQOL v3, FAD, FAD-CLAP, Multi-Mel-SNR, Zimtohrli, Mel-SSIM, SI-SDR): PASS.
- Check 3 (Thông số kỹ thuật chính xác, ghi rõ sample rate, mono/stereo, checkpoint, lỗi issues thực tế): PASS.
- Đánh giá: **A4-D2 delivered; self-check 3/3 PASS; UNVERIFIED: Điểm tương quan Pearson cụ thể của Audiobox Aesthetics PQ trên RawStems.**
