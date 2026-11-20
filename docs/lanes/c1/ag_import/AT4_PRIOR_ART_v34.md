Sau G0, C1 kiểm được thêm hai tài liệu về mở rộng băng thông, trong khi câu hỏi thực nghiệm của D1 vẫn là fidelity tại cùng PQ. Đây là phần đã đối chiếu của thẻ AT4.

- FlashSR đưa đặc trưng waveform độ phân giải thấp vào vocoder. DisCoder sử dụng đường nối từ encoder khi giải mã nhạc. AudioGAR dùng latent trung gian được sinh từ mô hình đóng băng để thích nghi decoder. Mỗi cơ chế có thể giải thích một phần lợi ích của IAD nếu thí nghiệm thiếu đối chứng. [FlashSR](https://arxiv.org/html/2501.10807v1) · [DisCoder](https://arxiv.org/html/2502.12759v1) · [AudioGAR](https://arxiv.org/html/2610.05691v1)
- BaME báo chất lượng suy giảm khi dùng pha có reverb trong một số điều kiện speech. StableSR cho phép quét độ mạnh CFW ở decoder ảnh. Trong toàn văn StableSR v2 C1 chưa xác định được bảng “pixel blending ở quality khớp” mà A nêu. C1 đã gửi yêu cầu sửa một lần. [BaME](https://arxiv.org/html/2611.22628v1) · [StableSR §3.2](https://arxiv.org/html/2305.07015v2)
- UniverSR hồi phục dạng sóng qua iSTFT sau flow matching. Koops và cộng sự khảo sát hiệu vector tâm trên latent codec cho music bandwidth extension. C1 kiểm hai abstract, chưa đối chiếu đầy đủ các ablation. Hai bài đã xuất hiện trước ngày khóa G0 và mới được thêm vào danh sách đọc của C1. Chúng chưa cung cấp căn cứ để tuyên bố “đầu tiên”. [UniverSR](https://arxiv.org/abs/2510.00771) · [Geometry of Music Bandwidth Extension](https://arxiv.org/abs/2608.03721)

A đã sửa AGQ-C1-004 và rút nhận định StableSR có đối chứng pixel blending ở PQ khớp. Thuật ngữ trong bản gốc là controllable feature wrapping. Không có cơ sở chốt một tuyên bố vắng mặt trên toàn bộ văn liệu. [Toàn văn StableSR](https://arxiv.org/html/2305.07015v2)

### Thẻ của A đã dùng

- **AT4-01**. FlashSR sử dụng LR Encoder 1D đưa waveform phân giải thấp vào BigVGAN, và Table I đối chứng trực tiếp HiFi-GAN (GT-Mel), HiFi-GAN, LFR (GT-Mel) và SR Vocoder (GT-Mel). [Nguồn của thẻ](https://arxiv.org/html/2501.10807v1)
- **AT4-03**. AudioGAR giải quyết hiện tượng lệch phân phối giữa huấn luyện và sinh của codec decoder bằng cách tinh chỉnh decoder trên các biểu diễn latent trung gian chứ không đưa tín hiệu đầu vào vào decoder. [Nguồn của thẻ](https://arxiv.org/html/2610.05691v1)
