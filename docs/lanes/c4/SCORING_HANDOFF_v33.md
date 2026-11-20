# Chuyển baseline C4 sang scorer C3

C4 chỉ render và tạo request metadata; C3 chạy scorer ở commit pin. Chưa có request khoa học thực vì S/Cv DEV_FIT chưa được phát hành. Adapter hiện là source đã review/AST, không phải kết quả numerical.

Mỗi renderer xuất file SHA256, decoded little-endian float32 PCM SHA256, sample rate, channels, subtype và scoring support. Toán BLEND/M1/POST/D3 không đổi. BLEND/M1 giữ support 1.320.960; POST/D3 xử lý full 1.323.000 rồi crop. C3-041 đã ACK tại aa1b21ce3106d75e6d771af9cf671dc9d2008ecc (API v1.1): candidate common support được nhận với khai báo tường minh; C/X/S endpoint vẫn full. Không pad hoặc đổi vùng fit M1.

File references dùng schema `sc203-c4-scoring-references-v1`, `split=DEV_FIT`, `split_lock_sha256`, `kernel_sources`, `dataset_sources`, `items`. Mỗi item mang nguyên canonical metadata C3, `reference_record` gồm path/hash staging, và `arms` gồm C/X/S với file hash, frames/subtype; C/X phải có PCM hash staging. Nếu C3 chưa có PCM hash S, renderer ghi hash decoded full S ngay trên Kaggle và request adapter gắn vào S sau kiểm file hash. C/X phải đối chiếu staging record; S là PCM16. Không chép clean waveform về Mac hay dùng clean để fit.

Sau render COMPLETE/private được verify, dùng `scripts/lanes/c4/prepare_v33_score_request.py` với render folder, references, harness commit, profile và output dưới outputs/lanes/c4/requests. Script kiểm membership từ split pin, đủ source/variant và mọi output arm; không cho chọn bớt kết quả. BLEND_00 và BLEND_10 được alias sang S/X chỉ sau worker xác nhận PCM prefix. Chấm S/X, chín alpha nội bộ và M1 tạo đủ đường 11 điểm, không lặp hai endpoint. POST/D3 thêm S đối chứng.

Request giữ kernel/version/source/result/proof hashes của renderer, split lock, source identity và pin validator C3. Script chạy chỉ metadata validator nguyên bytes từ commit C3 được chỉ định; không import scorer hay đọc audio. C3 copy request sang prefix C3, xác nhận commit evaluator đúng request, rồi prepare/commit/push/admit theo quyền sở hữu. Fast và full tách rõ; full thiếu vocal extractor phải báo incomplete. Không coi request hay COMPLETE là certification hoặc FREEZE.
