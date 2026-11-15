# Đối chiếu D-0 — v25

| Mục | Trạng thái | Bằng chứng / còn thiếu |
|---|---|---|
| S1 | DONE | commit 2264b01fb2; docs/v24/STATE.md |
| S2 | DONE | DISK_AUDIT.md; chưa xóa file |
| S3 | DONE | STATE.md; pull up-to-date |
| Inventory 0b.a | DONE | INVENTORY.md; eight refreshed inventories, owned/shared, quota |
| L0.1 | DONE | PIPELINE_MAP.md; K0 source slot to extend when found |
| L0.2 | DONE | LIT_DIAGNOSIS.md; 21 opened sources, explicit retrieval limits |
| L0.3 | DONE | RESEARCH_PLAYBOOK.md; R3 còn ba ví dụ phụ thuộc kết quả thật |
| L0.4 | DONE | CASE_STUDIES.md; six opened papers, explicit limits and ten patterns |
| L0.5 | DONE | L0_QUIZ.md: 12 questions, code/paper evidence |
| L0.6 | DONE | IDEA_BANK.md; 12 rows, no method run or novelty claim |
| T0 | DONE | ENGINE_CHECK.md: parity 32/32 PASS; 200 items/mode throughput; pinned precision 64 nguồn COMPLETE, CI source-bootstrap; EXACT mặc định |
| T1 | DONE | learn/T1.md; CLI + synthetic tests PASS trên Kaggle; TOOLKIT.md; limitations ghi rõ |
| T2 | DONE | learn/T2.md; CLI + synthetic tests PASS trên Kaggle; TOOLKIT.md; limitations ghi rõ |
| T3 | DONE | learn/T3.md; CLI + synthetic tests PASS trên Kaggle; TOOLKIT.md; limitations ghi rõ |
| T4 | IN PROGRESS | learn/T4.md; 2/2 Python tests PASS; 3 synthetic items; r4 ERROR locator sau offline/audio checks; LISTENING_KIT.md + private dryrun ZIP; chờ R1 manual |
| T5 | IN PROGRESS | DETECTOR_SYNTHETIC.md; r2 COMPLETE7/7unit+CLI PASS,1 registry row; 5/5featurefixtures PASS;40vocal cohort khóa;assetsr1 ERROR/bootstrap,r2 PREPARED;full AUC pending |
| T6 | DONE | T6_VOCAL_LABELS.md; 1000test +198train hash-verified; train119/57/22vocal/no_vocal/ambiguous; K1 cohort12 và A64 đã khóa |
| T7 | DONE | learn/T7.md; CLI; retry/conflict/hash fixture PASS trên Kaggle t7-registry-r1 |
| T8 | IN PROGRESS | learn/T8.md; H-T8; parity50 QUEUED; chưa kết quả, pinned vẫn mặc định |
| K0 | DONE | K0_PROVENANCE.md: 20/20items,40/40regions EXACT>.999; 5600headers/scorer hashes; Table1/listened set UNRESOLVED theo closure v25d |
| K1 | IN PROGRESS | learn/K1.md + H-K1a–d; k1_train12.json khóa12nguồn/24items; stage COMPLETE/hash;inference4arms QUEUED;scoring/kit code đã viết;metadata23500train xác nhận0source có90s |
| A | IN PROGRESS | learn/A.md;H-A1–7;cohort64 khóa32/32 cân bằng5groups;CPU stage64 COMPLETE/hash;owner-local staging để chia8accounts;pilot4×29 chưa chạy;sweep chưa chạy |
| W1 | IN PROGRESS | learn/W1.md; H-W1sample; CPU sample job chuẩn bị; chưa có sample192 hay audio mới |
| W2 | NOT STARTED | Chưa có kết quả; phụ thuộc theo REQUEST.md §5 |
| W3 | NOT STARTED | Chưa có kết quả; phụ thuộc theo REQUEST.md §5 |
| W4 | NOT STARTED | Chưa có kết quả; phụ thuộc theo REQUEST.md §5 |
| W5 | NOT STARTED | Chưa có kết quả; phụ thuộc theo REQUEST.md §5 |
| R1 | NOT STARTED | Chưa có kết quả; phụ thuộc theo REQUEST.md §5 |
| R2 | NOT STARTED | Chưa có kết quả; phụ thuộc theo REQUEST.md §5 |
| R3 | NOT STARTED | Chưa có kết quả; phụ thuộc theo REQUEST.md §5 |

Các mốc 14–22/11 trong REQUEST.md §6 ánh xạ đầy đủ vào bảng này. DONE của v24 WP0/WP1 và kết quả cũ được kế thừa, không tính lại.

HARD_STOP_SCOPE đã resolved by user resume 2026-11-15; BLOCKED.md. Đây là lịch sử lúc dừng; đã được supersede: L0 DONE, T0 acceptance COMPLETE và precision scorer r1 bị từ chối trước compute (15/11).

Pause 2026-11-15T05:27:43.717827+00:00: PAUSED_BY_USER; T0 core nháp, chưa acceptance; không đổi mục nào thành DONE.

Resume: resolved by user 2026-11-15 14:05. STOP đã lưu và gỡ; không thay trạng thái khoa học nào thành DONE. S2/S3 là kiểm tra bắt buộc mỗi phiên, đã kiểm lại disk/pull.

Tiếp tục 2026-11-15T08:16:37.754770+00:00: người dùng yêu cầu tiếp tục sau handoff; không STOP, pull up-to-date. T0 scorer r1 SUBMISSION_REJECTED do private input chưa được mount; chưa job v25 nào đang chạy theo manifest. Không suy từ trạng thái PREPARED cũ rằng scoring đã chạy.

Tiếp tục goal sau bàn giao 15/11: T0 scorer r2 COMPLETE và nhập128 rows (registry1596); train-c-batch-r1 xác nhận ERROR sau49 records, assertion header item50 chưa in giá trị. T4 r2 bị từ chối mount trước compute; r3 chưa gửi. Không suy từ header r1 rằng dataset hỏng hoặc tự thay cohort.

Tiếp tục goal 2026-11-15T10:24:35.089728+00:00: lượt trước chỉ bàn giao (no progress); đã kiểm lại job, T5r2 COMPLETE và7hash PASS, registry1597. Train staging r3 RUNNING; metadata K0 s14 chỉ ra dataset input thuộc owner. T4r4 vẫn chưa có ngoại lệ được chấp thuận.

Tiếp tục v25c: REQUEST đã thay bằng nguyên văn prompt mới; ưu tiên K0/T4r4/train/T5/K1/T8/A. Ngoại lệ r4 được người dùng cấp trong §0b.
