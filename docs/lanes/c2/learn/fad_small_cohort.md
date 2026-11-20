# FAD trên cohort E2 nhỏ

FAD của bốn nguồn chỉ hỗ trợ mô tả thăm dò; C2 giữ recipe C1 và không thay estimator theo kết quả IAD. Mục đích của ghi chú này là kiểm cách giữ nguồn/variant trước bảng full E2 và E3.

Nguồn đã đọc ngày 20/11/2026: [Kilgour et al., FAD](https://arxiv.org/abs/1812.08466), [Gui et al., ICASSP 2024, mục 3.3](https://arxiv.org/html/2311.01616v2), và implementation [Microsoft FADtk, fad.py](https://github.com/microsoft/fadtk/blob/main/fadtk/fad.py). FAD so sánh phân phối embedding; bài ICASSP chỉ ra bias phụ thuộc cả cỡ mẫu lẫn model/embedding. FADtk tính covariance trên tập embedding và FAD∞ dùng nhiều cỡ mẫu. Không áp FAD∞ mới cho pilot này hoặc suy rằng cùng n đã triệt tiêu bias.

Code C1 được đọc bằng AST, không chạy: paired_metrics.py SHA b556aa48a11dabac658579956b2f0e086a9a4f2514d7ae4eeb4873a87d2137e4, từ bundle C3. Hàm yêu cầu hai ma trận cùng shape, ít nhất hai hàng, float64/covariance ddof=1 và PSD cutoff đã pin. C3 distribution_fad.matrix hiện chỉ nhận một embedding cho mỗi source ID duy nhất. Helper này chưa tự biểu diễn tập ứng viên có nhiều variant trong một nguồn; không kết luận worker FAD đã sai khi worker tổng hợp chưa được giao.

E0_INTAKE và STATS_PLAN của C1 tại c5819d29bc9584365bf5cfd41deb3b43956dbb01 yêu cầu giữ mọi variant/embedding theo trọng số và bootstrap cùng cụm nguồn cho mọi arm. Khi nối bốn clean embedding với các candidate variant, C3 cần ghi rõ layout và clean multiplicity để đáp ứng shape của hàm đã pin. Không trung bình embedding hoặc đặt variant thành nguồn độc lập chỉ để qua helper. Bootstrap phải giữ bản sao của cùng source khi một draw chọn nó nhiều lần; không deduplicate draw.

Clean CLAP này là recipe C1, khác MSR FAD-CLAP. Giữ nguyên bốn S anchor không trùng bit và đo ảnh hưởng lên toàn FAD trên Kaggle; embedding delta không cùng đơn vị với biên FAD. Không có FAD, CI, đo rank hoặc tính toán vector mới trong ghi chú này. C3 sở hữu phần tổng hợp; C2 tiếp tục train/render đang chạy với nguồn, loss và ngân sách không đổi.
