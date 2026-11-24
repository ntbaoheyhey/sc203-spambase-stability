# Thẻ AT2 dùng cho H-C2

AT2-03 nêu rằng Mel-Band RoFormer ánh xạ các bin tần số thành những dải Mel chồng lấn. Bài gốc báo kết quả MUSDB18HQ cho vocal, drums và other. C2 đã mở cả ba nguồn về HTDemucs, SCNet và Mel-Band RoFormer trong lô AT2. Ước lượng tốc độ và độ bền với clipping trong bảng của A còn cần nguồn đo. [Mel-Band RoFormer](https://arxiv.org/abs/2310.01809) · [HTDemucs](https://arxiv.org/abs/2211.08553) · [SCNet](https://arxiv.org/abs/2401.13276)

Để smoke, C2 dùng đúng trọng số HTDemucs trong D3 của C4, SHA256 bắt đầu bằng 8726e21a. Đầu vào là X nguyên clip. Thời gian tách riêng sẽ lấy từ worker cùng thiết bị và số lần gọi.
