# Tiếp nhận clean CLAP cho cohort E2

Đã kiểm độc lập đầu vào clean CLAP của bốn nguồn E2. Đây là recipe C1, khác MSR FAD-CLAP; dữ liệu sẽ dùng để C3 tính FAD tương ứng. Chưa có kết quả FAD hoặc kết luận chất lượng của IAD.

Kết quả C3 tại `02b035a9cdb0ab8efd591b2548b571426b2616d2`, private v1 `vanthinhh/sc203-c3-v33-clean-clap-r1`. SHA256 result: `9c3e024fccb3f44c5c8195c7b343de4e768a8ad5c05700518c84e48e2f1a2712`. Nguồn C, anchor S, support [0, 1320960), scorer và code số học khớp reference E2.

Có bốn embedding clean, mỗi embedding 512 chiều, và bốn lần chạy lại S. Tám model call chạy trên CPU Kaggle; GPU và PQ call bằng 0. C2 chỉ kiểm metadata và bytes, không tính vector hoặc thống kê trên Mac.

| Nguồn | Sai lệch tuyệt đối lớn nhất của S, do Kaggle báo |
|---|---:|
| 1184762 | 9.070083111092572e-08 |
| 1290444 | 1.0890261397267925e-07 |
| 1492585 | 1.4628604433353232e-07 |
| 1683638 | 1.2121169468137794e-07 |

Bốn anchor đều không trùng bit. Giữ nguyên sai lệch để C3 kiểm độ nhạy FAD; chưa khẳng định tương đương số học hoặc đặt tolerance mới. n = 4 nguồn; không có CI ở bước intake này.

File JSONL riêng chưa được tải; hash serialization do producer quy định khớp row trong result được bind. Không tạo file thay thế hoặc giả nhận đã thu JSONL.

Bằng chứng: `outputs/lanes/c2/scores/clean_clap_v33/{result,intake}.json`; verifier `scripts/lanes/c2/intake_clean_clap_v33.py`.
