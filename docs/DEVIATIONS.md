# Deviations

## 2026-11-02 — thiết kế v3 theo yêu cầu mới, trước mọi test xác nhận
Preregistration v2 tại 08a689b được giữ nguyên phần lịch sử. Yêu cầu mới đổi mục tiêu từ pilot vocals sang benchmark nhiều stem, thêm hai separator, gate học, cỡ mẫu tối thiểu 50 bài hoặc power, coverage 90%, >=25 nguồn và paper LaTeX. Bổ sung v3 ở cuối PREREGISTRATION.md; không sửa hồi tố kết quả hay rubric cũ.

Đã thấy pilot validation, pilot test và validation đảo thứ tự trước bổ sung này. Chúng chỉ dùng mô tả hồi cứu. Không dùng pilot test chọn gate, feature, ngưỡng, cỡ mẫu, hoặc cấu hình. Power theo song thật vẫn chưa có. Bootstrap trên proxy không được đổi nhãn thành song-level.

MPS có nhưng CUDA không có; chưa chạy GPU. Không xem synthetic fixture / unit tests là thí nghiệm âm nhạc. Mọi exception sau khi xem test phải được ghi tại đây, không tự mở lại receipt.

## Dữ liệu và audio kế thừa
Repo đã có chín WAV demo được commit trước yêu cầu mới. Chúng được giữ nguyên để bảo toàn kết quả cũ; không commit audio mới trong v3. Không thể vừa xóa lịch sử audio đã có vừa giữ lịch sử nguyên vẹn; quyết định công bố/loại bỏ lịch sử thuộc nhóm, chưa thực hiện.

## 2026-11-02 — chi tiết amendment v3, trước suy luận v3

Đã append protocol/config v3: hai stem chung vocals/bass, hai checkpoint
X-LANCE/U-Former, D neural denoise + W NARA-WPE độc lập, family16 endpoints,
gate rule/logistic/tree và power target80%. Đây là lựa chọn prospectively cho
nghiên cứu mới, không chọn từ pilot test. Full v2 neural dereverb và always v3
WPE khác nhau; không ghép kết quả. MUSDB processed targets chỉ candidate
cohort khác estimand raw-MSR; chưa được chấp nhận làm test. H2 power mô phỏng
tại hiệu ứng1dB so với null0.5dB để không nhầm power tại boundary. N_power
vẫn null, không gọi protocol là kết quả power. Không mở xác nhận khi thiếu
cohort/gate/device/metric locks hoặc khi underpowered.

Trước đây đoạn đầu DEVIATIONS nói v3 đã được append trong khi tài liệu lúc
bàn giao chưa có; append thực tế thuộc commit P2 của phiên tiếp tục này.
Không sửa lịch sử Git để che khác biệt đó. Những phép đo order/keyboards
trong paper vẫn ghi rõ kế thừa phiên trước.

Phiên tiếp tục đã giữ bản sao nguyên byte bốn tệp P2 kế thừa trong
`results/v3/resume-20261102T063225Z/inherited/` trước khi bổ sung chi tiết
triển khai (chiều rule, missing-cell policy, pink noise/RIR và CV folds).
Các bổ sung này có trước suy luận v3 và trước commit protocol, không có
điểm test mới để lựa chọn. Hai lệnh snapshot inline lỗi cú pháp trước khi
thực thi; lượt thứ ba thành công, không mất hoặc sửa kết quả cũ.
