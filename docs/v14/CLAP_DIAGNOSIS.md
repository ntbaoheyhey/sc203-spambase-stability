# Chẩn đoán CLAP v14

## Verified — Đã xác minh
P13 **FAIL**: sai lệch cực đại 0.000107280921027 > dung sai khóa 0.0001. Ba lần đường gốc CPU giống bitwise; đường tái tính độc lập v12 so CPU gốc sai lệch 0.0. Trọng tài float64 vẫn lệch cache T4 0.000107680591267; so CPU float32 0.000001021666183. Chẩn đoán dùng 9.174 CPU-giây và 13.436 giây wall; không sửa cache/ngưỡng.

Đầu vào source 1507582, alpha=0.25, stereo44100Hz,1320960 mẫu; downmix float32 rồi librosa/soxr_hq48000Hz;3 crop480000 mẫu, padding2220 mẫu, batch3 theo thứ tự0,1,2. Torch2.8.0, numpy1.26.4, librosa0.11.0, soxr1.1.0, scipy1.14.1. Các hash checkpoint, wheel, embedding và phiên bản có trong receipt.

## Assumed — Chưa xác minh
**Cause suspected**, chưa xác nhận nguyên nhân khác biệt CPU–T4. Tính tất định CPU và đồng nhất hai đường CPU loại được một số khác biệt tiền xử lý, không xác định phép toán T4 gây sai lệch. Trọng tài float64 dùng chung kiến trúc, trọng số và primitive PyTorch; không phải mô hình độc lập. Mọi FAD-CLAP v14 gắn cờ P13 FAIL và chỉ dùng chẩn đoán thăm dò. Không đề xuất nới ngưỡng sau kết quả.

Bằng chứng: `outputs/v14_20261107T161546Z/clap-diagnosis-v2/result.json`; các original-0/1/2.json và float64.json cùng thư mục. Các lần chạy lỗi trước giữ nguyên.
