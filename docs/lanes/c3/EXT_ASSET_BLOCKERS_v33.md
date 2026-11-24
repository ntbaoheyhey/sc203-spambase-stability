# EXT: asset còn thiếu bằng chứng

20 microphone IR gốc đã xác minh; 12 real RIR còn bị chặn ở xác nhận license từng địa điểm và tiền xử lý của SonicMaster. Đây là vấn đề hạ tầng/tái lập asset, không phải kết luận khoa học về hướng D1.

Đã thử ba đường độc lập: trang OpenAIR hiện tại trả timeout; tìm bản được lập chỉ mục không khôi phục được các trang cần thiết; API Internet Archive tìm được bảy snapshot cũ nhưng endpoint đọc snapshot trả HTTP error. Không dùng điều khoản được website bên thứ ba nhắc lại làm bằng chứng cấp phép cho cả bộ.

Tám Read Me trên máy chủ chính thức University of York tải được và đã lưu hash tại `outputs/lanes/c3/provenance/openair_readme_v33.json`. Chúng xác nhận rate/channel khác nhau: Elveden 44,1 kHz stereo; Nashville và St George's 96 kHz stereo; Falkland 48 kHz B-format bốn kênh; Heslington, Patrington và Ron Cooke 96 kHz B-format; St Albans 44,1 kHz B-format. Read Me không có license. Việc chọn/kết hợp channel và resampling chưa đủ bằng chứng để gọi tương đương với asset TRAIN.

Các receipt tra cứu là `openair_archive_lookup_v33.json` và `openair_archived_licenses_v33.json`. C1 cần quyết định đường tiếp theo cho phần asset này: cung cấp bản license/asset đã có, hoặc giữ rõ giới hạn tái lập trong EXT. C3 tiếp tục clean staging, chuẩn bị metadata, sinh latent và đánh giá DEV_FIT; chưa dùng 12 RIR thiếu license.
