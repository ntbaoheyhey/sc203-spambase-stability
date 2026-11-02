# Deviations

## 2026-11-02 — thiết kế v3 theo yêu cầu mới, trước mọi test xác nhận
Preregistration v2 tại 08a689b được giữ nguyên phần lịch sử. Yêu cầu mới đổi mục tiêu từ pilot vocals sang benchmark nhiều stem, thêm hai separator, gate học, cỡ mẫu tối thiểu 50 bài hoặc power, coverage 90%, >=25 nguồn và paper LaTeX. Bổ sung v3 ở cuối PREREGISTRATION.md; không sửa hồi tố kết quả hay rubric cũ.

Đã thấy pilot validation, pilot test và validation đảo thứ tự trước bổ sung này. Chúng chỉ dùng mô tả hồi cứu. Không dùng pilot test chọn gate, feature, ngưỡng, cỡ mẫu, hoặc cấu hình. Power theo song thật vẫn chưa có. Bootstrap trên proxy không được đổi nhãn thành song-level.

MPS có nhưng CUDA không có; chưa chạy GPU. Không xem synthetic fixture / unit tests là thí nghiệm âm nhạc. Mọi exception sau khi xem test phải được ghi tại đây, không tự mở lại receipt.

## Dữ liệu và audio kế thừa
Repo đã có chín WAV demo được commit trước yêu cầu mới. Chúng được giữ nguyên để bảo toàn kết quả cũ; không commit audio mới trong v3. Không thể vừa xóa lịch sử audio đã có vừa giữ lịch sử nguyên vẹn; quyết định công bố/loại bỏ lịch sử thuộc nhóm, chưa thực hiện.
