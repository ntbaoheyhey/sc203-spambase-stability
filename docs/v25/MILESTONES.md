# Mốc v25j — giờ Việt Nam (UTC+7)

Cập nhật 17/11/2026 10:06 VN — PAUSED_BY_USER. STOP đã đặt; dispatcher 28295 đã dừng, remote jobs giữ nguyên; không tự freeze.
| Mốc / gate | Hạn VN | Trạng thái | Bằng chứng / còn thiếu |
|---|---|---|---|
| 4.0 đối chiếu | 17/11 | DONE | 79 exact refs; không API error, terminal đã thu; dispatcher 28295 duy nhất/đúng worktree; E2 COMPLETE |
| M1 ears | 17/11 23:59 | DONE WITH GAPS | Đã chốt 17/11/2026 23:59:22 VN; E1–E9/E2m 40/40, không adopted pair; không gia hạn; m1_freeze.json |
| W3 full192 +16 repeats | 19/11 23:59 | DONE | aggregate r2 COMPLETE, 192 nguồn, 80 arm repeats / 2.960 values identical; pinned-reference FAD, hash và registry đã kiểm |
| W2 presence + attribution | 19/11 23:59 | ON TRACK | Gap đã chốt: không adopted pair, không đo presence; chờ W4/export ghi NA và lý do cho từng dòng |
| M2 taxonomy | 19/11 23:59 | ON TRACK | Bản nháp mô tả sẵn; sau freeze W4/export NA; không có nhóm xác nhận nếu pair rỗng |
| W5 TRAIN replication | Sau R1 | AT RISK | FOCUS: chỉ collect job đã chạy, không mở gói mới; 154/154 nguồn có domain |
| A cutoff cho R1 | 19/11 18:00 | AT RISK | 32 configs/11 joint; acceptance 9/9 + J15 probe PASS; recovery16 logical attempt 3 đã đóng gói, dự báo 4,68 giờ |
| M3 R1 Markdown + PDF | 20/11 23:59 (hard) | ON TRACK | Nháp 6/13 trang, no-vocal/32 configs rõ; hash/build/visual đạt; chưa giao |
| Candidates v2 | Sau R1 | ON TRACK | Tạm đóng theo FOCUS; sau báo cáo ưu tiên giả thuyết có training, dùng TRAIN mới |
| G1 pilot WIN | 30/11 | ON TRACK | Chưa bắt đầu P; M02/M03/M05 KILL kế thừa; cần fresh TRAIN |
| G2 replication | 10/12 | ON TRACK | Chưa G1; nguồn mới, criteria và power khóa trước |
| G3 scale + FREEZE | 31/12 | ON TRACK | Chưa G2; forecast ≤60% remaining quota; holdout khóa |
| G4 official-test một lần | Sau G3 + F8 | AT RISK | F8 trống: KHÔNG chạy; manuscript ghi pending |
| G5 draft + reproducibility | 15/01/2027 (planning) | ON TRACK | Chưa method WIN; full manuscript/template/≥25 opened refs còn thiếu |

Fallback M1/M2 giữ nguyên gate AUC/swap/FA; single-family hiện diện=NA. M3 giao đúng hạn với gaps.


Dự báo lịch sử trước pause, không còn hiện hành: Giả định dự báo CPU tại 17/11/2026 09:57 VN: aajayagh: 17/11 11:15 VN; lquangnhtt: 17/11 13:17 VN. 1,9 giờ/shard, 5 CPU/account; chưa cộng API hoặc analysis.
