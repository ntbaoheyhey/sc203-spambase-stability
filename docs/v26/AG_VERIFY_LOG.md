# Kiểm chứng output Antigravity

## 17/11/2026 — AGR-00 / AG_LEARNING_NOTES.md
Import: `ag_import/20261117/AG_LEARNING_NOTES.md`, SHA256 `03a4dcf835e4ec1837b28b2ad836e3a0aacc69f6728ca8c8ff2870580e97fec4`.
Chọn ngẫu nhiên có thể tái hiện: `random.Random(int(sha256[:16],16)).sample(range(1,7),3)` → Q3, Q5, Q4. Đã mở trực tiếp source ghim trong worktree sau import; đây là kiểm metadata/code, không compute khoa học.

| Claim | Đã kiểm | Verdict |
|---|---|---|
| Q3: pooled train first-third giữ25%, infer zero/CFG | `U/official_model.py:524–531` đúng cơ chế train; infer thực tế :421–426, đoạn trích AG đánh số422–427 bị lệch1. | FAIL về file:line chính xác; cơ chế đã tự xác minh, chỉ dùng cơ chế với dòng sửa. |
| Q5: clamp trước carry, clamp dòng166 | `U/infer_single.py:163–170`: clamp thực tế165, tail169, encode170; comment164. Fullsong :255–260 không clamp. | FAIL citation/numbered quotation; quan hệ clamp→carry PASS khi tự mở nguồn. |
| Q4: ptload_batch empty prompt/100 Euler | `U/inference_ptload_batch.py:277–293`: text rỗng277, steps100 tại284, Euler292. | PASS. |

Quy tắc sử dụng: file có FAIL nên không tiếp nhận nhãn “all6 verified”; chỉ dùng claims đã tự kiểm ở bảng trên. Không kế thừa venue2027 hoặc kết luận “giảm nghiêm trọng”. Decode645×2048 cần trace/model config, không chỉ hai dòng gọi encode/decode. `U/` = `outputs/v25/provenance/upstream/`. Đã gửi yêu cầu sửa qua AG_REQUESTS (không ghi vào thư mục Antigravity).
