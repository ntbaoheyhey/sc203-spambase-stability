# H6 — export contract chưa khớp ở một cached source

Ngày 2026-11-20T04:11:23.596066+00:00, C1 chỉ đọc AST của cached source `outputs/v24/run7000_discovery/auto_s15.py`, SHA256 `c227cb6249a4ba6e8b95d26c1244a43be0f4108b15f792b879049ce930020ca2`. File này là evidence cục bộ chưa tracked; receipt không nhận nó là source đã xác minh live. Lệnh `sf.write` dòng96 ghi WAV **PCM_16**, sau đó assert subtype PCM_16. Snapshot `outputs/v30/f8/candidate_plan.json` có export **FLOAT**, SHA256 `99479ce9ce1a74b5a93edda28cc99c17a33aaf9f4269dab1138aeb12a2f67e2e`. [Receipt](../../outputs/v32/provenance/h6_export_source_audit.json), [script](../../scripts/v32/h6_export_source_audit.py).

Đã xác nhận một khác biệt **source contract**; chưa xác nhận remote runtime/version hoặc subtype/hash output thực, và không suy ra cả7000item đều khác. Identity1000/7000 và cache798/5586 vẫn đúng scope metadata. Source metadata đơn lẻ chưa đủ chấp nhận exact-config reuse hoặc kết luận phải recompute. Không chuyển định dạng, đọc waveform, chấm lại, xóa evidence hoặc tạo official package.

Một tìm kiếm văn bản quá rộng đã vô tình in literal case metadata lịch sử kèm author-provided content-score fields. Không có phép đánh giá mới hoặc dùng chúng để chọn/tune/loại mẫu; đây không phải bằng chứng test chưa từng được xem. Các lần kiểm tiếp theo chỉ trích AST và trường contract cần thiết, không in literal cases.

Final Method B thuộc C2 và đang N; candidate A chưa là final freeze của B. G3/FREEZE/reuse bindings/tổng budget/F8 vẫn mở; official evaluation chưa được phép. [Identity addendum](H6_IDENTITY_ADDENDUM.md), [gói F8 DRAFT](../v30/F8_REQUEST_PACKAGE.md).
