C4 khóa cấu hình baseline trước sự kiện G1. Các điểm α là các arm riêng, áp cùng một mức lên toàn bộ cohort. C1 quản lý luật chọn điểm vận hành và việc mở G1.

| Arm | Cấu hình khóa |
|---|---|
| X, S | X gốc và S từ SM5 ở cdf43061f2474e54ec91bd0b4903eb3e5d15a229. S dùng PCM16 chính thức, Euler 10 bước, guidance 1, seed 0. |
| BLEND | (1−α)S + αX. α = 0, 0,05, 0,10, 0,15, 0,20, 0,25, 0,30, 0,35, 0,40, 0,45, 0,50, 0,60, 0,70, 0,80, 0,90, 1. Tính ở float64 và ghi FLOAT32. Hai đầu tái dùng S và X. |
| M1 | DSP ở d6acb0b15d4d874c3af4e42e438c7e90067fa6a9, 40 bước Adam, lr 0,05, trọng số loudness/envelope đều 0,1. Fit với Cv và S rồi áp vào X theo route đã pin. |
| DFT0_SONIC | C2 renderer dae668e5c6314fb41081e9305cefb302917c974b, w=1, không đưa X vào decoder. Checkpoint SHA256 a4ab42e15c0d493ba5795bf1668b9b6c4a95bdfe0f4678b2056374de5200759d, phiên bản 1 của vyonle/sc203-c4-v33-dft0-e3-r1. Huấn luyện 2.000 bước/147 nguồn, native z_hat, FP32, seed 20333. DFT0 fine-tune 78.122.626 tham số decoder. |
| POST | Apollo e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6, weight SHA256 99d9af7f1ff20e63c393035513a655392818d66b4d7fc23d658175c1f15e8d76. Đầu vào S, chunk 6 giây, overlap/context mỗi phần 1 giây, batch 2, FP32. |
| DeepAFx-ST | Đối chứng phụ trên FOCUS dark/xband đơn. Checkpoint Jamendo autodiff v0.1.0, một cấu hình, X và S làm hai đầu vào. Chi tiết trong STRONG_FOCUS_v34.md. |
| D3 | Cả hai cấu hình đã đóng theo D3_VERDICT_v34.md. |

Tín hiệu stereo 44,1 kHz, toàn clip 1.323.000 frame. C3 chấm cùng support [0, 1320960). Split SHA256 6ad25f1cb7d886edb7010421208c6a81cb4cdd92bb7aa6b7bfc6f63e1308f571. FOCUS do C1 khóa ở 0096927e2665a03bf21786d93b3a0c1c21c72ce6. Lưới α được làm dày theo vùng giao trên DEV_FIT đã có điểm, trước khi đo năm mức mới. Phải báo mọi giao theo luật C1, các lượt mất giao và CI95 theo nguồn. Tình trạng render và chấm ghi riêng trong RUNS.csv. [Kế hoạch cơ sở](BASELINE_PLAN_v33.md) · [Kế hoạch FOCUS](STRONG_FOCUS_v34.md) · [Kết quả huấn luyện](../../../outputs/lanes/c4/jobs/c4-v33-dft0-e3-r1/collected/c4-v33-dft0-e3-r1/result.json)
