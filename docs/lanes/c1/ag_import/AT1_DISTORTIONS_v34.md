Từ lô AT1, C1 giữ các dữ kiện kiểm được ở hai bảng bài báo, hàm DSP và trình ghi dữ liệu. Đây là phần nhập để phục vụ FOCUS; tên thẻ nguồn là AT1_focus_dataset_distortions.md.

- Các thước đo EQ, biên độ, dynamics, reverb và stereo có đơn vị riêng. Bảng 2 full-song của SonicMaster Large cho sai số reverb tăng ở small, big và real so với input, còn mix giảm. Hàng reconstructed input là D(E(X)). [Bảng 1–2](https://arxiv.org/html/2508.03448v1)
- Tại pin ab32b2d, shelf và peaking EQ có gain hữu hạn. destereo cộng hai kênh rồi nhân bản. clip_audio_choice cắt cứng sau chuẩn hóa. lower_volume cũng chuẩn hóa peak trước khi nhân gain. Đây là lý do kiểm độ trung thực và sai số đúng loại cùng lúc. [Các hàm sinh lỗi](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/deg_functions.py)
- Nhánh vocal ghi kết quả lọc vào out_audio nhưng câu lệnh ghi FLAC dùng audio. increase_muddiness trả về bandpass. Chưa chứng minh pin công khai trùng pin sinh mọi bản ghi phát hành. C1 đã báo C3 và yêu cầu A sửa một lần, giữ panel vocal độc lập với nhãn biến thể vocal. [Trình sinh dữ liệu](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/degrade_final.py)

A đã sửa AGQ-C1-001 ở thẻ AT1-12 đến AT1-14. C1 giữ kết luận đã kiểm từ mã về out_audio, đầu ra bandpass và chuẩn hóa peak. Những số dòng trong thẻ phải đọc theo chính pin ab32b2d.

### Thẻ của A đã dùng

- **AT1-05**. Hàm khử stereo (destereo) trong SonicMaster cộng gộp hai kênh trái phải thành mono rồi xếp chồng thành 2 kênh giống nhau. [Nguồn của thẻ](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/deg_functions.py)
- **AT1-12**. Trong mã nguồn public của SonicMaster tại commit ab32b2d, nhánh làm suy thoái vocal tính toán ra biến out_audio nhưng không gán lại vào audio trước khi lưu ra tệp. [Nguồn của thẻ](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/degrade_final.py)
- **AT1-14**. Hàm lower_volume trong mã nguồn SonicMaster thực hiện chuẩn hóa biên độ tuyệt đối về 1.0 trước khi nhân với hệ số suy giảm, làm mất mức đỉnh biên độ gốc của bản thu. [Nguồn của thẻ](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/deg_functions.py)
