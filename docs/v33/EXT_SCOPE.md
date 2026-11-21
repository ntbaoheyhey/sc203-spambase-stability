# Phạm vi đánh giá EXT

Đã chuẩn bị 40 đoạn MedleyDB cho đánh giá hệ đã khóa. Mỗi đoạn có bản phối sạch và stem giọng gốc. Hiện EXT có 0 lượt tạo lỗi, 0 lượt suy luận và 0 lượt chấm. [Tổng hợp đầu vào của C3](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-medley40-inputs-r1/result.json)

## Danh mục 40 đoạn đã chuẩn bị

Trong 100 bài đã chọn, sáu bài quá ngắn để cắt đủ 30 giây. Trong 94 bài đủ thời lượng, sổ quyền theo bài của dự án ghi điều khoản nghiên cứu phi thương mại cho 40 bài MedleyDB. 54 bài DSD còn cần xác nhận riêng. Mỗi hàng trong danh mục mới ghép một `source_id` với hai đường dẫn private trên Kaggle, khung bắt đầu/kết thúc của đoạn cắt đã khóa và nguồn điều khoản. Cả 40 cặp bản phối–stem cung cấp tổng cộng 1.200 giây nhạc đầu vào. Hai tệp của một bài cùng thuộc một đơn vị phân tích. [Danh sách 40 đoạn và stem gốc](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-medley40-inputs-r1/ext_sources.csv) · [Sổ quyền theo bài](../../outputs/lanes/c3/ext_v34/license_retained.csv)

Riêng trong 40 bài này, *Hop Along – Sister Cities* có đính chính của SigSep về nhạc cụ lọt vào stem giọng. Giữ ghi chú bên cạnh kết quả theo bài khi diễn giải khoảng cách đến stem gốc. Ghi chú tương tự cho *Chris Durban – Celebrate* thuộc phần DSD đang chờ điều khoản. [Hồ sơ C3](../lanes/c3/EXT_v34.md)

## Thành phần theo tên nghệ sĩ ghi công

40 bài có 30 tên ghi công. Bốn tên lặp lại chiếm 14/40 bài (35%). Riêng Music Delta đóng góp 7/40 bài. Các tên dưới đây dùng đúng nhãn trong danh mục.

| Tên nghệ sĩ ghi công | Số bài | Tỷ trọng khi cân đều 40 bài |
|---|---:|---:|
| Music Delta | 7 | 17,5% |
| Clara Berry And Wooldog | 3 | 7,5% |
| Alexander Ross | 2 | 5% |
| Meaxic | 2 | 5% |
| 26 tên có một bài mỗi tên | 26 | 65% |

C1 ghi trước cách đối chiếu trung bình cân đều bài với trung bình cân đều tên ghi công cho các hiệu scalar có điểm ghép theo bài. Khi đủ cả panel, trọng số tổng của bốn tên lặp lại ở phép đối chiếu thứ hai là 4/30 (13,33%). [Kế hoạch thống kê EXT](STATS_PLAN.md#độ-nhạy-của-các-hiệu-ext-theo-tên-nghệ-sĩ-ghi-công) · [Danh sách 40 đoạn và stem gốc](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-medley40-inputs-r1/ext_sources.csv)

## Đối chiếu metadata với TRAIN

C3 đối chiếu 94 bài EXT với 23.500 tên nguồn TRAIN. Có 85 bài có tên khác sau chuẩn hóa. Chín bài còn lại có 11 cặp trùng tên. C3-v34-082 đã xác định nghệ sĩ cho cả 11/11 cặp. Tên nghệ sĩ khác nhau trong từng cặp. Ứng viên TRAIN 1333793 là On The Line của Slingshot Miracle (Jamendo artist ID 428682), dài 311 giây theo Openverse và bảy bản ghi biến thể TRAIN. Bản EXT của James May dài 256,27 giây. Riêng danh mục 40 bài MedleyDB có bốn bài trùng tên với năm ứng viên TRAIN. Tên nghệ sĩ ghi công khác nhau ở cả năm cặp. Đây là kết quả đối chiếu metadata. Danh tính bản thu và mức phơi nhiễm của mô hình tiền huấn luyện còn mở. [Kết quả theo bài EXT](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-train-overlap-r2/overlap.csv) · [Nghệ sĩ theo 11 cặp ứng viên](../../outputs/lanes/c3/ext_v34/candidate_artists_v34.csv)

## Phạm vi các hiệu ứng âm học

Căn cứ cho giới hạn về RIR là [hồ sơ asset C3](../lanes/c3/EXT_ASSET_BLOCKERS_v33.md) và [hồ sơ nguồn dữ liệu](../lanes/c3/EXT_LICENSE_v33.md), đã tích hợp từ pin `321b22762c64b2f500a24f77c6920c474d96e889` tại `a85f45b39522bed302c8c6465599e511b068c558`. C3 đã thử trang hiện hành, tìm kiếm được lập chỉ mục và bản lưu trữ. Tám Read Me chính thức xác nhận khác biệt channel/rate nhưng không cung cấp bằng chứng license cần thiết hoặc phép tiền xử lý của SonicMaster.

C3 tiếp tục kiểm danh tính, eligibility, provenance và staging sạch theo quy tắc đã ghi trước. Bộ 20 microphone IR POLIPHONE đã có metadata nguồn và điều khoản riêng; checksum từng member đã kiểm trên Kaggle, nhưng chưa chứng minh byte tương đương asset tác giả hoặc kiểm checksum toàn archive. Không gộp hai mức chứng cứ này.

Các phép tạo lỗi phụ thuộc 12 RIR chưa đủ bằng chứng vẫn chưa thực hiện. Không thay bằng RIR tùy chọn rồi gọi là cùng protocol, không suy license của cả bộ từ một trang chung, và không tuyên bố phủ đủ 19 loại. Nếu sau này có asset hoặc điều khoản chính thức phù hợp, ghi một amendment trước outcome EXT; quyết định đó không được dựa trên metric của EXT.

Không chạy model/metric hoặc dùng EXT để chọn cấu hình trước freeze. Không đưa EXT vào training, không xuất bản audio, và không mở OFFICIAL. C1 chấp nhận giới hạn này trong bản thảo để C3 tiếp tục dữ liệu và đánh giá DEV_FIT đang được cấp ngân sách.
