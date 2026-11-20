# Đặc trưng vocal từ X

C2 chọn HTDemucs cho smoke H-C2 vì C4 đã chạy cùng trọng số trên clip DEV_FIT 44,1 kHz trong D3 và có recipe chuẩn hóa, căn chiều dài và cache offline. Thời gian 633,6 giây mà C4 báo là toàn worker D3 cho bảy cặp, bao gồm cả SonicMaster. Tốc độ riêng của bước tách sẽ được đo trong smoke. [Worker D3 và ghi chú của C4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/ddc0f72a61a2cb8a05534eb97afb392c5a61f7da/docs/lanes/c4/D3_PROBE_NOTE.md)

HTDemucs phối hợp biểu diễn waveform và phổ. SCNet dùng sparse compression. Mel-Band RoFormer dùng các dải Mel chồng lấn. Kết quả MUSDB của tác giả mô tả khả năng tách trên benchmark đó. Ba nguồn sơ cấp của thẻ AT2 đã được mở. C2 đã yêu cầu A sửa version của HTDemucs và dẫn nguồn riêng cho các ước lượng thời gian. [HTDemucs](https://arxiv.org/abs/2211.08553) · [SCNet](https://arxiv.org/abs/2401.13276) · [Mel-Band RoFormer](https://arxiv.org/abs/2310.01809)

Tách vocal từ cả clip X trước khi lấy crop. Encoder Oobleck đóng băng đưa đặc trưng vocal vào một nhánh residual riêng ở năm tầng. Ablation cùng số tham số thay vocal bằng tensor bằng 0 có cùng kích thước. Nhánh đánh giá dùng cả ba separator theo endpoint của C3, vì HTDemucs cũng cung cấp điều kiện cho phương pháp. Việc lựa chọn thiết kế chỉ dùng DEV_FIT. [Mã inference Demucs](https://github.com/facebookresearch/demucs/blob/main/demucs/apply.py)
