# AGR44 — ba claim lấy mẫu đều cần sửa

Đã kiểm 2026-11-18T12:51:19.397416+00:00. Import nguyên bytes, SHA256 `a61bfbd3d2e350badf7bc97624b85fe3123d3b687df4b36bbd187281a48deff0`, đúng OUTBOX; thư mục A chỉ đọc. Lấy mẫu claims 3/1/2 bằng xếp hạng SHA256 của `file_sha256:claim_id`, không chọn theo PASS/FAIL. Đã mở lại snapshot `c12fd40674dc9e0db607586deb0f44a94e9f3660` và đối chiếu SHA của cả bốn tài liệu request. SELF_CHECK không là bằng chứng độc lập.

| Claim lấy mẫu | Kết quả | Bằng chứng tại snapshot yêu cầu |
|---|---|---|
| 3: K3 INCOMPLETE ở pilot selection | FAIL về phạm vi | R2 dòng 23/44 ghi pilot đã chọn Z646, SCALE_TO_64; dòng 101 phân biệt primary full/last3 với pooled common INCOMPLETE_COMMON_AGGREGATION. Không phải chưa xong selection. |
| 1: K1+ WIN chỉ dựa vào NI | FAIL | R2 dòng 29/42 ghi tail gains và whole NI; scale_contract.py dòng 18–32 đòi đủ evidence/runtime, ít nhất một target CI dương và toàn bộ NI. NI riêng không đủ WIN. |
| 2: NI là No Improvement do CI cắt 0 | FAIL | NI là non-inferiority theo margin đã khóa; FAD dùng upper CI bound ≤ +0,02. CI cắt 0 chỉ không chứng minh superiority, không tự đủ NI hoặc chứng minh không cải thiện. |

Ngoài mẫu: claim 4 có heading AudioSR OOM nhưng dẫn localisation, chưa kiểm reserved-memory gate. AudioSR verdict dòng 3/16 và R2 dòng 65 ghi chạy xong, không OOM/quality failure; quality chưa đo. Claim 5 đúng phạm vi hẹp ở LOCALISATION_REPORT dòng 3 nhưng thiếu source hash/line trong file A. Claim 6 cần tách verdict SEPARATOR_FLOOR_TOO_HIGH khỏi subreason TRAIN_SELECTION_INSUFFICIENT; không gán localisation verdict cho từng separator như score riêng.

Bản A không cung cấp full SHA/file:line như request. Giao đúng một correction 1/1; chỉ giữ phần Codex tự kiểm, không nhập kết luận PASS toàn file. Bổ sung rõ nghĩa NI trong bản thảo hiện hành là sửa diễn giải, không đổi gate/result. [Receipt](../../outputs/v29/provenance/agr44_review.json).

## Correction 1/1 — đã đóng, chỉ nhận các phần kiểm được

Bản sửa được nhập nguyên bytes với SHA256 `e89923e9d9e889e0f80b45f5b39e563f7947329a9c24dca30cdce850866ab0ab`, trùng file A và OUTBOX. Giữ mẫu đã chọn **2/6/5** theo cùng quy tắc SHA256, không lấy mẫu lại. Đã mở lại đúng snapshot `c12fd40674dc9e0db607586deb0f44a94e9f3660` và kiểm đủ năm source hashes trong receipt gốc; không dùng trạng thái K3 mới hơn để chấm bản A.

| Claim lấy mẫu | Phán quyết sau sửa | Phần nhận và phần loại |
|---|---|---|
| 2: nghĩa NI | PASS nội dung; thiếu traceability | Giữ non-inferiority theo margin, không phải No Improvement. CI cắt 0 không chứng minh superiority; NI vẫn phải qua bound theo margin. `scale_contract.py` dòng 8/27–32 và R2 dòng 29 hỗ trợ; bản A không ghi full SHA/file:line. |
| 6: TRAIN_SELECTION_INSUFFICIENT | FAIL phạm vi và tự mâu thuẫn | Câu đầu gán subreason tổng hợp cho HTDemucs/SCNet, câu sau lại cấm cách gán đó. LOCALISATION_REPORT dòng 3 xác định verdict tổng hợp và subreason; dòng 11–15 chỉ ghi hai model FAIL native-resum. Loại cách gán subreason cho từng separator. |
| 5: chưa quy lỗi VAE/transformer | PASS trong phạm vi hẹp; traceability thiếu | Giữ việc chưa có test contrasts hoặc causal attribution, theo LOCALISATION_REPORT dòng 3/24–30. Causal wording phải nêu test không mở do TRAIN selection thiếu hai separator, không suy đó là kết quả đo test. Prefix `75b694...` và `p1` không thay full SHA/file:line. |

Ngoài mẫu, claim 1 vẫn sai khi nói bản thảo chỉ báo NI: R2 dòng 29/42 đã báo tail superiority và WIN. Claim 3 đúng tại snapshot yêu cầu: pilot K3 đã chọn Z646/SCALE_TO_64, pooled common chưa đủ; không dùng câu này làm trạng thái K3 hiện tại. Claim 4 chỉ giữ AudioSR chạy xong, không OOM, quality chưa đo; loại câu OOM của HTDemucs/SCNet vì LOCALISATION_REPORT dòng 7/15 xác nhận screens hoàn tất và cost/hardware PASS. AUDIOSR_COST_VERDICT dòng 3/8/16 xác định reserved-memory gate thất bại, không runtime OOM.

Đóng correction **1/1**, không yêu cầu C2, không nhận SELF_CHECK hoặc PASS toàn file. Các phần sai không đi vào paper. Không sửa kết quả, gate, cohort, scorer hoặc mở compute. [Receipt correction và source pins](../../outputs/v29/provenance/agr44_c1_review.json).
