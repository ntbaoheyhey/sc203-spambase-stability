V12 tiếp tục kiểm chứng trên CPU sau khi lần đóng gói trước dừng quá sớm. Package `62edca1f5b7b1cb0d42f3bd678c2dd8e491ebda4` đã push và đối chiếu remote. **R2/R3/R4 và test 83 nguồn chưa chạy; chưa hoàn tất mục tiêu tái lập.** PR giữ open/draft.

Kết quả bổ sung đã xác minh bằng receipt, không đổi cấu hình được chọn hoặc số liệu cũ:

- ARM: 39 lượt (14/150 trial và 25/25 seed/ablation), 2.496 dự đoán khớp; 195 trung bình lệch tối đa 1,78e-15. Nhãn, fold, phép chiếu PQ và suy luận cây/MLP cài riêng; phần fit vẫn dùng cùng sklearn.
- Waveform: 112 giá trị của bốn metric tham chiếu trên 28 waveform, bao phủ 4/64 nguồn và 24/384 candidate (6,25%) cộng target. Sai lệch lớn nhất 2,45866e-8, dưới ngưỡng 1e-7.
- Audiobox PQ: 28/28 mẫu đạt, sai lệch tối đa 2,86102e-6 < 1e-4. Checkpoint pin khớp hash; 103.859.112 tham số chạy CPU. Kiến trúc/toán tử mạng chia sẻ với bản gốc; đường nạp và tổng hợp riêng.
- **CLAP FAIL:** nguồn 1507582, alpha 0,25, sai lệch thành phần embedding tối đa **0,000107280921027 > 0,0001**. Dừng ở mẫu thứ hai, không retry hoặc nới ngưỡng. Strict-load 287 tensor audio + 4 tensor projection từ checkpoint pin. Nguyên nhân chưa xác minh; không kết luận cache cũ sai, không thay embedding/FAD. **P13 vẫn FAIL.**
- Đối soát lại hash file và PCM của 948 FLAC / 474 nguồn: khớp receipt, không có nhóm trùng chính xác khác nguồn hoặc khác split. Chưa loại trừ near-duplicate, crop hoặc gain khác. Split 247/82/83 và 62 nguồn cách ly giữ nguyên.
- Registry **271 dòng sạch**, prefix từ 1192370 giữ nguyên. Ba lượt lỗi được append, CPU không đo ghi null. Hai lỗi CPU được sửa mỗi lỗi một lần; script snapshot khớp launch hash, tạo sau execution được ghi đúng là tạo sau.
- PDF mới **6 trang**, thêm phụ lục audit từ receipt và kiểm hiển thị; năm trang kết quả gốc giữ nguyên. Checkpoint tải về và audio giữ local, không push.

Kết quả khoa học trước đó được giữ:

- L2 mở 10 nguồn toàn văn mới, 7 từ 2024–2026; chọn M4 phân tích (14/18), thử M3 ARM-Pareto (12/18).
- PREREG v12 commit `d81e0a0`, SHA256 `fc2502d78cfba18952fc8c4a9fee93f12da9a2d5d57e93d3ed30973d9f680359`, trước B1. Không sửa worker, metric, cohort, threshold hoặc split.
- Pilot 64 nguồn validation cũ: 150 trial, 5 fold; chọn trial 1 ARM-G. G-pilot PASS nhưng **không đạt cải thiện Pareto**: PQ 7,833152, Δ so SonicMaster 0,052395 < 0,10; so copy-input, mel-SSIM giảm 0,057109 và LSD tăng 0,949414.
- 10 seed cấu hình chọn + 3 ablation × 5 seed; 6 factor inactive ghi NA. Importance fANOVA/PED-ANOVA, M4 frontier 183 hệ thống, hình/bảng và 24 cặp A/B local đã có. OOF dùng chung cho HPO nên có selection bias; seed của G tất định không tăng cỡ mẫu.
- COHORT_DIAGNOSTIC chỉ mô tả, không nhân quả. PQ không thay nghe thử; chưa tuyển người, publish hoặc sẵn sàng A/A*.

**Acceptance cập nhật: 38 PASS / 4 FAIL / 5 NA.**

- S1 FAIL lịch sử: raw pytest log có đường dẫn tuyệt đối; giữ bằng chứng và bản redact. Tổng tự chấm vẫn tối đa 3/10.
- P3 FAIL: chưa có R2/P1-full và band oracle đầy đủ.
- P13 FAIL: CLAP kiểm chứng không đạt.
- **V8 sửa từ PASS thành FAIL:** kết luận hết backlog lúc 15:03Z là quá sớm; continuation này chứng minh còn phần CPU hợp lệ. Không xóa lịch sử bằng việc chạy tiếp.
- 53 test PASS là lần kiểm trước, **không tuyên bố chạy lại 53 test** trong continuation. Các audit bổ sung và registry được thực chạy.

GPU mới **0**; tổng **23,693539570/60 T4-giờ**, gate 58: aajayagh 22,236671548; lquangnhtt 1,456868023 **lịch sử**, không dùng mới. CPU đo được **0,135121 giờ** cộng các phần chưa đo; không phải toàn thời gian CPU hay wall-clock.

R2 còn bị H9 metadata 403 lúc 14:40:05Z và cổng quota riêng chặn. Snapshot quota aajayagh 30 giờ, trừ dự phòng 1 còn cap 29; 22,236671548 + R2 margin 7 > 29. Không gọi Kaggle mới, đổi tài khoản/ref, retry upload hoặc gửi GPU. Tài khoản thứ hai chưa được đặt tên. Full/test phụ thuộc R2; không FROZEN_SELECTION giả hoặc chạy nửa cohort. Backlog còn lại không thể chạy hợp lệ theo khóa hiện tại. Dọn reminder qua DONE và lưu receipt sau delivery; không gửi signal.

- [Báo cáo cập nhật](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v12/REPORT_v12.md)
- [Audit bổ sung và SHA256](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v12/AUDIT_CONTINUATION.md)
- [Acceptance](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v12/ACCEPTANCE_v12.json)
- [Handoff/delivery](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v12/HANDOFF_v12.md)
- [Claims ledger](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v12/CLAIMS_LEDGER.md)
- [PDF có phụ lục audit](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/outputs/v12_20261107T142957Z/continuation-20261107T151020Z/paper-addendum/paper-v12-with-audit.pdf)

Không merge/đóng PR/comment, publish, tuyển người hoặc phát lại intent cũ. Muốn mở R2 cần giải quyết quyền dataset ref cũ và quota trong một phiên đối soát được phép; H9 không tự reset.
