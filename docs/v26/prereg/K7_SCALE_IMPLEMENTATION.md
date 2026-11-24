# K7 — triển khai proxy scale trước dữ liệu

Hai nhánh chỉ mở riêng sau pilot gate SCALE_TO_64 đã thu đủ và kiểm hash. K7a giữ đúng variant chọn trên first8 so với L10; K7b giữ L_grid so với W_grid, không chọn lại variant. Ba block lấy các nguồn 16–31, 32–47 và 48–63 theo thứ tự cohort đã khóa. Mỗi nguồn dùng đúng ba variants trong long_proxy_rows, cùng prompt của variant đầu; không tuyển lại hoặc dùng V/test/panel192.

Staging proxy scale dùng chung cho hai nhánh nếu cả hai được mở. Gate thuận lợi đầu tiên cho phép tải 48 inputs của một block; mỗi nhánh inference vẫn phải kiểm gate riêng trước tạo package. Không tải hoặc chạy lại block staging đã COMPLETE. Worker giữ phase scale_proxy để không nhầm với scale 30 s của các K khác.

Inference dùng nguyên adapter/policy/engine của pilot, GPU identity trên cả hai workers trước arms. K7a chỉ chạy baseline và variant đã chọn; E10 tái dùng chunks L10 và tính đầy đủ runtime L10 cộng restitch/export. K7b giữ canonical initialization và fusion như addendum latent. Official anchors của pilot giữ làm mô tả; không chạy lại trên scale để chọn phương pháp. Mọi score vẫn dùng common support 3.966.960 samples và chín target windows đã khóa; hai artificial splices không đổi.

Gộp pilot16 và scale48 chỉ làm mô tả all64. Phân tích xác nhận chỉ dùng 56 nguồn ngoài first8, bootstrap ghép cặp theo source 10.000 draws, seed 20261117; raw quyết định, aligned sensitivity. Không chọn metric, window, overlap, carry hoặc solver từ confirmation. K7a và K7b là hai giả thuyết riêng; chưa có kết luận family-wise nếu chưa khóa và thực hiện hiệu chỉnh đa kiểm định. Gate CI95/whole NI của mỗi contrast giữ nguyên, mọi WIN phải ghi rõ chỉ trên proxy.

Đây là triển khai có điều kiện, chưa là kết quả hay lệnh mở scale. Fixture routing mới chỉ kiểm nguồn/variant/selection độc lập và từ chối gate thiếu/âm; chạy trên Kaggle. Mac chỉ biên tập, kiểm metadata/hash và AST. Factory cần fixture PASS trước stage/inference; cohort K7 và pilot vẫn phải qua prerequisite K1+ như cũ.
