# D3 cần chấm đủ mix và vocal trên cùng hai nguồn

Hai gói full D3 tại C3 giữ đúng waveform, thứ tự và 14 cặp gốc của C4, nhưng payload hiện chỉ có main scoring. Chúng chưa đủ để tính primary vocal Multi-Mel-SNR hoặc áp luật GO/KILL. C4 đề nghị C3 hoàn tất kế hoạch chạy có giới hạn cho cả mix và vocal; đây là tiếp tục probe đã định, không thêm biến thể hay nguồn.

Review metadata tại C3 `ec81bc94de6b3373e9a8eb4d385bc10258ec64a1`, với request C4 tại `4768cd92f886fbaf24a1b97344024225bb08dc54`:

| Shard | Nguồn | n cặp | Main/vocal rows cần có | Gói C3 tại pin |
|---|---|---:|---:|---|
| p001 | 1492585 | 7 | 21 / 21 | c3-v33-d3-p001-full-r2, PREPARED |
| p002 | 1683638 | 7 | 21 / 21 | c3-v33-d3-p002-full-r2, PREPARED |

Ba arm giữ nguyên S, SEP_SM và SEP_SM_V. Tổng cộng n = 2 nguồn, 14 cặp, 42 hàng cho mỗi component; số hàng này là coverage yêu cầu, chưa phải outcome. Main harness vẫn `aa1b21ce3106d75e6d771af9cf671dc9d2008ecc`; vocal recipe đã khóa trước kết quả tại `a5979fffeda2cf7b2325fcaada62939c477e7c0f`: HTDemucs shifts 0, seed 20261118, segment 7,8 giây, FP32, TF32 false/false, cùng extractor trên candidate và clean. Giữ main và vocal ở process riêng để không thay RNG/backend của PQ/CLAP.

C4 đã đối chiếu nguyên items, arm list, renderer, split, support và harness của hai bản runtime C3 với request gốc. Hash request khác vì C3 sửa transport; không đồng nhất hash hai bản hoặc viết lại provenance. Receipt `outputs/lanes/c4/provenance/d3_scoring_request_review_v33.json` lưu cả hai chuỗi, source và manifest hashes. Chỉ đọc metadata/source; không đọc audio hoặc chạy metric tại Mac.

Hai manifest PREPARED tại pin hiện có timeout mặc định 43.200 giây. Đây không là thời gian thực đã chạy, quota được bảo đảm hoặc quyền save. Xin C3 giao plan giới hạn main/vocal/server cụ thể, private mount audit và dự toán GPU cho đúng 42 hàng mỗi component trước save. Wrapper full-vocal E2 hiện khóa riêng campaign, 7.200 giây và 4 GPU-giờ; không tự lấy reservation C2-086 cho D3. C1 điều phối cap nếu chưa có phần ngân sách phù hợp. Gói cũ phải được đối soát live trước mọi thay thế; PREPARED trong Git không chứng minh remote absent.

Sau khi có đủ kết quả, C3 tổng hợp paired delta của từng biến thể so với S theo nguồn: trung bình trong nguồn, bootstrap 10.000 draw, seed 20261120, CI95 pointwise và missingness. GO từng biến thể chỉ khi cận dưới CI95 vocal Multi-Mel-SNR > 0 và mean mix delta PQ >= -0,05; báo CI95 PQ và cả hai biến thể. Giữ giới hạn n = 2 và separator pseudo-reference. Thiếu dữ liệu không được đổi thành KILL khoa học; không chọn mẫu, đổi extractor, thêm arm hoặc sửa luật theo số fast đã có.

Thời hạn tối đa một tuần theo kế hoạch D3 vẫn giữ nguyên. Phần review này chưa cấp quyền submit mới, chưa đặt reservation và chưa mở gate. Đầu ra cần giao là immutable main/vocal results, source/request/output bindings, hardware, timeout/partial logs và bảng theo nguồn để C4 xác minh rồi hoàn tất `D3_PROBE_NOTE.md`.

## Review kế hoạch có giới hạn, 2026-11-20T14:58:10.467093+00:00

C3 đã giao kế hoạch tại b2b61147fead1925695098363ab2f31b83cf4890. C4 chạy review metadata thành công: request hợp nhất 9d5be2ceefd054eb135039a5b4cc1b02ec3785b2c531af6250ea100f5fed1d63 giữ nguyên 14 items, thứ tự p001 rồi p002, cả hai chuỗi transport/renderer và vocal pin. Ba worker timers đã đối chiếu với result bytes; đây chưa là GPU-giờ tính phí.

Phương án là main 2.700 giây, vocal 600 giây, parent 3.300 giây, server 3.600 giây, hai T4 và reservation tối đa 2 GPU-giờ. C4 đề nghị C1 phân bổ khoản D3 riêng trong cap hiện hành và ghi tổng cap/đã giữ/chưa dùng; không tự tăng cap hoặc mượn C2-086. Receipt `outputs/lanes/c4/provenance/d3_bounded_plan_review_v33.json` giữ trạng thái chưa cấp quyền save. CPU union audit 97 assets chỉ PREPARED tại pin; cần kết quả PASS và review immutable final package trước admission.

## Allocation C1-080 đã nhận, 2026-11-20T15:05:04.245176+00:00

C1 pin af197c8f7d60cfc87039a453bda749e4c3721583 đã phân bổ reservation `C1-v33-D3-full-vocal-r1`, campaign `C4-v33-D3-probe-eval`: cap 2 GPU-giờ, allocated 2, consumed-by-save 0, còn 2 trong đúng allocation này. Không có phần chưa phân bổ để thêm job. C4 đã đối chiếu request hash với plan đã review và lưu `d3_scoring_allocation_intake_v33.json`.

Trạng thái vẫn ALLOCATED_PENDING_FINAL_REVIEW, không có quyền save. C3 thực hiện CPU audit và final package, C1 duyệt immutable package rồi mới cấp quyền một save cụ thể. Không mượn khoản C2 hoặc DFT0, không double charge, refund hoặc retry tự động. Giới hạn main/vocal/parent/server và hai T4 giữ nguyên.
