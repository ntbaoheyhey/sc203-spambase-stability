# Đối chiếu D-0 — v24

| WP | Trạng thái | Bằng chứng / điều kiện còn thiếu |
|---|---|---|
| WP0 | DONE | Pause archive commit 711ee3037d; pull --ff-only 14/11 up-to-date; audit mới + STATE/RECONCILE/BLOCKED; commit/push cùng bước này. |
| WP1 | IN PROGRESS | Có output metadata từ phiên trước; sẽ poll 4 refs đúng một lần trong phiên 14/11, chỉ thu log/kết quả nhỏ. |
| WP2 | NOT STARTED | Chưa có vocal_labels.csv; rule cố định trong prompt. |
| WP3 | NOT STARTED | Phụ thuộc WP2; chưa lấy mẫu, chưa nghe. |
| WP4 | NOT STARTED | Phụ thuộc sample và 5 phiên bản audio. |
| WP5 | NOT STARTED | Chưa có metrics/detectors_192.csv. |
| WP6 | NOT STARTED | Chưa phát kit và chưa có nhãn người. |
| WP7 | NOT STARTED | Chỉ scale sau validation; không coi chưa có nhãn là detector không đạt. |
| WP8 | NOT STARTED | Chưa có báo cáo cuối/PDF. |
| WP9 | NOT STARTED | Chỉ chạy khi mọi WP trên chờ người. |

Các phần DONE của v21–v23 (baseline fgd-dev và Phase R) được tái sử dụng; không chạy lại.
