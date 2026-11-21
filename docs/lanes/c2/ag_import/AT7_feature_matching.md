# Loss khớp đặc trưng khi thích nghi decoder

Phần dùng cho C2 trong thẻ AT7 trả lời AGQ-C2-003, bản đính chính ngày 20/11/2026, là cách lấy đặc trưng của discriminator từ hai waveform cùng đoạn nhạc.

**HiFi-GAN.** Kong và cộng sự định nghĩa feature matching tại mục 2.4, phương trình (4). Mỗi discriminator nhận waveform thật và waveform do generator sinh. Mã tác giả cộng trung bình độ lệch tuyệt đối của từng cặp feature map tương ứng rồi nhân tổng với 2. HiFi-GAN dùng discriminator đa chu kỳ và đa tỷ lệ thời gian. Bước cập nhật discriminator dùng least squares và tách waveform sinh khỏi đồ thị gradient. Bước cập nhật generator dùng đặc trưng của cả hai họ discriminator cùng với loss đối kháng và loss mel. [Bài báo HiFi-GAN](https://arxiv.org/pdf/2010.05646) · [Hàm feature_loss](https://github.com/jik876/hifi-gan/blob/4769534d45265d52a904b850da5a622601885777/models.py#L251-L257) · [Hai bước tối ưu](https://github.com/jik876/hifi-gan/blob/4769534d45265d52a904b850da5a622601885777/train.py#L125-L156)

**Phạm vi của hai tiền lệ codec.** AudioGAR giữ cố định encoder và mô hình sinh latent trong khi huấn luyện decoder. Mục 3.3 mô tả loss tùy theo codec gốc. Trường hợp kiểu EnCodec kết hợp tái tạo trong miền thời gian và tần số, loss đối kháng và khớp đặc trưng. Kết quả giảm 20,5% FAD trong thẻ AT7-03 thuộc thí nghiệm TangoMusic trên MusicCaps ở Bảng 3. Stable Audio Open dùng thành phần đối kháng với feature matching từ năm discriminator tích chập khi huấn luyện autoencoder. [AudioGAR, mục 3.3 và Bảng 3](https://arxiv.org/html/2610.05691v1) · [Stable Audio Open, mục 4.1](https://arxiv.org/html/2407.14358v2)

**Tham chiếu cho AT7-05.** Bài *The Perception-Distortion Tradeoff* của Blau và Michaeli được xuất bản tại CVPR 2018, trang 6228–6237. C2 dùng bài này làm cơ sở cho việc so fidelity tại cùng chất lượng cảm nhận. [Bản của CVPR](https://openaccess.thecvf.com/content_cvpr_2018/html/Blau_The_Perception-Distortion_Tradeoff_CVPR_2018_paper.html)

C2 đã smoke phương án fit critic trên cặp C/S của TRAIN rồi khóa critic khi tối ưu adapter. Ba cấu hình vòng hai dùng loss tái tạo E3. [Phép thử, kết quả và quyết định](../learn/perceptual_loss_v34.md)
