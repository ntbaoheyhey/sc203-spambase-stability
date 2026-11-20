# DFT0 phải khớp cả latent lẫn ngân sách

Đối chứng không nhìn X chỉ có ý nghĩa khi C2 và C4 dùng cùng recipe trước khi có số. Đọc nguồn ngày 20/11/2026.

- [AudioGAR, mục 3.3 và 4](https://arxiv.org/html/2610.05691v1) thích nghi decoder với latent qua generator đóng băng; latent encoder và latent generator không có cùng phân phối. Giữ decoder-side objective nhưng đổi latent cũng là thay đổi quan trọng.
- [Implementation Audio-GAR](https://github.com/ml-maple-monk/Audio-GAR) tách cache latent, train decoder và evaluation; có các budget khác nhau cho AudioX và TangoMusic. Không lấy budget của hai mô hình khác nhau làm bằng chứng fairness cho SC203.
- [VoiceBridge v4](https://arxiv.org/html/2509.25275v4) có post-training chung LBM, decoder và discriminator. Đó không phải decoder-only control, cũng không tự động là baseline nhạc tương đương IAD.

Áp dụng: pin latent E2/E3, POOL_TRAIN/order/seed, crop/batch/accumulation, optimizer/steps/lr/schedule, loss/precision và checkpoint policy giống vòng IAD. `--no-x` phải loại đường X trực tiếp khi giữ latent/prompt cố định; latent do pipeline từ X tạo vẫn hợp lệ. Báo trainable parameters/FLOPs/GPU-giờ riêng. Nếu C2 chỉ làm adapter không nhận X, gọi đúng ablation đó; không gắn nhãn full decoder fine-tuning khi backbone vẫn đóng băng. C4-017 yêu cầu recipe và danh sách trainable trước run. Không tự lấy weights speech hoặc AudioGAR đưa vào music decoder không tương thích.
