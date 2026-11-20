# Cổng theo loại lỗi

C2 sẽ thử một hệ số trên mỗi tầng decoder, dự đoán từ 19 nhãn loại lỗi SonicMaster. Nhãn điều kiện có sẵn ở thí nghiệm này. Khi chỉ có văn bản tự do, việc suy nhãn là một bài toán riêng cần đánh giá.

SonicMaster dùng prompt để chỉ định phục hồi và ghi metadata cho các phép gây lỗi. Mỗi biến thể có thể mang nhiều lỗi, nên input của cổng là vector multi-hot. Cả 19 nhãn đều có thể tác động vào cổng. FOCUS của C1 chỉ dùng để phân tích kết quả. [SonicMaster](https://arxiv.org/html/2508.03448v1) · [Mã tạo biến thể](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/degrade_final.py)

FiLM sinh hệ số điều biến từ điều kiện. Ở đây mỗi tầng chỉ cần một hệ số nhân residual. C2 dùng một lớp tuyến tính và sigmoid để hệ số thuộc [0,1]. Ablation dùng vector toàn 0 cho cùng cổng, vẫn học được một bias riêng mỗi tầng. Hai arm dùng cùng kiến trúc, seed và lịch. [FiLM](https://arxiv.org/abs/1709.07871) · [Mã của tác giả](https://github.com/ethanjperez/film)

Hệ số w bên ngoài áp dụng cho toàn bộ phần hiệu chỉnh. Khi w bằng 0, decoder gọi trực tiếp nhánh gốc. Smoke cần kiểm gradient của cổng sau khi projection residual đã nhận một cập nhật, vì projection khởi tạo bằng 0.
