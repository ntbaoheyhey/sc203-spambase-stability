# Probe D3 cần kiểm cả vocal và mix

Tách rồi sửa là hướng đáng kiểm gọn, nhưng separator có thể đưa leakage và reverb sai vào hai stem. Đọc nguồn ngày 20/11/2026.

- [MSR Challenge 2026](https://arxiv.org/html/2601.04343v1) ghi xlancelab dùng separation→dereverb→denoise, CUP ensemble và cp-jku separation+restoration. Nhiều tầng không đủ bảo đảm tốt. Multi-Mel-SNR trung bình theo stem khác rõ: bass 4.59 dB, vocal 1.17 dB, percussion 0.29 dB; đây là số của bài, không là phép đo SC203 và không có CI trong bảng đó.
- [HTDemucs paper](https://arxiv.org/abs/2211.08553) đánh giá source separation; thành tích MUSDB không chứng minh phục hồi dry vocal khi X có EQ/reverb. Phân bố lỗi và định nghĩa reference khác nhau.
- [Demucs README](https://github.com/facebookresearch/demucs) và [export implementation](https://github.com/facebookresearch/demucs/blob/main/demucs/audio.py) mô tả rescale riêng để tránh clipping. Không dùng kiểu export đó để cộng stem vì nó làm thay đổi tổng; runtime dùng bản 4.0.1/weights đã pin, không tự nâng main.

Suy luận áp dụng: dùng residual X-vX, có control vX+(X-vX)=X; SEP_SM_V phải trừ vS từ S. Xử lý hai stem độc lập có thể phá triệt tiêu leakage/pha và tăng peak, nên kiểm mix PQ với biên -0.05. Vocal metric dùng extractor chung là proxy, cần báo giới hạn cùng kết quả. Hai biến thể, một tuần, CI95 bootstrap theo nguồn và luật GO/KILL đã ghi ở BASELINE_PLAN_v33 trước run. Không triển khai full CUP hoặc thêm separator/model sau khi nhìn số.
