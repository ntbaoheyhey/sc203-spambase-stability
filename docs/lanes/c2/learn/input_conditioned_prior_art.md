# Định vị sau G0

Kết luận: conditioning input và đưa đặc trưng nhiều tầng vào audio decoder đã có tiền lệ. C2 tiếp tục kiểm giả thuyết thực nghiệm D1, không nhận các cơ chế này là mới.

Nguồn đã đọc trực tiếp ngày 20/11/2026: [FlashSR §II-B](https://arxiv.org/html/2501.10807v1), [SRVocoder.py tại 2292814a7e](https://github.com/jakeoneijk/FlashSR_Inference/blob/2292814a7ef74f61a5479c8d96e653d2f90f369d/FlashSR/SRVocoder.py), [BaME §III-D](https://arxiv.org/html/2611.22628v1). Source FlashSR/hash được giữ trong outputs/lanes/c2/literature/v33/flashsr_source.json.

FlashSR nhận mel và waveform LR; implementation cộng audio_emb_list ngay sau upsampling, trước AMP. Vì có đánh giá nhạc, không thể claim decoder nhìn input lần đầu cho nhạc. C2 khác ở adapter nhỏ trên SonicMaster/Oobleck đóng băng, nhiều loại lỗi và kiểm frontier tại PQ khớp; đây là phạm vi cần chứng minh, chưa là kết quả. Không tự mở baseline FlashSR với backbone/rate khác.

BaME dùng pha của quan sát bị lỗi để khởi tạo vocoder và chọn giữa pha đó với pha zero theo chất lượng dự đoán. Điều này củng cố rủi ro đưa reverb hoặc lỗi khác của X trở lại output. Áp dụng bằng cách báo metric riêng loại lỗi từ C3 và giới hạn claim; chưa mở prompt/reliability gate của P2. G0 của C1 là DIFFERENTIATE, G1 chưa mở. Chuyển ý tưởng ảnh sang audio hoặc thêm hệ số w riêng lẻ chưa đủ đóng góp.
