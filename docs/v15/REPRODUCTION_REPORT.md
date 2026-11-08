# R2 — trạng thái tái lập v15

## Verified

Phạm vi đã khóa: **partial reproduction on the locked 474-source cohort**. Hiện verdict toàn cohort vẫn **unavailable**; không có shard R2 mới hoàn tất và không có T4-hour R2 mới phát sinh. WS4 có GPU riêng, đã đối soát dưới đây.

| Shard / route | Thiết bị | Trạng thái | Bằng chứng |
|---|---|---|---|
| s1 old ref, aajayagh | Kaggle T4 | BLOCKED: 403 đã xác minh ở v14 | docs/v14/REPRODUCTION_REPORT.md |
| s1 new ref, aajayagh | Kaggle T4 | BLOCKED: owner listing không tìm thấy dataset; quyền create lần 2 để trống | outputs/v15_20261107T234821Z/s1-reconcile/owner-list-endpointfix-result.json; outcome.json |
| s2 new private ref, lquangnhtt | Kaggle T4 | Create HTTP200; metadata verify HTTP403; dừng nhánh, chưa xác minh remote hash, chưa submit | outputs/v15_20261107T234821Z/new-private-s2/verify-result.json |
| R2-alt MPS | Mac MPS | Không được phép cast float32 vì trường quyền trống | outputs/v15_20261107T234821Z/r2-alt-decision.json |
| CPU pilot v14 | Mac CPU | Chỉ 2/8 equivalence; không phải R2 hoặc check 8/8 | docs/v14/REPRODUCTION_REPORT.md |

S1: đã đối chiếu client/API và tái hiện lỗi offline. Legacy UploadFile không tương thích ApiDatasetNewFile; wrapper có mock tests. **Traceback gốc không được lưu ở v14**; traceback tái hiện được ghi nhãn, không giả là bản gốc. Intent v14 đã tiêu thụ; không create lại. S2: local archive byte-identical được upload bằng tài khoản đã cho phép; 403 không được retry, không né bằng đổi token/call. Intents và receipts được giữ nguyên.

| Bảng phân tích yêu cầu | Kaggle | Mac DEVICE DEVIATION | Verdict |
|---|---|---|---|
| Reproduction metrics toàn 474 | Chưa có đủ hai shard | Không chạy | unavailable |
| P1-full 329 train+val / Pareto / oracle | Chưa có R2 | Không chạy | unavailable |
| M3 full / FROZEN_SELECTION | Gate P1 chưa đạt | Không chạy | unavailable |
| Test83 một lần | Chưa freeze hợp lệ | Không chạy | unavailable |

Ledger sau WS4: aajayagh 22.236671547642; lquangnhtt 1.798061311352; tổng 24.034732858994/60 T4-h, gate58. Hai lượt Apollo có freshquota/gate và intent riêng; chi phí WS4 0.341193288531 T4-h. R2 không có submission mới. Xem registry/v15-gpu-ledger.jsonl và báo cáo SECOND_MODEL.md. Không dùng snapshot quota cũ để cấp quyền mới. Không đọc hoặc dùng các tài khoản khác trên Mac.

SonicMaster CPU cho bộ nghe sử dụng nguồn mới riêng; Apollo và DSP trên validation64 là WS4. Không dùng chúng để đổi nhãn R2 thành đã hoàn tất.

## Assumed

Dataset s2 có thể tồn tại sau createHTTP200, nhưng chưa đọc được metadata và hash nên không xác nhận khả dụng. Không giả định GPU quota còn nguyên sau snapshot lịch sử. Phần chặn cần quyền hoặc trạng thái dịch vụ thay đổi, không thể giải quyết bằng đoán.
