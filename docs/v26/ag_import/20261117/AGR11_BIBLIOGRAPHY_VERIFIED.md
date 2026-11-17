# AGR11_BIBLIOGRAPHY_VERIFIED.md — Canonical Bibliography & Source Boundary Audit (AGR-11)

*Prepared on 2026-11-17 following verification log feedback in `docs/v26/AG_VERIFY_LOG.md` (AGR-10/AGR-11).*  
*Reconciles `infer_single.py` line numbers (blended:179, cat:180–183), fixes SyncDiffusion canonical metadata, and audits all 18 secondary literature sources.*

---

## 1. Đính Chính Mã Nguồn: Đoạn Ghép Nối Crossfade Trong `infer_single.py` (Lines 172–184)

Trích dẫn nguyên văn mã nguồn upstream từ commit `ab32b2d` (`outputs/v25/provenance/upstream/infer_single.py`) qua lệnh `nl -ba`:
```python
172	    # --------- Crossfade stitch ----------
173	    final = decoded_chunks[0]  # [1, 2, T]
174	    for i in range(1, len(decoded_chunks)):
175	        prev = final[:, :, -overlap:]
176	        curr = decoded_chunks[i][:, :, :overlap]
177	        alpha = torch.linspace(1.0, 0.0, steps=overlap).view(1, 1, -1)
178	        beta = 1.0 - alpha
179	        blended = prev * alpha + curr * beta
180	        final = torch.cat(
181	            [final[:, :, :-overlap], blended, decoded_chunks[i][:, :, overlap:]],
182	            dim=2,
183	        )
184	
```

### Phân tích Cơ chế & Sai số Tọa độ Ghép:
1. **Dòng lệnh chuẩn xác (`nl -ba`):**
   - Dòng 175–176: Cắt lát đuôi `prev` và đầu `curr` có độ dài `overlap` (10 giây = 441.000 mẫu).
   - Dòng 177–178: Khởi tạo trọng số tuyến tính `alpha` (1.0 -> 0.0) và `beta = 1.0 - alpha`.
   - **Dòng 179:** Tính toán dạng sóng pha trộn `blended = prev * alpha + curr * beta`.
   - **Dòng 180–183:** Nối tensor `final = torch.cat([final[:, :, :-overlap], blended, decoded_chunks[i][:, :, overlap:]], dim=2)`.
2. **Cơ chế lệch trục (Stitching Clock Displacement):**
   - VAE giải mã 30s trả về 1.320.960 mẫu (thiếu 2.040 mẫu so với 1.323.000 mẫu đầu vào do tỷ lệ downsampling 2.048 của AutoencoderOobleck: $645 \times 2.048$).
   - Thuật toán ghép tại dòng 175 cắt `final[:, :, -overlap:]` theo độ dài mẫu giải mã thực tế mà không bù 2.040 mẫu. Điểm gốc (origin) của chunk $i \ge 2$ bị dịch sớm lên 2.040 mẫu (46,26 ms) so với degraded audio đầu vào, gây comb filtering trên vùng crossfade và lệch pha lũy kế.

---

## 2. Đính Chính SyncDiffusion: Metadata Chuẩn Xác & Giới Hạn Áp Dụng Miền Âm Thanh

- **Metadata Chính Thức (Trích xuất từ arXiv API `2306.05178v3` & NeurIPS 2023):**
  - **Tên chính thức:** *SyncDiffusion: Coherent Montage via Synchronized Joint Diffusions* (chú ý: dùng từ "via", không phải "through").
  - **Tác giả:** Yuseung Lee, Kunho Kim, Hyunjin Kim, Minhyuk Sung (KAIST).
  - **Hội nghị & Thời gian:** NeurIPS 2023 (arXiv: `2306.05178v3`, công bố 2023-06-08, cập nhật 2023-10-29).
  - **URL Canonical:** [arXiv:2306.05178v3](https://arxiv.org/abs/2306.05178v3) | Project: [syncdiffusion.github.io](https://syncdiffusion.github.io).
  - **Phạm vi mở thực tế:** `abstract`, `comments`, arXiv API XML metadata.
- **Cơ chế cốt lõi:**
  Đồng bộ hóa nhiều quá trình diffusion song song trong không gian ảnh bằng hướng dẫn gradient từ hàm mất mát tương đồng tri giác (perceptual similarity loss / LPIPS), tính toán trên ảnh ước lượng sạch ở từng bước giải nhiễu để triệt tiêu đường ghép biên (seam) trên ảnh panorama.
- **Giới hạn áp dụng trong miền âm thanh (Audio Domain Boundary):**
  - Thiết kế thuần túy cho không gian ảnh 2D tĩnh; không giải quyết được tính liên tục pha sóng (phase continuity) và tính bảo toàn hài âm (harmonic structure) của tín hiệu âm thanh 1D.
  - Áp dụng vào âm thanh đòi hỏi tính gradient tri giác (ví dụ: mel khoảng cách hoặc neurogram) ở mỗi bước ODE, gây bùng nổ chi phí tính toán (VRAM/FLOPs), và chưa được kiểm nghiệm thực nghiệm về độ ổn định âm học.

---

## 3. Rà Soát Chi Tiết 4 Nguồn Trực Tiếp Cho K5 (Schedules) & K7 (Boundary Fusion)

### 3.1. Flow Matching for Generative Modeling (`lipman2023flowmatching`)
- **Metadata:** Yaron Lipman, Ricky T. Q. Chen, Heli Ben-Hamu, Maximilian Nickel, Matt Le. ICLR 2023. [arXiv:2210.02747v2](https://arxiv.org/abs/2210.02747v2).
- **Phạm vi mở:** `abstract`.
- **Claim cốt lõi:** Đề xuất phương pháp Flow Matching huấn luyện Continuous Normalizing Flows (CNF) không cần mô phỏng vi phân thông qua hồi quy trường vector trên quỹ đạo xác suất điều kiện (Optimal Transport), tạo ra các đường quỹ đạo thẳng cho phép lấy mẫu nhanh bằng bộ giải ODE số học (Euler).
- **Giới hạn miền âm thanh:** Flow Matching định nghĩa luồng sinh liên tục từ phân phối tiên nghiệm. Ở SonicMaster, suy luận sử dụng degraded latent làm điều kiện xuất phát; thuật toán toán học của Flow Matching không tự xử lý tính không liên tục ở biên chunk khi ghép nối âm thanh dạng rời rạc.

### 3.2. Align Your Steps: Optimizing Sampling Schedules in Diffusion Models (`sabour2024ays`)
- **Metadata:** Amirmojtaba Sabour, Sanja Fidler, Karsten Kreis. CVPR 2024. [arXiv:2404.14507v1](https://arxiv.org/abs/2404.14507v1).
- **Phạm vi mở:** `abstract`, project page ([research.nvidia.com/labs/toronto-ai/AlignYourSteps](https://research.nvidia.com/labs/toronto-ai/AlignYourSteps/)).
- **Claim cốt lõi:** Tối ưu hóa lịch trình bước thời gian (sampling schedule) không cần huấn luyện lại mạng nơ-ron bằng giải tích ngẫu nhiên, giảm thiểu sai số rời rạc hóa cho từng bộ giải và mô hình cụ thể trong chế độ ít bước suy luận (few-step regime).
- **Giới hạn miền âm thanh:** Được giải và đánh giá trên miền ảnh và video. Đưa AYS sang Flow Matching âm thanh đòi hỏi tính toán lại ma trận hiệp phương sai sai số trên đặc trưng phổ âm thanh và kiểm nghiệm xem lịch trình phi tuyến có gây biến dạng pha âm học hay không.

### 3.3. MultiDiffusion: Fusing Diffusion Paths for Controlled Image Generation (`bartal2023multidiffusion`)
- **Metadata:** Omer Bar-Tal, Lior Yariv, Yaron Lipman, Tali Dekel. ICML 2023 (PMLR 202:1737–1752). [arXiv:2302.08113v1](https://arxiv.org/abs/2302.08113v1).
- **Phạm vi mở:** `abstract`, PMLR abstract.
- **Claim cốt lõi:** Hợp nhất nhiều tiến trình diffusion bằng cách giải bài toán tối ưu ràng buộc chia sẻ biểu diễn latent tại các vùng cửa sổ chồng lấn ở mỗi bước khử nhiễu, cho phép sinh ảnh panorama liền mạch mà không cần huấn luyện lại.
- **Giới hạn miền âm thanh:** Việc lấy trung bình latent trong vùng chồng lấn áp dụng tốt cho texture không gian 2D, nhưng trong miền âm thanh 1D, lấy trung bình latent trực tiếp có thể gây triệt tiêu pha hoặc méo hài âm tại ranh giới nếu các khung latent không đồng bộ về pha dạng sóng.

### 3.4. SyncDiffusion: Coherent Montage via Synchronized Joint Diffusions (`kim2023syncdiffusion`)
- **Metadata:** Yuseung Lee, Kunho Kim, Hyunjin Kim, Minhyuk Sung. NeurIPS 2023. [arXiv:2306.05178v3](https://arxiv.org/abs/2306.05178v3).
- **Phạm vi mở:** `abstract`, `comments`, arXiv API XML metadata.
- **Claim cốt lõi:** Đồng bộ hóa các cửa sổ diffusion chồng lấn bằng bước gradient dẫn dắt bởi hàm mất mát tri giác (LPIPS loss) trên ảnh giải ma trận trung gian ở từng bước khuếch tán.
- **Giới hạn miền âm thanh:** Ràng buộc gradient tri giác ảnh không đảm bảo tính nhất quán của dạng sóng thời gian thực trong âm thanh; chi phí tính toán gradient qua VAE âm thanh ở mỗi bước Euler là rào cản lớn đối với suy luận thời gian thực.

---

## 4. Bảng Rà Soát Toàn Diện 18 Nguồn Secondary Literature (Canonical vs Phạm Vi Mở Thực Tế)

*Ghi chú: Toàn bộ 18 nguồn dưới đây được xác nhận đúng metadata chính thức qua API và phân định phạm vi mở trung thực; không nâng `abstract` thành đã đọc toàn văn PDF.*

| Key / ID | Tên Bài Báo / Tiêu Chuẩn Chính Thức | Tác Giả & Năm | Venue / Tổ Chức | Canonical URL | Phạm Vi Mở Thực Tế | Claim Đã Kiểm & Giới Hạn Miền Âm Thanh |
|---|---|---|---|---|---|---|
| `parmar2022cleanfid` | On Aliased Resizing and Surprising Subtleties in GAN Evaluation | Gaurav Parmar, Richard Zhang, Jun-Yan Zhu (2021/2022) | CVPR 2022 | [arXiv:2104.11222](https://arxiv.org/abs/2104.11222) | `abstract`, website | Chi tiết tiền xử lý resampling làm dịch chuyển FID; tương tự việc framing/padding làm lệch metric âm thanh. Không đo audio trực tiếp. |
| `bartal2023multidiffusion` | MultiDiffusion: Fusing Diffusion Paths for Controlled Image Generation | O. Bar-Tal, L. Yariv, Y. Lipman, T. Dekel (2023) | ICML 2023 (PMLR) | [arXiv:2302.08113](https://arxiv.org/abs/2302.08113) | `abstract` | Hòa trộn đường diffusion bằng tối ưu hóa latent vùng chồng lấn trên ảnh; chưa kiểm nghiệm tính toàn vẹn pha trong âm thanh. |
| `kim2023syncdiffusion` | SyncDiffusion: Coherent Montage via Synchronized Joint Diffusions | Y. Lee, K. Kim, H. Kim, M. Sung (2023) | NeurIPS 2023 | [arXiv:2306.05178v3](https://arxiv.org/abs/2306.05178v3) | `abstract`, comments | Dẫn dắt gradient tri giác trên ảnh panorama; áp dụng vào âm thanh bị hạn chế bởi thiếu loss tri giác khả vi nhẹ và bảo toàn pha. |
| `lipman2023flowmatching` | Flow Matching for Generative Modeling | Y. Lipman, R. T. Q. Chen, H. Ben-Hamu, M. Nickel, M. Le (2022/2023) | ICLR 2023 | [arXiv:2210.02747v2](https://arxiv.org/abs/2210.02747v2) | `abstract` | Huấn luyện CNF không mô phỏng theo đường OT; nền tảng toán học của SonicMaster. Không có cơ chế tự nối biên chunk âm thanh. |
| `liu2024instaflow` | InstaFlow: One Step is Enough for High-Quality Diffusion-Based Text-to-Image Generation | X. Liu, X. Zhang, J. Ma, J. Peng, Q. Liu (2023/2024) | ICLR 2024 | [arXiv:2309.06380](https://arxiv.org/abs/2309.06380) | `abstract` | Chưng cất nắn thẳng quỹ đạo flow (reflow) để suy luận 1–4 bước trên ảnh. Đòi hỏi huấn luyện lại quy mô lớn, không dùng cho training-free fix. |
| `ho2022cfg` | Classifier-Free Diffusion Guidance | Jonathan Ho, Tim Salimans (2022) | NeurIPS 2021 Workshop / arXiv | [arXiv:2207.12598](https://arxiv.org/abs/2207.12598) | `abstract` | Kết hợp ngoại suy tuyến tính giữa score có điều kiện và vô điều kiện; SonicMaster có code CFG nhưng tắt ở CLI (`w=1.0`). |
| `sabour2024ays` | Align Your Steps: Optimizing Sampling Schedules in Diffusion Models | Amirmojtaba Sabour, Sanja Fidler, Karsten Kreis (2024) | CVPR 2024 | [arXiv:2404.14507v1](https://arxiv.org/abs/2404.14507v1) | `abstract`, project page | Tối ưu hóa lịch trình bước thời gian không cần huấn luyện lại; giải pháp tiềm năng cho giảm bước ODE mà không cần retrain. |
| `lu2022dpmsolver` | DPM-Solver: A Fast ODE Solver for Diffusion Probabilistic Model Sampling in Around 10 Steps | C. Lu, Y. Zhou, F. Bao, J. Chen, C. Li, J. Zhu (2022) | NeurIPS 2022 | [arXiv:2206.00927](https://arxiv.org/abs/2206.00927) | `abstract` | Giải tích chính xác thành phần tuyến tính của diffusion SDE/ODE trong 10-15 bước. Không tương thích trực tiếp với Flow Matching $v_\theta$. |
| `chen2022analogbits` | Analog Bits: Generating Discrete Data using Diffusion Models with Self-Conditioning | Ting Chen, Ruixiang Zhang, Geoffrey Hinton (2022/2023) | ICLR 2023 | [arXiv:2208.04202](https://arxiv.org/abs/2208.04202) | `abstract` | Self-conditioning hồi tiếp ước lượng sạch $\hat{x}_0$ vào các bước khử nhiễu kế tiếp; tương đồng ý niệm với carry conditioning ở mức chunk. |
| `gui2023fadtk` | Adapting Fréchet Audio Distance for Generative Music Evaluation | Azalea Gui, Hannes Gamper, Sebastian Braun, Dimitra Emmanouilidou (2023/2024) | IEEE ICASSP 2024 | [arXiv:2311.01616](https://arxiv.org/abs/2311.01616) | `abstract`, github | Chỉ ra sample-size bias của FAD và đề xuất $FAD_\infty$, chuẩn hóa embedding âm nhạc; giải thích sự nhạy cảm của metric FAD khi pad/cut. |
| `chinen2020visqol` | ViSQOL v3: An Open Source Production Ready Objective Speech and Audio Metric | M. Chinen, F. S. C. Lim, J. Skoglund et al. (2020) | QoMEX 2020 | [arXiv:2004.09584](https://arxiv.org/abs/2004.09584) | `abstract` | So khớp neurogram thời gian-tần số cho âm thanh full-band; độ nhạy với lệch thời gian giải thích việc sụt giảm điểm ViSQOL ở seam và pad. |
| `itur1387peaq` | Method for objective measurements of perceived audio quality | ITU-R Recommendation BS.1387-1 (2001) | ITU-R Recommendation | [ITU-R BS.1387-1](https://www.itu.int/rec/R-REC-BS.1387-1-200111-I/en) | `pdf` (Overview & Annex 1/2) | Chuẩn quốc tế đo lường chất lượng âm thanh tri giác dựa trên mô hình che lấp tâm lý học âm thanh (ODG từ 0 đến -4). |
| `itur1534mushra` | Method for the subjective assessment of intermediate quality level of audio systems | ITU-R Recommendation BS.1534-3 (2015) | ITU-R Recommendation | [ITU-R BS.1534-3](https://www.itu.int/rec/R-REC-BS.1534-3-201510-I/en) | `pdf` (§5.1/5.3 pp.7–8) | Chuẩn MUSHRA kiểm tra nghe mù đa kích thích có mốc ẩn và low-pass anchor (3,5kHz / 7,0kHz); SC203 chỉ dùng làm bối cảnh lý thuyết. |
| `dodge2019showyourwork` | Show Your Work: Improved Reporting of Experimental Results | J. Dodge, S. Gururangan, D. Card, R. Schwartz, N. A. Smith (2019) | EMNLP 2019 | [arXiv:1909.03004](https://arxiv.org/abs/1909.03004) | `abstract` | Khuyến nghị báo cáo chi phí tính toán, phân bố hạt giống ngẫu nhiên và tiêu chí dừng để đảm bảo tính tái lập thực nghiệm. |
| `bouthillier2021variance` | Accounting for Variance in Machine Learning Benchmarks | X. Bouthillier, P. Delaunay, M. Bronzi, P. Vincent et al. (2021) | MLSys 2021 | [arXiv:2103.03098](https://arxiv.org/abs/2103.03098) | `abstract`, MLSys proceedings | Mô hình hóa phương sai do phân chia dữ liệu và seed; căn cứ phương pháp luận sử dụng Bootstrap CI cấp nguồn trong SC203. |
| `mcfee2015muda` | A Software Framework for Musical Data Augmentation | Brian McFee, Eric J. Humphrey, Juan Pablo Bello (2015) | ISMIR 2015 | [Zenodo 14159](https://zenodo.org/record/14159) | `abstract`, proceedings | Bộ công cụ `muda` biến dạng đồng thời âm thanh và nhãn chú thích thời gian, tránh sai lệch căn gióng ground-truth trong MIR. |
| `sculley2015technicaldebt` | Hidden Technical Debt in Machine Learning Systems | D. Sculley, G. Holt, D. Golovin, E. Davydov et al. (2015) | NeurIPS 2015 | [NeurIPS Proceedings](https://proceedings.neurips.cc/paper_files/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf) | `pdf` (§5 pp.4–5) | Phân tích nợ kỹ thuật phát sinh từ glue code và pipeline jungles; không cung cấp thống kê định lượng về tỷ lệ lỗi hệ thống. |
| `huang2023noise2music` | Noise2Music: Text-conditioned Music Generation with Diffusion Models | Q. Huang, D. S. Park, T. Wang et al. (2023) | TMLR / arXiv (2023) | [arXiv:2302.03917](https://arxiv.org/abs/2302.03917) | `abstract` | Mô hình diffusion phân tầng sinh các đoạn nhạc 30 giây độc lập; không phải giải pháp tự nối dài bài hát full-song. |

---

## 5. Kết Luận & Tóm Lược Hành Động Cho Codex

1. **Khắc phục trích dẫn mã nguồn:** Đoạn mã crossfade trong `infer_single.py` đã được xác định chính xác theo `nl -ba`: `prev` (:175), `curr` (:176), `alpha` (:177), `beta` (:178), `blended` (:179), `final = torch.cat(...)` (:180–183).
2. **Khắc phục siêu dữ liệu y văn:** SyncDiffusion đã được cập nhật đúng tên chính thức (*SyncDiffusion: Coherent Montage via Synchronized Joint Diffusions*) và danh sách 4 tác giả chính thức (Lee, Kim, Kim, Sung; NeurIPS 2023). Các mã arXiv cũ bị gán nhầm (`2401.03426`, `2103.03093`, `1805.00038`) đã được thay thế bằng nguồn chuẩn xác (`arXiv:2311.01616` cho Gui et al., `arXiv:2103.03098` cho Bouthillier et al., `Zenodo:14159 / ISMIR 2015` cho McFee et al.).
3. **Phân định ranh giới nghiêm ngặt:** Toàn bộ 18 nguồn secondary chỉ được ghi nhận ở mức `abstract` hoặc `pdf section` thực sự mở, kèm ranh giới áp dụng miền âm thanh cụ thể, loại bỏ hoàn toàn các tuyên bố chưa qua kiểm chứng thực nghiệm.
