# Kế hoạch v16 — owner Codex

Ưu tiên B1 core. D1 trước07:30 VN09/11; tiếp tục đến20:00 VN09/11 rồi FinalZ.

| WS | Công việc | ETA VN | Phụ thuộc |
|---|---|---|---|
| 0 | inventory, protocol, bàn giao | 23:50 08/11 | không |
| 1 | ingest/hash, tải5600WAV, overlap, clipping, FAD, bootstrap | 03:00 09/11 | endpoint Kaggle đọc được |
| 2 | >=15 nguồn toàn văn mới, >=8 từ2024–2026, quyết định novelty | 04:00 09/11 | nguồn công khai |
| 3 | Step0, parity, B1-0/C và comparators | 06:30 09/11 | WAV verified, prereg committed |
| 4 | official-val S/V; tận dụng cache khớp, T4<=1h hoặc MPS | 04:00 09/11 | ledger/quota trước T4 |
| 5 | val-only selection, importance, freeze rồi test1lần | 18:00 09/11 | G-R, Step0, WS4 |
| 6 | C-oracle/B1-learned/B2design | lúc core chờ | G-R, ngân sách, official train/val |
| 7 | bộ nghe có B1 và QA | 07:00 09/11 | B1 artifacts |
| 8 | addendum <=4trang, QA, push | 07:30 09/11 | kết quả xác minh; báo thật blocker |
| 9 | hoàn thiện paper/backlog, FinalZ | 20:00 09/11 | không dừng sớm |

Verified: các controller v15 đã hoàn tất; không kill/duplicate. Assumed: ETA tính toán phụ thuộc download và parity, không cam kết kết quả dương.
