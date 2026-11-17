# Mốc v25j — giờ Việt Nam (UTC+7)

Cập nhật 17/11/2026 09:33 VN. Trạng thái tiến độ không thay thế cổng khoa học.
| Mốc / gate | Hạn VN | Trạng thái | Bằng chứng / còn thiếu |
|---|---|---|---|
| 4.0 đối chiếu | 17/11 | DONE | 82 exact refs trực tiếp, terminal đã thu; dispatcher 28295 duy nhất/đúng worktree; E2 COMPLETE |
| M1 ears | 17/11 23:59 | READY FOR FREEZE | E1–E9/E2m aggregate đủ 40; không pair ở cả hai miền; không cần gia hạn; m1_review_complete.json, chưa frozen |
| W3 full192 +16 repeats | 19/11 23:59 | DONE | aggregate r2 COMPLETE, 192 nguồn, 80 arm repeats / 2.960 values identical; pinned-reference FAD, hash và registry đã kiểm |
| W2 presence + attribution | 19/11 23:59 | AT RISK | Chờ adopted pairs và ngưỡng TRAIN; không dùng test để fit |
| M2 taxonomy | 19/11 23:59 | ON TRACK WITH GAPS | Bản nháp mô tả sẵn; sau freeze chạy W4/export NA, không có nhóm xác nhận nếu pair rỗng |
| W5 TRAIN replication | Sau R1 | AT RISK | FOCUS: chỉ collect job đã chạy, không mở gói mới; 154/154 nguồn có domain |
| A cutoff cho R1 | 19/11 18:00 | ON TRACK | 28 configs/8 joint đã phân tích; 16 joint sửa route + O05/3 joint đóng gói; score states {'COMPLETE': 73, 'RUNNING': 10, 'PREPARED': 5} |
| M3 R1 Markdown + PDF | 20/11 23:59 (hard) | ON TRACK | Nháp 6/13 trang, seed/stereo audit và full40 đã thêm; hash/build/visual đã kiểm, chưa giao |
| Candidates v2 | Sau R1 | ON TRACK | Tạm đóng theo FOCUS; sau báo cáo ưu tiên giả thuyết có training, dùng TRAIN mới |
| G1 pilot WIN | 30/11 | ON TRACK | Chưa bắt đầu P; M02/M03/M05 KILL kế thừa; cần fresh TRAIN |
| G2 replication | 10/12 | ON TRACK | Chưa G1; nguồn mới, criteria và power khóa trước |
| G3 scale + FREEZE | 31/12 | ON TRACK | Chưa G2; forecast ≤60% remaining quota; holdout khóa |
| G4 official-test một lần | Sau G3 + F8 | AT RISK | F8 trống: KHÔNG chạy; manuscript ghi pending |
| G5 draft + reproducibility | 15/01/2027 (planning) | ON TRACK | Chưa method WIN; full manuscript/template/≥25 opened refs còn thiếu |

Fallback M1/M2 giữ nguyên gate AUC/swap/FA; single-family hiện diện=NA. M3 giao đúng hạn với gaps.


Giả định dự báo CPU tại 17/11/2026 09:33 VN: aajayagh: 17/11 11:15 VN; lquangnhtt: 17/11 13:17 VN. 1,9 giờ/shard, 5 CPU/account; chưa cộng độ trễ API.
