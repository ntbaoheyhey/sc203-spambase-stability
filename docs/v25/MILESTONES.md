# Mốc v25j — giờ Việt Nam (UTC+7)

Cập nhật 2026-11-16T03:07:28.148119+00:00. PAUSED theo yêu cầu người dùng 2026-11-16T03:14:17.520528+00:00; dispatcher đã dừng, remote jobs giữ nguyên. Trạng thái là tiến độ, không thay thế cổng khoa học.
| Mốc / gate | Hạn VN | Trạng thái | Bằng chứng / còn thiếu |
|---|---|---|---|
| 4.0 đối chiếu | 16/11 08:40 | DONE | session36633 ancestor; HEADremote verified; GPU['61017']/CPU['61010'] mỗi loại1; cap31.186251956944446/32 |
| M1 ears | 17/11 23:59 | AT RISK | full40 {'RUNNING': 9}; ASRr3 RUNNING; E2m pilot RUNNING; no-vocal assets COMPLETE |
| W3 full192 +16 repeats | 19/11 23:59 | ON TRACK | {'RUNNING': 5, 'PREPARED': 3}; aggregate chờ8shards |
| W2 presence + attribution | 19/11 23:59 | AT RISK | Chờ adopted pairs và ngưỡng TRAIN; không dùng test để fit |
| M2 taxonomy | 19/11 23:59 | AT RISK | Chưa nhóm xác nhận; fallback ít hơn 3 nếu không đủ gate |
| W5 TRAIN replication | 19/11 hoặc ngay sau R1 | AT RISK | Chờ adopted pairs; Phase R/fgd-dev là cohort replication |
| A cutoff cho R1 | 19/11 18:00 | AT RISK | 5/40joint analyzed; O00 chờp10+4reuse; chưaOFAT/fANOVA/H-A1–7 |
| M3 R1 Markdown + PDF | 20/11 23:59 (hard) | ON TRACK | Bản nháp10trang đãrender; chưaM3, chờM1/W2/W3/A/candidatesv2/figures |
| Candidates v2 | Cùng M3 | ON TRACK | ≥12 candidates, ≥4 mới, ≥3 families; phụ thuộc M2/M3 TRAIN evidence |
| G1 pilot WIN | 30/11 | ON TRACK | Chưa bắt đầu P; M02/M03/M05 KILL kế thừa; cần fresh TRAIN |
| G2 replication | 10/12 | ON TRACK | Chưa G1; nguồn mới, criteria và power khóa trước |
| G3 scale + FREEZE | 31/12 | ON TRACK | Chưa G2; forecast ≤60% remaining quota; holdout khóa |
| G4 official-test một lần | Sau G3 + F8 | AT RISK | F8 trống: KHÔNG chạy; manuscript ghi pending |
| G5 draft + reproducibility | 15/01/2027 (planning) | ON TRACK | Chưa method WIN; full manuscript/template/≥25 opened refs còn thiếu |

Fallback M1/M2 giữ nguyên gate AUC/swap/FA; single-family hiện diện=NA. M3 giao đúng hạn với gaps.
