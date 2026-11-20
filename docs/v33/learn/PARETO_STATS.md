# Học trước khi so đường Pareto

Nguồn: [Blau–Michaeli, CVPR 2018](https://openaccess.thecvf.com/content_cvpr_2018/html/Blau_The_Perception-Distortion_Tradeoff_CVPR_2018_paper.html), [StableSR §3.2](https://arxiv.org/html/2305.07015v2), tài liệu [SciPy bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html) và bản cài đặt [statsmodels multipletests](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html). Hai tài liệu thống kê là tham chiếu cách cài đặt, không là bằng chứng rằng bootstrap tự sửa thiên lệch chọn điểm.

Perception trong định lý là khác biệt phân phối; Audiobox PQ chỉ là proxy, không đồng nhất với đại lượng lý thuyết. Đường cong thực nghiệm phải giữ thứ tự tham số đã chạy; không sắp xếp tùy tiện theo fidelity rồi nối thành một hệ thống không tồn tại. Nội suy metric không đồng nghĩa đã chấm waveform ở hệ số nội suy.

Áp dụng: khóa lưới w/alpha và quy tắc ghép PQ trên DEV_FIT, bootstrap cả nguồn cùng mọi arm, dựng lại nội suy trong từng lần lấy mẫu. Không ngoại suy hoặc chọn w đẹp nhất sau khi thấy DEV_GATE. Báo các miền không chồng lấp là không xác định. CI pointwise không là simultaneous band; claim chính dùng Holm và ngân sách alpha theo lần mở gate. FAD tính lại ở cấp cohort từ embedding trong mỗi bootstrap, không tạo per-source FAD giả.

E0 phải đo độ ổn định và power trên DEV_FIT. Không diễn giải seed variance bằng không ở suy luận tất định thành metric không có bất định; bất định giữa nguồn vẫn tồn tại. Những lựa chọn dưới đây là kế hoạch SC203 cần C3 triển khai và kiểm, không là một kết quả thống kê đã chạy.
