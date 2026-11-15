# T8 — NOT ADOPTED; giữ evaluator pinned

Ngày 15/11/2026. Một bounded fix đã kết thúc trên Kaggle; không retry hoặc nới ngưỡng. Batch CPU không đạt parity đã khóa. GPU parity chưa được kiểm và cũng không được dùng. Các job K1/W3 giữ singleton CPU FP32 pinned.

Reference gồm 50 item TRAIN: tái dùng nguyên 48 hàng hợp lệ, tính thêm đúng 2 hàng. SHA256 `pinned.jsonl`: `6d84744d13a9f419fe95acbc743e3c6bd47ed943a28113d61f59c1b574600d4e`.

| Đại lượng | Sai khác lớn nhất / cosine nhỏ nhất | Ngưỡng trong job đã khóa | Kết quả |
|---|---:|---:|---|
| Mel-SSIM | 2,9689193992e−8 | ≤1e−6 | PASS |
| KL×1000 | 1,4853477478e−4 | ≤1e−6 | FAIL |
| PQ | 4,7683715820e−6 | ≤1e−4 | PASS |
| ViSQOL | 0 | ≤1e−6 | PASS |
| CLAP cosine | 0,999999999998655 | ≥0,9999 | PASS |

Đây là gate trên cột KL×1000 như implementation đã khóa, không đổi đơn vị/ngưỡng sau kết quả để nhận PASS. Batch mất 1.110,328551043 s; toàn worker 1.217,177122755 s CPU, 0 GPU giờ, 0 training steps. Reference repair trước đó mất 169,686206315 s. Không suy parity GPU từ CPU, và không có kết quả FAD mới: recipe FAD riêng đã PASS 16 fixtures tại `design-checks-r2`.

Bằng chứng: `outputs/v25/jobs/t8-batch-repair-r1/collected/t8-repair/{result.json,parity.csv,fast.json,pinned.jsonl,RUN_REGISTRY.csv}`. Sáu metadata files khớp SHA manifest; 50 run rows đã nhập registry. Learn note: `learn/T8.md`. T8 đóng trong giới hạn effort một giờ; pinned evaluator là lựa chọn mặc định cho v25.
