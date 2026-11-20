# Bản đồ claim → thí nghiệm → ô paper

Bản v34 đã có hai đường P1 trên bốn nguồn oracle và PQ/fidelity của C, X, Cv_FLOAT, S trên 32 nguồn. E3 đã render đủ cho C3 chấm. Quần thể FOCUS đã khóa. E3, G1 và xác nhận còn mở. [Bảng P1](../v34/P1_PARETO.md) · [Quần thể FOCUS](../v34/FOCUS_v34.md)

| ID / claim hoặc điều kiện | Thí nghiệm / dữ liệu | Ô bảng/hình | Lane chịu trách nhiệm | Trạng thái |
|---|---|---|---|---|
| C0: codec làm mất fidelity trong phép phân rã cụ thể | Phase R, codec comparison đã chốt; audit chunk/định vị chỉ tóm tắt | T1, phần Analysis | C1 | Phase R, định vị bốn phiên bản và audit chunk được diễn giải riêng trong Analysis. test60 đã qua cổng khoanh vùng, cả ba separator cho NO_DOMINANT_STAGE. |
| E0: độ nhiễu/scale/power đủ để đặt cổng | DEV_FIT; deterministic repeat, source bootstrap, chất lượng theo loại lỗi | T0 protocol, phụ liệu E0 | C3 | C3 có PQ/fidelity của C, X, Cv_FLOAT và S trên 32 nguồn, trên hợp FOCUS/vocal có 28 nguồn. PQ của nội điểm blend/IAD oracle vẫn n=4. Joint power và n của E3 phụ thuộc điểm E3/DFT0 cùng mask. |
| D0: tập và evaluator độc lập theo nguồn | Split/hash/exclusions, latent C/X/zhat, harness parity | T0, F1 | C3; C1 ACK | C3 API/reference merge 0c6518c428; waveform merge 4ab1419168 xác minh membership TRAIN64 và DEV_FIT150/1050; consumer DEV_FIT196 đã kiểm 196 items/28 nguồn, 1.177 files, 981 PCM/subtype và 392 tensor receipts tại a85f45b395; TRAIN147 vẫn là prefix, full certification mở |
| H0: no-X chỉ cải thiện một phần | DFT0 đúng code --no-x, công bố trainable weights và cùng ngân sách | Table P; T2 DFT0 | C4; C2 cung cấp code | Full E2 400 bước/64 TRAIN, render28/n4 đã kiểm tại ed6e09270e; paired fidelity có trong E2_REVIEW, PQ/full còn thiếu; E3 lane báo RUNNING |
| C1a: input hữu ích với latent oracle | E2: decoder nhận latent C, oracle có/không X | Table P; T2 Oracle, T3 Oracle-vs-real | C2 tạo; C3 chấm | E2 n=4 có fidelity và PQ; các hiệu oracle ở PQ khớp trong P1 mới là nội suy trung bình. |
| C1b: input hữu ích với latent dự đoán | E3 IAD trên zhat của SonicMaster đóng băng | T2 IAD; F2 đường w | C2 tạo; C3 chấm | C2-104 đã giao toàn bộ E3 dùng latent dự đoán, 1.120 waveform cho 224 cặp/32 nguồn và năm w. Đang chờ chấm ghép với blend, M1, DFT0 và các đối chứng. |
| H-A: lợi ích thay đổi theo loại lỗi | 19 loại, 5 nhóm; tương tác và mức lỗi | T3; F3 nhóm lỗi | C3 chấm; C2 mô hình | FOCUS khóa tại 0096927e26: dark, xband, comp, volume và panel vocal. E2 đơn lỗi đúng mask chỉ có 1/2/1/2 nguồn theo thứ tự này; chưa có bằng chứng tương tác. Loại còn lại được mô tả trong bảng đủ 19 loại. |
| H-B: IAD vượt blend X/S ở PQ khớp | Lưới w và alpha, điểm vận hành khóa trước gate | F2; T2 matched-PQ | C2/C4 tạo; C3 chấm; C1 thống kê | E2 oracle n=4 có CI95 đầy đủ cho hiệu tại PQ khớp ở w=1. Trên 32 nguồn đã có hai đầu mút PQ của blend; chờ nội điểm và điểm E3 để dựng đường thực dụng. |
| B1: so hệ cơ sở và baseline rẻ | X, Cv, S, SM5, M1, blend, post-filter | T2 mỗi arm; T4 chi phí | C4; C3 chấm | Fidelity S/X/blend/M1 đủ 32. PQ của C, X, Cv_FLOAT và S đủ 32; S − X có PQ +0,5864 và Mel-SSIM −0,1540 (CI95 trong P1). PQ M1/nội điểm blend hiện n=4. |
| B2: so baseline mạnh với ngân sách công bằng | Baseline phục hồi mạnh C4 chọn từ DEV_FIT, ghi thất bại | T2 Strong baseline; T4 | C4; C3 chấm | C4 đề xuất theo G0 và feasibility |
| H-C1: prompt gate có ích | IAD đầy đủ trừ prompt; cùng training budget | T3 ablation prompt | C2; C3 chấm | Chưa có số |
| H-C2: vocal features có ích | IAD đầy đủ trừ vocal; lỗi vocal và mixture | T3 ablation vocal | C2; C3 chấm | Chưa có số; separator không là ground truth |
| A0: w=0 giữ baseline; không sao chép lỗi | Off-path identity, w sweep, wrong-prompt/input ablation trong thiết kế C2 | F1; T3 controls | C2; C3 kiểm | NCT merge5df807c109: synthetic render/consumer12 controls và8 TRAIN nguồn; chưa real-data render quality hoặc không sao chép lỗi |
| G0: khác biệt với nghiên cứu gần nhất | >=30 thẻ 2024–2026, >=5 full text + StableSR nền | Related Work; G0_NOVELTY | C1 tự làm A1 | DIFFERENTIATE giữ nguyên. Đã kiểm AT4, bổ sung giới hạn của conditioning và đối chứng IAD-S. |
| G1: GO/ITERATE/KILL có hành động | C2/C4 FREEZE → C3 DEV_GATE → luật C1 | T2 gate; GATE_LOG | C1 + C3 | Bản v34 so matched-PQ blend và DFT0 trên hợp FOCUS/vocal. GATE_OPEN_COUNT=0. G1 còn DRAFT_E0_REQUIRED. |
| D3: tách–phục hồi đáng chi phí | Probe một tuần, mixture/identity controls, kill gate | T3 D3; T4 | C4; C3 chấm | Đã render 2 nguồn và 14 cặp. Chờ điểm ghép vocal/PQ để áp luật của probe. Sổ GPU khám phá v33 đã hết hiệu lực. |
| L1: full-song giữ gain | Nhạc liên tục thật; boundary/whole, không coi clip lặp là full-song | T4 long-form; F3 | C3 dữ liệu/chấm; C2/C4 arm | Chưa có số; license EXT cần kiểm |
| C2: confirm cùng dấu với dev | CONFIRM một lần, cấu hình khóa | T5 Confirm | C3; C1 G3 | Chưa mở |
| C3: transfer ra nhạc ngoài | EXT chỉ đánh giá; không gradient/tuning | T5 EXT | C3 | Chỉ metadata/clean staging; EXT_SCOPE giữ 12 RIR chưa đủ license/preprocessing, không claim full 19-type; model/metric sau freeze, không tuning |
| C4: official test một lần | F8 chữ ký nhóm và config/scorer freeze | T5 Official | C3; C1 chuẩn bị F8 | Chưa được phép chạy |
| C5: lợi ích người nghe | MUSHRA P3, người ngoài nhóm, hệ thống khóa | T5 Listening | C3 gói; người thật chạy; C1 thống kê | Draft C3 c1735e8 đã C1 rebuild byte-identical: 2 practice/12 unique/2 repeat, center 10s, năm candidate; MUSHRA_ANALYSIS_PLAN bổ sung missingness/screening/crossed inference, chưa hiệu chuẩn/power/audio/consent/P3 freeze |
| R0: chi phí và tái lập | RUNS.csv, GPU-hour, parameters, RTF, session/checkpoint hashes | T4; phụ liệu | C2/C3/C4 | Mỗi run ghi GPU-giờ thực, số nguồn, claim và đường dẫn output trong RUNS.csv. Dùng hồ sơ riêng ở các sự kiện cổng. |

Nếu có đề xuất thí nghiệm mới, lane ghi ID claim và ô tương ứng trước khi tiêu GPU. C1 không mở thêm việc bài A. G1 KILL mới tạo D2_PLAN; hiện chưa tạo vì chưa có verdict.
