# Phần dùng được từ thẻ AT4

Ba công trình trong thẻ AT4 của Antigravity giúp xác định hai đối chứng của C2. Phần dưới giữ các kết luận đã đối chiếu với tài liệu tác giả.

- AT4-01. FlashSR dùng thông tin waveform LR tại SR Vocoder. Bảng I có đối chứng HiFi-GAN với và không có hậu xử lý LFR. [FlashSR, mục II-B và bảng I](https://arxiv.org/html/2501.10807v1)
- AT4-03. AudioGAR so decoder gốc với decoder thích nghi từ latent encoder hoặc latent AudioGAR. Đây là cơ sở để giữ ẑ giống nhau khi kiểm tra thông tin của X. [AudioGAR, mục 4.3 và bảng về loại latent](https://arxiv.org/html/2610.05691v1)
- AT4-05. StableSR cho điều chỉnh mức trộn đặc trưng bằng hệ số lúc suy luận. C2 sẽ kiểm so sánh với blend X/S tại PQ khớp trên chính DEV_FIT32. [StableSR, mục 3.2](https://arxiv.org/html/2305.07015v2)
