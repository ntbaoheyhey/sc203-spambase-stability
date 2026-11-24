# Đọc lại mỗi wake, sau compaction và trước compute

1. `docs/v32/REQUEST_v32b_C4.md`, rồi `docs/v32/REQUEST_v32_LANES.md`.
2. `docs/v31/REQUEST_v31_WAKE.md`, `docs/v29/REQUEST_v29b.md`, `docs/v30/REQUEST_v30.md`, `docs/v29/REQUEST_v29.md`; v28/v28a/v28b còn hiệu lực khi tương thích.
3. `docs/v26/STATE.md`, `docs/v26/BLOCKED.md`, `docs/v32/DECISIONS.md`, `docs/v29/LEARNING_v29.md`, `docs/v30/LEARNING_v30.md`, `docs/v29/PREREG_LOCALISATION.md` gồm deviation và `docs/v29/TEST_SUBSET_RULING.md`.
4. `~/Documents/ChatGPT/sc203-lanes/PROTOCOL_v32b.md`, `ACCOUNT_LEASES.json`, `INBOX_C1.md` từ cursor STATE. ACK/REJECT tin mới; chỉ C1 cập nhật lease/merge. C4 sở hữu baseline/harness; B thuộc C2.
5. `docs/KAGGLE_POOL.md`, pool receipt, `docs/v26/AG_REQUESTS.md` và OUTBOX_AG read-only; không mở lại correction đã CLOSED1/1.
6. Intake mới: `docs/v32/C2_N_DISPOSITION.md`, `C4_SCALAR_INTAKE.md`, `C3_FAD_INTAKE.md`, `C3_SECONDARY_INTAKE.md`, `C3_ROBUSTNESS_INTAKE.md`, `C4_FOLLOWUP_INTAKE.md`, `H6_EXPORT_COMPATIBILITY.md`, `DEVIATIONS.md`. Final N chưa merge trước batching; C4 chỉ partial scalar; ba FAD point discrepancies đã third-confirmed và cả ba cutoff diagnostics tái lập C1, không đổi estimator/verdict.

7. Intake và tái lập mới: `docs/v32/C3_REPRODUCTION_INTAKE.md`, `PAPER_A_REPRODUCTION.md`, `C3_MANUSCRIPT_INTAKE.md`, `C4_FAD_CLI_INTAKE.md`. Source replay/parity không thay independent evidence; ledger chỉ snapshot; full private-repository route chưa chạy.

Tiếp tục v32b: kiểm STOP root/W, STOP_ALL, STOP_C1 hiện tồn tại; kiểm disk, Git, dispatcher và API exact refs trước submit. Automation15phút giữ cùngID. Không dùng hold cũ hoặc NEXT_ACTIONS lịch sử làm trạng thái mới.

Full localisation test60 đã COMPLETE và report đãpushcbbefac055; đọc `docs/v32/LOCALISATION_INTERPRETATION.md` để tích hợp. Không chạy lại K/H đã COMPLETE hoặc rerender report đã có receipt. C3 đã nhận VERDICT; chỉ gửi C2 sau blind preregSHA đã commit/push. F8 trống; không official evaluation. Dưới60GB chỉ file nhỏ, dưới50GB hard stop; evidence không xóa nếu chưa backup.
