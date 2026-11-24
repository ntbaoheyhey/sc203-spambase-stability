Một ưu thế ở cùng PQ phải tính cả độ bất định của vị trí trên đường blend. Bảng P1 chỉ nội suy trung bình đã giao để mô tả, còn suy luận do C3 tính từ các nguồn ghép cặp.

- Blau và Michaeli định nghĩa quan hệ giữa méo và độ khác biệt phân phối. Audiobox PQ là thước đo dự đoán cho bài toán thực nghiệm này. [CVPR 2018](https://openaccess.thecvf.com/content_cvpr_2018/html/Blau_The_Perception-Distortion_Tradeoff_CVPR_2018_paper.html)
- Tài liệu SciPy mô tả paired bootstrap dùng cùng chỉ số cho các mẫu. Ở đây cùng source draw phải đi qua mọi cấu hình và cả phép tìm đoạn giao PQ. Mỗi tọa độ được báo CI95 riêng. [Cài đặt bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html)
- Hàm multipletests có lựa chọn Holm cho họ contrast đã liệt kê. Kiểm định nhiều giả thuyết không tự hiệu chuẩn khoảng nội suy hoặc khắc phục dùng lại một panel sau khi đổi phương pháp. [Cài đặt statsmodels](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html)

C1 chọn so với blend và DFT0 cho quyết định thực dụng. IAD-S là đối chứng cần để quy lợi ích cho thông tin trong X. Không suy CI cho hiệu matched-PQ bằng phép trừ hai đầu mút CI95.
