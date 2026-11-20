# Phương án chấm D3 main và vocal

Đề xuất một session private tối đa 3.600 giây với hai T4 để chấm đủ 42 hàng main và 42 hàng vocal trên hai nguồn D3; cần C1/C4 phân bổ reservation riêng trước gói GPU cuối và save. C3 chưa thấy reservation chuyên biệt cho D3, nên không có số cap còn lại đã xác nhận để báo. Khoản C2-086 dành riêng E2 vẫn giữ nguyên; phương án này không vay hoặc cộng vào khoản đó.

Request hợp nhất `outputs/lanes/c3/requests/d3_paired_full_vocal_plan_v33.json` có SHA256 `9d5be2ceefd054eb135039a5b4cc1b02ec3785b2c531af6250ea100f5fed1d63`. Giữ nguyên items và thứ tự p001 rồi p002: 14 cặp từ 1492585 và 1683638, ba arm S/SEP_SM/SEP_SM_V. `original_request_bindings` và `source_item_origins` giữ cả hai request gốc C4 lẫn hai request transport C3 cùng renderer; không coi các hash khác nhau là cùng một request. Receipt `outputs/lanes/c3/provenance/d3_bounded_plan_v33.json` lưu đầy đủ mapping.

| Thành phần | Giới hạn đề xuất | Phạm vi |
|---|---:|---|
| Main | 2.700 giây | 42 hàng, harness aa1b21ce3106d75e6d771af9cf671dc9d2008ecc, đủ mix PQ và full endpoints |
| Vocal | 600 giây | 42 hàng, extractor a5979fffeda2cf7b2325fcaada62939c477e7c0f |
| Parent | 3.300 giây từ script start | Hai process tuần tự, giữ partial rows/logs khi lỗi |
| Server | 3.600 giây | Tối đa 2 GPU-giờ; quota phải đủ trọn session trước save |

Main và vocal dùng cwd/process riêng, giữ numerical sources nguyên bytes. Không bỏ hoặc cache S khi chưa có exact-equivalence proof. Vocal dùng HTDemucs shifts 0, seed 20261118, segment 7,8 giây, FP32, TF32 false/false và cùng separator cho clean/candidate. Không đổi recipe sinh arm của C4, không align hoặc fit gain. Hardware thật phải được quan sát bằng nvidia-smi trước model, giữ cả GPU count/model trong output.

Thời gian làm cơ sở chỉ là đo worker từ kết quả đã xác minh: reference main 84 hàng mất 2.609,121 giây; BLEND/M1 main 84 hàng mất 2.874,352 giây; reference vocal 84 hàng mất 280,824 giây. Nguồn và result hash nằm trong receipt. D3 chỉ 42 hàng mỗi component, nhưng thời gian model startup và mount không tuyến tính; các giới hạn trên là dự toán có dự phòng, không là số đo D3 hoặc cam kết hoàn thành. Không suy GPU-giờ tính phí từ worker timer.

CPU union audit sẽ dùng đúng tập private mounts của main và vocal hợp nhất, kiểm hash/uniqueness mọi metric asset, wheel, binary, separator weight, reference record và waveform. Job `c3-v33-d3-full-mount-audit-r1` không model/metric/audio decode/GPU. Chỉ receipt PASS đã gắn exact source/result mới chứng minh mount; hiện kế hoạch chưa có kết quả audit. Hai gói full-r2 cũ vẫn là evidence PREPARED trong Git; cần live exact-ref reconciliation trước gói thay thế, không suy absent từ trạng thái đó.

Sau audit, C1/C4 xác nhận dedicated reservation và source/package pin; guard D3 riêng phải khóa 3.600 giây, hai GPU, 2 GPU-giờ, không refund hoặc tự retry. Guard E2 hiện khóa 7.200 giây/4 GPU-giờ và không được nới hoặc tái sử dụng authorization cho D3. Mọi save vẫn cần STOP/disk/lease, inventory owner đầy đủ gồm QUEUED, quota mới và exact-ref absent. Nếu quota/cap chưa đủ, giữ kế hoạch và tiếp tục CPU work.

Khi đủ main/vocal, ghép theo đúng source/row/arm/audio bindings. Từng biến thể so S dùng trung bình variant trong nguồn rồi bootstrap cùng source indices 10.000 draw, seed 20261120; CI95 pointwise và đầy đủ missingness. GO từng biến thể khi lower CI95 vocal Multi-Mel-SNR > 0 và mean mix delta PQ >= −0,05; báo cả CI95 PQ và cả hai biến thể. Giữ n = 2, separator pseudo-reference, hạn một tuần và không kết luận KILL khoa học từ dữ liệu thiếu. Chỉ DEV_FIT; không mở gate hoặc thêm arm.

Học và cơ sở process isolation: `learn/D7_bounded_full_vocal.md`, với Python subprocess/CPython implementation/PyTorch CUDA semantics đã đọc. Thay đổi tại đây là thời gian và budget của probe riêng; numerical workers không đổi.
