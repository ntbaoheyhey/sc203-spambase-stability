# AGR44 — ba claim lấy mẫu đều cần sửa

Đã kiểm 2026-11-18T12:51:19.397416+00:00. Import nguyên bytes, SHA256 `a61bfbd3d2e350badf7bc97624b85fe3123d3b687df4b36bbd187281a48deff0`, đúng OUTBOX; thư mục A chỉ đọc. Lấy mẫu claims 3/1/2 bằng xếp hạng SHA256 của `file_sha256:claim_id`, không chọn theo PASS/FAIL. Đã mở lại snapshot `c12fd40674dc9e0db607586deb0f44a94e9f3660` và đối chiếu SHA của cả bốn tài liệu request. SELF_CHECK không là bằng chứng độc lập.

| Claim lấy mẫu | Kết quả | Bằng chứng tại snapshot yêu cầu |
|---|---|---|
| 3: K3 INCOMPLETE ở pilot selection | FAIL về phạm vi | R2 dòng 23/44 ghi pilot đã chọn Z646, SCALE_TO_64; dòng 101 phân biệt primary full/last3 với pooled common INCOMPLETE_COMMON_AGGREGATION. Không phải chưa xong selection. |
| 1: K1+ WIN chỉ dựa vào NI | FAIL | R2 dòng 29/42 ghi tail gains và whole NI; scale_contract.py dòng 18–32 đòi đủ evidence/runtime, ít nhất một target CI dương và toàn bộ NI. NI riêng không đủ WIN. |
| 2: NI là No Improvement do CI cắt 0 | FAIL | NI là non-inferiority theo margin đã khóa; FAD dùng upper CI bound ≤ +0,02. CI cắt 0 chỉ không chứng minh superiority, không tự đủ NI hoặc chứng minh không cải thiện. |

Ngoài mẫu: claim 4 có heading AudioSR OOM nhưng dẫn localisation, chưa kiểm reserved-memory gate. AudioSR verdict dòng 3/16 và R2 dòng 65 ghi chạy xong, không OOM/quality failure; quality chưa đo. Claim 5 đúng phạm vi hẹp ở LOCALISATION_REPORT dòng 3 nhưng thiếu source hash/line trong file A. Claim 6 cần tách verdict SEPARATOR_FLOOR_TOO_HIGH khỏi subreason TRAIN_SELECTION_INSUFFICIENT; không gán localisation verdict cho từng separator như score riêng.

Bản A không cung cấp full SHA/file:line như request. Giao đúng một correction 1/1; chỉ giữ phần Codex tự kiểm, không nhập kết luận PASS toàn file. Bổ sung rõ nghĩa NI trong bản thảo hiện hành là sửa diễn giải, không đổi gate/result. [Receipt](../../outputs/v29/provenance/agr44_review.json).
