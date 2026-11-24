# AUTO_AUDIT v8 — đang thực hiện, chưa đóng gói cuối

Ngày 07/11/2026; đây là bản audit tiến độ, không phải tuyên bố hoàn tất R1–R4.
Bảng snippet 1: **chưa đủ dữ liệu để phán**.
Bảng snippet 2: **chưa đủ dữ liệu để phán**.
Bảng snippet 3: **chưa đủ dữ liệu để phán**.
Scale-up: chưa chọn để thực hiện; S1 dẫn đầu rubric sơ bộ 10/15, chờ R2 và gate F.
GPU đã hạch toán: **23.693539570463336/60 T4-giờ**; chưa gửi GPU v8, gate 58, dự phòng 2.
NEEDS_HUMAN: nghe thử/tuyển người; dữ liệu và exact evaluation list full song/piano/RemFX nếu muốn mở rộng.
BLOCKERS: thiếu dữ liệu full song/piano/RemFX; upload s1 bị ngắt đang được khôi phục cùng ref. B3 tải input đã giải quyết, đủ 474/474.
Chưa có quyết định ngoài quy tắc cần nhóm trả lời để nối phần tự động hiện tại.

## Công việc và mức công nhận

| Giai đoạn | Đã làm và bằng chứng | Chưa làm/chưa được công nhận |
| --- | --- | --- |
| R1 | Đối chiếu bài/upstream; REPRO_MATRIX và PREREG khóa SHA256. Cohort 474 nguồn/19 thuộc tính. Kiểm trích số độc lập trong r1-independent-check.json. | Tái lập full test, full song, piano, RemFX và mọi baseline ngoài SonicMaster/copy-input không thuộc kết quả đã có. |
| R2 | Đủ 474/474 input, hai shard đã kiểm local; hai gói private đang upload. Runner, budget, thu hồi, CPU replay, registry audit, bootstrap và report đã chuẩn bị; launcher nối receipt s1 với driver R2. | Chưa có GPU submission hoặc metric R2 được công nhận ở lần cập nhật này. Chưa phán bảng, chưa có CI R2. |
| R3 | Mười nguồn nghiên cứu 2024–2026 và nguồn CORE đã mở; bốn ứng viên được chấm sơ bộ. Receipt r3-preliminary-check.json kiểm lại rubric. | Chưa chọn E vì chưa có R2; điểm sơ bộ không phải quyết định thực nghiệm. S2/S3 train vẫn future work. |
| R4 | Cập nhật báo cáo v5, đối chiếu bốn tiêu chí TA, khôi phục nhật ký/handoff và draft PR #4. | Chưa thực hiện E, chưa tạo gói nghe thử, chưa có registry-check R2 hoặc khóa gói cuối. |

## Ngân sách và quyết định tự động

Ledger hiện hành: `outputs/v8_20261107T051659Z/budget-ledger.json`; mở đầu 23.693539570463336 T4-giờ từ F1, attempts v8 còn rỗng. Quyết định nâng trần 60/giữ 2 đã được lưu trong cap-amendment.json và A12; prompt cũ người dùng gửi lại ngày 07/11 có SHA256 trùng nguyên bản, chỉ là nhắc context, không thu hồi amendment.

Mọi quyết định có nhật ký tại `DECISIONS.md`: D0 khởi động; D1 trần phase; D2 cohort/hai recipe FAD; D3 adapter mono; D5 driver có gate; D6 tạm dừng; D7 tiếp tục sau lỗi kết nối và một recovery upload cùng ref. Không bật driver B3 hoặc lịch cũ, không dùng quota tài khoản để nâng trần khoa học.

## Kiểm chứng độc lập và tính toàn vẹn

- R1: r1-independent-check.json và r1-lock.json; các hash còn đúng tại lần tiếp tục.
- Adapter mono: bảo toàn byte FLAC, chỉ lặp mẫu thành L/R trong bộ nhớ; audio-adapter-lock.json còn đúng. Không thay cohort, metric hoặc PREREG.
- Mã quyết định/aggregate: r2-analysis-code-lock.json còn đúng; bảy test v8 đạt lại. Năm test mới xác minh recovery không gửi trùng, kiểm owner inventory nhiều trang, private control và giữ intent.
- CPU replay R2: 24/474 nguồn đã chọn trước kết quả, seed 8205. **Chưa chạy**; test mã và kiểm hash không thay cho replay metric.
- Registry audit/analysis orchestration: chín test mới đạt, gồm fixture đủ 474 nguồn/1422 dòng, phát hiện đổi artifact, thiếu/trùng coverage, STOP, lỗi driver, resume và redact log. Mã mới không thay source đã khóa; chưa có registry-check thật vì R2 chưa chạy.
- Cohort metadata: mỗi row giữ nguyên từ catalog official; 38 ô đếm thuộc tính được tính lại độc lập. `COHORT_DIAGNOSTIC.md` báo sai khác thành phần mẫu, không coi đây là nguyên nhân đã giải thích mismatch hoặc đổi trọng số phán bảng.
- B2/F1: ta-evidence-inputs.json kiểm lại SHA256/số dòng của 13 registry với registry-check cũ: 3264 dòng sweep và 384 dòng metric bổ sung. Không gọi đây là replay mới.
- Bootstrap: benchmark trên dữ liệu tổng hợp chỉ ước lượng thời gian CPU; không tạo score hoặc kết luận R2 và không thay số lần bootstrap đã khóa.

## Bằng chứng vận hành và giới hạn còn mở

`resume-current-session.json` liên kết khóa, test và tiến trình được nhận lại từ chat lỗi kết nối. S1 có build/upload-intent cũ; reconcile-current-session.json và receipt reconcile theo thời gian xác nhận private control ready và target chưa có trong toàn bộ owner inventory. upload-recovery-1-intent.json khóa đúng một lần tiếp tục, cùng dataset ref, không xóa intent hoặc build. Chỉ receipt verified.json mới cho phép gửi GPU.

BLOCKERS và NEEDS_HUMAN là danh sách hiện hành. Không nhận định mismatch trước khi có số; không dùng score chưa kiểm để quyết định F/E. Các log cũ có đường dẫn tuyệt đối phải được xuất bản bản redact kèm hash nguồn khi đóng gói; không ghi đè log gốc hoặc đưa audio/model/token lên git.

Bốn tiêu chí TA và file/dòng registry: `TA_EVIDENCE.md`. Draft PR #4 đã cập nhật theo v8 và giữ draft. Audit này cần được cập nhật sau mỗi giai đoạn được công nhận; chưa có hash khóa cuối vì công việc còn chạy.
