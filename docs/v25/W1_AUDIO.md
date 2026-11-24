# W1 — bộ audio taxonomy đã hoàn tất

Đã kiểm 15/11/2026: job `aajayagh/sc203-v25-w1-audio-aajayagh-r2` COMPLETE, đủ 192 nguồn độc lập và năm phiên bản C/X/V/Cv/S. Mẫu đã khóa trước đo, 12 ô × 16 nguồn; sample SHA256 `fb708e2b8999a9ea98650743f9b3e03be188e8d03d7f84b463a6d474b9cfcbd2`. Không có nhãn lỗi hoặc phép đo chất lượng W2 trong kết quả này.

S dùng EXACT, Euler 10, guidance 1, seed 0; V/Cv dùng FP32 và latent mode. C/X dài 1.323.000 frames; V/Cv/S giữ valid support 1.320.960 frames rồi pad phải về 30 s. Khi score phải trim common valid support, không tính 2.040 mẫu pad như dữ liệu thật. Worker ghi SHA256, byte size và valid frames cho từng audio; audio giữ trên Kaggle riêng tư.

Kết quả worker: wall time 1.473,767889402 s, GPU-hours 0,8187599385566667 trên hai T4. Đây là số đo worker, không thay cho quota-hours Kaggle. Đã kiểm SHA256 của 7 metadata files theo manifest và nhập 576 dòng RUN_REGISTRY không trùng. Bằng chứng: `outputs/v25/jobs/w1-audio-aajayagh-r2/{manifest.json,collected/w1-audio/result.json,collected/w1-audio/RUN_REGISTRY.csv}`.

16 repeats dùng lại audio có cùng hash; W2 phải chạy lại scoring độc lập để kiểm determinism, không copy kết quả. Bộ 5.600 output cũ là S_on theo K0; `old_S_off=UNAVAILABLE_K0_FOUND_S_ON`. Chưa có OFFICIAL đúng các item này để gán wrapper attribution; không tự đổi tên S_on thành S_off.

Tất cả nhãn sau này sẽ là tự động; hiện chưa có machine ear qua validation. Không nghe bằng người, không chọn cấu hình theo TEST.
