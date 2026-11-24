# Tự rà soát bản thảo v15, bản 2

## Verified — phạm vi của lần rà soát

Đây là ba góc nhìn do cùng một người thực hiện công việc tổng hợp, không phải phản biện bên ngoài hoặc ba đánh giá độc lập. Đối tượng là [bản thảo nội bộ v2](../../paper/v15/draft-v2/manuscript_vi.md), đã kiểm số liệu và xem đủ các trang trong [receipt QA](../../paper/v15/draft-v2/review.json). Không có thí nghiệm, dữ liệu người nghe, lựa chọn cấu hình hoặc thay đổi threshold mới trong lần rà soát này.

## Góc nhìn thống kê và độc lập dữ liệu

| Vấn đề | Cách bản thảo đang xử lý | Phần còn thiếu |
|---|---|---|
| Các vòng thăm dò dùng lại validation | Tiêu đề, tóm tắt và thiết kế ghi rõ cùng 64 nguồn; bootstrap không được trình bày là loại bỏ selection bias | Bằng chứng xác nhận ngoài mẫu vẫn chưa có |
| CI bootstrap FAD không nhất thiết bao quanh ước lượng gốc | Phần FAD nêu giới hạn mẫu nhỏ và không tuyên bố coverage quần thể đã được hiệu chỉnh | Nghiên cứu bias ở vòng sau phải đăng ký trước; không thay CI hiện tại |
| Điểm trung bình, số lần thắng và cải thiện thực tiễn dễ bị đánh đồng | Bảng ghi chiều metric; văn bản tách raw frontier, dấu floating point và gate Pareto | Không dùng tỷ lệ thắng của DSP trên mel/SI để tuyên bố lợi ích |
| Quyền chấm baseline trên test có thể bị hiểu thành quyền chọn mô hình | Bản 2 giới hạn ngoại lệ vào Copy/SonicMaster cố định, giữ train+validation cho P1 | Phương pháp mới vẫn cần freeze thật trước test83 |

[Gui và cộng sự](https://arxiv.org/html/2311.01616v2), mục Addressing sample size bias đã được mở lại từ bản toàn văn lưu cục bộ, cho thấy bias phụ thuộc cỡ mẫu và hệ thống. Kết quả đó giải thích vì sao cần hạn chế cách diễn giải; nó không cho phép đổi công thức, tolerance hoặc resampling đã khóa trong phiên này.

## Góc nhìn phương pháp âm thanh và diễn giải

| Vấn đề | Cách bản thảo đang xử lý | Phần còn thiếu |
|---|---|---|
| Identity không phải ý tưởng mới | Phần đóng góp dẫn tiền lệ Cadenza và xác định đây là kiểm toán trường hợp | Giá trị phải đến từ bằng chứng cụ thể, không từ tuyên bố phát hiện baseline identity |
| Apollo được áp dụng ngoài loại suy giảm huấn luyện | Thiết kế và kết quả gọi rõ chuyển miền codec sang EQ/dynamics | Không thể suy chất lượng của Apollo trong tác vụ gốc từ bảng này |
| Kiểm implementation có thể bị nhầm thành kiểm validity | P13v2 chỉ được gọi là nhất quán số học trong dung sai; P13 cũ vẫn FAIL | Chưa có bằng chứng tương quan với người nghe trên SC203 |
| Oracle dùng target có thể bị trình bày như phương pháp | Phần oracle ghi target-dependent, không triển khai được và không thay P1-full | M3 chỉ được đi tiếp khi gate hợp lệ; oracle thuận một trục chưa đủ |
| Khác thiết bị có thể bị che khuất khi kết hợp kết quả | Bản 2 tách Kaggle R2 và MPS R2-alt; không suy từ 8/8 sang tương đương toàn cohort | Chưa có verdict toàn cohort hoặc kết quả Kaggle R2 mới |

[Nghiên cứu encoder bias](https://arxiv.org/html/2602.23958), mục Implications and Limitations/Conclusion, và [Music Source Separation Bake-Off](https://arxiv.org/html/2507.06917), mục Fréchet Audio Distance, đã được mở lại. Chúng hỗ trợ yêu cầu báo rõ encoder và domain, không chứng minh metric của SC203 sai. [Cadenza](https://pmc.ncbi.nlm.nih.gov/articles/PMC12858752/) có điều kiện giữ nguyên đầu vào trong một tác vụ và quần thể nghe khác; không dùng kết quả đó làm kết quả của dự án này.

## Góc nhìn nghiên cứu nghe và bàn giao

| Vấn đề | Cách bản thảo đang xử lý | Phần còn thiếu |
|---|---|---|
| Chưa có dữ liệu người nghe | Tóm tắt, tiêu đề cảnh báo và giới hạn đều nói rõ; synthetic chỉ kiểm công cụ | Pilot cần người phụ trách và người tham gia thật |
| Một số điều kiện nghe trùng hoặc gần trùng | FixedBlend alpha bằng không và DSP sau cân loudness được gọi là control | Không quảng bá số điều kiện thành số phương pháp âm thanh khác biệt |
| Cân loudness thay đổi câu hỏi đánh giá | Phần nghe tách waveform đã cân khỏi waveform dùng tính metric | Phân tích quan hệ metric-rating phải có protocol prospective phù hợp |
| Nguồn nghe mới với dự án chưa chắc mới với checkpoint | Giới hạn nêu khả năng mô hình đã thấy train chính thức | Không gọi bộ nghe là đánh giá chưa từng thấy dữ liệu khi chưa có bằng chứng |
| Người đọc có thể mở nhầm báo cáo thiếu quyền cũ | Đã có [chỉ mục phiên bản hiện hành](CURRENT_ARTIFACTS.md); bản cũ được giữ làm lịch sử | Khi R2/P1 hoàn tất phải tạo phiên bản mới và cập nhật chỉ mục |

Pilot nội bộ là bước cần trước khi khóa cỡ mẫu main theo protocol hiện hành. Nó có thể bắt đầu khi nhóm sẵn sàng, không cần đợi R2, nhưng không được tự giả lập phản hồi hoặc khóa N từ dữ liệu synthetic. Bộ nghe hiện tại không kiểm Apollo; mọi phiên bản bổ sung phải khóa điều kiện và family trước dữ liệu nghe tương ứng.

## Assumed và quyết định biên tập

Bản thảo đủ để đọc và phản biện nội bộ tại snapshot, chưa đủ để nộp như nghiên cứu xác nhận hiệu quả. Những phần đang thiếu không được sửa bằng câu chữ: R2 cần kết quả đã kiểm, M3 cần gate/freeze/test đúng thứ tự, và nghe cần người thật. Không đổi protocol hiện hành theo kết quả thăm dò. Lần rà soát này không sửa các FAIL lịch sử hoặc thay nghiệm thu cuối phiên.
