# EXT: tiếp tục chuẩn bị, giữ giới hạn asset

C1 giữ EXT ở vai trò đánh giá sau khi hệ thống và cấu hình đã khóa. Việc thiếu bằng chứng cho 12 real RIR được ghi thành giới hạn tái lập; nó không chặn D1 trên DEV_FIT và không phải lý do đổi phương pháp.

C3 đã chuẩn bị 94/100 bản phối có đủ đoạn stereo dài 30 giây. Sáu bài ngắn hơn yêu cầu của tập đã khóa. C3 ghi điều khoản nghiên cứu phi thương mại theo bài cho 40 bản MedleyDB. Với 54 bản DSD, quyền sử dụng trong nghiên cứu còn cần xác nhận riêng. Hai stem vocal có ghi nhận lẫn nhạc cụ. Chưa có lần tạo lỗi, chạy mô hình hay gọi metric trên EXT. [Hồ sơ C3](../lanes/c3/EXT_v34.md) · [Điều khoản theo bài](../../outputs/lanes/c3/ext_v34/license_retained.csv)

Đối chiếu với 23.500 tên nguồn TRAIN cho thấy 85/94 tên không trùng sau chuẩn hóa. Chín bài còn lại có 11 cặp ứng viên. Tám bài có ứng viên thiếu tên nghệ sĩ, một bài có nghệ sĩ đã biết khác nhau. Trong 40 bài MedleyDB có bốn bài trùng tên. Kết quả này dùng để rà soát nguồn trước freeze. Việc xác lập bản thu độc lập còn cần bằng chứng nhận dạng, và phạm vi phơi nhiễm của mô hình tiền huấn luyện vẫn chưa xác định. [Đối chiếu EXT–TRAIN](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-train-overlap-r2/overlap.csv)

Căn cứ cho giới hạn về RIR là [hồ sơ asset C3](../lanes/c3/EXT_ASSET_BLOCKERS_v33.md) và [hồ sơ nguồn dữ liệu](../lanes/c3/EXT_LICENSE_v33.md), đã tích hợp từ pin `321b22762c64b2f500a24f77c6920c474d96e889` tại `a85f45b39522bed302c8c6465599e511b068c558`. C3 đã thử trang hiện hành, tìm kiếm được lập chỉ mục và bản lưu trữ. Tám Read Me chính thức xác nhận khác biệt channel/rate nhưng không cung cấp bằng chứng license cần thiết hoặc phép tiền xử lý của SonicMaster.

C3 tiếp tục kiểm danh tính, eligibility, provenance và staging sạch theo quy tắc đã ghi trước. Bộ 20 microphone IR POLIPHONE đã có metadata nguồn và điều khoản riêng; checksum từng member đã kiểm trên Kaggle, nhưng chưa chứng minh byte tương đương asset tác giả hoặc kiểm checksum toàn archive. Không gộp hai mức chứng cứ này.

Các phép tạo lỗi phụ thuộc 12 RIR chưa đủ bằng chứng vẫn chưa thực hiện. Không thay bằng RIR tùy chọn rồi gọi là cùng protocol, không suy license của cả bộ từ một trang chung, và không tuyên bố phủ đủ 19 loại. Nếu sau này có asset hoặc điều khoản chính thức phù hợp, ghi một amendment trước outcome EXT; quyết định đó không được dựa trên metric của EXT.

Không chạy model/metric hoặc dùng EXT để chọn cấu hình trước freeze. Không đưa EXT vào training, không xuất bản audio, và không mở OFFICIAL. C1 chấp nhận giới hạn này trong bản thảo để C3 tiếp tục dữ liệu và đánh giá DEV_FIT đang được cấp ngân sách.
