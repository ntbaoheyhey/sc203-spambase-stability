# Học trước scale-up — 16/11/2026

Đã đọc PAPER_ANATOMY và baseline worker thực; BigVGAN cần OOD/capacity controls, DAC/Vocos cần ablation chứ không chỉ một bảng mean. DisCoder/AudioGAR là đối chứng gần codec; không được gọi residual heuristic là architecture mới. Bài học K1: mean nằm trong margin không đủ equivalence; scale-up phải giữ CI và source clustering.

Đã mở lại [ICML2027 Dates](https://icml.cc/Conferences/2027/Dates), [CORE ICML](https://portal.core.edu.au/conf-ranks/1121/), [Interspeech2027 CFP](https://interspeech2027.org/calls/call_for_papers/), [CORE Interspeech](https://portal.core.edu.au/conf-ranks/494/), [ACM MM](https://www.acmmm.org/). ICML A*,14/01 abstract và22/01 full AoE; Interspeech A,09/02 paper,16/02 update; MM2027 chưa có deadline chính thức. Interspeech chỉ hợp nếu đóng góp về vocal/speech rõ; CFP cũng yêu cầu nhóm tác giả chịu trách nhiệm phát triển/viết bài, không thể coi đầu ra tự động là manuscript hoàn tất.

Hàm ý: kế hoạch paper phải contingent vào WIN/replication, giữ official test đến một lần cuối, và đo throughput thật trước phân bổ23,5k sources. Mọi phép tính runtime/statistics triển khai trên Kaggle; Mac chỉ viết kế hoạch và orchestrate. Quyết định: thiết kế scale-up theo stage gates, không hứa kịp mentor nếu detector chưa validated.
