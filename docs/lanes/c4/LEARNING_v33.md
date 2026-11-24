# Học trước làm v33

C4 trực tiếp kiểm nguồn vì Antigravity/A4 chưa khả dụng. Các ghi chú dưới đây được viết trước code/run DEV_FIT; không có số D1 được dùng để chọn cấu hình.

| Hạng mục | Ghi chú | Áp dụng |
|---|---|---|
| Baseline và perception–distortion | learn/baselines_blend_m1.md | 11 alpha cố định, M1 cũ, metric riêng lỗi và ngân sách công khai. |
| Decoder fine-tuning | learn/dft0_fairness.md | Khớp recipe C2, đặc biệt latent và trainable set; không đánh đồng VoiceBridge với decoder-only. |
| POST | learn/post_apollo.md | Apollo configuration 2, giữ OOM lịch sử, không search sau số. |
| D3 và MSR Challenge | learn/d3_separate_restore.md | Hai biến thể, residual đúng, báo vocal và mix, luật một tuần. |
| Input-conditioned prior art | learn/input_conditioned_prior_art.md | FlashSR/BaME đã có input vào vocoder; giới hạn domain và artifact trước khi xét baseline P2. |

Ba kết luận kiểm trực tiếp thay A4: Apollo README có configuration 2 tại pin đã dùng; AudioGAR code tách cache/train/eval và có weights theo model nên không cắm chung vào SonicMaster; Demucs mặc định rescale lúc export có thể phá tổng stem. Đây là nguồn và suy luận, chưa phải kết quả khoa học SC203.

- Precision: learn/precision_tf32.md; ba nguồn primary, T4/Turing so với TF32/Ampere; không suy numerical parity từ cờ.

## D3-v35

D3 đã đóng với KILL cho cả hai phương án trên đủ 15 nguồn/105 cặp. C3 đã kiểm độc lập cả hai hiệu vocal và hai hiệu PQ so với S. [Kết luận cuối](D3_VERDICT_v34.md). [Sổ học D3](learn/d3_vocal_panel_v35.md). Lịch ISMIR 2027 trên trang chính thức ghi nộp abstract ngày 09/03/2027 và full paper ngày 16/03/2027. [ISMIR 2027](https://ismir2027.ismir.net/)
