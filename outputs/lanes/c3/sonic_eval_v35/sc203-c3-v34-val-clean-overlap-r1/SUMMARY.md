Cả 303 bài có đoạn C khác nhau khi so toàn bộ PCM stereo 30 giây và khi so đúng phần dùng để chấm. Mỗi bài dùng cùng một bản C cho các biến thể đã stage.

| Vai trò | Bài | Biến thể | Hash PCM toàn đoạn khác nhau | Hash PCM phần chấm khác nhau |
|---|---:|---:|---:|---:|
| Chọn bộ tách đầu vào | 24 | 168 | 24 | 24 |
| Đánh giá FOCUS/vocal giữ riêng | 279 | 1.580 | 279 | 279 |

Kaggle đọc bản C từ năm manifest FINAL, kiểm SHA256 của tệp FLAC rồi giải mã thành PCM stereo int32 little-endian theo thứ tự khung. Sổ ghi hai hash cho mỗi đoạn, một trên 1.323.000 khung và một trên 1.320.960 khung đầu. Có 0 nhóm trùng giữa hai vai trò và 0 nhóm trùng giữa hai ID khác nhau trong một vai trò. C3 đã đếm lại kết quả từ [bảng hash theo nguồn](source_hashes.csv). [Các nhóm trùng](duplicate_sources.csv) · [Độ phủ và năm nguồn private](result.json)

Phép đối chiếu áp dụng cho đoạn cắt ở gain gốc. Các đoạn cắt khác vị trí hoặc có bản mastering khác vẫn có thể bắt nguồn từ cùng bản thu. Mức phơi nhiễm của checkpoint tác giả với từng bài còn chưa rõ.
