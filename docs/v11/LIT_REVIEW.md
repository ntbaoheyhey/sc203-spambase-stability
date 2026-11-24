# Phase L — tổng quan có nguồn

Ngày 2026-11-07. Đã mở 17 bản ghi nguồn (16 công trình độc lập; SonicMaster có hai phiên bản), trong đó 11 bản ghi từ 2024–2026. Chỉ S01 đã đọc phần toàn văn HTML; các nguồn còn lại ở mức abstract/bibliography. Không tuyên bố đã đọc PDF. Receipt: `outputs/v11_20261107T134644Z/literature-access.json`.

## S01 — SonicMaster: Towards Controllable All-in-One Music Restoration and Mastering
Jan Melechovsky; Ambuj Mehrish; Dorien Herremans (2025), arXiv v1. [Nguồn](https://arxiv.org/html/2508.03448v1). Đã mở: full HTML, sections Experimental Setup, Results; lines 224–254.
Protocol gốc có degraded/reconstructed input, Text2FX-EQ, WPE, HPSS; metric thuộc tính và FAD/KL/SSIM/PQ. Các metric tham chiếu không đồng nghĩa chất lượng nghe; giữ no-op làm baseline.

## S02 — Meta Audiobox Aesthetics: Unified Automatic Quality Assessment for Speech, Music, and Sound
Andros Tjandra et al. (2025), arXiv. [Nguồn](https://arxiv.org/abs/2502.05139). Đã mở: abstract.
Bốn trục đánh giá, predictor không tham chiếu so với MOS; dùng PQ như ràng buộc phụ, không coi là nghe thử thật.

## S03 — Adapting Frechet Audio Distance for Generative Music Evaluation
Azalea Gui; Hannes Gamper; Sebastian Braun; Dimitra Emmanouilidou (2024), ICASSP (abstract arXiv v2). [Nguồn](https://arxiv.org/abs/2311.01616). Đã mở: abstract.
FAD lệ thuộc cỡ mẫu, embedding và tập tham chiếu; báo CI theo nguồn, không diễn giải FAD là metric từng clip hoặc có cỡ mẫu tối thiểu phổ quát.

## S04 — KAD: No More FAD! An Effective and Efficient Evaluation Metric for Audio Generation
Yoonjin Chung; Pilsun Eu; Junwon Lee; Keunwoo Choi; Juhan Nam; Ben Sangbae Chon (2025), arXiv. [Nguồn](https://arxiv.org/abs/2502.15602). Đã mở: abstract.
Phê bình giả định Gaussian và bias cỡ mẫu của FAD; KAD chỉ là hướng tương lai, không thay metric đã khóa.

## S05 — PED-ANOVA: Efficiently Quantifying Hyperparameter Importance in Arbitrary Subspaces
Shuhei Watanabe; Archit Bansal; Frank Hutter (2023), IJCAI. [Nguồn](https://ijcai.org/proceedings/2023/488). Đã mở: abstract; DOI 10.24963/ijcai.2023/488.
Độ quan trọng trong vùng tốt có thể khác toàn miền; dùng PED-ANOVA song song fANOVA, không diễn giải importance là nhân quả.

## S06 — Fréchet Audio Distance: A Reference-Free Metric for Evaluating Music Enhancement Algorithms
Kevin Kilgour; Mauricio Zuluaga; Dominik Roblek; Matthew Sharifi (2019), Interspeech. [Nguồn](https://www.isca-archive.org/interspeech_2019/kilgour19_interspeech.html). Đã mở: abstract; DOI 10.21437/Interspeech.2019-2219.
Đánh giá metric tín hiệu có thể bỏ lỡ biến dạng nghe; bằng chứng về FAD phụ thuộc môi trường thí nghiệm, không đảm bảo tương quan trên cohort của ta.

## S07 — The AudioMOS Challenge 2025
Wen-Chin Huang et al. (2025), ASRU (theo abstract). [Nguồn](https://arxiv.org/abs/2509.01336). Đã mở: abstract.
Các track chất lượng âm thanh tổng hợp và Audiobox cho thấy dự đoán chất lượng là bài toán riêng; cần kiểm miền phục hồi nhạc.

## S08 — Correlation of Fréchet Audio Distance With Human Perception of Environmental Audio Is Embedding Dependant
Modan Tailleur; Junwon Lee; Mathieu Lagrange; Keunwoo Choi; Laurie M. Heller; Keisuke Imoto; Yuki Okamoto (2024), arXiv. [Nguồn](https://arxiv.org/abs/2403.17508). Đã mở: abstract.
Embedding tốt trên môi trường âm thanh chưa chắc tốt cho nhạc; giữ CLAP pin sẵn và nêu giới hạn.

## S09 — An Efficient Approach for Assessing Hyperparameter Importance
Frank Hutter; Holger Hoos; Kevin Leyton-Brown (2014), ICML. [Nguồn](https://proceedings.mlr.press/v32/hutter14.html). Đã mở: abstract.
Surrogate random forest cho marginal và interaction fANOVA; báo sai số surrogate, biên độ metric, bootstrap trial.

## S10 — An Analysis of the Variance of Diffusion-based Speech Enhancement
Bunlong Lay; Timo Gerkmann (2024), Interspeech. [Nguồn](https://www.isca-archive.org/interspeech_2024/lay24_interspeech.html). Đã mở: abstract.
Variance điều khiển trade-off khử nhiễu/biến dạng trong speech diffusion; không chứng minh SonicMaster cần stochastic seed inference.

## S11 — The Perception-Distortion Tradeoff
Yochai Blau; Tomer Michaeli (2018), CVPR. [Nguồn](https://arxiv.org/abs/1711.06077). Đã mở: abstract.
Lý thuyết trong ảnh cảnh báo tối ưu distortion không đảm bảo perceptual quality; dùng như động lực, không tuyên bố là chứng minh cho PQ âm nhạc.

## S12 — Optuna: A Next-generation Hyperparameter Optimization Framework
Takuya Akiba; Shotaro Sano; Toshihiko Yanase; Takeru Ohta; Masanori Koyama (2019), KDD. [Nguồn](https://arxiv.org/abs/1907.10902). Đã mở: abstract.
HPO define-by-run hỗ trợ search/prune; khóa miền, seed và ghi cả trial lỗi, tránh chỉ lưu winner.

## S13 — Accounting for Variance in Machine Learning Benchmarks
Xavier Bouthillier et al. (2021), MLSys (abstract arXiv). [Nguồn](https://arxiv.org/abs/2103.03098). Đã mở: abstract.
Sampling, initialization và lựa chọn hyperparameter tạo biến thiên; nhiều seed, split theo nguồn và bootstrap, không coi seed là mẫu độc lập thay nguồn.

## S14 — Diffusion-based Generative Modeling with Discriminative Guidance for Streamable Speech Enhancement
Chenda Li; Samuele Cornell; Shinji Watanabe; Yanmin Qian (2024), arXiv. [Nguồn](https://arxiv.org/abs/2406.13471). Đã mở: abstract.
Hybrid discriminative/generative cho trade-off và giảm bước; cần đổi mô hình/đường inference nên không áp dụng vào R2 khóa.

## S15 — Mitigating Over-Suppression in Speech Enhancement via Inference-Time Rethink-and-Refine Correction Module
Mike Qu; Yu-Wen Chen; Julia Hirschberg (2026), MLSP (theo abstract). [Nguồn](https://arxiv.org/abs/2608.07781). Đã mở: abstract.
Chọn vùng enhancement không đáng tin rồi nội suy noisy/enhanced theo mục tiêu tổng hợp. ARM không mới ở ý tưởng adaptive mixing; kết quả speech không bảo đảm kết quả nhạc.

## S16 — Diffiner: A Versatile Diffusion-based Generative Refiner for Speech Enhancement
Ryosuke Sawata; Naoki Murata; Yuhta Takida; Toshimitsu Uesaka; Takashi Shibuya; Shusuke Takahashi; Yuki Mitsufuji (2023), Interspeech. [Nguồn](https://www.isca-archive.org/interspeech_2023/sawata23_interspeech.html). Đã mở: abstract; DOI 10.21437/Interspeech.2023-1547.
Refiner sinh đã dùng adaptive mixing để cải thiện output SE; cần train/generative sampling nên không phù hợp nhánh offline rẻ.

## S17 — SonicMaster: Towards Controllable All-in-One Music Restoration and Mastering
Jan Melechovsky; Ambuj Mehrish; Abhinaba Roy; Dorien Herremans (2026), ICML. [Nguồn](https://proceedings.mlr.press/v306/melechovsky26a.html). Đã mở: abstract and bibliographic record.
Phiên bản hội nghị đã mở, khác danh sách tác giả v1; không thay silently protocol v8 pin vào bài cũ; chưa đối soát đầy đủ bảng phiên bản 2026.

## Q1 — SonicMaster và follow-up
S01: Table 1 EQ, Table 2 các thuộc tính còn lại, Table 3 nghe thử, Table 4 fidelity. Full song dùng chunk 30 s, overlap 10 s; evaluation gốc 7000 clip và reference 1000; nghe 43 cặp, 8 người. Đây là số trong bài, không phải run của ta. Protocol subset/common-prefix v8 là tái lập một phần. S17 xác nhận bản ICML 2026; đã tìm xuôi bằng tên bài + năm, chưa xác minh công trình độc lập trực tiếp cải thiện hoặc phản bác SonicMaster. Không suy “không có follow-up”.

## Q2–Q3 — Làm quá tay và sửa mô hình đóng băng
S15 là tiền lệ trực tiếp cho adaptive remixing; S16 cho refinement có train; S14/S10 hỗ trợ kiểm trade-off guidance/bước trong speech. Giả thuyết ARM có thể giảm biến dạng tham chiếu nhưng có nguy cơ giảm PQ. Không có nguồn nào đã mở chứng minh band-mixing frozen SonicMaster sẽ thắng cùng lúc các metric khóa. LoRA/adapters, early stopping flow và quality predictor chỉ là ứng viên, chưa đủ bằng chứng mới/chi phí trên SonicMaster; không chạy.

## Q4 — Metric và nghe thử
S02/S06–S08 có bằng chứng tương quan trong dữ liệu riêng; không suy tương quan ở đây. Chưa có nguồn đã mở chứng minh mel-SSIM/MR-STFT/LSD/SI-SDR tương quan nghe thử mastering nhạc hoặc cỡ mẫu FAD tối thiểu phổ quát. Giữ đủ metric, FAD chỉ theo tập, PQ chỉ predictor. S01 có nghe thử nhưng không xác lập quy định chung rằng mọi venue A/A* bắt buộc MUSHRA hay số người cố định. Gói A/B cần người thực hiện, power analysis trước tuyển người.

## Q5 — Thống kê/importance/split
S09/S05: fANOVA và PED trả lời hai câu hỏi khác nhau; correlation rank chỉ là consistency. S13: nguồn nhạc là đơn vị độc lập; nhiều seed không nhân n nguồn; pilot CV trên validation cũ không là held-out mới. Bootstrap 10000 theo nguồn, 200 bootstrap trial importance là quy tắc v11. Holm là quy tắc người dùng khóa; PDF Holm bị HTTP 403, nhánh nguồn đó dừng H9, chưa xác minh toàn văn. Không thay phép kiểm.

## Ma trận phương án và rubric (0–3 × 6; nhận định thiết kế, không số thực nghiệm)
| Phương án | RQ / cơ chế kỳ vọng | Nguồn | CPU/GPU dự toán | Căn cứ; sơ bộ; khả thi; mới đã kiểm; TA; rủi ro thấp | Tổng |
|---|---|---|---|---|---|
| ARM-G/C (pilot discrete cache), B khi full mở | Chọn mức can thiệp giảm distortion mà PQ không giảm quá 0.10? | S15,S11,S01,S02 | pilot 0.5–2 CPU giờ, 0 T4; full chưa đo | 3;3;3;0;3;2 | 14 |
| Quality-only bypass | PQ chọn copy/model có giữ fidelity? | S02,S15 | 0.5–2 CPU giờ, 0 T4 | 2;2;3;0;2;1 | 10 |
| Generative refiner/adapter | Sinh phần lỗi để cải thiện cả fidelity/PQ? | S16,S14 | chưa dự toán đáng tin; ngoài cổng/không chạy | 2;1;0;0;2;1 | 6 |
| P-B evaluation validity | No-op/headroom và mâu thuẫn metric có làm kết luận sai? | S01,S03,S04,S06,S08 | 0.5–2 CPU giờ, 0 T4 | 3;3;3;0;2;2 | 13 |

Chọn ARM làm thử nghiệm thăm dò CPU; adaptive mixing có prior art, điểm mới = 0 cho cơ chế. P-B là nhánh khi G-P1 không đạt; không gọi ARM mới/SOTA. Bằng chứng sơ bộ dùng F1/v5 cũ (registry F1, PREREG_v5), chưa có số R2. G-P1 thiếu metric hoặc PQ không đạt → chưa thông qua, không giả PASS. Không sửa ngưỡng để tạo cải thiện.

## Nguồn bị chặn / giới hạn
Holm PDF tại ime.usp.br trả 403; không retry. Link PMLR thử cho Bouthillier không khả dụng; bản arXiv khác đã mở và được ghi riêng. Một số truy vấn CORE không mở được; hạng không có trang mở được giữ “chưa xác minh”. Không có kiểm tra trích dẫn xuôi bao phủ toàn bộ Scholar/Semantic Scholar; mới chỉ tìm theo tên/năm.

## Research bổ sung trước khóa split — S18/S19
S18: Konstantinos Sechidis, Grigorios Tsoumakas, Ioannis Vlahavas (2011), *On the Stratification of Multi-label Data*, ECML PKDD. Đã mở brochure hội nghị chứa abstract: https://www.ecmlpkdd2011.org/brochure.pdf ; PDF tác giả timeout, không retry. S19: Piotr Szymański, Tomasz Kajdanowicz (2017), *A Network Perspective on Stratification of Multi-Label Data*, arXiv:1704.08756, https://arxiv.org/abs/1704.08756, abstract đã mở. Các nguồn ủng hộ giữ phân bố nhãn thay vì floor độc lập cho tổ hợp nhãn hiếm; không chứng minh split cụ thể của ta tối ưu. Khóa iterative first-order với thứ tự hash và quota toàn cục; không áp dụng second-order chưa cài. Bản split thử 176/41/195 giữ nguyên làm bằng chứng lỗi metadata trước metric; bản chốt 247/82/83 và cách ly 62 nguồn. Không có số R2 hay test nào dùng cho sửa này.

## Research bổ sung sau G-P1 pilot FAIL
Ngày 2026-11-07: mở lại abstract S15 (arXiv:2608.07781), S11 (1711.06077) và S04 (2502.15602). S15 dùng tín hiệu ASR để định vị đoạn speech bị suppress; pilot âm nhạc này chỉ chọn alpha toàn clip nên không có bằng chứng cơ chế tương đương. S11 là lý thuyết ảnh, không giải thích nhân quả kết quả âm nhạc. S04 cảnh báo bias FAD/cỡ mẫu; không đổi metric. Kết quả pilot không đủ headroom theo gate và cấu hình chọn quay về copy-input; đây là quan sát, không chứng minh mọi adaptive mixing thất bại. Đề xuất nghiên cứu sau: dữ liệu độc lập và nghe thử, không tuning lại đêm nay.


## Research bổ sung sau P4 — 2026-11-07T14:14:26.844007+00:00
Đã mở lại S05 (abstract + HTML toàn văn đoạn 1–3) và S09 (abstract), receipt `literature-importance-followup.json`. fANOVA mô tả biến thiên surrogate toàn miền; PED-ANOVA nhấn vùng chất lượng tốt. Hai thứ hạng có thể khác; đây là căn cứ không ép chúng đồng nhất, chưa chứng minh nguyên nhân lệch ở dữ liệu của ta. ARM có rho −0.50 tới 0.0228 theo `importance-summary.json`; tham số inactive và chỉ 40 trial giới hạn diễn giải. Không đổi search, ngưỡng, metric hoặc chọn lại cấu hình.
