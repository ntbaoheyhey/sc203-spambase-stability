# Bản đồ claim → thí nghiệm → ô paper

E2 hiện có kết quả thăm dò trên bốn nguồn DEV_FIT; E3, Pareto và các cổng vẫn chưa có verdict. Xem E2_REVIEW.md để đọc đủ lưới và giới hạn. Số lịch sử không được điền vào ô kết quả D1. T = bảng, F = hình trong paper/v33/main.tex. C1 giữ bản đồ; C3 giữ kết quả và scorer.

| ID / claim hoặc điều kiện | Thí nghiệm / dữ liệu | Ô bảng/hình | Lane chịu trách nhiệm | Trạng thái |
|---|---|---|---|---|
| C0: codec làm mất fidelity trong phép phân rã cụ thể | Phase R, codec comparison đã chốt; audit chunk/định vị chỉ tóm tắt | T1, phần Analysis | C1 | Có bằng chứng lịch sử; không là trần toán học |
| E0: độ nhiễu/scale/power đủ để đặt cổng | DEV_FIT; deterministic repeat, source bootstrap, chất lượng theo loại lỗi | T0 protocol, phụ liệu E0 | C3 | E0 baseline/curve/PQ cùng n4 đã kiểm trong E0_REVIEW; chưa đủ joint-GO, type NI, matched-PQ/FAD để khóa cổng |
| D0: tập và evaluator độc lập theo nguồn | Split/hash/exclusions, latent C/X/zhat, harness parity | T0, F1 | C3; C1 ACK | C3 API/reference merge 0c6518c428; waveform merge 4ab1419168 xác minh membership TRAIN64 và DEV_FIT150/1050; consumer DEV_FIT196 đã kiểm 196 items/28 nguồn, 1.177 files, 981 PCM/subtype và 392 tensor receipts tại a85f45b395; TRAIN147 vẫn là prefix, full certification mở |
| H0: no-X chỉ cải thiện một phần | DFT0 đúng code --no-x, công bố trainable weights và cùng ngân sách | Table P; T2 DFT0 | C4; C2 cung cấp code | Full E2 400 bước/64 TRAIN, render28/n4 đã kiểm tại ed6e09270e; paired fidelity có trong E2_REVIEW, PQ/full còn thiếu; E3 lane báo RUNNING |
| C1a: input hữu ích với latent oracle | E2: decoder nhận latent C, oracle có/không X | Table P; T2 Oracle, T3 Oracle-vs-real | C2 tạo; C3 chấm | Full E2 400/64 và render140/n4 đã merge d5164dcfbf; paired summary gốc C3 đã merge a85f45b395, C2 mirror ở 96fd510474; Table P báo đủ bốn w và CI pointwise, không chọn w hoặc thay E3; diagnostic C3-083 đã merge e13cc9c973, 350 bảng/140 raw rows cùng n4, chưa DFT0 diagnostic hoặc bằng chứng nghe |
| C1b: input hữu ích với latent dự đoán | E3 IAD trên zhat của SonicMaster đóng băng | T2 IAD; F2 đường w | C2 tạo; C3 chấm | IAD và DFT0 E3 được lane báo RUNNING theo recipe 2.000/147; chưa outcome |
| H-A: lợi ích thay đổi theo loại lỗi | 19 loại, 5 nhóm; tương tác và mức lỗi | T3; F3 nhóm lỗi | C3 chấm; C2 mô hình | Chưa có số; không dùng test60 để chọn |
| H-B: IAD vượt blend X/S ở PQ khớp | Lưới w và alpha, điểm vận hành khóa trước gate | F2; T2 matched-PQ | C2/C4 tạo; C3 chấm; C1 thống kê | Chưa có số |
| B1: so hệ cơ sở và baseline rẻ | X, Cv, S, SM5, M1, blend, post-filter | T2 mỗi arm; T4 chi phí | C4; C3 chấm | Blend/M1 cohort mới 2.352 outputs/196 cặp/28 nguồn, 19-type/5-group metadata đã merge 4224267178; tách E2 n4. POST paired summary 320 bảng/604 source rows từ C3 c1735e8 đã merge e13cc9c973: Mel-SSIM giảm, LSD/KL bất lợi; chưa PQ/FAD, selection hoặc FREEZE |
| B2: so baseline mạnh với ngân sách công bằng | Baseline phục hồi mạnh C4 chọn từ DEV_FIT, ghi thất bại | T2 Strong baseline; T4 | C4; C3 chấm | C4 đề xuất theo G0 và feasibility |
| H-C1: prompt gate có ích | IAD đầy đủ trừ prompt; cùng training budget | T3 ablation prompt | C2; C3 chấm | Chưa có số |
| H-C2: vocal features có ích | IAD đầy đủ trừ vocal; lỗi vocal và mixture | T3 ablation vocal | C2; C3 chấm | Chưa có số; separator không là ground truth |
| A0: w=0 giữ baseline; không sao chép lỗi | Off-path identity, w sweep, wrong-prompt/input ablation trong thiết kế C2 | F1; T3 controls | C2; C3 kiểm | NCT merge5df807c109: synthetic render/consumer12 controls và8 TRAIN nguồn; chưa real-data render quality hoặc không sao chép lỗi |
| G0: khác biệt với nghiên cứu gần nhất | >=30 thẻ 2024–2026, >=5 full text + StableSR nền | Related Work; G0_NOVELTY | C1 tự làm A1 | 32 cards, DIFFERENTIATE; FlashSR/BaME/DisCoder/AudioGAR đã đưa vào khung paper |
| G1: GO/ITERATE/KILL có hành động | C2/C4 FREEZE → C3 DEV_GATE → luật C1 | T2 gate; GATE_LOG | C1 + C3 | DRAFT, chưa mở gate |
| D3: tách–phục hồi đáng chi phí | Probe một tuần, mixture/identity controls, kill gate | T3 D3; T4 | C4; C3 chấm | Hai shard D3 có 42 fast score rows/14 cặp/2 nguồn đã tích hợp; C1 kiểm bounded plan b2b61147 giữ nguyên items và cấp B.5 scoring cap riêng 2 GPU-giờ trong D3_SCORING_ALLOCATION. Audit/final package còn thiếu, chưa save/full/vocal/PQ/verdict |
| L1: full-song giữ gain | Nhạc liên tục thật; boundary/whole, không coi clip lặp là full-song | T4 long-form; F3 | C3 dữ liệu/chấm; C2/C4 arm | Chưa có số; license EXT cần kiểm |
| C2: confirm cùng dấu với dev | CONFIRM một lần, cấu hình khóa | T5 Confirm | C3; C1 G3 | Chưa mở |
| C3: transfer ra nhạc ngoài | EXT chỉ đánh giá; không gradient/tuning | T5 EXT | C3 | Chỉ metadata/clean staging; EXT_SCOPE giữ 12 RIR chưa đủ license/preprocessing, không claim full 19-type; model/metric sau freeze, không tuning |
| C4: official test một lần | F8 chữ ký nhóm và config/scorer freeze | T5 Official | C3; C1 chuẩn bị F8 | Chưa được phép chạy |
| C5: lợi ích người nghe | MUSHRA P3, người ngoài nhóm, hệ thống khóa | T5 Listening | C3 gói; người thật chạy; C1 thống kê | Draft C3 c1735e8 đã C1 rebuild byte-identical: 2 practice/12 unique/2 repeat, center 10s, năm candidate; MUSHRA_ANALYSIS_PLAN bổ sung missingness/screening/crossed inference, chưa hiệu chuẩn/power/audio/consent/P3 freeze |
| R0: chi phí và tái lập | RUNS.csv, GPU-hour, parameters, RTF, session/checkpoint hashes | T4; phụ liệu | C2/C3/C4 | Mỗi run ghi một dòng; phân biệt worker time với GPU-hour reservation. C2 E2b 10/10; C2-086 đã cấp quyền một save, C3-079 private v1 RUNNING theo immutable admission; reserve4 full E2 nằm trong ledger53/100 và render_eval5/10; C4 E3 reserve8/20. Không suy refund hoặc cộng hai lần delegated reservation |

Nếu có đề xuất thí nghiệm mới, lane ghi ID claim và ô tương ứng trước khi tiêu GPU. C1 không mở thêm việc bài A. G1 KILL mới tạo D2_PLAN; hiện chưa tạo vì chưa có verdict.
