# Hình kết quả scale đã kiểm

[PDF vector](figures/k_scale_effects.pdf), [SVG](figures/k_scale_effects.svg), [PNG](figures/k_scale_effects.png), [bảng số và provenance](figures/k_scale_effects.csv).

Hình chỉ chép mean và CI95 từ các aggregate Kaggle đã có receipt độc lập. Không tính lại metric, estimator hoặc bootstrap trên Mac. Hình đủ sáu primary scale: K7a WIN qua PQ và K7b NULL đều có receipt độc lập. Không thay bằng số pilot hoặc partial cohort. [Receipt render](../../outputs/v29/provenance/k_scale_figure_rendered.json) ghi đúng danh sách item và hash nguồn của bản hình hiện hành.

| Item | Chiều delta | Vùng primary | Cohort quyết định |
|---|---|---|---|
| K1+ | S_on − S_off | tail, từ 20 s tới hết common support | TRAIN 64, gồm pilot 16 |
| K2 | peak − hard | whole, common support | confirmation 56, loại selection 8 |
| K3 | Z646 − B645 | last3, full support | confirmation 56, loại selection 8 |
| K5 | R10 − U10 | whole, common support | confirmation 56, loại selection 8 |
| K7a | N10 − L10 | mean của chín cửa sổ blend trong từng nguồn | confirmation 56, loại selection 8 |
| K7b | L_grid − W_grid | mean của chín cửa sổ blend trong từng nguồn | confirmation 56, loại selection 8 |

Caption đề xuất: Hiệu ứng ghép cặp raw theo nguồn của các can thiệp đã khóa trong SonicMaster. Điểm biểu diễn mean; thanh biểu diễn CI95 percentile source-bootstrap 10.000 draws, seed 20261117. Hai panel trên dùng vùng primary riêng của từng K; runtime dưới trái gồm pipeline/export, FAD dưới phải dùng toàn clip và là khoảng cách cohort. Các K có cohort và estimand riêng; hình không là một ước lượng gộp hoặc phép kiểm giữa các K. Các hiệu ứng nhỏ được in số để tránh phụ thuộc độ phân giải của trục chung.

WIN/NULL bên mỗi dòng là verdict toàn bộ prereg, không phải verdict riêng của metric trong panel. FAD chỉ là một trong năm whole non-inferiority gates; bảng đầy đủ ở các verdict report. K5 FAD tăng dù WIN theo gate, K3 FAD giảm dù primary NULL. K7a có PQ primary CI dương nhưng ViSQOL/runtime CI cắt 0; K7b có cả hai primary CIs dưới 0. FAD của cả hai chỉ NI, không superiority. K7 dùng proxy ghép degraded variants, không phải bài nhạc 90 s tự nhiên. L10 ghi decoded chunks trong wall_s, N10 không ghi; cả hai giữ carry encoding. Runtime gồm chênh I/O, không tách riêng chi phí conditioning; không trừ I/O, tính CI điều chỉnh hoặc chạy lại inference. Không diễn giải CI cắt 0 thành equivalence hoặc tự suy non-inferiority. CI pointwise chưa hiệu chuẩn có điều kiện theo pilot continuation hoặc đồng thời nhiều K/OR endpoints. Confirmation 56 vẫn gồm confirmation 8 dùng mở scale; K1+ giữ pilot 16. Các metric dự đoán không thay human listening hoặc validation cảm nhận đúng miền; target 3 s của K3/K7 có giới hạn đã nêu trong learning.

[K1+](../v28/K1PLUS_SCALE_VERDICT.md), [K2](K2_SCALE_VERDICT.md), [K3](K3_SCALE_VERDICT.md), [K5](../v28/K5_SCALE_VERDICT.md), [K7a](K7A_SCALE_VERDICT.md), [K7b](K7B_SCALE_VERDICT.md), [giới hạn đo lường](LEARNING_v29.md).

Lệnh tái tạo từ evidence hiện có: `.qa/v15-remote/bin/python scripts/v29/render_k_scale_evidence.py`. Python chỉ đọc/hash/định dạng metadata; R base graphics chỉ render các trường có sẵn. Không tải audio, weights hoặc chạy model/metric/bootstrap.
