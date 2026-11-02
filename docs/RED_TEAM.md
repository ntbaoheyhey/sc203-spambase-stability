# Tự phản biện nghiên cứu MSR

Không mục nào dưới đây được xem là đã giải quyết chỉ vì có unit test.

| Mã | Cách kết quả có thể sai hoặc gây hiểu lầm | Đã kiểm tra và kết quả | Còn thiếu |
|---|---|---|---|
| R01 | Xem hash file là ID bài hát | Actual manifest bị validate_song_split từ chối | Mapping bài từ nguồn xác thực |
| R02 | Đếm 12 biến thể validation như 12 bài độc lập | Chỉ 4 proxy group, bootstrap theo group | Số bài thực chưa biết |
| R03 | Gọi kết quả test đã xem là xác nhận đăng ký trước | PREREGISTRATION công khai điểm cũ và mốc commit 08a689b | Test mới chưa chạy |
| R04 | Giấu outlier kéo trung bình âm | Giữ 215_DT0, biểu đồ từng clip và failures.csv | Cơ chế nhân quả chưa xác định |
| R05 | Đổi gain để tăng chất lượng giả | Test SI-SDR bất biến gain, SNR nhạy gain | Đánh giá cảm nhận/loudness |
| R06 | Căn chỉnh theo target gây tối ưu test | Test giới hạn đuôi 10 ms, không dịch mẫu | Codec vẫn có độ trễ nội tại |
| R07 | Bootstrap proxy cho CI quá tự tin | Mọi hàng statistics.csv gắn nhãn proxy và hồi cứu | CI bài hát và power chưa có |
| R08 | Nhiều kiểm định gây p nhỏ giả | Holm toàn family 28 contrast mỗi seed | Family xác nhận chưa đánh giá |
| R09 | Ba seed bootstrap bị gọi là ba lần chạy mô hình | Ghi rõ chỉ là ngẫu nhiên Monte Carlo của phân tích | Không có ba seed inference |
| R10 | Khác dữ liệu học bị diễn giải thành kiến trúc tốt hơn | U-Former chỉ là phân tích phụ, X-LANCE học RawStems | Danh sách pretrained songs chưa biết |
| R11 | Đủ tám WAV bị gọi là đủ tám nguồn tốt | Audit RMS/peak/SR/length/correlation; keyboards FAIL | Target của 7 nguồn khác thiếu |
| R12 | Stem im lặng bị sửa gain để giấu lỗi | RMS keyboards −102,3094 dBFS; giữ WAV, replay PCM giống | Không biết vắng nguồn hay bỏ sót |
| R13 | Peak >1 bị clip lúc xuất hoặc nghe | WAV float giữ drums peak 1,0269; không normalize | Playback có thể clip ở thiết bị |
| R14 | Mocks trong tests bị xem là inference thật | Test pipeline dùng FakeStore ghi rõ; coverage 89% gồm mọi src | Model loading/GPU chưa kiểm đầy đủ |
| R15 | RTF cộng các nhánh thành wall time | runtime_original.csv nêu stage timing có chia sẻ | Không có wall-clock tổng của pilot cũ |
| R16 | Reproduce CSV bị gọi là từ đầu từ waveform | make reproduce chỉ bảng/hình từ điểm và phổ đã lưu | A2 end-to-end FAIL |
| R17 | Dùng SNR vocals-vs-mixture làm SNR nhiễu | PREREGISTRATION từ chối suy diễn đó | Metadata SNR/RT60 riêng chưa có |
| R18 | Gate chọn bằng test hoặc oracle target | Không fit gate trên pilot test; confirmatory chưa mở | Gate chưa chọn/chạy đúng một lần |
| R19 | 2×2 bị gọi là ablation ba trục | Báo rõ pilot chỉ hai trục; thứ tự đảo mới là kế hoạch | Nhánh đảo chưa chạy |
| R20 | Báo cáo Word lạc số so với CSV | Claim map, dựng từ Markdown, so bảng số, render mọi trang | Người nhóm vẫn phải đọc hiểu trước nộp |
