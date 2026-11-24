# Baseline rẻ và đường fidelity–quality

Cần báo toàn bộ đường blend và chi phí chỉnh, vì lợi ích fidelity có thể chỉ là giữ lại X. Đọc nguồn ngày 20/11/2026; không dùng số DEV_FIT.

- [Blau–Michaeli, CVPR 2018](https://arxiv.org/abs/1711.06077) phân biệt distortion và khác biệt phân phối cảm nhận. Đây là động cơ đánh giá hai trục; định lý không chứng minh đường trộn waveform là đường tối ưu, cũng không biến PQ thành perception metric lý thuyết.
- [SonicMaster v5, mục 4 và Bảng 1–2](https://arxiv.org/html/2508.03448v5) có input/reconstruction và các phương pháp DSP theo tác vụ, tách metric lỗi khỏi quality tổng quát. Áp dụng: X và S là endpoints, M1 không thay thế các metric lỗi. Công bố số cấu hình khác nhau giữa các phương pháp.
- [SonicMaster CLI đã pin](https://github.com/AMAAI-Lab/SonicMaster/blob/cdf43061f2474e54ec91bd0b4903eb3e5d15a229/infer_single.py) là implementation dùng lại; defaults và export được kiểm ở `sonicmaster_pins.json`. M1 implementation nội bộ `scripts/v20/m1.py` fit V/S rồi áp X, có route trả S cho lỗi không khả nghịch.

Suy luận áp dụng của C4: với error eX=X-C, eS=S-C, bình phương sai số blend có hạng chéo 2 alpha(1-alpha)<eX,eS>; tương quan/pha làm điểm giữa có thể tốt hoặc xấu. Vì vậy đo đủ 11 alpha, giữ timing và không gain-fit. Alpha áp toàn tập; không chọn oracle từng clip. M1 giữ 40 bước/lr .05/weights .1/.1, cần V từ C3, không dùng clean để fit. Không quét thêm và không tuyên bố blend luôn tốt hơn S.
