V11 + v11b đã hoàn tất phần tính toán **offline CPU** và đóng gói kết quả tại commit `c1c3d5cd2af93f1b3f99793750d7cf56f2a29610`, nhánh `research-v5-panel`. Các ô xác nhận gốc vẫn trống: **không API Kaggle, upload/recovery hoặc GPU mới; R2/R3/R4 chưa chạy**. PR giữ open/draft; chưa có kết luận paper hoặc tái lập mới được công nhận.

Kết quả đã đo, phạm vi **pilot thăm dò trên 64 validation cũ**:

- 40 trial HPO, 5-fold theo nguồn. G-P1 pilot **FAIL**, 0 metric tham chiếu vượt cổng đã khóa; chuyển P-B.
- Trial chọn số 7 là ARM-G, `alpha=0` ở cả 64 nguồn: bằng copy-input, không cải thiện vượt đối chứng này. ΔPQ so với SonicMaster = **−0,09229619056**. Không chấm test v11 hoặc đọc metric test 128 cũ.
- PREREG commit `85e4d58`, SHA256 `5771de80a3870902e44db1c7fd21214ae5510e6652b2266bbf8fce81ce709232`. Split metadata P: 247/82/83, cách ly 62 nguồn đã tiêu thụ; cohort R2 474 giữ nguyên, không reweight.
- Importance: 13 bảng metric/objective, mỗi bảng 200 bootstrap, fANOVA + PED-ANOVA; tái sử dụng 48 cấu hình SonicMaster lịch sử, không inference mới. Thứ hạng ARM không nhất quán cao (Spearman −0,50 đến 0,0228); có confounding tham số inactive, không suy nhân quả.
- 8 hình (F1–F6 và 2 phụ lục), CSV/hash, bảng R2/held-out/ablation ghi NA, PDF tiếng Việt 5 trang; 24 cặp A/B local cùng bảng chấm trống. **Audio không push, chưa nghe thử, chưa gửi ai.** Khung bản thảo chưa sẵn sàng A/A*.

Kiểm chứng và giới hạn:

- `tests-final.log`: **39 PASS**; `registry-final.json`: **clean 62 dòng**, append-only.
- Kiểm độc lập: 200 mean trial + 2 FAD covariance, 7 CI pilot, 13 CI importance; thêm 60 kiểm số hình/bảng và 24 ô bản thảo. Kiểm 48 hash WAV. A0 đã rehash 948 FLAC/hai archive; final xác nhận khóa và ledger không đổi.
- **S8 FAIL:** wrapper compile đầu chưa có hash executor lúc launch; receipt gốc giữ nguyên, correction + failed run được append. Font thiếu đã sửa 1/2 bằng bản render riêng; không sửa số/khóa.
- **P3/P13 FAIL:** P1 pilot chưa đầy đủ và kiểm độc lập chưa bao phủ phổ F6/learned PQ-CLAP; không gọi kiểm aggregate là độc lập toàn bộ mô hình.
- Reminder singleton, `PUSH_MODE=none`, không launchd. Test chức năng đã lưu; nhịp thực 45/60 phút chưa đủ thời gian quan sát. Phase Z dùng DONE và receipt cleanup, không signal/restart process nghiên cứu. Snapshot cũ từng bỏ sót Python viết hoa; có correction, không dùng nó để suy PID đã chết.
- Whitespace ở log XeLaTeX nguyên vẹn được giữ cùng hash; diff-check phần code/tài liệu ngoài log đã PASS.

Ngân sách **23,693539570463336/36 T4-giờ**; còn **12,306460** tới trần, **10,306460** tới gate34. GPU mới **0**. CPU phase đo được **0,181519 giờ**, chưa gồm teardown, shell/research/compile child/test. Gate-amendment chỉ **PROPOSED** do ô xác nhận 3 trống; mã/ledger cũ 60/58 không được vận hành.

Blocker remote còn nguyên: metadata 403 lịch sử, hai shard chưa có upload/verified local, s1 recovery1/2 và s2 0/2; inventory remote/nguyên nhân PID v8 kết thúc chưa xác minh. Intent cũ không được phát lại. Muốn mở R2 phải điền đủ khối xác nhận v11, kiểm token/owner, giữ trần36/gate34. COHORT_DIAGNOSTIC chỉ mô tả.

Bằng chứng:

- [Báo cáo v11](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v11/REPORT_v11_overnight.md)
- [Acceptance và trạng thái delivery](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v11/ACCEPTANCE_v11.json)
- [Handoff](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v11/HANDOFF_v11.md)
- [Claims ledger](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v11/CLAIMS_LEDGER.md)
- [Tái lập và giới hạn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v11/REPRODUCIBILITY.md)
- Output `outputs/v11_20261107T134644Z`; `pilot-hpo.json` SHA256 `0c86476fb9e1b6b072ba603066fc636e60b3a04f82a8cd096e3f2c72099bc10c`.

Không merge/đóng PR/comment, không publish hoặc train SonicMaster. Kết thúc nhánh offline tại Phase Z và chờ quyết định của người dùng.
