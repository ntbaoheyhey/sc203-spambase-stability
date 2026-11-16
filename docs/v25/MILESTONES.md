# Mốc v25j — giờ Việt Nam (UTC+7)

Cập nhật 16/11/2026 17:14 VN. Trạng thái tiến độ không thay thế cổng khoa học.
| Mốc / gate | Hạn VN | Trạng thái | Bằng chứng / còn thiếu |
|---|---|---|---|
| 4.0 đối chiếu | 16/11 | DONE | v25k: 118 refs đối chiếu; PREPARED vắng trong profile đã phân trang; 15 checkpoint code đã kiểm; receipt reconcile_v25k.json |
| M1 ears | 17/11 23:59 | AT RISK | full40 {'RUNNING': 9}; ASRr3 COMPLETE; E2m pilot COMPLETE; no-vocal assets COMPLETE |
| W3 full192 +16 repeats | 19/11 23:59 | DONE | aggregate r2 COMPLETE, 192 nguồn, 80 arm repeats / 2.960 values identical; pinned-reference FAD, hash và registry đã kiểm |
| W2 presence + attribution | 19/11 23:59 | AT RISK | Chờ adopted pairs và ngưỡng TRAIN; không dùng test để fit |
| M2 taxonomy | 19/11 23:59 | AT RISK | Chưa nhóm xác nhận; fallback ít hơn 3 nếu không đủ gate |
| W5 TRAIN replication | Sau R1 | AT RISK | FOCUS: chỉ collect job đã chạy, không mở gói mới; 154/154 nguồn có domain |
| A cutoff cho R1 | 19/11 18:00 | ON TRACK | 8/40 joint + O00; runtime 62/62; seed floor/OFAT còn thiếu. Forecast có điều kiện ở dưới |
| M3 R1 Markdown + PDF | 20/11 23:59 (hard) | ON TRACK | PDF nháp 6 trang chính/13 trang tổng; chờ tai máy, attribution, W3 và Phase A |
| Candidates v2 | Sau R1 | ON TRACK | Tạm đóng theo FOCUS; sau báo cáo ưu tiên giả thuyết có training, dùng TRAIN mới |
| G1 pilot WIN | 30/11 | ON TRACK | Chưa bắt đầu P; M02/M03/M05 KILL kế thừa; cần fresh TRAIN |
| G2 replication | 10/12 | ON TRACK | Chưa G1; nguồn mới, criteria và power khóa trước |
| G3 scale + FREEZE | 31/12 | ON TRACK | Chưa G2; forecast ≤60% remaining quota; holdout khóa |
| G4 official-test một lần | Sau G3 + F8 | AT RISK | F8 trống: KHÔNG chạy; manuscript ghi pending |
| G5 draft + reproducibility | 15/01/2027 (planning) | ON TRACK | Chưa method WIN; full manuscript/template/≥25 opened refs còn thiếu |

Fallback M1/M2 giữ nguyên gate AUC/swap/FA; single-family hiện diện=NA. M3 giao đúng hạn với gaps.

Giả định dự báo CPU tại 16/11/2026 17:14 VN: aajayagh: 55 shard, 5 slots sau 16/11 17:14, dự kiến xong 17/11 14:08 VN; lquangnhtt: 15 shard, 5 slots sau 16/11 21:42, dự kiến xong 17/11 03:24 VN. 1,9 giờ/wave; chưa cần GPU-session lever.
Dispatcher v25k: 42642 vừa dừng ở guard HTTP 403; chuẩn bị restart duy nhất sau commit.
