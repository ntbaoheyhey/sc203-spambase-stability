# Learning v30 — học từng mục rồi triển khai

Đọc trực tiếp 19/11/2026; ghi URL và phạm vi thực mở. Localisation v29b vẫn ưu tiên1. Suy luận áp dụng bên dưới là của Codex; không là verdict thí nghiệm hoặc bảo đảm venue.

## L1 — Khi nào audit vượt quá engineering note?

Nguồn đã mở: [ISMIR reviewer guidelines](https://ismir.net/conferences/reviewer-guidelines/), Evaluation Criteria; [IEEE SPS Guidelines for Reviewers](https://signalprocessingsociety.org/publications-resources/guidelines-reviewers), bản July2025, đoạn novelty/appropriateness và conference-to-journal; [Clean-FID project](https://www.cs.cmu.edu/~clean-fid/), Abstract/Aliased Resizing/Effects of JPEG, paper CVPR2022. ISMIR nêu chất lượng khoa học, tính mới và hiểu biết tái sử dụng; SPS yêu cầu lợi ích mới rõ và thực nghiệm hoàn chỉnh. Clean-FID nối cơ chế preprocessing với biến động metric và implementation tham chiếu. Không nguồn nào trong phần đã mở đặt quy tắc đủ hai model là chắc được nhận.

Áp dụng: claim về lớp lỗi cần đối chứng PR5, miền độ dài, replication cùng cơ chế và đối chứng âm; H1/H2/H3/H4 giải quyết các khoảng thiếu riêng. Số commit/fixtures hoặc một gain trong một repo không tự trả lời các câu hỏi đó. Chưa biết: review công khai cụ thể của Implementation Matters/Clean-FID; OpenReview r1etN1rtPB trả browser-verification, chưa đọc review. AGR47 đang tìm nguồn đó; không coi search snippet là review đã mở.

## L2 — OLA, joint diffusion và tail policy khác gì?

[SonicMaster PR5](https://github.com/AMAAI-Lab/SonicMaster/pull/5), Summary/Background/Validation, mở19/11: PR vẫn open, head hiển thịcdf4306; cần API/full SHA và code trước H1. PR mô tả main645/carry215 frames và stride880640 ở VAE hop2048, duration conditioning30s. Validation trong PR là tác giả báo, không kết quả SC203.

[SaFa v3](https://arxiv.org/html/2502.05130v3), §1–5 tới Self-Loop Latent Swap: averaging ở mỗi diffusion step có thể làm trơn latent spectrum; SaFa dùng swap phần latent overlap và reference guidance. Đây là prior art trên generation, chưa chứng minh transfer sang restoration hoặc Oobleck. Waveform OLA/crossfade ghép output sau decode; carry conditioning đưa lịch sử vào model; joint diffusion trao đổi ở từng step. Chính sách dừng/pad quyết định có tạo chunk đuôi thêm hay không, độc lập với lựa chọn operator ghép.

Áp dụng: H1 tách PR5 clock khỏi early break, H4 cần giả thuyết pad/carry riêng. Không mở lại K7b NULL chỉ vì SaFa. Chưa biết: tail implementation và zero-pad của SaFa ở exact code; paper đã mở chưa đủ khóa một arm mới, D10 sẽ bổ sung. MultiDiffusion paper gốc còn phải đọc, không nhận mô tả của SaFa là đã đọc paper gốc.

## L3 — MSR có phải đã tách rồi sửa?

[Music Source Restoration v1](https://arxiv.org/html/2505.21827v1), abstract/§1–2.1: task phục hồi stem chưa xử lý từ mixture có production degradations; RawStems578 bài, tám nhóm chính. Không đồng nhất task có stem thật với pseudo-stem localisation SC203. §1 nêu Mel-SSIM và SI-SDR; chưa đọc đủ experimental section để nhận kết quả baseline.

[Challenge summary v1](https://arxiv.org/html/2601.04343v1), §2–5: validation2000 clip10s48kHz stereo, non-blind1000 và blind500; objective Multi-Mel-SNR/Zimtohrli/FAD-CLAP và human MOS ở một tập khác. Hệ đứng đầu chuỗi separation/dereverb/denoise; nhiều hệ modular. Spearman0.9 là tương quan thứ hạng năm hệ giữa hai đường đánh giá, không clip-level human validation của từng metric.

[CUPAudioGroup v1](https://arxiv.org/html/2603.16926v1), §2–3/Table1: ensemble separation rồi targeted BSRNN restoration đã có. Vocals MMSNR trong bảng validation không tăng so baseline; percussion bypass được chọn sau validation. Không copy selection đó vào test60. Áp dụng: B phải so với prior art này và chứng minh điểm khác; sau verdict mới thiết kế TRAIN pilot. Chưa biết: pin/licence weights/chi phí tái lập và domain overlap với SonicMaster. D7 nhận phần khảo sát rộng.

## L4 — Decoder/VAE ceiling
Chưa hoàn tất; D8 được giao breadth. Chưa chọn hoặc chạy phương pháp B.

## L5 — Metric và bằng chứng người nghe
Mới kiểm phạm vi challenge ở L3; chưa chọn H7. Cần đọc validation gốc từng metric đúng domain, phân biệt hệ-level ranking với clip-level correlation. D9 không lặp AGR45 đã đóng.

## L6 — Holm/Hochberg với paired bootstrap

Câu hỏi: hiệu chỉnh họ sáu claim K thế nào khi metric/nguồn phụ thuộc? Đã mở [R stats4.6.0 p.adjust, Details](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/p.adjust.html), 19/11/2026: Holm cho strong FWER với p-values hợp lệ và không đòi independence; Hochberg cần điều kiện dependence. Vì cùng nguồn/metric, chọn Holm cho phụ lục H5; không suy Holm làm p-values sai trở thành đúng. Không lấy CI95 endpoints làm p-value hoặc sửa verdict prereg.

Đã đọc [Hall–Wilson, Biometrics47(2), 1991, §2 pp758–759](https://ruc-econometrics.weebly.com/uploads/2/3/3/8/23387606/two_guidelines_for_bootstrap_hypothesis_testing.pdf): phân bố bootstrap cho kiểm định phải phản ánh null; centered statistic và studentization có vai trò khác nhau. Áp dụng: với mean paired deltas có source rows, H5 dùng null-centered, studentized source bootstrap; cùng indices cho endpoints, không bootstrap cửa sổ. Receipt chỉ có CI endpoints không đủ; báo INCOMPLETE thay suy p.

H5 là hồi cứu sau kết quả K, không confirmatory FWER cho toàn lịch sử tìm kiếm. Cần khóa sáu family members, cách hợp nhất OR superiority/AND NI và missingness trước tính; FAD phi tuyến cần phân phối gốc và phép kiểm null phù hợp, không tự studentize bằng scalar nguồn. Đây là điểm chưa giải quyết trước prereg H5; không mở lại K để đổi kết luận.


## L2 bổ sung 2026-11-19T06:36:22.176180+00:00 — PR5 native coverage và MultiDiffusion gốc

Đã đọc exact PR5 helper/infer_single/inference_fullsong qua GitHub API và lưu full SHA tại `outputs/v30/provenance/upstream_pr5/readback.json`. PR vẫn open, headcdf43061f2474e54ec91bd0b4903eb3e5d15a229. Helper chia theo start<total; strict coverage stop trên30s vẫn cần hai chunks vì native chunk thiếu2040 so input. Đây là suy luận integer geometry của Codex, không quality measurement. H1 khóa alias P5K1=P5 ở miền này và không cắt input để tạo gain; H2 sẽ cần length grid độc lập. Câu hỏi còn mở: PR5 clock/carry geometry thay score trong common support bao nhiêu?

Đã mở [MultiDiffusion ICML2023 bản PMLR](https://proceedings.mlr.press/v202/bar-tal23a/bar-tal23a.pdf), §3 pp3–4, equations3–6/Algorithm1: tối ưu least-squares các crop updates từng denoising step; direct crops có nghiệm weighted average. Proposition3.1 đòi đúng marginal noise và zero objective, không unconditional quality guarantee. Phân biệt với waveform crossfade sau decode và policy quyết định số chunks. Không dùng paper ảnh để suy audio gain hoặc mở lại K7b.

L3 bổ sung: [MSR v1](https://arxiv.org/html/2505.21827v1), §4.3–5 đã đọc: per-stem heldout songs, synthetic degradations heuristic và single-stem models; author nhận metric disagreement/phase ambiguity. Đây không phải validation human-listening cho pseudo-stem của SC203. Không dùng kết quả VoiceFixer trong task có stem để nhận là baseline trực tiếp đủ cho mixture restoration.
