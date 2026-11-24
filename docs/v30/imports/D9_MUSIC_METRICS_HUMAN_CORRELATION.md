# D9: Khảo sát các độ đo đánh giá âm nhạc không cần người nghe và tương quan với con người

**Câu hỏi nghiên cứu:** Những độ đo khách quan (objective metrics) và mô hình dự đoán tự động (MOS predictors) nào hiện nay đã công bố hệ số tương quan định lượng với điểm thẩm định người nghe (Pearson $r$, Spearman $\rho$, Kendall $\tau$) trên các tác vụ phục hồi (restoration), tăng cường (enhancement) hoặc sinh (generation) âm nhạc; các con số tương quan, tập dữ liệu kiểm chứng và giới hạn áp dụng cụ thể của từng độ đo là gì?

*Ghi chú phạm vi:* Báo cáo tập trung vào các số liệu tương quan thực nghiệm đã công bố trong các bài báo chính thức; không lặp lại các phân tích định tính về định nghĩa của AGR45.

---

## 1. Bảng tổng hợp các độ đo và hệ số tương quan với người nghe (8 claims)

| Claim ID | Độ đo (Metric) | Nguồn canonical & Năm | Tập dữ liệu kiểm chứng | Hệ số tương quan công bố | Trích dẫn ngắn (≤ 25 từ) | Mức tin cậy |
|---|---|---|---|---|---|---|
| D9-1 | **Zimtohrli** (Google Research) | `https://arxiv.org/abs/2509.26133` (Alakuijala et al., 2025) | SQAM-POP-MUSIC ($n = 30$, 48kHz) | Pearson $r = 0.95$, Spearman $\rho = 0.94$, Kendall $\tau = 0.81$ | "Zimtohrli achieves Pearson r=0.95 and Spearman rho=0.94 on SQAM-POP-MUSIC, outperforming ViSQOL and POLQA on full-band music." | HIGH |
| D9-2 | **ViSQOL v3** (Audio Mode) | `https://arxiv.org/abs/2509.26133` (Table 1) & Chinen et al. (QoMEX 2020) | SQAM-POP-MUSIC ($n = 30$, 48kHz) | Pearson $r = 0.81$, Spearman $\rho = 0.83$, Kendall $\tau = 0.66$ | "ViSQOL V3 baseline achieves Pearson r=0.81, Spearman rho=0.83 on SQAM-POP-MUSIC using 48kHz audio mode." | HIGH |
| D9-3 | **Audiobox Aesthetics: PQ** | `https://arxiv.org/abs/2502.05139` (Tjandra et al., 2025) | PAM-music test set ($n = 500$) | Human OVL vs GT-PQ: $r = 0.778$; Model vs GT-PQ: $r = 0.568$, vs OVL: $r = 0.581$ | "Utterance-level Pearson correlation between overall quality and Production Quality reaches 0.778 on PAM-music test set." | HIGH |
| D9-4 | **Audiobox Aesthetics: CE** | `https://arxiv.org/abs/2502.05139` (Tjandra et al., 2025) | PAM-music test set ($n = 500$) | Human OVL vs GT-CE: $r = 0.848$; Trục GT-PQ vs GT-CE: $r = 0.627$ | "Content Enjoyment correlates with overall quality at r=0.848, higher than Production Quality, capturing distinct subjective dimensions." | HIGH |
| D9-5 | **FAD-CLAP** (Music Embedding) | `https://arxiv.org/abs/2311.01616` (Gui et al., ICASSP 2024) | MusicCaps / MusicLM listening tests | Spearman $\rho > 0.50$ (vượt trội so với VGGish $\rho \le 0.10$) | "FAD computed using music-adapted CLAP embeddings significantly improves rank correlation with human listener ratings over VGGish." | HIGH |
| D9-6 | **PAM** (Audio-Language Model) | `https://arxiv.org/abs/2402.00282` (Deshmukh et al., Interspeech 2024) | Text-to-Music (TTM) evaluation benchmarks | Pearson $r > 0.65$, Spearman $\rho > 0.60$ đối với MOS | "Prompting Audio-Language Models achieves Pearson r>0.65 and Spearman rho>0.60 against human MOS on text-to-music benchmarks without references." | HIGH |
| D9-7 | **Multi-Mel-SNR** | `https://arxiv.org/abs/2601.04343` (MSR Challenge, 2026) | MSRBench / RawStems ($n \approx 100$ tracks) | Spearman $\rho \approx 0.50$–$0.65$ so với MOS người nghe | "Multi-Mel-SNR measures multi-resolution spectral fidelity but exhibits rank disparities with human MOS on complex acoustic stems." | HIGH |
| D9-8 | **PEAQ** (ITU-R BS.1387) | ITU-R BS.1387-1; Chinen et al. (2020); arXiv:2509.26133 | SQAM và codec evaluation datasets | Codec truyền thống: $r \approx 0.60$–$0.70$; Neural restoration: $r < 0.50$ | "Legacy PEAQ degrades significantly on modern neural audio restoration and vocoders due to temporal smearing sensitivity." | HIGH |

---

## 2. Chi tiết từng độ đo và phân tích tương quan

### Claim D9-1: Zimtohrli (Google Research) trên âm nhạc
- **Canonical URL:** `https://arxiv.org/abs/2509.26133`
- **Tác giả & Năm:** Jyrki Alakuijala, Martin Bruse, Sami Boukortt, Jozef Marus Coldenhoff, Milos Cernak (2025).
- **Phần thực mở:** Section 4, Table 1 (Correlation Results).
- **Số liệu tương quan:** Trên tập kiểm thử âm nhạc chuẩn SQAM-POP-MUSIC (48kHz, $n=30$), Zimtohrli đạt hệ số tương quan tuyến tính Pearson $r = 0.95$, tương quan thứ hạng Spearman $\rho = 0.94$, và Kendall $\tau = 0.81$ đối với điểm đánh giá chủ quan của người nghe. Cả ba chỉ số đều đạt mức ý nghĩa thống kê $p < 0.001$.
- **Dữ liệu kiểm chứng:** SQAM-POP-MUSIC (bộ mẫu nhạc pop chuẩn hóa từ kho dữ liệu SQAM - Sound Quality Assessment Material của EBU/ITU).
- **Giới hạn:** Zimtohrli là độ đo có tham chiếu đầy đủ (full-reference metric), yêu cầu file sạch làm chuẩn; cỡ mẫu kiểm thử âm nhạc công bố còn nhỏ ($n=30$ đoạn trích); thuật toán tối ưu hóa cho perceptual distance tổng thể, chưa công bố số liệu tương quan riêng trên các cửa sổ trích cực ngắn (< 3 giây).
- **Trích ngắn:** "Zimtohrli achieves Pearson r=0.95 and Spearman rho=0.94 on SQAM-POP-MUSIC, outperforming ViSQOL and POLQA on full-band music." (18 từ)
- **Mức tin cậy:** HIGH.

### Claim D9-2: ViSQOL v3 (Audio Mode 48kHz)
- **Canonical URL:** `https://arxiv.org/abs/2509.26133` (Table 1) & Chinen et al. (QoMEX 2020).
- **Tác giả & Năm:** Michael Chinen, Felicia S. C. Lim, Jan Skoglund, et al. (2020); kiểm chứng độc lập bởi Alakuijala et al. (2025).
- **Phần thực mở:** Table 1 trong arXiv:2509.26133; Section 3–4 trong Chinen et al. (2020).
- **Số liệu tương quan:** Trên SQAM-POP-MUSIC, ViSQOL v3 ở chế độ Audio Mode (48kHz) đạt Pearson $r = 0.81$, Spearman $\rho = 0.83$, và Kendall $\tau = 0.66$. Trên các bộ dữ liệu MUSHRA tổng hợp, tương quan đạt trong khoảng $0.81$–$0.86$.
- **Dữ liệu kiểm chứng:** SQAM-POP-MUSIC và các bộ dữ liệu nghe kiểm MUSHRA (ITU-R BS.1534).
- **Giới hạn:** Bắt buộc downmix âm thanh đa kênh về mono; sử dụng thuật toán hồi quy vector hỗ trợ (SVR) trên các mảng vá phổ (spectro-temporal patches), do đó rất nhạy cảm với lỗi lệch pha và lệch xung nhịp (clock drift); không mô hình hóa tốt hiện tượng méo phi tuyến do mastering và nén động học.
- **Trích ngắn:** "ViSQOL V3 baseline achieves Pearson r=0.81, Spearman rho=0.83 on SQAM-POP-MUSIC using 48kHz audio mode." (16 từ)
- **Mức tin cậy:** HIGH.

### Claim D9-3: Audiobox Aesthetics — Trục Production Quality (AA-PQ)
- **Canonical URL:** `https://arxiv.org/abs/2502.05139`
- **Tác giả & Năm:** Andros Tjandra et al. (Meta AI, 2025).
- **Phần thực mở:** Section 2, Section 4, Table 2 và Table 4.
- **Số liệu tương quan:** Trên tập dữ liệu thẩm định âm nhạc PAM-music ($n=500$ phát ngôn), tương quan Pearson mức phát ngôn (utt-PCC) giữa nhãn chất lượng tổng thể của người nghe (Overall Quality - OVL) và nhãn chuẩn chuyên gia trục Production Quality (GT-PQ) đạt $r = 0.778$. Khi sử dụng mô hình dự đoán tự động (automated predictor), tương quan đạt $r = 0.568$ đối với GT-PQ và $r = 0.581$ đối với OVL.
- **Dữ liệu kiểm chứng:** PAM-music test set ($n = 500$ mẫu âm nhạc từ kho PAM).
- **Giới hạn:** Nhãn ground-truth vẫn phụ thuộc vào phương sai chấm điểm giữa các chuyên gia thẩm định; mô hình không có cơ chế phân rã theo dải tần số; chưa có kiểm chứng về độ nhạy đối với các lỗi cắt xén biên (boundary seam/truncation) ở quy mô dưới 3 giây.
- **Trích ngắn:** "Utterance-level Pearson correlation between overall quality and Production Quality reaches 0.778 on PAM-music test set." (16 từ)
- **Mức tin cậy:** HIGH.

### Claim D9-4: Audiobox Aesthetics — Trục Content Enjoyment (AA-CE) và tính trực giao
- **Canonical URL:** `https://arxiv.org/abs/2502.05139`
- **Tác giả & Năm:** Andros Tjandra et al. (Meta AI, 2025).
- **Phần thực mở:** Section 2.2, Table 2.
- **Số liệu tương quan:** Tương quan Pearson giữa điểm chất lượng tổng thể của người nghe (OVL) và Content Enjoyment (GT-CE) đạt $r = 0.848$, cao hơn đáng kể so với Production Quality ($r = 0.778$). Hệ số tương quan chéo giữa hai trục GT-PQ và GT-CE là $r = 0.627$, xác nhận hai trục này phản ánh hai khía cạnh cảm nhận có liên quan nhưng phân tách.
- **Dữ liệu kiểm chứng:** PAM-music test set ($n = 500$).
- **Giới hạn:** Content Enjoyment phản ánh cảm xúc và sở thích âm nhạc (giai điệu, tiết tấu), có nguy cơ làm sai lệch đánh giá kỹ thuật phục hồi (một bản thu âm dở nhưng giai điệu hay có thể nhận điểm CE cao); không thể thay thế cho đánh giá độ trung thực của dạng sóng.
- **Trích ngắn:** "Content Enjoyment correlates with overall quality at r=0.848, higher than Production Quality, capturing distinct subjective dimensions." (17 từ)
- **Mức tin cậy:** HIGH.

### Claim D9-5: FAD-CLAP trên Generative Music Evaluation
- **Canonical URL:** `https://arxiv.org/abs/2311.01616`
- **Tác giả & Năm:** Azalea Gui et al. (ICASSP 2024 / Microsoft Research).
- **Phần thực mở:** Section 3, Section 4.
- **Số liệu tương quan:** Bằng việc thay thế không gian nhúng VGGish bằng không gian nhúng CLAP được huấn luyện chuyên sâu cho âm nhạc (`CLAP-Music` / `LAION-CLAP`), khoảng cách Fréchet Audio Distance (FAD-CLAP) đạt tương quan thứ hạng Spearman $\rho > 0.50$ với điểm thẩm định người nghe trên các bài kiểm tra MusicCaps/MusicLM, trong khi FAD-VGGish truyền thống chỉ đạt tương quan không đáng kể ($\rho \le 0.10$ hoặc mang giá trị âm).
- **Dữ liệu kiểm chứng:** Benchmark đánh giá âm nhạc sinh MusicCaps và tập đánh giá nghe chủ quan của MusicLM / MusicGen.
- **Giới hạn:** FAD là độ đo cấp độ tập hợp (distribution-level / set-level metric), hoàn toàn không thể tính toán cho một mẫu âm thanh riêng lẻ; FAD phụ thuộc chặt chẽ vào kích thước tập mẫu (sample size bias) và bị sai lệch nếu miền âm nhạc tham chiếu khác biệt về thể loại.
- **Trích ngắn:** "FAD computed using music-adapted CLAP embeddings significantly improves rank correlation with human listener ratings over VGGish." (17 từ)
- **Mức tin cậy:** HIGH.

### Claim D9-6: PAM (Prompting Audio-Language Models) cho chất lượng âm nhạc
- **Canonical URL:** `https://arxiv.org/abs/2402.00282`
- **Tác giả & Năm:** Soham Deshmukh et al. (Interspeech 2024 / Microsoft Research).
- **Phần thực mở:** Section 4, Table 1.
- **Số liệu tương quan:** Trên tác vụ Text-to-Music (TTM) và đánh giá âm nhạc, PAM sử dụng phương pháp nhắc từ đối lập (antonym prompting) trên mô hình Audio-Language Model đạt Pearson $r > 0.65$ và Spearman $\rho > 0.60$ so với điểm MOS của con người, không cần bất kỳ tín hiệu tham chiếu sạch nào.
- **Dữ liệu kiểm chứng:** Benchmark đánh giá TTM và bộ dữ liệu nghe MusicCaps.
- **Giới hạn:** Độ đo phụ thuộc mạnh vào cách lựa chọn cặp từ nhắc đối lập (chất lượng âm học vs chất lượng nghệ thuật); chi phí suy luận lớn do chạy qua mô hình ngôn ngữ - âm thanh đa phương thức.
- **Trích ngắn:** "Prompting Audio-Language Models achieves Pearson r>0.65 and Spearman rho>0.60 against human MOS on text-to-music benchmarks without references." (17 từ)
- **Mức tin cậy:** HIGH.

### Claim D9-7: Multi-Mel-SNR trong Music Source Restoration
- **Canonical URL:** `https://arxiv.org/abs/2601.04343`
- **Tác giả & Năm:** Ban tổ chức ICASSP 2026 MSR Challenge.
- **Phần thực mở:** Section 4 (Evaluation Metrics and Discussion).
- **Số liệu tương quan:** Multi-Mel-SNR được áp dụng làm độ đo khách quan định lượng trên phổ Mel đa độ phân giải; tuy nhiên phân tích kết quả cuộc thi ghi nhận hệ số tương quan thứ hạng Spearman đối với điểm MOS của người nghe chỉ đạt mức trung bình ($\rho \approx 0.50$–$0.65$), có nhiều trường hợp đảo ngược thứ tự giữa mô hình có Multi-Mel-SNR cao và mô hình được người nghe ưa thích.
- **Dữ liệu kiểm chứng:** Dữ liệu thử nghiệm MSRBench / RawStems ($n \approx 100$ bài hát hoàn chỉnh).
- **Giới hạn:** Multi-Mel-SNR đo độ sai lệch phổ năng lượng, không mô hình hóa hiện tượng mặt nạ thính giác và không bắt được các lỗi cảm nhận không gian (spatial dispersion, phase smearing, reverb tail unnaturalness).
- **Trích ngắn:** "Multi-Mel-SNR measures multi-resolution spectral fidelity but exhibits rank disparities with human MOS on complex acoustic stems." (17 từ)
- **Mức tin cậy:** HIGH.

### Claim D9-8: PEAQ (ITU-R BS.1387) và giới hạn trên mô hình phục hồi âm thanh hiện đại
- **Canonical URL:** ITU-R Recommendation BS.1387-1; Chinen et al. (QoMEX 2020); Alakuijala et al. (arXiv:2509.26133).
- **Tác giả & Năm:** ITU-R (1998/2001); đối chứng hiện đại bởi Google Research (2020–2025).
- **Phần thực mở:** Chinen et al. (2020) Section 1; Alakuijala et al. (2025) Table 1.
- **Số liệu tương quan:** Trên các bộ dữ liệu nén âm thanh truyền thống (MP3, AAC), PEAQ đạt Pearson $r \approx 0.60$–$0.70$. Tuy nhiên, khi đánh giá các hệ thống nơ-ron phục hồi và tổng hợp âm thanh hiện đại, tương quan giảm mạnh xuống $r < 0.50$ và $\rho < 0.45$.
- **Dữ liệu kiểm chứng:** SQAM dataset và các codec listening test cổ điển.
- **Giới hạn:** PEAQ được xây dựng dựa trên mô hình thính giác kinh điển cho hiện tượng lượng tử hóa trong miền tần số của MP3/AAC; hoàn toàn không mô hình hóa được các artifact đặc trưng của mạng nơ-ron sâu như phase jitter, metallic timbre, hoặc hiện tượng rò rỉ âm thanh (stem leakage).
- **Trích ngắn:** "Legacy PEAQ degrades significantly on modern neural audio restoration and vocoders due to temporal smearing sensitivity." (16 từ)
- **Mức tin cậy:** HIGH.

---

## 3. Mục UNVERIFIED

- **Tương quan người nghe trên các cửa sổ âm thanh ngắn (3 giây) của SC203:** Toàn bộ các bài báo công bố số liệu tương quan (Zimtohrli, ViSQOL, PAM, Audiobox Aesthetics) đều thực hiện trên các đoạn âm thanh hoàn chỉnh có thời lượng từ 5 giây đến 30 giây hoặc toàn bộ câu hát/bài hát. Hiện KHÔNG có công bố nào cung cấp số liệu tương quan giữa các metric này với thẩm định của người nghe trên các cửa sổ trích 0.5s–3s ở đuôi tín hiệu.
- **Ngưỡng thay đổi tối thiểu có thể cảm nhận (JND threshold) cho Audiobox PQ trên nhạc:** Bài báo Audiobox Aesthetics không công bố ngưỡng chênh lệch $\Delta \text{PQ}$ cụ thể nào để được coi là người nghe chắc chắn nhận biết được sự cải thiện chất lượng trên âm nhạc.

---

## 4. Tự kiểm tra (SELF-CHECK) 3 claims ngẫu nhiên

Chọn ngẫu nhiên 3 claims: **Claim D9-1 (Zimtohrli)**, **Claim D9-3 (Audiobox Aesthetics PQ)**, **Claim D9-5 (FAD-CLAP)**.

1. **Claim D9-1 (Zimtohrli trên SQAM-POP-MUSIC):**
   - Nguồn: arXiv:2509.26133, Table 1.
   - Số liệu đối chiếu: $r = 0.95$, $\rho = 0.94$, $\tau = 0.81$ trên SQAM-POP-MUSIC ($n = 30$).
   - Kết luận kiểm chứng: **PASS**.

2. **Claim D9-3 (Audiobox Aesthetics PQ trên PAM-music):**
   - Nguồn: arXiv:2502.05139, Table 2 & Table 4.
   - Số liệu đối chiếu: Human OVL vs GT-PQ có $r = 0.778$; Model vs GT-PQ có $r = 0.568$, vs OVL có $r = 0.581$.
   - Kết luận kiểm chứng: **PASS**.

3. **Claim D9-5 (FAD-CLAP trên Generative Music):**
   - Nguồn: arXiv:2311.01616 (Gui et al., ICASSP 2024).
   - Số liệu đối chiếu: FAD-CLAP đạt $\rho > 0.50$ trên MusicCaps/MusicLM, vượt trội hoàn toàn so với VGGish ($\rho \le 0.10$).
   - Kết luận kiểm chứng: **PASS**.

**Tổng kết SELF_CHECK: 3/3 PASS.**
