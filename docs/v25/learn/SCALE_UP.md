# Học trước scale-up — 16/11/2026

Đã đọc PAPER_ANATOMY và baseline worker thực; BigVGAN cần OOD/capacity controls, DAC/Vocos cần ablation chứ không chỉ một bảng mean. DisCoder/AudioGAR là đối chứng gần codec; không được gọi residual heuristic là architecture mới. Bài học K1: mean nằm trong margin không đủ equivalence; scale-up phải giữ CI và source clustering.

Đã mở lại [ICML2027 Dates](https://icml.cc/Conferences/2027/Dates), [CORE ICML](https://portal.core.edu.au/conf-ranks/1121/), [Interspeech2027 CFP](https://interspeech2027.org/calls/call_for_papers/), [CORE Interspeech](https://portal.core.edu.au/conf-ranks/494/), [ACM MM](https://www.acmmm.org/). ICML A*,14/01 abstract và22/01 full AoE; Interspeech A,09/02 paper,16/02 update; MM2027 chưa có deadline chính thức. Interspeech chỉ hợp nếu đóng góp về vocal/speech rõ; CFP cũng yêu cầu nhóm tác giả chịu trách nhiệm phát triển/viết bài, không thể coi đầu ra tự động là manuscript hoàn tất.

Hàm ý: kế hoạch paper phải contingent vào WIN/replication, giữ official test đến một lần cuối, và đo throughput thật trước phân bổ23,5k sources. Mọi phép tính runtime/statistics triển khai trên Kaggle; Mac chỉ viết kế hoạch và orchestrate. Quyết định: thiết kế scale-up theo stage gates, không hứa kịp mentor nếu detector chưa validated.

Review timing16/11: T0 throughput EXACT ghi200items/551,014488888wall-seconds và2,75507244444s/item trong job haiGPU. Đây đã là wall seconds/item của cả session, không được chia2 thêm lần nữa. GPU-hours báo riêng×2. Forecast cần dùng toàn worker wall/setup và rate score từ method pilots khi hoàn tất; không gọi giờ compute đã dùng là queue time. Official ICML/Interspeech dates và CORE rank đã mở lại16/11, không thay đổi các mốc trong plan.

Forecast còn dùng5generation receipts TRAIN cũ (64sources/448variants) cho cảS/V/Cv. Worker cũ chạy model trêncuda mặc định dù được allocate2T4; dùng toàn session wall/samples, không tự giả định2×speedup. Đây là estimate thay thế S-only, không cộng chồng hai estimate. Chi phí staging, codec/model transfer và ablations phải đo riêng.
