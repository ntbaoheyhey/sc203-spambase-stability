# Bản đồ claim → thí nghiệm → ô paper

Mọi hàng D1 dưới đây là giả thuyết hoặc công việc chuẩn bị, chưa có outcome. Số lịch sử không được điền vào ô kết quả D1. T = bảng, F = hình trong paper/v33/main.tex. C1 giữ bản đồ; C3 giữ kết quả và scorer.

| ID / claim hoặc điều kiện | Thí nghiệm / dữ liệu | Ô bảng/hình | Lane chịu trách nhiệm | Trạng thái |
|---|---|---|---|---|
| C0: codec làm mất fidelity trong phép phân rã cụ thể | Phase R, codec comparison đã chốt; audit chunk/định vị chỉ tóm tắt | T1, phần Analysis | C1 | Có bằng chứng lịch sử; không là trần toán học |
| E0: độ nhiễu/scale/power đủ để đặt cổng | DEV_FIT; deterministic repeat, source bootstrap, chất lượng theo loại lỗi | T0 protocol, phụ liệu E0 | C3 | E0_INTAKE đã viết; chưa có đủ paired endpoints/power |
| D0: tập và evaluator độc lập theo nguồn | Split/hash/exclusions, latent C/X/zhat, harness parity | T0, F1 | C3; C1 ACK | C3 API/reference merge 0c6518c428; waveform merge 4ab1419168 xác minh membership TRAIN64 và DEV_FIT150/1050; consumer/8 prefix checks chỉ partial, full certification mở |
| H0: no-X chỉ cải thiện một phần | DFT0 đúng code --no-x, công bố trainable weights và cùng ngân sách | T2 DFT0 | C4; C2 cung cấp code | Smoke 200 bước/8 nguồn TRAIN đã kiểm tại merge 5461491d28; chưa chất lượng DEV_FIT |
| C1a: input hữu ích với latent oracle | E2: decoder nhận latent C, oracle có/không X | T2 Oracle, T3 Oracle-vs-real | C2 tạo; C3 chấm | Smoke 200 bước/8 nguồn TRAIN đã kiểm tại merge e826438ab2; full E2 được lane báo SUBMITTED, chưa quality và không thay E3 |
| C1b: input hữu ích với latent dự đoán | E3 IAD trên zhat của SonicMaster đóng băng | T2 IAD; F2 đường w | C2 tạo; C3 chấm | Chưa có số |
| H-A: lợi ích thay đổi theo loại lỗi | 19 loại, 5 nhóm; tương tác và mức lỗi | T3; F3 nhóm lỗi | C3 chấm; C2 mô hình | Chưa có số; không dùng test60 để chọn |
| H-B: IAD vượt blend X/S ở PQ khớp | Lưới w và alpha, điểm vận hành khóa trước gate | F2; T2 matched-PQ | C2/C4 tạo; C3 chấm; C1 thống kê | Chưa có số |
| B1: so hệ cơ sở và baseline rẻ | X, Cv, S, SM5, M1, blend, post-filter | T2 mỗi arm; T4 chi phí | C4; C3 chấm | Blend/M1 có 336 outputs/28 cặp/4 nguồn, metadata/request bindings đã kiểm tại 5461491d28; chưa quality/FREEZE |
| B2: so baseline mạnh với ngân sách công bằng | Baseline phục hồi mạnh C4 chọn từ DEV_FIT, ghi thất bại | T2 Strong baseline; T4 | C4; C3 chấm | C4 đề xuất theo G0 và feasibility |
| H-C1: prompt gate có ích | IAD đầy đủ trừ prompt; cùng training budget | T3 ablation prompt | C2; C3 chấm | Chưa có số |
| H-C2: vocal features có ích | IAD đầy đủ trừ vocal; lỗi vocal và mixture | T3 ablation vocal | C2; C3 chấm | Chưa có số; separator không là ground truth |
| A0: w=0 giữ baseline; không sao chép lỗi | Off-path identity, w sweep, wrong-prompt/input ablation trong thiết kế C2 | F1; T3 controls | C2; C3 kiểm | NCT merge5df807c109: synthetic render/consumer12 controls và8 TRAIN nguồn; chưa real-data render quality hoặc không sao chép lỗi |
| G0: khác biệt với nghiên cứu gần nhất | >=30 thẻ 2024–2026, >=5 full text + StableSR nền | Related Work; G0_NOVELTY | C1 tự làm A1 | 32 cards, DIFFERENTIATE; FlashSR/BaME/DisCoder/AudioGAR đã đưa vào khung paper |
| G1: GO/ITERATE/KILL có hành động | C2/C4 FREEZE → C3 DEV_GATE → luật C1 | T2 gate; GATE_LOG | C1 + C3 | DRAFT, chưa mở gate |
| D3: tách–phục hồi đáng chi phí | Probe một tuần, mixture/identity controls, kill gate | T3 D3; T4 | C4; C3 chấm | Probe riêng, không mở lại N |
| L1: full-song giữ gain | Nhạc liên tục thật; boundary/whole, không coi clip lặp là full-song | T4 long-form; F3 | C3 dữ liệu/chấm; C2/C4 arm | Chưa có số; license EXT cần kiểm |
| C2: confirm cùng dấu với dev | CONFIRM một lần, cấu hình khóa | T5 Confirm | C3; C1 G3 | Chưa mở |
| C3: transfer ra nhạc ngoài | EXT chỉ đánh giá; không gradient/tuning | T5 EXT | C3 | Chưa mở; không khẳng định checkpoint-unseen khi thiếu provenance |
| C4: official test một lần | F8 chữ ký nhóm và config/scorer freeze | T5 Official | C3; C1 chuẩn bị F8 | Chưa được phép chạy |
| C5: lợi ích người nghe | MUSHRA P3, người ngoài nhóm, hệ thống khóa | T5 Listening | C3 gói; người thật chạy; C1 thống kê | Chỉ kế hoạch |
| R0: chi phí và tái lập | RUNS.csv, GPU-hour, parameters, RTF, session/checkpoint hashes | T4; phụ liệu | C2/C3/C4 | Mỗi run ghi một dòng; phân biệt worker time với GPU-hour reservation. C2 báo E2b 10/10 sau full submit; C4 smoke 4 GPU-h, không suy refund |

Nếu có đề xuất thí nghiệm mới, lane ghi ID claim và ô tương ứng trước khi tiêu GPU. C1 không mở thêm việc bài A. G1 KILL mới tạo D2_PLAN; hiện chưa tạo vì chưa có verdict.
