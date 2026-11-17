# Mốc v25j — giờ Việt Nam (UTC+7)

Cập nhật 17/11/2026 09:13 VN. Trạng thái tiến độ không thay thế cổng khoa học.
| Mốc / gate | Hạn VN | Trạng thái | Bằng chứng / còn thiếu |
|---|---|---|---|
| 4.0 đối chiếu | 17/11 | DONE | 75 exact refs, terminal đã thu; dispatcher 28295 duy nhất, đúng worktree; E2 đã thông |
| M1 ears | 17/11 23:59; hard cut 18/11 11:59 | ON TRACK | Coverage E1–E9 40/40; E6/E8/E9 aggregate COMPLETE, chưa pair; E1/E3/E4/E5 retry 2 và E2/E7 aggregate sẵn sàng |
| W3 full192 +16 repeats | 19/11 23:59 | DONE | aggregate r2 COMPLETE, 192 nguồn, 80 arm repeats / 2.960 values identical; pinned-reference FAD, hash và registry đã kiểm |
| W2 presence + attribution | 19/11 23:59 | AT RISK | Chờ adopted pairs và ngưỡng TRAIN; không dùng test để fit |
| M2 taxonomy | 19/11 23:59 | AT RISK | Chưa nhóm xác nhận; fallback ít hơn 3 nếu không đủ gate |
| W5 TRAIN replication | Sau R1 | AT RISK | FOCUS: chỉ collect job đã chạy, không mở gói mới; 154/154 nguồn có domain |
| A cutoff cho R1 | 19/11 18:00 | ON TRACK | Năm seed + 15 OFAT, 8/40 joint đã phân tích; batch 16 joint đóng gói; scores {'COMPLETE': 68, 'PREPARED': 10, 'RUNNING': 10} |
| M3 R1 Markdown + PDF | 20/11 23:59 (hard) | ON TRACK | Nháp 6/13 trang, build/hash khớp; xem lại trang 3/4/6/7; stereo/generator/seed đã bổ sung, chưa giao |
| Candidates v2 | Sau R1 | ON TRACK | Tạm đóng theo FOCUS; sau báo cáo ưu tiên giả thuyết có training, dùng TRAIN mới |
| G1 pilot WIN | 30/11 | ON TRACK | Chưa bắt đầu P; M02/M03/M05 KILL kế thừa; cần fresh TRAIN |
| G2 replication | 10/12 | ON TRACK | Chưa G1; nguồn mới, criteria và power khóa trước |
| G3 scale + FREEZE | 31/12 | ON TRACK | Chưa G2; forecast ≤60% remaining quota; holdout khóa |
| G4 official-test một lần | Sau G3 + F8 | AT RISK | F8 trống: KHÔNG chạy; manuscript ghi pending |
| G5 draft + reproducibility | 15/01/2027 (planning) | ON TRACK | Chưa method WIN; full manuscript/template/≥25 opened refs còn thiếu |

Fallback M1/M2 giữ nguyên gate AUC/swap/FA; single-family hiện diện=NA. M3 giao đúng hạn với gaps.


Giả định dự báo CPU tại 17/11/2026 09:13 VN: aajayagh: 17/11 11:33 VN; lquangnhtt: 17/11 13:49 VN. 1,9 giờ/shard, 5 CPU/account; chưa cộng độ trễ API và audit seed ngắn.
