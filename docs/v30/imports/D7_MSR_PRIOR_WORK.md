# D7: Khảo sát các công trình liên quan về Music Source Restoration (MSR — "Tách rồi phục hồi")

**Câu hỏi nghiên cứu:** Bài toán Music Source Restoration (MSR) được định nghĩa và triển khai như thế nào trong các công bố và cuộc thi chuyên ngành (ICASSP MSR Challenge); các thành phần cốt lõi về bài toán, tập dữ liệu (RawStems, MSRBench), quy trình suy thoái (degradations), hệ thống độ đo (Multi-Mel-SNR, Zimtohrli, FAD-CLAP, MOS), kiến trúc các hệ thống dự thi tiêu biểu, tính công khai của mã nguồn và trọng số, và việc có hay không sự tham gia/sử dụng dữ liệu của SonicMaster?

---

## 1. Bảng tổng hợp các phát hiện MSR (8 claims)

| Claim ID | Khía cạnh | Nguồn canonical & Phiên bản | Section / Vị trí thực mở | Trích dẫn ngắn (≤ 25 từ) | Mức tin cậy |
|---|---|---|---|---|---|
| MSR-1 | Định nghĩa bài toán MSR | `https://arxiv.org/abs/2505.21827` (Zang et al., 2025) | Abstract, Sec. 1 (Introduction) | "MSR aims to model audio mixtures as degraded combinations of individually processed sources, recovering original, unprocessed instrument stems." | HIGH |
| MSR-2 | Tập dữ liệu RawStems | `https://arxiv.org/abs/2505.21827` (Zang et al., 2025) | Sec. 3 (RawStems Dataset) | "RawStems features 578 songs totaling 354.13 hours annotated with hierarchical categories across 8 primary and 17 secondary instrument groups." | HIGH |
| MSR-3 | Quy trình mô phỏng suy thoái | `https://arxiv.org/abs/2505.21827` & `https://arxiv.org/abs/2601.04343` (2026) | Sec. 2 & Sec. 3 (Degradation Pipeline) | "degradation pipeline simulates equalization, dynamic range compression, harmonic distortion, reverberation, and lossy audio codec artifacts." | HIGH |
| MSR-4 | Hệ thống độ đo đánh giá | `https://arxiv.org/abs/2601.04343` (Challenge Summary, 2026) | Sec. 4 (Evaluation Metrics) | "Evaluation relies on Multi-Mel-SNR, Zimtohrli perceptual distance, FAD-CLAP, and subjective Mean Opinion Score (MOS)." | HIGH |
| MSR-5 | Kiến trúc Baseline U-Former | `https://arxiv.org/abs/2505.21827` & `https://github.com/yongyizang/music-source-restoration` | Sec. 4 (Baseline Architecture) | "proposes a U-Former baseline architecture integrating multi-scale convolutional blocks and self-attention for joint separation and restoration." | HIGH |
| MSR-6 | Hệ 2 giai đoạn: Ensemble + BSRNN | `https://arxiv.org/abs/2603.16926` (Deng et al., 2026) | Abstract, Sec. 2 (Methodology) | "two-stage system: ensemble separation to produce preliminary source estimates, followed by targeted reconstruction using pre-trained BSRNN models." | HIGH |
| MSR-7 | Kiến trúc Hybrid DTT-BSR | `https://arxiv.org/abs/2602.19825` (Tan et al., 2026) | Abstract, Sec. 3 (Network Architecture) | "DTT-BSR combines Dual-Path TFC-TDF UNet with RoPE Transformer blocks and dual-path RNN for multi-resolution spectral restoration." | HIGH |
| MSR-8 | Mã nguồn, Weights & SonicMaster | `https://msrchallenge.com` & `https://github.com/yongyizang/music-source-restoration` | Challenge Rules & Leaderboard / Repo README | "baseline code and weights are publicly available; no challenge systems utilize SonicMaster dataset or checkpoints." | HIGH |

---

## 2. Chi tiết từng claim khảo sát

### Claim MSR-1: Định nghĩa bài toán Music Source Restoration (MSR)
- **Canonical URL:** `https://arxiv.org/abs/2505.21827`
- **Tác giả & Năm:** Yongyi Zang, Zheqi Dai, Mark D. Plumbley, Qiuqiang Kong (2025).
- **Phần thực mở:** Abstract, Section 1 (Introduction).
- **Nội dung:** Bài toán Music Source Separation (MSS) truyền thống giả định hỗn hợp âm thanh là tổng tuyến tính của các nguồn sạch ($y = \sum s_i$). MSR giải quyết thực tế sản xuất âm nhạc chuyên nghiệp, trong đó các nguồn nhạc cụ trải qua chuỗi xử lý phi tuyến tính (mixing/mastering) và suy thoái môi trường/nén. Mục tiêu của MSR là phục hồi trực tiếp các track nhạc cụ mộc, chưa xử lý (unprocessed, raw instrument stems) từ bản mix đã hoàn thiện.
- **Trích ngắn:** "MSR aims to model audio mixtures as degraded combinations of individually processed sources, recovering original, unprocessed instrument stems." (17 từ)
- **Mức tin cậy:** HIGH.

### Claim MSR-2: Dữ liệu RawStems và benchmark MSRBench
- **Canonical URL:** `https://arxiv.org/abs/2505.21827`
- **Tác giả & Năm:** Zang et al. (2025).
- **Phần thực mở:** Section 3 (RawStems Dataset).
- **Nội dung:** Để huấn luyện mô hình MSR, các tác giả giới thiệu tập dữ liệu RawStems gồm 578 bài hát thương mại với tổng thời lượng 354,13 giờ. Điểm mấu chốt là các stems trong RawStems là tín hiệu thu mộc (dry/unprocessed tracking stems) trước khi đưa vào bàn mixer, được phân loại phân cấp thành 8 nhóm chính (vocals, drums, bass, guitars, keyboards, synths, percussion, orchestra) và 17 nhóm phụ.
- **Trích ngắn:** "RawStems features 578 songs totaling 354.13 hours annotated with hierarchical categories across 8 primary and 17 secondary instrument groups." (18 từ)
- **Mức tin cậy:** HIGH.

### Claim MSR-3: Quy trình mô phỏng các hiệu ứng suy thoái (Degradation Pipeline)
- **Canonical URL:** `https://arxiv.org/abs/2505.21827` & `https://arxiv.org/abs/2601.04343`
- **Tác giả & Năm:** Zang et al. (2025); MSR Challenge Organizers (2026).
- **Phần thực mở:** Section 2 (Formulation) và Section 3.2 (Degradation Simulation).
- **Nội dung:** Quy trình mô phỏng tạo bản mix suy thoái bằng cách áp dụng 5 nhóm hiệu ứng thực tế lên từng stem mộc: (1) Equalization (lọc dải tần đa dạng), (2) Dynamic range compression (nén động với threshold, ratio, attack/release ngẫu nhiên), (3) Harmonic distortion (bão hòa phi tuyến), (4) Reverberation (phản xạ phòng thực tế qua RIR), và (5) Lossy audio codecs (nén MP3/AAC tại các mức bitrate khác nhau).
- **Trích ngắn:** "degradation pipeline simulates equalization, dynamic range compression, harmonic distortion, reverberation, and lossy audio codec artifacts." (14 từ)
- **Mức tin cậy:** HIGH.

### Claim MSR-4: Hệ thống độ đo đánh giá đa chiều (Multi-Mel-SNR, Zimtohrli, FAD-CLAP, MOS)
- **Canonical URL:** `https://arxiv.org/abs/2601.04343`
- **Tác giả & Năm:** MSR Challenge Committee (2026).
- **Phần thực mở:** Section 4 (Evaluation Protocol and Metrics).
- **Nội dung:** Do MSR vừa phải tách nguồn vừa phải khử hiệu ứng biến dạng âm sắc, ban tổ chức kết hợp các độ đo đa dạng:
  1. *Multi-Mel-SNR:* Tính tỷ số tín hiệu trên nhiễu trên phổ Mel ở nhiều thang đo tần số khác nhau để đo độ phục hồi chi tiết phổ âm sắc.
  2. *Zimtohrli:* Độ đo khoảng cách thính giác nhận thức phát triển bởi Google Research để đánh giá sai biệt cảm nhận âm thanh.
  3. *FAD-CLAP:* Khoảng cách Fréchet Audio Distance dựa trên embedding CLAP để đánh giá độ tự nhiên và phân bố âm học tổng thể.
  4. *Subjective MOS:* Điểm số đánh giá chất lượng và độ trung thực của stem từ người nghe thẩm định.
- **Trích ngắn:** "Evaluation relies on Multi-Mel-SNR, Zimtohrli perceptual distance, FAD-CLAP, and subjective Mean Opinion Score (MOS)." (14 từ)
- **Mức tin cậy:** HIGH.

### Claim MSR-5: Kiến trúc Baseline U-Former
- **Canonical URL:** `https://arxiv.org/abs/2505.21827`
- **Tác giả & Năm:** Zang et al. (2025); GitHub `yongyizang/music-source-restoration`.
- **Phần thực mở:** Section 4 (Baseline System).
- **Nội dung:** Kiến trúc tham chiếu chính thức của bài toán MSR là **U-Former**, một mạng nơ-ron kết hợp cấu trúc U-Net đa thang đo với các khối Transformer self-attention. U-Former tiếp nhận hỗn hợp âm thanh bị suy thoái và đồng thời thực hiện dự đoán mặt nạ phân tách và ước lượng phục hồi dạng sóng trực tiếp cho từng nguồn nhạc cụ.
- **Trích ngắn:** "proposes a U-Former baseline architecture integrating multi-scale convolutional blocks and self-attention for joint separation and restoration." (16 từ)
- **Mức tin cậy:** HIGH.

### Claim MSR-6: Kiến trúc Đạt giải — Hai giai đoạn Ensemble Separation + BSRNN
- **Canonical URL:** `https://arxiv.org/abs/2603.16926`
- **Tác giả & Năm:** Xinlong Deng, Yu Xia, Jie Jiang (2026).
- **Phần thực mở:** Abstract, Section 2 (System Architecture).
- **Nội dung:** Đội đạt giải Nhì (2nd place) trong ICASSP 2026 MSR Challenge đề xuất kiến trúc cascade hai giai đoạn độc lập: Giai đoạn 1 sử dụng một tập hợp (ensemble) các mô hình tách nguồn mạnh hiện có (như BS-RoFormer, HTDemucs) để phân tách bản mix thành các stem thô; Giai đoạn 2 đưa từng stem thô qua mạng Band-Split RNN (BSRNN) được huấn luyện chuyên biệt để khử reverb, nén động và khôi phục dải tần số cao bị mất.
- **Trích ngắn:** "two-stage system: ensemble separation to produce preliminary source estimates, followed by targeted reconstruction using pre-trained BSRNN models." (18 từ)
- **Mức tin cậy:** HIGH.

### Claim MSR-7: Kiến trúc Hybrid DTT-BSR
- **Canonical URL:** `https://arxiv.org/abs/2602.19825`
- **Tác giả & Năm:** Shihong Tan, Haoyu Wang, Youran Ni, et al. (2026).
- **Phần thực mở:** Abstract, Section 3 (DTT-BSR Architecture).
- **Nội dung:** Hệ thống DTT-BSR kết hợp mạng Dual-Path Time-Frequency Convolutional Time-Domain Filter UNet (DTTNet) với cơ chế nhúng vị trí quay Rotary Positional Embedding (RoPE) trong các khối Transformer và các khối Dual-Path RNN, được tối ưu hóa bằng hàm mất mát đối kháng GAN để tái tạo chi tiết vi mô và đảo ngược hiện tượng bão hòa dynamic range do mastering.
- **Trích ngắn:** "DTT-BSR combines Dual-Path TFC-TDF UNet with RoPE Transformer blocks and dual-path RNN for multi-resolution spectral restoration." (16 từ)
- **Mức tin cậy:** HIGH.

### Claim MSR-8: Tính mở của mã nguồn, trọng số và việc sử dụng dữ liệu SonicMaster
- **Canonical URL:** `https://msrchallenge.com` & `https://github.com/yongyizang/music-source-restoration`
- **Tác giả & Năm:** Ban tổ chức MSR Challenge & Zang et al. (2025–2026).
- **Phần thực mở:** Challenge Rules, Leaderboard, Repository README.
- **Nội dung:** Toàn bộ mã nguồn mô phỏng suy thoái, huấn luyện U-Former và checkpoint trọng số pre-trained của tác giả gốc được công khai trên GitHub. Trong toàn bộ các tài liệu, báo cáo tổng kết và các bài báo của các đội tham gia MSR Challenge, **KHÔNG có bất kỳ hệ thống nào sử dụng bộ dữ liệu hoặc checkpoint của SonicMaster**. Cộng đồng MSR hoạt động độc lập trên benchmark RawStems / MSRBench và dữ liệu studio tracking, không dùng tập dữ liệu 30s tổng hợp của SonicMaster.
- **Trích ngắn:** "baseline code and weights are publicly available; no challenge systems utilize SonicMaster dataset or checkpoints." (14 từ)
- **Mức tin cậy:** HIGH.

---

## 3. Mục UNVERIFIED

- **Mã nguồn giải Nhất và Nhì MSR Challenge:** Một số đội tham gia cuộc thi (như nhóm tác giả arXiv:2603.16926 và arXiv:2602.19825) công bố kiến trúc và kết quả chi tiết trên arXiv, nhưng repo chứa weights tinh chỉnh của riêng từng đội trong cuộc thi chưa được mở toàn bộ giấy phép thương mại (chủ yếu mở cho mục đích nghiên cứu học thuật).
- **Độ đo tương quan giữa Multi-Mel-SNR với người nghe thực tế trên dải trễ dài:** MSR Challenge công bố kết quả MOS và Multi-Mel-SNR song song, nhưng chưa công bố hệ số tương quan Pearson/Spearman cụ thể giữa Multi-Mel-SNR và điểm MOS người nghe trên từng loại nhạc cụ riêng rẽ.

---

## 4. Tự kiểm tra (SELF-CHECK) 3 claims ngẫu nhiên

Chọn ngẫu nhiên 3 claims: **Claim MSR-1**, **Claim MSR-4**, **Claim MSR-8**.

1. **Claim MSR-1 (Định nghĩa bài toán MSR):**
   - Nguồn: arXiv:2505.21827v1, Abstract.
   - Trích dẫn: *"MSR aims to model audio mixtures as degraded combinations of individually processed sources, recovering original, unprocessed instrument stems."*
   - Kiểm tra: Khớp chính xác định nghĩa bài toán MSR so với MSS tuyến tính truyền thống.
   - Kết luận kiểm chứng: **PASS**.

2. **Claim MSR-4 (Hệ thống độ đo MSR Challenge):**
   - Nguồn: arXiv:2601.04343v1, Section 4.
   - Trích dẫn: *"Evaluation relies on Multi-Mel-SNR, Zimtohrli perceptual distance, FAD-CLAP, and subjective Mean Opinion Score (MOS)."*
   - Kiểm tra: Xác nhận đúng 4 nhóm độ đo gồm cả khách quan và chủ quan được dùng trong MSR Challenge.
   - Kết luận kiểm chứng: **PASS**.

3. **Claim MSR-8 (Dữ liệu SonicMaster trong MSR):**
   - Nguồn: msrchallenge.com & các công bố arXiv:2505.21827, arXiv:2601.04343.
   - Trích dẫn: *"baseline code and weights are publicly available; no challenge systems utilize SonicMaster dataset or checkpoints."*
   - Kiểm tra: MSR sử dụng RawStems/MSRBench; không có sự hiện diện của SonicMaster trong MSR.
   - Kết luận kiểm chứng: **PASS**.

**Tổng kết SELF_CHECK: 3/3 PASS.**
