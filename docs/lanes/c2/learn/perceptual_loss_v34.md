# Phương án loss nếu PQ giảm khi tăng w

Nếu đường E3 thực tế trên DEV_FIT32 cho thấy đổi fidelity lấy PQ ở w lớn, phương án dành cho vòng thiết kế còn lại là thêm feature matching trên waveform. C3 vẫn giữ Audiobox PQ làm endpoint độc lập.

HiFi-GAN so đặc trưng trung gian khi cùng discriminator nhận waveform sạch và waveform sinh. Mã tác giả cộng trung bình trị tuyệt đối của hiệu ở từng tầng. Đặc trưng convolution trên waveform vẫn có thể nhạy với căn thời gian và pha. EnCodec cho một tiền lệ dùng discriminator nhiều độ phân giải cho codec âm thanh. [HiFi-GAN](https://arxiv.org/abs/2010.05646) · [Hàm feature_loss của tác giả](https://github.com/jik876/hifi-gan/blob/master/models.py) · [EnCodec](https://arxiv.org/abs/2210.13438)

C2 đề xuất fit một discriminator trên C và S của TRAIN SonicMaster, khóa trọng số của nó, rồi thêm khoảng cách L1 trung bình giữa đặc trưng của IAD và C vào loss E3. Gradient từ đặc trưng của IAD truyền về adapter. Cặp waveform dùng cùng crop, gain và support. Việc khóa discriminator là lựa chọn của thí nghiệm này. Cần ghi thời gian fit, số tham số và chi phí mỗi bước.

Nếu được chọn, ablation giữ cùng khởi tạo, crop và số bước với hệ số loss mới bằng 0. Cường độ thành phần mới sẽ được ấn định bằng độ lớn gradient trên TRAIN trước khi mở DEV_FIT. So sánh theo nguồn tại PQ khớp và theo FOCUS. C3-v34-031 đã ghi nhận PQ giảm trên đủ 32 nguồn ở w = 1. Kết quả này cho phép chuẩn bị phương án feature matching. Việc chọn loss cho vòng 2 cần thêm đối chứng ở cùng PQ.

E2 oracle trên 4 nguồn có PQ trung bình 7,378 ở w = 0 và 7,146 ở w = 1 theo P1_PARETO. Prototype dùng ba discriminator waveform ở ba tỷ lệ thời gian, fit C và S của TRAIN với hinge loss. Hai bước fit chỉ dành cho smoke. Cờ feature-weight bằng 0 giữ nguyên loss E3. Nhánh có feature matching đọc trọng số đã khóa theo SHA và release TRAIN. [Đường Pareto của C1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e8dce31f361dc2c00c3766c6585f701452f86f7d/docs/v34/P1_PARETO.md)

Smoke native đã hoàn tất trên hai nguồn TRAIN và hai nguồn DEV_FIT. Critic có 132.915 tham số, nhận hai cập nhật từ TRAIN rồi đóng băng cho hai cập nhật adapter. Worker CPU chạy 125,94 giây. Các cửa sổ DEV_FIT chỉ kiểm kích thước và tính hữu hạn. [Kết quả smoke](../../../../outputs/lanes/c2/jobs/c2-v34-feature-smoke-r1/collected/iad-feature-smoke/result.json)
