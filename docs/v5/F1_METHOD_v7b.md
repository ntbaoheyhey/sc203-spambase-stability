# Phương pháp bổ sung F1 theo v7b

Khóa ngày 07/11/2026 trước phân tích bổ sung. Đã xem báo cáo B0/B1, tiến độ và chẩn đoán số học a5. A6 đã có carry, đang chờ thu hồi và kiểm toàn bộ bằng chứng. Phân tích và chọn cấu hình dùng 64 nguồn validation đã khóa. Tiền đăng ký gốc tiếp tục có SHA256 `d523f6fd15bb4a21b8bb4543fb127654d41e0cc9ae2c9ee7152e488991177151`.

## So sánh cấu hình

Tính delta có hướng, dương là cải thiện, cho 48 cấu hình duy nhất so với baseline frozen B1 và copy-input B1 trên cùng 64 nguồn. Đối chiếu waveform baseline B2 với B1 trước khi dùng tham chiếu. CI percentile 95% dùng 10.000 bootstrap paired theo nguồn, seed 9203, cùng vector chỉ số cho mọi metric và cấu hình. FAD tính lại thống kê tập với cùng các nguồn được lấy lại. Các CI ở F1 là pointwise trên validation đã dùng để khảo sát cấu hình. Việc kiểm tổng quát trên held-out phụ thuộc quyết định F2.

Một metric được đếm thắng copy-input khi delta vượt ngưỡng thực tiễn đã khóa và cận dưới CI lớn hơn 0. Bảng đếm dùng tập bốn metric tham chiếu được yêu cầu gồm mel-SSIM, MR-STFT, LSD và FAD-CLAP. Tính phụ thuộc giữa các metric được nêu cùng tương quan thực tế. Ngưỡng FAD dùng max(0.01, 10% giá trị của phương án tham chiếu trong phép so sánh). Báo thêm kết quả với ngưỡng FAD của baseline SonicMaster để đối chiếu tính nhạy của phép so no-op. Quy tắc chọn tối đa hai cấu hình tiếp tục dùng hàm và ngưỡng đã khóa của v5.

## Importance

Tái dùng thiết kế fANOVA/PED-ANOVA, random forest, bootstrap trial, CV và sensitivity baseline trong PREREG_v5. Báo min, max, biên độ và tỷ số biên độ/ngưỡng thực tiễn. Biên độ nhỏ hơn ngưỡng được ghi “không có ý nghĩa” theo quy tắc v7b. Báo factor đứng đầu của hai phương pháp, mức trùng top-1 và Spearman giữa hai vector importance, cùng CI thứ hạng. Phần G2 cần được diễn giải tại F2. Factor segment_seconds gộp thay đổi độ dài với zero-padding lên 30 giây và hard-concat, nên kết quả áp dụng cho toàn quy trình segment đó.

## Blend và oracle trên validation

Grid alpha gồm 0, 0.25, 0.5, 0.75, 1, 1.25. Công thức float32 là input + alpha * (baseline - input), giữ sample ngoài [-1,1] và báo tỷ lệ. Dùng baseline B1 đã kiểm. Tính cả sáu metric bằng recipe và checkpoint metric đã khóa. Alpha 0 có thể tái dùng receipt copy-input khi waveform trùng chính xác. Alpha 1 vẫn được kiểm theo waveform công thức do phép toán float32 có thể khác bit so với baseline.

Tính oracle chọn alpha tốt nhất riêng cho mỗi nguồn đối với từng metric theo nguồn, hòa chọn alpha nhỏ hơn. Đây là cận trên trên validation của grid đã khảo sát, có dùng target. Oracle chính để trình bày sáu metric dùng alpha tối đa mel-SSIM của từng nguồn, rồi tính lại FAD của tập embedding được chọn và trung bình các metric còn lại. Với FAD, báo thêm alpha chung đạt FAD nhỏ nhất trong grid. FAD là metric của tập nên phương án alpha chung chỉ là kết quả tốt nhất trong sáu blend cố định, còn tối ưu FAD trên mọi tổ hợp alpha theo nguồn chưa được thực hiện.

Tại F2 sẽ đề xuất một alpha chung chọn trên validation theo mean mel-SSIM, hòa chọn alpha nhỏ hơn, để áp dụng cho held-out nếu nhóm phê duyệt. Quy tắc này sẽ được khóa trước khi xem target/metric held-out. Oracle theo từng nguồn validation và blend triển khai trên dữ liệu mới được báo với tên và phạm vi riêng.

## Nhóm dữ liệu và tương quan

So baseline với copy-input theo EQ/Dynamics, 12 thuộc tính đã có và ba mức suy giảm. Mức suy giảm lấy LSD(input,target), chia ba nhóm theo thứ tự tăng dần trên 64 nguồn validation, hòa theo source_id. Báo ranh giới, ID và số nguồn. Bootstrap trong từng nhóm, ghi giới hạn cỡ mẫu của CI và FAD.

Ma trận theo nguồn dùng năm metric có giá trị theo nguồn, đổi hướng để giá trị cao đều biểu thị tốt hơn. Báo riêng mức metric baseline, mức copy-input và delta baseline trừ copy-input có hướng. FAD được đặt N/A trong hàng/cột thứ sáu vì công thức gốc dùng mean/covariance của cả tập. Liệt kê các cặp có Spearman âm và số nguồn có hai delta trái dấu. Các giá trị N/A được giữ trong báo cáo, tránh gán tên FAD cho một khoảng cách embedding từng nguồn.

## Bằng chứng và dừng checkpoint

Ghi hash đầu vào, mã, package, receipt theo nguồn và registry bổ sung append-only. Thu hồi và hạch toán mọi phiên GPU trước khi chốt F1. Diễn giải sai khác mel-SSIM a5 phải nêu sai số tuyệt đối ở mỗi môi trường, kết quả replay cùng host và phần nguyên nhân số học còn chưa xác định. F1 hoàn tất rồi dừng chờ “F1: OK”.
