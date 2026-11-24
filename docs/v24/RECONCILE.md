# Đối chiếu D-0 — v24

| WP | Trạng thái | Bằng chứng / điều kiện còn thiếu |
|---|---|---|
| WP0 | DONE | Pause archive commit 711ee3037d; pull --ff-only 14/11 up-to-date; audit mới + STATE/RECONCILE/BLOCKED; commit/push cùng bước này. |
| WP1 | DONE | F0_COLLECTED.md và PARETO_COLLECTED.md: 2 COMPLETE, 2 CANCEL_ACKNOWLEDGED; gate/frontier chưa có vì thiếu kết quả/đầu vào. |
| WP2 | IN PROGRESS | Đã tìm các dataset input run7000 riêng tư; chuẩn bị rule và job HTDemucs, chưa gửi GPU. |
| WP3 | NOT STARTED | Phụ thuộc WP2; chưa lấy mẫu, chưa nghe. |
| WP4 | NOT STARTED | Phụ thuộc sample và 5 phiên bản audio. |
| WP5 | NOT STARTED | Chưa có metrics/detectors_192.csv. |
| WP6 | NOT STARTED | Chưa phát kit và chưa có nhãn người. |
| WP7 | NOT STARTED | Chỉ scale sau validation; không coi chưa có nhãn là detector không đạt. |
| WP8 | NOT STARTED | Chưa có báo cáo cuối/PDF. |
| WP9 | NOT STARTED | Chỉ chạy khi mọi WP trên chờ người. |

Các phần DONE của v21–v23 (baseline fgd-dev và Phase R) được tái sử dụng; không chạy lại.
