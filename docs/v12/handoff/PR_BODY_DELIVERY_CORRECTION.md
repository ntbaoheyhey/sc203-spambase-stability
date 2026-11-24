R2/R3/R4 và test 83 nguồn **chưa chạy**. Nhánh này bổ sung pilot ARM-Pareto, phân tích M4 và kiểm chứng độc lập trên CPU; **chưa chứng minh cải thiện Pareto hoặc hoàn tất tái lập SonicMaster**. PR giữ draft.

Kiểm tra delivery phát hiện **registry 271 dòng FAIL tại dòng 257**: `v12_paper` ghim hash claims `c938a85e…`, nhưng phụ lục nối tại commit `62edca1` làm file hiện tại có hash `db495fcc…`. Git xác minh bản trước khớp expected. Receipt sạch trước đó chỉ là lịch sử; nhánh registry dừng theo H9, giữ nguyên file, registry và receipt.

Kết quả có receipt:

- Pilot 64 nguồn validation cũ: 150 trial, 5 fold, chọn ARM-G. PQ = 7,833152; Δ so SonicMaster = 0,052395 < ngưỡng 0,10. So copy-input, mel-SSIM giảm 0,057109 và LSD tăng 0,949414. OOF đã dùng HPO, không phải held-out.
- 10 seed cấu hình chọn, 3 ablation × 5 seed; 6 factor inactive ghi NA. Có fANOVA/PED-ANOVA và M4 frontier 183 hệ thống. Seed của ARM-G tất định không tăng cỡ mẫu.
- ARM: 39 lượt / 2.496 dự đoán khớp; 112 metric waveform và 28 PQ đạt. **CLAP FAIL** ở mẫu 2: 0,000107280921027 > 1e-4; dừng, không retry hoặc nới ngưỡng. Nguyên nhân CLAP chưa xác minh; không kết luận cache cũ sai.
- Audit 948 FLAC / 474 nguồn khớp hash file và PCM, không trùng chính xác khác nguồn/split; chưa loại near-duplicate. Delivery đối chiếu 126 hash khớp nhưng registry FAIL như trên; không tính lại audio.
- L2 có 10 nguồn toàn văn mới, 7 từ 2024–2026; M4 chính 14/18, M3 thử 12/18. PREREG v12 commit `d81e0a0`, SHA256 `fc2502d78cfba18952fc8c4a9fee93f12da9a2d5d57e93d3ed30973d9f680359`. Khóa khoa học, split, ledger và intent giữ nguyên.
- PDF 6 trang có phụ lục audit; hình/bảng và 24 cặp A/B local đã có. Số liệu pilot giữ nguyên; COHORT_DIAGNOSTIC chỉ mô tả, không nhân quả. Chưa nghe thử, chưa sẵn sàng A/A*.

**Acceptance: 37 PASS / 5 FAIL / 5 NA.** Năm FAIL: S1 (raw log chứa đường dẫn tuyệt đối), S8 (hash claims), P3 (chưa P1-full), P13 (CLAP), V8 (lần dừng trước còn việc CPU). 53 test PASS thuộc lần kiểm trước, không chạy lại trong delivery. Tổng tự chấm tối đa 3/10.

GPU mới **0**; tổng **23,693539570/60 T4-giờ**, gate 58: aajayagh 22,236671548; lquangnhtt 1,456868023 lịch sử. CPU đo được 0,135121 giờ, chưa gồm toàn phiên. R2 bị metadata 403 lúc 14:40:05Z và quota: cap riêng 29, nhưng 22,236671548 + 7 > 29. Tài khoản thứ hai chưa được đặt tên. Không gọi Kaggle mới, đổi ref/account hoặc chạy nửa cohort. Các bước full/test phụ thuộc R2.

- [Báo cáo](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v12/REPORT_v12.md)
- [Registry blocker và chứng cứ Git](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v12/handoff/REGISTRY_H9_20261107T153359Z.json)
- [Acceptance](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v12/ACCEPTANCE_v12.json)
- [Audit và SHA256](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v12/AUDIT_CONTINUATION.md)
- [Handoff/delivery](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v12/HANDOFF_v12.md)
- [PDF](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/outputs/v12_20261107T142957Z/continuation-20261107T151020Z/paper-addendum/paper-v12-with-audit.pdf)
