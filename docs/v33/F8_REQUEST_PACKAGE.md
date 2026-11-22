# F8 v33 — DRAFT_P3_ONLY

Gói này chỉ để nhóm duyệt ở P3, không là lệnh chạy OFFICIAL. F8 còn trống; D1 chưa qua G1/G2/G3. Bản v30 được giữ nguyên là lịch sử bài A; candidate K1+ trong đó không phải final IAD.

## Kết quả và cấu hình cần khóa

Nhóm phê duyệt đúng FREEZE commit/hash, gồm IAD checkpoint/w/prompt/vocal settings; X, S, Cv, SM5, blend, M1, DFT0 và baseline mạnh được chọn trên DEV_FIT; scorer commit, metric versions, alignment/export/support; danh sách source/variant/reference; STATS_PLAN, family/NI margins và bảng T5. CONFIRM một lần và G3 phải hoàn tất trước official admission. Không đổi arm sau khi đọc official outcome.

Đối chiếu identity metadata 1.000 nguồn/7.000 item đã có không thay kiểm waveform/exact-config reuse. Cache legacy chỉ được reuse nếu input/reference/model/config/export/metric bytes đều khớp, với ledger rõ nguồn gốc. PCM16/FLOAT mismatch đã ghi ở H6 phải được giải quyết bằng quyết định trước freeze; không convert ngầm rồi gọi cùng điều kiện. Nguồn test đã xuất hiện trong lịch sử phải công khai; không gọi OFFICIAL là pristine nếu đã xem.

Bổ sung lịch sử theo ID ngày 22/11. Bốn danh sách ghi lần lượt 32 nguồn test ở starter, 128 ở manifest research, 200 ở manifest run1400 (1.400 biến thể) và 60 ở panel khoanh vùng đã đóng. Hợp có **342 ID test khác nhau**. Có 15/60 ID của panel khoanh vùng trong hợp ba danh sách còn lại. Đây là số nguồn có tên trong các manifest đã đối chiếu. Khi xin F8, C3 đối chiếu đủ lịch sử sử dụng và đánh dấu từng nguồn đã render, đã chấm hoặc chỉ được kê tên. C1 chỉ dùng ID để kiểm giao nguồn ở bước thiết kế. [Starter](../../configs/kaggle/manifest.jsonl) · [Research](../../configs/kaggle/manifest_research.jsonl) · [Run1400](../../outputs/v16_20261108T162135Z/official-execution-preflight-v2/test_manifest.json) · [Danh sách 60 nguồn](../../outputs/v29/cohorts/test60.json)


## Ngân sách để điền trước khi xin chữ ký

| Hạng mục | Đơn vị tính | Dự toán |
|---|---|---|
| IAD/S/baselines inference | số clip mới × thời gian DEV_FIT đo trên cùng hardware + setup | Chưa có số v33 |
| Scalar và type metrics | clip × arm × thời gian scorer | Chưa có số v33 |
| FAD/bootstrap | source clusters × resamples × arms | Chưa có số v33 |
| Recovery/checkpoint | chỉ retry lỗi platform, cùng immutable payload | Chưa chốt |

Không ngoại suy timing K1+ thành timing adapter. C3/C4 cập nhật dự toán bằng pilot v33 trước F8; đọc quota/capacity thật gồm QUEUED trước submit, private datasets và remote checkpoints. Không tải audio/latent/weights về Mac.

## Chạy một lần và bảng công bố

C3 tạo một evaluation ledger gồm exact refs, dataset hash, source support, attempt/failure, config/scorer hashes và output hashes. Retry vì platform phải giữ bytes/config/seed, bảo tồn lỗi và không xem số để sửa thiết kế. C1 nhận aggregate một lần, áp family đã khóa; bảng T5 báo mean/CI, paired deltas, missingness và tất cả arm đã freeze. OFFICIAL chỉ đánh giá, không chọn w hoặc prompt.

Chữ ký nhóm: **chưa có**. FREEZE_SHA: **chưa có**. Tổng budget: **chưa có**. Người chịu trách nhiệm chấm: C3. C1 chỉ mở bước xin F8 sau khi gói đã cụ thể đủ để nhóm duyệt.

Khi nhóm xem F8 cho D1, hồ sơ cần trỏ đến commit FOCUS 0096927e26, luật G1 đã khóa và verdict trong GATE_LOG, hệ E3 thực dụng và các baseline freeze, bảng CONFIRM và thông tin license của EXT. Hiện F8 vẫn ở bản nháp, phần ký để trống.
