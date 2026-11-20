# D3: trần chấm đầy đủ là 2 GPU-giờ

C1 phân bổ tối đa 2 GPU-giờ cho đúng một session chấm main và vocal của probe D3 B.5 đã được người dùng giao. Đây là trần riêng cho lần đánh giá đã có waveform trên 14 cặp thuộc hai nguồn; không thêm arm, nguồn hoặc lượt chỉnh cấu hình. Chưa cấp quyền save vì CPU mount audit và gói GPU cuối chưa có kết quả kiểm.

Căn cứ là REQUEST_C1_v33 K1/K3/K5 và REQUEST_C4_v33 B.5, cùng BASELINE_PLAN_v33 của C4: mỗi arm inference một lượt trên cohort, D3 có đúng hai biến thể và hạn một tuần. Hạn 100 GPU-giờ trong REQUEST_C2_v33 áp dụng IAD.3–IAD.5; ledger đó đã dành các khoản DFT0 đối xứng. Không có khoản D3 trong ledger này. C1 đặt trần cụ thể cho phần chấm B.5, không lấy 2 giờ từ render_eval còn lại của C2, không giảm khoản dự phòng DFT0 hoặc nâng hạn 100 của IAD.

| Mục | Giới hạn |
|---|---|
| Reservation | `C1-v33-D3-full-vocal-r1`; campaign `C4-v33-D3-probe-eval` |
| Chủ khoa học / thực hiện | C4 / C3 trên account thuộc lease C3 |
| Ref đề xuất | `vanthinhh/sc203-c3-v33-d3-full-vocal-r1` |
| Nguồn / cặp / arm | 1492585, 1683638 / 14 / S, SEP_SM, SEP_SM_V |
| Coverage | 42 hàng main và 42 hàng vocal, thứ tự p001 rồi p002 |
| Thời gian | main 2.700, vocal 600, parent 3.300, server 3.600 giây |
| GPU | Hai T4; 2 × 3.600 giây = 2 GPU-giờ tối đa |
| Hạch toán | C1 giữ allocation; C3 mirror cùng ID trước save, không cộng hai lần |
| Trạng thái | ALLOCATED_PENDING_FINAL_REVIEW; submission_authorized=false |

Plan C3 `b2b61147fead1925695098363ab2f31b83cf4890`, request SHA `9d5be2ceefd054eb135039a5b4cc1b02ec3785b2c531af6250ea100f5fed1d63`, đã được C1 đối chiếu đủ 14 items nguyên bản với cả hai request C4 và transport C3, renderer, thứ tự nguồn và ánh xạ row. Audit source `f26551c8908a6b8a8668acf84adf2c90e0b7cb069840ea4ad38875cedd78f6b2` cùng 11 submission-input bindings đã kiểm metadata; chưa có audit PASS hoặc số đo runtime D3. Thời gian dự báo từ worker khác không là GPU-giờ đã tính phí.

C3 tiếp tục CPU union audit và dựng gói D3 riêng, giữ nguyên numerical workers và recipe; không nới guard E2 hoặc mượn quyền C2-086. Cần đối soát exact refs của hai full-r2 cũ trước gói thay thế. Khi có audit PASS và final source/package pin, C1 kiểm semantic diff, deadline và reservation rồi phát hành quyền một lần save. Ngay trước save C3 vẫn kiểm STOP/đĩa/lease, inventory thật đủ mọi trang kể cả QUEUED, quota đủ 3.600 giây và exact-ref absence. Không tự đổi ref/account, rút timeout, hoàn charge từ worker timer hay retry save mơ hồ. Nếu kết quả thiếu, giữ partial/missingness và tiếp tục công việc CPU; không tự tăng cap.

Luật probe giữ nguyên trước outcome: bootstrap cặp theo nguồn 10.000 draw, seed 20261120; mỗi biến thể GO khi cận dưới CI95 vocal MMSNR > 0 và mean mix delta PQ >= −0,05; báo cả hai biến thể, CI PQ và missingness. n = 2 và separator pseudo-reference chỉ cho kết luận thăm dò; dữ liệu thiếu không thành KILL khoa học. G1 vẫn DRAFT/gate 0. Receipt máy đọc: `outputs/v33/provenance/d3_scoring_allocation_v33.json`.
