# Nhật ký nghiên cứu v2

Tối đa 25 vòng; thiếu bằng chứng là FAIL. Không thay rubric để đạt.

| Vòng | Thay đổi | Tự chấm | Bằng chứng |
|---|---|---|---|
| 1 | Kiểm kê pilot, tài nguyên; tạo research-v2 và đăng ký trước có cổng song ID | Chưa đạt C1/B1; metadata pilot chỉ là proxy. Chưa chạy xác nhận | results/v2/feasibility-20261102/source_inventory.json; docs/PREREGISTRATION.md |
| 2 | Statistics, leakage guard, QA demo, pipeline/download tests; cài sạch | 29 test pass, coverage 89%; B/C còn FAIL | results/v2/verification/clean-test.log |
| 3 | Tái tạo CSV/PNG; spectra ca xấu; kiểm nguyên vẹn 668 file | Bảng sai khác 0, ba PNG giống hash; A2 end-to-end FAIL | results/v2/verification/reproduction_check.json; results/v2/integrity/ |
| 4 | Hoàn thiện Word 5 trang, kiểm từng trang; đủ 13 nguồn, RED_TEAM, final_check | Phần mềm/đối chiếu đạt local; rubric nghiên cứu vẫn FAIL; CI đang chờ | results/v2/verification/word_qa.json; docs/BLOCKERS.md |
| 5 | Commit 20bd693 khóa đồ thị đảo trên 12 validation trước inference; người dùng cho phép thăm dò không phụ thuộc song ID | Test wiring PASS; inference đang chạy, không test xác nhận | configs/order_validation.json; results/v2/order-validation-20261102/run.json |
