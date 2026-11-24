Trên ba công trình C1 đã đọc để kiểm thẻ AGQ-C1-007, bằng chứng gần nhất giải thích vì sao việc đưa đặc trưng đầu vào sang bộ giải mã có thể tăng fidelity hoặc mang theo lỗi của đầu vào.

| Công trình và phép thử đã đối chiếu | Hàm ý cho thí nghiệm SC203 |
|---|---|
| FlashSR đưa waveform băng hẹp qua LR Encoder vào bộ sinh BigVGAN. Bảng I so các vocoder và các hệ mở rộng băng thông, với LSD/STFT-D. [Phương pháp II-B và Bảng I](https://arxiv.org/html/2501.10807v1) | Giữ đối chứng blend X/S ở cùng PQ để đo phần vượt qua việc chép tín hiệu băng hẹp. Số của FlashSR thuộc nhiệm vụ mở rộng băng thông. |
| DisCoder cho đặc trưng mel đi tắt vào decoder DAC. Tác giả mô tả một cải thiện nhỏ khi thêm kết nối. [Kiến trúc III-A](https://arxiv.org/html/2502.12759v1) | So H-C1 với bộ giải mã cùng kiến trúc khi bỏ hoặc tráo điều kiện đầu vào, đồng thời báo mức PQ có thể ghép. |
| BaME thay nguồn pha của vocoder trên tiếng nói. Pha có âm vang làm giảm điểm chất lượng phi xâm lấn so với khởi tạo pha bằng 0. [Thí nghiệm pha tại Hình 4](https://arxiv.org/html/2611.22628v1) | Theo dõi chỉ số riêng từng lỗi ở cùng PQ. So với bản bỏ stem trong khi giữ nhãn giúp xác định phần thay đổi gắn với nhánh giọng. |

Cả ba phép thử trên khác phép so giữa H-C1 và đường blend 16 mức ở PQ bản phối khớp trên bốn lỗi FOCUS. Hiệu so với blend, đối chứng bỏ stem và độ phủ giao PQ là bằng chứng phân biệt trong bài SC203. Tuyên bố về tính mới giới hạn ở câu hỏi thực nghiệm này. [Bản đồ công trình gần](../../../v33/G0_NOVELTY.md) · [Thiết kế hai câu hỏi trên SonicMaster](../../../v35/SONIC_VAL_DESIGN.md)
