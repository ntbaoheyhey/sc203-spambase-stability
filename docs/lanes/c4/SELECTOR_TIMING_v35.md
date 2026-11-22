# Đo thời gian chọn bộ tách đầu vào trên SonicMaster VAL

C2 đo ba lần phục hồi cùng các hàng đã đăng ký, mỗi lần dùng một bộ tách ở đầu vào H-C1. C3 chấm bản phối cuối. C1 dùng thứ tự PQ, ViSQOL, Mel-SSIM rồi mới xét tốc độ trong nhóm đạt dung sai. Mỗi bộ tách có tối đa 24 bài × 7 biến thể = 168 hàng và 5.040 giây âm thanh đầu vào. [Thiết kế C1-165](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e86c43c5171c26214ea84aa6e76497b2f732548b/docs/v35/SONIC_VAL_DESIGN.md)

## Điều kiện cho ba lượt

- Dùng cùng ảnh Kaggle, loại và số GPU được cấp. Trên cấu hình hai T4 của H-C1, chạy nối tiếp trên `cuda:0`, một biến thể mỗi lần, cùng thứ tự và cách chia shard. Ghi tên GPU thực, số cấp/sử dụng, cấu hình batch/chunk nội bộ của mỗi implementation, phiên bản Torch/CUDA, dtype, TF32 và AMP. Dùng chung FP32, TF32 theo H-C1, gain gốc và checkpoint H-C1 với w=0,50. Ghi riêng mọi ngoại lệ.
- Bắt đầu mỗi lượt với tiến trình/mô hình mới và cùng chính sách cache. Nạp tường minh các model rồi đồng bộ GPU. Không dành lượt warm-up riêng. Chi phí lần gọi đầu, bao gồm khởi tạo trễ nếu có, đi vào hàng đầu. Dùng cùng X stereo 44.100 Hz × 1.323.000 khung, prompt, nhãn và cách tạo latent PR5. Chấm trên [0, 1.320.960). Đếm **30 giây** cho mỗi biến thể thành công, một lần cho mỗi arm, kể cả khi chia thành hai chunk. Ghi locator nguồn và bản xuất.
- Dùng đồng hồ đơn điệu `time.perf_counter_ns()` của worker, đồng bộ mọi thiết bị thực dùng trước và sau mỗi vùng CUDA. Giữ nguyên thứ tự đọc X, tách stem, phục hồi, xuất FLOAT và kiểm tra có thể đọc lại. Ghi riêng thời gian nạp model, đọc/ghi, tách đầu vào, decode H-C1, suy luận mỗi biến thể và tổng thời gian worker. Cộng bảy biến thể trong bài để được thời gian theo bài. Giữ thời gian và lý do của lần lỗi, chỉ một bản thành công cho mỗi khóa. Ghi ref/version của mọi lượt, kể cả lượt thử lại.
- **Đo trực tiếp toàn pipeline** từ ngay trước nạp mô hình tới khi hoàn tất ghi/kiểm bản phối cuối, gồm PR5, bộ tách, H-C1 và I/O. Mẫu số là tổng khung X thực của các khóa hoàn tất duy nhất chia cho 44.100. Tử số là tổng giây worker của các lượt cùng biên đo, gồm tải mô hình, chi phí lỗi và thử lại. Phiên Kaggle xếp hàng, cài package chung và chấm điểm có biên riêng. Cột GPU-giờ dùng thời gian được cấp thực × số GPU được cấp / 3.600 khi biết hai đại lượng.
- **Khi C3 đã tạo sẵn latent**, đo trực tiếp đoạn C2 từ nạp model và đọc X/latent tới bản xuất. Ghi đó là thời gian worker hậu PR5. Để dựng thêm tổng nối tiếp có PR5, C3 cung cấp giây của chặng tạo latent trên **cùng các hàng**, cấu hình, biên I/O và chi phí nạp đã nêu rõ. Chỉ cộng các chặng rời nhau, ghi chi phí trung gian đọc/ghi latent nếu pipeline dùng cache. Giữ hai cột riêng cho tổng trực tiếp và tổng dựng từ hai worker. Thiếu chặng PR5 thì để trống tổng có PR5, ghi lý do. Các thời gian có thể so giữa arm khi dùng cùng cách tính, cấu hình, shard và tập khóa hoàn tất.
- Bảng cho từng arm ghi số bài hoàn tất đủ bảy biến thể, số hàng thành công duy nhất, giây âm thanh thực, số lỗi/tái dùng/thiếu, giây nạp, thời gian từng bài và giây worker trên giây âm thanh. Kèm danh sách hàng thiếu và nguyên nhân. C3 ghép PQ, ViSQOL và Mel-SSIM của chính đầu ra. Có thể mô tả tốc độ tách riêng trước khi đủ dữ liệu. Quyết định chọn theo toàn bộ 24 bài cùng biến thể và theo luật C1. [Đồng hồ Python](https://docs.python.org/3/library/time.html#time.perf_counter_ns) · [Đồng bộ CUDA trong PyTorch](https://github.com/pytorch/pytorch/blob/v2.5.1/docs/source/notes/cuda.rst#asynchronous-execution)

## Đo sau PR5 trên mẫu phát triển DEV_FIT

C2-212 đã giao đủ 12 bản phục hồi trên bốn biến thể thuộc ba bài DEV_FIT, dùng cùng X, latent PR5 và prompt cho cả ba bộ tách. Mỗi bộ tách xử lý 120 giây âm thanh gốc. Worker được cấp hai Tesla T4 và dùng một thiết bị trên `cuda:0` cho mỗi phương án, batch 1, FP32/TF32, AMP tắt và 0 lượt warm-up. [Lượt phát triển private của C2, phiên bản 1](https://www.kaggle.com/code/doanemily/sc203-c2-v35-selector-dev4-r1/output)

| Bộ tách đầu vào | Nạp decoder (s) | Nạp bộ tách (s) | Từ khi nạp đến khi xuất xong sau PR5 (s) | Giây sau PR5 / giây âm thanh |
|---|---:|---:|---:|---:|
| HTDemucs | 15,227 | 1,120 | 64,468 | 0,53724 |
| SCNet-small | 12,960 | 0,266 | 57,027 | 0,47522 |
| Mel-Band RoFormer KJ | 12,914 | 4,400 | 113,422 | 0,94518 |

Thời gian suy luận theo bài cộng thời gian tách và giải mã của các biến thể trong bài, tính bằng giây.

| ID bài | Biến thể | Giây âm thanh | HTDemucs (s) | SCNet-small (s) | Mel-Band RoFormer KJ (s) |
|---|---:|---:|---:|---:|---:|
| 1184762 | 1 | 30 | 15,558 | 11,229 | 23,684 |
| 1492585 | 2 | 60 | 20,605 | 21,122 | 48,399 |
| 1683638 | 1 | 30 | 10,500 | 10,780 | 23,373 |

Toàn worker chạy 391,543 giây, trong đó 139,284 giây dành cho thiết lập chung. Từ thời gian worker và hai GPU được cấp, C2 tính 0,217524 GPU-giờ. Các số trong hai bảng lấy từ `selector/result.json`, SHA-256 `1fcc5d5e70c75da3b59dda7d969ca25a5694d26ca85576313571c5db662c8375`. Bảng từng biến thể nằm ở `selector/timing.csv`. Chi phí tạo latent PR5 và thời gian toàn pipeline của mẫu phát triển chưa được đo cùng các hàng này.

Quyết định chọn bộ tách dùng mẫu VAL riêng gồm 24 bài/168 biến thể. Tại mốc C2-212, lượt chất lượng `doanemily/sc203-c2-v35-selector-val24-r1` v1 đã nộp với đúng PR5 `vanthinhh/sc203-c3-v34-val-selector-pr5-24-r1` v1. Kaggle báo QUEUED lúc 20:03 UTC ngày 22/11. Chuỗi đo đã đăng ký cần bản phát hành PR5 r2 của C3 và lượt phục hồi C2 đọc chính bản đó. [Bảng thời gian VAL](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv)
