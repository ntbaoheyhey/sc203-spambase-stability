# L2 — bằng chứng và giới hạn, trước R2

Bằng chứng mở nguồn: `outputs/v12_20261107T142957Z/litbatch{1,2,4,5,6,7}.json` (response công cụ web, URL/section/dòng; hash trong literature-manifest.json). Mở được **10 công trình mới** có toàn văn, **7 từ 2024–2026**; đọc các phần phương pháp/kết quả/giới hạn được ghi dưới đây, không tuyên bố đã thẩm định toàn bộ từng bài. V11 mở19 bản ghi ban đầu/bổ sung, không phải19 toàn văn: S01 full HTML và S05 thêm HTML sections1–3 ở follow-up; phần lớn còn lại chỉ abstract. Bản v11 giữ nguyên để không mất bằng chứng lịch sử; tài liệu này là phần nối tiếp.

| ID | Nguồn mới, tác giả/năm; toàn văn đã mở | Phần đọc và ý nghĩa cho quyết định |
|---|---|---|
| N1 | Lemercier, Richter, Welker, Moliner, Välimäki, Gerkmann, 2024, [Diffusion Models for Audio Restoration](https://arxiv.org/html/2402.09821v2) | Data consistency đưa phần quan sát tin cậy vào output; phép chiếu kín chỉ có cho một số inverse problem tuyến tính. Không suy mọi artifact SonicMaster có mask đúng. |
| N2 | Moliner, Turunen, Elvander, Välimäki, 2024; bản v2 2025, [A Diffusion-based Generative Equalizer for Music Restoration](https://arxiv.org/html/2403.18636v2) | §3–4: cùng ước lượng filter và sinh audio; noise regularization/LTAS initialization hỗ trợ chất lượng. Không bảo đảm trội cả distortion và PQ trên cohort ta. |
| N3 | Guimarães, Su, Kumar, Falk, Jin, 2025, [DiTSE](https://arxiv.org/html/2504.09381v2) | §2/3.2/3.3: conditioning giữ nội dung, đo WER/quality MOS/speaker MOS; post-hoc quantization tăng chất lượng nhưng giảm fidelity nhẹ. Bằng chứng trực tiếp phải kiểm nhiều trục. |
| N4 | Chang Li và cộng sự, 2024, [QA-MDT](https://arxiv.org/html/2405.15863v2) | §4/6: quality-token/pseudo-MOS conditioning; vẫn có nghe thử. Học generator mới nhiều A100 không là bằng chứng LoRA SonicMaster vừa T4. |
| N5 | Levy, Di Giorgi, Weers, Katharopoulos, Nickson, 2023, [Controllable Music Production with Diffusion Models and Guidance Gradients](https://arxiv.org/html/2311.00613v2) | §3/4: guidance tái dựng + classifier; data-consistency projection cho operator tuyến tính. Cơ chế giữ context hỗ trợ M1/M3, không chứng minh baseline ta nằm dưới biên Pareto. |
| N6 | Hu và cộng sự, 2021, [LoRA](https://arxiv.org/pdf/2106.09685) | §4.1/4.2: đóng băng W, học BA; giảm optimizer memory. Không giảm mọi activation hay bộ nhớ encoder/VAE; không có benchmark SonicMaster T4 ở nguồn này. |
| N7 | Lemercier, Richter, Welker, Gerkmann, 2023 TASLP (preprint2022), [StoRM](https://arxiv.org/pdf/2212.11851) | §phương pháp và thí nghiệm: predictive estimate dẫn diffusion giảm artifact sinh; train/corpus speech, không phải adapter sẵn cho nhạc. |
| N8 | Yi-Cheng Lin, Jia-Hung Chen, Hung-yi Lee, 2025, [MMMOS](https://arxiv.org/html/2507.04094v1) | §III–V: nhiều encoder/loss và ensemble cho bốn trục; correlation trên AudioMOS không là xác nhận tự động trên phục hồi nhạc. |
| N9 | MuQ-Eval, 2026, [An Open-Source Per-Sample Quality Metric for AI Music Generation Evaluation](https://arxiv.org/html/2603.22677v2) | §5/6.7: frozen feature khá mạnh; cross-dataset chưa kiểm, nhạy kém pitch/tempo. Không thay PQ khóa bằng metric mới sau pilot; tác giả/venue chưa đối chiếu metadata đầy đủ, không tự điền. |
| N10 | Serbest, Stojkovic, Cernak, Harper, 2025, [DeepFilterGAN](https://arxiv.org/html/2505.23515v1) | §3: đưa cả noisy và enhanced vào bộ sinh để giữ thông tin bị suppress; NISQA tăng không đủ chứng minh Pareto music. |

## Q6 — Fidelity và perceptual quality
Mở toàn văn [Blau & Michaeli](https://arxiv.org/pdf/1711.06077) (đã là nguồn v11 nên không tính mới). Định lý nói về distortion kỳ vọng và phân phối, không định lý cho cặp mel-SSIM/Audiobox-PQ. Bài DiTSE đo riêng content/quality/identity và ghi rõ trade-off hậu xử lý. Vì vậy cải thiện có nghĩa ở đây là đẩy **biên quan sát trên hai trục** với CI, vượt copy và SonicMaster; không được gọi tối ưu một metric là thắng perceptual. Một tập hệ thống hữu hạn không phải biên Pareto lý thuyết. `COHORT_DIAGNOSTIC` chỉ mô tả, chưa giải thích nguyên nhân.

## Q7 — Cơ chế và giới hạn chuyển giao
N1/N5: data consistency giữ vùng tin cậy; N2: xử lý operator suy giảm; N3/N7/N10: conditioner/estimate giữ nội dung. Chúng tạo giả thuyết cải thiện đồng thời, không bảo đảm. M3 chỉ can thiệp ở mức/dải phù hợp và ràng buộc PQ; pilot v11 bác kỳ vọng scalar reference-only, chưa thử hard-PQ band control. M2 đổi seed ở inference tất định có thể không thêm đa dạng; đổi guidance/steps đã có pilot48 thất bại, chưa đủ cơ sở chi GPU. Không có nguồn được đọc chứng minh best-of-N SonicMaster thắng cả copy/PQ.

## Q8 — Dataset, license, LoRA
[Paper v1 §Dataset](https://arxiv.org/html/2508.03448v1): khoảng25k đoạn Jamendo chất lượng cao, 7 suy giảm/đoạn,175k cặp. [Dataset card](https://huggingface.co/datasets/amaai-lab/SonicMasterDataset) hiện hiển thị một HF split `train`175k nhưng **meta.split** phân biệt train/test gốc; không dùng nhãn HF `train` như chứng cứ disjoint. Card ghi CC-BY-2.0; [model card](https://huggingface.co/amaai-lab/SonicMaster/blob/main/README.md) Apache-2.0. Các thành phần upstream và license từng nguồn vẫn phải đối chiếu trước phát hành; đêm nay không phát hành.
Có đường LoRA khả dĩ: đóng băng VAE/text encoder, attention rank thấp, fp16, checkpointing và crop ngắn, cache latent; đây là **đề xuất kỹ thuật, chưa chạy**, không khẳng định vừa16GB. Ước lượng chỉ weights863M×2 byte≈1.73GB chưa gồm encoder/VAE/activation/optimizer/workspace; con số863M lấy từ prompt, chưa đo tham số mới. Vendor local không có trainer hoàn chỉnh được xác minh; đường train JSONL trong config là placeholder upstream. Chưa có manifest train gốc pin+hash và kiểm disjoint474. Do đó không chọn M1 chạy chính; không tải506GB hay tự tạo corpus khác.

## Q9 — Chọn trục perceptual
Mở toàn văn [Audiobox](https://arxiv.org/html/2502.05139v1): Table4 trên PAM-music, predictor PQ có PCC0.587 với human GT-PQ,0.464 với OVL; đó là số nguồn, không số run của ta. PQ có căn cứ nhưng không tương đương nghe thử. [FAD adaptation](https://arxiv.org/html/2311.01616v2) §3.3/4.4 chứng minh lệ thuộc embedding/reference/sample size; CLAP/LAION-CLAP có kết quả tương quan tốt hơn VGGish trong thí nghiệm đó. Không có cỡ mẫu tối thiểu phổ quát được chứng minh cho cohort này. Giữ PQ đã pin làm trục perceptual, FAD-CLAP chỉ theo tập + CI; không tạo FAD mỗi nguồn từ một embedding. N8/N9 củng cố giới hạn chuyển miền, không đổi metric.

## Ma trận quyết định (điểm thiết kế, không số thực nghiệm)
Rubric18 giữ6 mục0–3: tài liệu; sơ bộ; khả thi; mới đã xác minh; TA; rủi ro thấp. Cột cuối là điều kiện bổ sung0–3, **không cộng vào18** để không đổi gate.

| Phương án/cơ chế kỳ vọng cả hai trục | Chi phí dự toán | Sáu điểm | /18 | Pilot v11 không phản bác | Quyết định |
|---|---|---|---:|---:|---|
| M1 fidelity-aware LoRA: loss flow + nhất quán vùng tốt, học sửa vùng lỗi (N1,N3,N6) | pilot≤1.5T4, full≤20; chưa có dự toán đo |2,1,0,0,3,1|7|2|Chưa đủ cổng train/disjoint/memory; không chạy|
| M2 best-of-N: quality selection loại artifact, giữ fidelity bằng predictor(N4,N8) |N∈2,4; tối thiểu nhiều inference, chưa đo|2,0,1,0,3,1|7|0|F1/seed không ủng hộ; không chi GPU|
| M3 ARM-Pareto: học alpha oracle ref trên train, **hard PQ mask** khi chọn alpha, giảm sửa thừa(N1,N5) |pilot≤1CPU giờ; full≤4CPU giờ, metricGPU≤2 nếu mở|3,1,3,0,3,2|12|1|Runner-up thực nghiệm; pilot âm cũ là rủi ro chính|
| M4 evaluation validity: đo frontier/no-op/correlation, không hứa phương pháp mới(N1–3,N8–9,FAD)|≤2CPU giờ|3,3,3,0,2,3|14|3|Chính cho paper phân tích; vẫn thử M3 có kiểm soát|

**Chọn M4 chính, M3 điểm nhì**; không có phương án GPU đủ căn cứ. G-L2 đạt nghiên cứu/điểm nhưng không tự mở GPU cho M1/M2. M4 không có HPO riêng: importance áp trên runner-up M3 và48 inference cũ. PREREG addendum khóa điều này trước R2. Nếu R2 bị chặn, tất cả số mới chỉ là pilot64 nguồn cũ, không test83 hay kết luận paper xác nhận.
