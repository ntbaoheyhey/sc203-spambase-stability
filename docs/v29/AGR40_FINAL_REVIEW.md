# AGR40 — đóng correction AGR39 sau vòng 1/1

Đã nhập nguyên byte và kiểm cả ba claim theo thứ tự mẫu trong [receipt](../../outputs/v29/provenance/agr40_final_review.json). Không lấy SELF_CHECK của A làm bằng chứng. Bản sửa vẫn thiếu URL canonical và claim AudioSR không nêu input28s; Codex mở mã đúng commits và kiểm độc lập.

- Claim1 giữ loop chunk15/overlap2/step13, zero-padding và hai nửa Hann; redundancy chỉ suy ở input28s như ví dụ đã khóa, không suy mọi độ dài. Chưa đo quality/runtime, không nhận chữ “xác nhận compute” là measurement.
- Claim2 giữ nhánh first==last luôn fadeout và loop không break. Bỏ diễn giải “nếu không zero-padded context30s”: không được mã đang dẫn hỗ trợ và không phân biệt inference_chunk với merge. Thêm break đơn lẻ chưa đủ an toàn.
- Claim3 giữ chunking opt-in và function200/CLI50 DDIM steps, provenance do Codex bổ sung.

[Đọc mã và URL đầy đủ](GENERALITY_CODE_READING.md). AGR39/40 đóng, không sửa vòng2. Chưa chọn hoặc chạy experiment model thứ hai; licence và chi phí tiếp tục theo nguồn chính thức, không test60 hoặc human listening.
