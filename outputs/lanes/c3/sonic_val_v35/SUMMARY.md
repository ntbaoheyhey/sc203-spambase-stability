Sau khi dành riêng 24 bài vocal để chọn bộ tách, SonicMaster VAL còn tối đa **307 bài** cho đánh giá nội bộ. Với 213 bài vocal, độ chính xác của phép khoanh vùng phụ thuộc mạnh vào độ phân tán giữa các bài. Với 279 bài FOCUS/vocal, phép mô phỏng chính cho bản phối đạt hai đích độ rộng của C1. Độ bất định của pilot còn đủ lớn để Mel-SSIM vượt đích độ rộng trong một số kịch bản.

## Nguồn và lịch sử

C3 đọc metadata của 1.894 sidecar tại revision `04cc0dd51ff748b41373308d9ee152796c840233`. Có 500 mã nguồn VAL, mỗi mã có bảy biến thể. Hợp dữ liệu bảo vệ v33 với hai manifest vận hành chứa 169 mã. C3 đối chiếu thêm các phiên bản trước của hai manifest, ID trong tên tệp đã thu, manifest VAL64 và năm phân vùng hiện hành. Cả 64 ID trong VAL64 thuộc hợp đã loại. Trong 331 bài ngoài hợp, 237 bài mang nhãn vocal. C3 chọn 24 bài vocal theo thứ tự SHA-256 C1-165 chỉ định, giữ cả 168 biến thể. [Vai trò và lý do theo từng nguồn](source_history.csv) · [Mã tái tạo](../../../../scripts/lanes/c3/sonic_val_population_v35.py)

| Panel sau khi tách mẫu chọn | Bài | Biến thể | Bài vocal | Biến thể thuộc bài vocal |
|---|---:|---:|---:|---:|
| Toàn bộ | 307 | 2.149 | 213 | 1.491 |
| Hợp FOCUS/vocal | 279 | 1.580 | 213 | 1.491 |
| Dark đơn | 51 | 56 | 36 | 39 |
| Xband đơn | 103 | 115 | 63 | 72 |
| Compression đơn | 61 | 66 | 45 | 49 |
| Volume đơn | 39 | 42 | 28 | 30 |

Có 140 bài vocal với 190 biến thể đơn thuộc ít nhất một trong bốn lỗi. Một bài có thể góp vào nhiều nhóm lỗi. Tập 24 chọn bộ tách đầu vào dùng PQ, ViSQOL, Mel-SSIM của bản phục hồi cuối và thời gian thực của toàn hệ. Đánh giá sau khi chốt lựa chọn dùng các bài còn lại. Việc đối chiếu lịch sử dựa trên mã nguồn. Mã huấn luyện công khai của tác giả dùng VAL để theo dõi checkpoint. Mức độ tiếp xúc của chính bộ trọng số phát hành với từng bài VAL còn chưa xác định. [Các cỡ mẫu trước và sau tách](panel_counts.csv) · [Mã huấn luyện của tác giả](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/train_ptload_inference.py#L757)

## Khoanh vùng trên SonicMaster

Tham chiếu giọng là z(C), do cùng bộ tách tạo. C1 định nghĩa A = d(z(Cv),z(C)) và B = d(z(S),z(Cv)). Đích là phát hiện hiệu ghép trung bình A−B bằng 0,05 với nửa rộng CI95 bằng 0,025. Pilot được phép chưa có bộ khoảng cách A và B tương ứng trên đủ ba bộ tách. Vì vậy bảng dưới dùng SD giả định của **hiệu ghép theo bài**, áp riêng cho mỗi bộ tách. Kiểm định t ghép hai phía ở mức 5% giả định hiệu giữa bài độc lập và có phân phối chuẩn.

| SD giả định | Bài cần để đạt nửa rộng 0,025 | Nửa rộng với 213 bài | Power với hiệu thật 0,05 |
|---:|---:|---:|---:|
| 0,05 | 18 | 0,00675 | ≈100% |
| 0,10 | 64 | 0,01351 | ≈100% |
| 0,15 | 141 | 0,02026 | 99,80% |
| 0,25 | 387 | 0,03377 | 82,78% |
| 0,40 | 986 | 0,05403 | 44,29% |

Ở SD 0,10, cả bốn panel vocal đơn lỗi đều có ít hơn 64 bài. Ngay cả xband cũng chỉ có 63 bài. C3 báo khoảng và độ phủ thực của từng lỗi khi có phép đo. Bảng r2 có 30 hàng hữu hạn cho sáu panel vocal, dùng đuôi của F không trung tâm tương đương với phép t ghép hai phía. [Toàn bộ kịch bản A−B](sc203-c3-v34-sonic-val-precision-r2/localisation_scenarios.csv)

## H-C1 trước blend tại PQ bản phối

Mô phỏng dùng scalar DEV_FIT trên 28 bài FOCUS và 17 bài vocal. Mỗi lượt lấy lại bài giữ toàn bộ thông tin chung của H-C1 và 16 nút blend. Tính lại PQ, xét mọi nghiệm kề nhau, lấy blend mạnh nhất riêng cho từng endpoint. Dưới giả định VAL có cùng phân bố nguồn và quan hệ PQ–endpoint như pilot, nửa rộng dưới đây là nửa khoảng giữa hai phân vị 2,5% và 97,5% trong 10.000 lượt có số liệu thiết kế, seed 20261120. CI dùng các lượt có giao. Khoảng cuối mỗi hàng cho thấy độ bất định khi lấy lại pilot 200 lần và lấy lại 500 lượt thiết kế trong mỗi lần.

| Endpoint | Bài thiết kế | Nửa rộng đích | Nửa rộng chính | Khoảng nửa rộng qua các pilot |
|---|---:|---:|---:|---:|
| Mel-SSIM | 279 | 0,015 | 0,00625 | 0,00402–0,03285 |
| Multi-Mel-SNR | 279 | 0,25 dB | 0,10190 dB | 0,05723–0,20825 dB |
| Khoảng cách HTDemucs | 213 | 0,025 | 0,00477 | 0,00309–0,01342 |
| Khoảng cách SCNet-small | 213 | 0,025 | 0,00556 | 0,00314–0,01314 |
| Khoảng cách Mel-Band RoFormer | 213 | 0,025 | 0,00460 | 0,00273–0,01279 |

Tại hai cỡ mẫu tối đa, cả 10.000 lượt chính có giao và 0 lượt thiếu. Khi thay pilot, hai phân vị của tỷ lệ giao là 61,04%–100% cho bản phối và 99,07%–100% cho giọng. Trên lưới đã thử, hai đích bản phối cùng đạt lần đầu ở n=64, với 24/10.000 lượt thiếu giao. Ba đích giọng đạt ngay tại cỡ nhỏ nhất đã thử là 17, với 63/10.000 lượt thiếu giao. Đây là độ phân giải mô phỏng từ pilot. Hiệu thật trên VAL còn chưa đo. G1 dùng luật và quần thể riêng. [60 kịch bản, SD hiệu dụng và độ phủ giao](sc203-c3-v34-sonic-val-precision-r2/matched_precision.csv) · [Đầu ra Kaggle r2](sc203-c3-v34-sonic-val-precision-r2/result.json)
