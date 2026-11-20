Phép nghịch đảo chỉ có nghĩa khi biết thành phần tín hiệu nào còn trong X và phép sinh thực sự đã ghi gì ra file.

- Bảng 1 của SonicMaster đo các thuộc tính EQ theo nhiều đơn vị. Bảng 2 dùng độ lệch phổ điều chế cho reverb, chỉ số riêng cho dynamics, amplitude và stereo. Các giá trị dẫn hướng theo từng cột. Hàng reconstructed input là codec của đầu vào lỗi. [Bài SonicMaster](https://arxiv.org/html/2508.03448v1)
- Mã hàm cho thấy gain volume có bước chuẩn hóa peak, stereo collapse bỏ tín hiệu side, còn EQ shelf có đáp ứng hữu hạn. Khi đọc tín hiệu clip hoặc đã lượng tử hóa, việc biết gain vẫn chưa đủ để phục hồi biên độ tuyệt đối. [deg_functions.py](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/deg_functions.py)
- Nhánh vocal lưu kết quả tạm ở out_audio và viết FLAC từ audio. Nhánh mud dùng bandpass làm đầu ra. Nhãn manifest mô tả ý định sinh lỗi, còn kết luận về waveform phải gắn với pin tạo dataset. C1 đã báo C3 và yêu cầu A đính chính AT1 một lần. [degrade_final.py](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/degrade_final.py)

C1 giữ các hàng đơn lỗi, loại hidden clipping, đếm nguồn riêng và dùng clean roundtrip khi xét khoảng mất qua VAE. Điểm của ba separator là proxy giọng hát. FOCUS tách lựa chọn loại từ baseline ra khỏi việc kiểm IAD.
