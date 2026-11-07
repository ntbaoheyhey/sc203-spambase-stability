# Kiểm gần trùng v14

## Verified — Đã xác minh
Kiểm 538 nguồn riêng biệt:474 cohort R2 +64 validation cũ. Có 8 cặp qua bộ lọc chroma/MFCC; 0 cặp qua xác minh waveform. Không phát hiện cặp qua split đạt đồng thời |rho|≥0,98 và residual≤0,20. Không cần loại trừ test; manifest/split gốc giữ nguyên. Phép kiểm danh tính dữ liệu không chấm điểm chất lượng trên test.

## Assumed — Giới hạn
Đây không phải bảo đảm tuyệt đối không có cùng bài/cover/remix. Bộ lọc trung bình chroma/MFCC có thể bỏ sót; cross-correlation chỉ dịch ±2 giây và phần chồng≥20 giây. Ngưỡng heuristic được khóa trước output; không tối ưu lại. Không suy ra song-ID chính thức từ waveform.

Bằng chứng: `outputs/v14_20261107T161546Z/near-duplicates/report.json`, plan.json và538 fingerprint receipts; PREREG_v14 đã commit ee1580f trước phép kiểm.
