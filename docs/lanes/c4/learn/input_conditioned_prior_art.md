# FlashSR/BaME: prior art và giới hạn baseline

FlashSR và BaME phải được trích khi nói decoder dùng input; chưa có cơ sở gọi checkpoint nguyên bản là đối chứng công bằng cho 19 lỗi SC203. C4 tự kiểm ngày 20/11/2026 theo C1-040, không dùng kết quả DEV_FIT.

| Nguồn primary đã kiểm | Điều xác nhận | Áp dụng cho C4 |
|---|---|---|
| [FlashSR §II-B](https://arxiv.org/html/2501.10807v1#S2.SS2) | SR Vocoder nhận mel và waveform LR; encoder nhiều tầng đưa đặc trưng vào BigVGAN. Bài có đánh giá music. | Không nhận injection waveform vào decoder là mới. Đây là bài toán mở rộng băng tần. |
| [FlashSR implementation, pin 2292814a7ef74f61a5479c8d96e653d2f90f369d](https://github.com/jakeoneijk/FlashSR_Inference/blob/2292814a7ef74f61a5479c8d96e653d2f90f369d/FlashSR/SRVocoder.py) và [example](https://github.com/jakeoneijk/FlashSR_Inference/blob/2292814a7ef74f61a5479c8d96e653d2f90f369d/Example.py) | Cộng feature LR ngay sau upsampling, trước AMP. Example dùng 48 kHz, 245760 sample; kênh được đưa vào chiều batch. | Không cắm trực tiếp vào latent Oobleck. Nếu xét P2 phải khóa resampling, chunk/context và xử lý stereo; chưa xác minh phát hành weights/license của toàn pipeline. |
| [BaME §III-D](https://arxiv.org/html/2611.22628v1#S3.SS4) | Dùng degraded phase trong vocoder. QDV sinh hai candidate zero/degraded phase rồi chọn bằng evaluator không cần clean. | Prior art trực tiếp về mức tin cậy của input. Không tự đưa lựa chọn theo PQ từng clip vào 11 blend alpha toàn tập. |
| [BAME repository, pin dda1207b96d281abd1b9a90eec8e3535cec21914](https://github.com/Andong-Li-speech/BAME/tree/dda1207b96d281abd1b9a90eec8e3535cec21914) | Git tree chỉ có README.md và LICENSE tại lần kiểm. | Chưa có implementation/weights ở snapshot này để kiểm baseline; không kết luận tác giả không thể có artifact nơi khác. |

Suy luận cho thiết kế: D1 phải chứng minh lợi ích của adapter trong restorer nhạc đóng băng, đường fidelity–quality và lỗi bị chép lại; khác domain hoặc tên backbone tự nó chưa đủ novelty. BaME là speech/Mel, FlashSR là BWE; chuyển sang 44,1 kHz stereo nhiều lỗi cần một hợp đồng đánh giá và ngân sách riêng trước số. Ưu tiên B.2/B.3 hiện tại vẫn là BLEND/M1/DFT0; P2 chỉ mở khi C1 chốt. Không tải weights, chạy audio hay nghe demo trong lần nghiên cứu này.

Git trees, file hashes và thời điểm đọc nằm ở `outputs/lanes/c4/provenance/g0_baseline_applicability_v33.json`. Đây là bằng chứng applicability/source, không là score, benchmark reproduction hoặc tuyên bố hơn các bài trên.
