# Cổng theo loại lỗi

C2 sẽ thử một hệ số trên mỗi tầng decoder, dự đoán từ 19 nhãn loại lỗi SonicMaster. Nhãn điều kiện có sẵn ở thí nghiệm này. Khi chỉ có văn bản tự do, việc suy nhãn là một bài toán riêng cần đánh giá.

SonicMaster dùng prompt để chỉ định phục hồi và ghi metadata cho các phép gây lỗi. Mỗi biến thể có thể mang nhiều lỗi, nên input của cổng là vector multi-hot. Cả 19 nhãn đều có thể tác động vào cổng. FOCUS của C1 chỉ dùng để phân tích kết quả. [SonicMaster](https://arxiv.org/html/2508.03448v1) · [Mã tạo biến thể](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/degrade_final.py)

FiLM sinh hệ số điều biến từ điều kiện. Ở đây mỗi tầng chỉ cần một hệ số nhân residual. C2 dùng một lớp tuyến tính và sigmoid để hệ số thuộc [0,1]. Ablation dùng vector toàn 0 cho cùng cổng, vẫn học được một bias riêng mỗi tầng. Hai arm dùng cùng kiến trúc, seed và lịch. [FiLM](https://arxiv.org/abs/1709.07871) · [Mã của tác giả](https://github.com/ethanjperez/film)

Hệ số w bên ngoài áp dụng cho toàn bộ phần hiệu chỉnh. Khi w bằng 0, decoder gọi trực tiếp nhánh gốc. Smoke cần kiểm gradient của cổng sau khi projection residual đã nhận một cập nhật, vì projection khởi tạo bằng 0.

Trên 147 nguồn TRAIN của E3, mỗi nguồn có một biến thể. Có 95 biến thể một lỗi, 36 biến thể hai lỗi và 16 biến thể ba lỗi. Cả 19 nhãn đều xuất hiện, ma trận đa nhãn kể cả cột bias có hạng 20. Mức phủ từng nhãn khác nhau. Với dark, xband, comp và volume, số nguồn TRAIN mang nhãn lần lượt là 7, 14, 20 và 8. Nếu lấy riêng biến thể đơn lỗi đủ tiêu chí FOCUS, các số tương ứng là 4, 8, 7 và 3. [Các ID của release TRAIN](../../../../outputs/lanes/c2/c3_train_prefix147_v33.json)

Trong 224 biến thể DEV_FIT32, 136 có tổ hợp nhãn từng xuất hiện trong TRAIN. Tách theo số lỗi, các số là 118/128, 16/64 và 2/32. Hai nhãn airy và boom chỉ xuất hiện cùng lỗi khác trong TRAIN nhưng có lần lượt sáu và bốn biến thể đơn lỗi trong DEV_FIT32. Cổng tuyến tính dùng chung hệ số theo nhãn nên có thể áp dụng cho các tổ hợp mới. Nếu được chọn cho vòng 2, chênh lệch giữa bản có nhãn và ablation sẽ được diễn giải trong điều kiện phân bố này. Các số trên là số đếm toàn bộ hai cohort. [Nhãn của 224 cặp DEV_FIT](../../../../outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json)
