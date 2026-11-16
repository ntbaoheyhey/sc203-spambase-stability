# Mốc v25j — giờ Việt Nam (UTC+7)

Cập nhật 16/11/2026 21:24 VN. Trạng thái tiến độ không thay thế cổng khoa học.
| Mốc / gate | Hạn VN | Trạng thái | Bằng chứng / còn thiếu |
|---|---|---|---|
| 4.0 đối chiếu | 16/11 | DONE | v25k: 118 refs đối chiếu; PREPARED vắng trong profile đã phân trang; 15 checkpoint code đã kiểm; receipt reconcile_v25k.json |
| M1 ears | 17/11 23:59 | AT RISK | E1/E2 terminal đã giữ raw; 10 continuation shards, E1 {'PREPARED': 3, 'RUNNING': 2}; E2 {'PREPARED': 5}; routing acceptance chờ |
| W3 full192 +16 repeats | 19/11 23:59 | DONE | aggregate r2 COMPLETE, 192 nguồn, 80 arm repeats / 2.960 values identical; pinned-reference FAD, hash và registry đã kiểm |
| W2 presence + attribution | 19/11 23:59 | AT RISK | Chờ adopted pairs và ngưỡng TRAIN; không dùng test để fit |
| M2 taxonomy | 19/11 23:59 | AT RISK | Chưa nhóm xác nhận; fallback ít hơn 3 nếu không đủ gate |
| W5 TRAIN replication | Sau R1 | AT RISK | FOCUS: chỉ collect job đã chạy, không mở gói mới; 154/154 nguồn có domain |
| A cutoff cho R1 | 19/11 18:00 | ON TRACK | Năm seed + 7 OFAT COMPLETE; 8/40 joint; runtime 62/62; chưa đủ importance |
| M3 R1 Markdown + PDF | 20/11 23:59 (hard) | ON TRACK | Nháp 6/13 trang; đã cập nhật seed/E1, chưa giao |
| Candidates v2 | Sau R1 | ON TRACK | Tạm đóng theo FOCUS; sau báo cáo ưu tiên giả thuyết có training, dùng TRAIN mới |
| G1 pilot WIN | 30/11 | ON TRACK | Chưa bắt đầu P; M02/M03/M05 KILL kế thừa; cần fresh TRAIN |
| G2 replication | 10/12 | ON TRACK | Chưa G1; nguồn mới, criteria và power khóa trước |
| G3 scale + FREEZE | 31/12 | ON TRACK | Chưa G2; forecast ≤60% remaining quota; holdout khóa |
| G4 official-test một lần | Sau G3 + F8 | AT RISK | F8 trống: KHÔNG chạy; manuscript ghi pending |
| G5 draft + reproducibility | 15/01/2027 (planning) | ON TRACK | Chưa method WIN; full manuscript/template/≥25 opened refs còn thiếu |

Fallback M1/M2 giữ nguyên gate AUC/swap/FA; single-family hiện diện=NA. M3 giao đúng hạn với gaps.

Tạm dừng theo người dùng 16/11/2026 21:27 VN: STOP đã đặt; dispatcher 78497 đã dừng. Job Kaggle giữ nguyên.

Dự báo lịch sử trước pause, không còn hiện hành; đã tính tại 16/11/2026 21:24 VN: aajayagh: 17/11 12:27 VN; lquangnhtt: 18/11 03:22 VN. Gồm continuation E1/E2; E3–E9 còn phải tính khi terminal.
