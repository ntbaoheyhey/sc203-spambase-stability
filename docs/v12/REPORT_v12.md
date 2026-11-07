# Báo cáo v12 - kiểm chứng bổ sung

1. **Chưa hoàn tất mục tiêu toàn bộ:** R2/R3/R4 chưa chạy; lỗi metadata 403 và quota riêng đang chặn.
2. L2 chọn M4 chính (14/18), thử M3 (12/18); 150 trial trên pilot 64 nguồn cũ, không phải held-out.
3. Pilot không đạt cải thiện Pareto: PQ M3 = 7,833152; Δ so SonicMaster = 0,052395 < 0,10. Không tuning lại.
4. Kiểm ARM: 39 lượt, 2.496 dự đoán khớp; 112 metric waveform và 28 PQ đạt ngưỡng kiểm chứng.
5. CLAP lệch 0,000107280921027 > 0,0001 ở mẫu thứ hai; đã dừng, không retry. **P13 vẫn FAIL.**
6. Hash file và PCM của 948 FLAC / 474 nguồn khớp; không trùng chính xác khác nguồn/split; chưa loại near-duplicate.
7. GPU: aajayagh 22,236672; lquangnhtt 1,456868 lịch sử; tổng 23,693540/60, gate 58. GPU mới: 0.
8. Còn 36,306460 tới trần, 34,306460 tới gate; riêng aajayagh còn 6,763328 < 7 cần cho R2. Chưa có tên account thứ hai.
9. Acceptance: **38 PASS / 4 FAIL / 5 NA**. S1, P3, P13, V8 FAIL; V8 sửa từ PASS vì lần dừng trước còn việc CPU hợp lệ.
10. Registry 271 dòng sạch; PDF 6 trang thêm audit, giữ 5 trang số liệu cũ. CPU đo được 0,135121 giờ, chưa gồm toàn phiên.
11. Phần CPU hợp lệ đã xử lý; full/test vẫn bị chặn. Push, PR và cleanup được ghi bằng receipt delivery riêng.
12. **Một câu hỏi để mở nhánh bị chặn:** quyền dataset ref cũ và quota hợp lệ cho toàn R2 đã được xử lý xong chưa?

## Đã xác minh

- predictor: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/predictor-audit.json`, SHA256 `d12ba129ac12847733d23bc8439c16f57dca8d11c63ac477ac59cc93df2e3159`.
- waveform: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/waveform-audit.json`, SHA256 `70c9f949d5d81bf8d10536c5ce8e14aad564c3e179100388610db6af78ae5dbe`.
- pq: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/learned-pq-repair1/learned-pq-audit.json`, SHA256 `8bfc3f407a623297cbf119a26dfcc6bf79d76d7321c7880713ff5fb078ccc14d`.
- clap: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/learned-clap-blocker.json`, SHA256 `2e71014cc1c130d134c2131e3d317a6672f339dcbe13c875ed1e67b1c771b161`.
- identity: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/audio-identity-repair1/audio-identity-audit.json`, SHA256 `a86cac552ef64514a912802bf8de40595b0de9c15f7d790eb5ca474825a4583c`.
- integrity: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/current-integrity.json`, SHA256 `8a62d58e2ee901f4e4700c62628aa957938f34a278e7da829a8207bf911a9e68`.
- registry: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/registry-continuation.json`, SHA256 `30504f6bebcf8302704b33fa52b206d0dcbb22ae6a404251c28c1c989edcf0f8`.
- failures: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/failed-attempts-accounting.json`, SHA256 `ceadbae241b5fe6a37cfb41385a10e4cdad3b99ef3598eb78c21ffb8ad4a8b5f`.
- pdf: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/paper-addendum/build-receipt.json`, SHA256 `1c93d1a4491019a87572500d9ca62dee5c88a7250c1cfe63212f88e1a71ad63f`.
- visual: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/paper-addendum/visual-qa.json`, SHA256 `201178ed4e0fdeddffc3b3d772f454fdefd4dccad4cb27cb07aa926232cc9914`.
- Hash ba khóa khoa học và mọi dependency, PREREG v11/v12, split, ledger, intent và selection giữ nguyên; `current-integrity.json` kiểm prefix registry từ commit 1192370.
- GPU theo tài khoản ở `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/compute-accounting-continuation.json`. Quota là snapshot trước 403, không tự đọc lại.
- **53 test PASS thuộc lần kiểm trước**, log `outputs/v12_20261107T142957Z/tests-complete-repair1.log`. Continuation không chạy lại bộ 53 test; kiểm mới là predictor, waveform, PQ, CLAP, identity và registry thực chạy.
- Phụ lục PDF sinh từ receipt và đã kiểm hiển thị sáu trang. PDF gốc, số HPO, ablation và thống kê giữ nguyên.
- Hai lỗi CPU khi khởi chạy được sửa mỗi lỗi một lần, giữ log và snapshot mã; ba lượt lỗi được append vào registry. CPU không đo được ghi null.

## Giả định / chưa kiểm

- Nguyên nhân process v8 cũ biến mất chưa xác minh; hai shard remote chưa verified. Archive local không chứng minh upload hoàn tất.
- Nguyên nhân sai lệch CLAP chưa xác minh. Không quy cho CPU/GPU, resample hoặc cache khi chưa có bằng chứng.
- Kiểm ARM chia sẻ thư viện fit; kiểm PQ chia sẻ kiến trúc và toán tử. Hash PCM chỉ loại trùng chính xác, chưa loại cùng track với crop/gain khác.
- R2, R3/R4, P1-full 329, band oracle đầy đủ, full method và test 83 chưa chạy; không có FROZEN_SELECTION.
- COHORT_DIAGNOSTIC là mô tả, không giải thích nhân quả. PQ không thay nghe thử; chưa tuyển người, nghe thử, publish hoặc merge.

## Sửa kết luận dừng trước và blocker

Kết luận “không còn backlog hợp lệ” tại `backlog-closeout.json` lúc 15:03Z là quá sớm. Receipt cũ giữ nguyên; bản này rút lại kết luận đó. V8 FAIL ghi nhận lịch sử dù đã tiếp tục. S1 FAIL về raw log chứa đường dẫn tuyệt đối vẫn giữ; tổng tự chấm tối đa 3/10.

R2 bị H9 (403) và cap tài khoản chặn; CLAP audit đã dừng vì mismatch; full/test phụ thuộc R2. Không còn phép chạy hợp lệ trong backlog theo khóa hiện tại. Dừng theo v12 mục 0 điều 3 sau đóng gói **không đồng nghĩa hoàn tất tái lập**. Chi tiết: BLOCKERS.md và `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/continuation-summary.json`.
