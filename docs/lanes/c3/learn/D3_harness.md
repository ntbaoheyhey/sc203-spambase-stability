# D.3 — Harness độc lập và metric riêng loại lỗi

C3 nhận code đã merge nguyên bytes, giữ phạm vi kiểm chứng cũ và bổ sung các phép đo còn thiếu trên Kaggle.

Nguồn: [SonicMaster v3, A.5](https://arxiv.org/html/2508.03448v3); [code metric SonicMaster](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/evaluation/evaluate_control_multiple_degs_mass.py); [MSRKit đã pin](https://github.com/yongyizang/MSRKit/blob/70b715d9f543993d458a6f5fa1600c8b9b2b1c35/calculate_metrics.py). Code chính thức có sẵn; không cần dựng công thức thay thế khi chưa kiểm code.

Multi-Mel-SNR gốc chuẩn hóa scale theo từng kênh và dùng ba độ phân giải mel. Vì vậy không dùng nó một mình để phát hiện lỗi âm lượng; giữ metric riêng loại lỗi, fidelity và quality cùng nhau. Resampling 48 kHz của wrapper được khai báo rõ; C1 CLAP và MSRKit CLAP có recipe khác nhau, không gộp nhãn FAD. FAD tính theo toàn bộ cohort; stereo channels hoặc chunk không tăng n nguồn độc lập.

Bản C4 gồm scalar fixture, saved-vector FAD, MMSNR/SI-SNR controls và extractor pins. C3 đã kiểm Mel/KL độc lập; PQ/ViSQOL, embedding/bootstrap và 19 loại lỗi còn mở. Sau intake, dựng một worker Kaggle cho kiểm méo có kiểm soát và transport chung. Vocal dùng separator cố định trên cả output và C, gọi là pseudo-reference; shared separator bias không được diễn giải thành stem thật. D3 MMSNR là primary đã đề xuất, bootstrap nguồn seed 20261120 theo STATS_PLAN C1 (thay đề xuất 3304 trước số), 10.000 lần, CI95; C1 quyết định quy tắc gate.
