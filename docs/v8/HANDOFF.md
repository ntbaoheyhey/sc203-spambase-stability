# Handoff v8-AUTO — ĐANG TIẾP TỤC

## Trạng thái nối việc đã kiểm lúc 07:44 UTC (14:44 Việt Nam)

- Tải xong **474/474 nguồn**, blocked=0; downloader đã kết thúc. Cả `inputs/verification-s1.json` và `verification-s2.json` đều verified, mỗi shard 237 nguồn/474 FLAC. Không chạy lại downloader.
- Uploader recovery s1 PID 99120 vẫn sống, giữ đúng upload-recovery-1-intent. Uploader s2 PID 4531 (con helper 99579) vẫn sống. Offset đọc local lần lượt 1.172.062.208/3.151.064.995 và 781.369.344/3.121.148.054 byte; đây **không** phải xác nhận byte server nhận. Chưa có upload.json/verified.json, chưa gửi GPU v8.
- Launcher `resume_after_upload.py` PID 9210 đã chạy từ 07:34 UTC, log `resume-after-upload.log`. Nó chờ uploader s1 nhả khóa, đóng receipt input-preparation còn thiếu, kiểm private dataset/hash/budget rồi gọi đúng một driver R2 đã khóa. Không bật launcher hoặc driver thứ hai.
- Driver `continue_analysis.py` PID 11544, session 23840, đã chạy từ 07:46 UTC; log `continue-analysis.log`. Chỉ sau hai shard verified mới audit 1422 dòng, chạy sáu tác vụ FAD bootstrap (tối đa hai CPU process), aggregate và report đã khóa. Không gọi upload/GPU/E trong driver analysis, không bật bản thứ hai. Chín test mới đạt, gồm fixture đầy đủ 474 nguồn, phát hiện đổi artifact, chặn thiếu/trùng registry, STOP, lỗi driver, resume và redact log.
- Các scientific lock còn nguyên; ledger vẫn 23.693539570463336/60, R2 cap 7, gate 58, reserve 2. Sau report, agent vẫn phải kiểm F, ghi quyết định R3 và hoàn tất R4; không xem driver kết thúc là toàn công việc hoàn tất.
- Receipt `continuation-snapshot-1794037411159986000.json`; trạng thái live trong `outputs/v8_20261107T051659Z/status.json`. Các snapshot phía dưới là lịch sử.
- `COHORT_DIAGNOSTIC.md` và `cohort-diagnostic.json` mô tả chênh thành phần mẫu trước khi có score R2, kiểm lại độc lập 38 ô đếm. Không reweight, đổi cohort hoặc coi sampling là nguyên nhân đã giải thích mismatch. Source/runner audit đã push ở commit 07eb915.

Người dùng yêu cầu “tiếp tục công việc từ handoff” ngày 07/11/2026. Chat trước bị systemError sau khi gỡ STOP đúng yêu cầu “tiếp tục”; một downloader sống sót. Đã kiểm chỉ có một downloader và chưa có GPU submission-intent R2. Receipt mới: outputs/v8_20261107T051659Z/resume-current-session.json. Snapshot bên dưới được giữ nguyên như lịch sử; các câu “đã tạm dừng” trong snapshot không còn là trạng thái hiện tại.

## Trạng thái nối việc đã kiểm lúc 07:02 UTC (14:02 Việt Nam)

- Downloader PID 93230, log fetch-inputs-resume-science-0652.log: đang tải tiếp từ receipt; 358/474 ở lần kiểm gần nhất, blocked=0. Không bật downloader thứ hai; nếu gặp 429 lần này thì H9 dừng phần tải.
- Reconcile s1: credential đúng owner, private control dataset ready; complete owner inventory không có s1; status s1 trả 403. Receipt reconcile-current-session.json và reconcile-1794034844350261000.json. Đã cho đúng một lần recovery vào cùng ref, giữ upload-intent gốc. Không xóa upload-recovery-1-intent.json hoặc gửi lại.
- Uploader recovery PID 99120, session 74094, log dataset-s1/recovery-upload.log. Chưa có upload.json/verified.json tại lần kiểm này. Process này đã nạp phiên bản script trước khi thêm finish(); khi nó hoàn tất cần tự đóng input-preparation-s1.json sau kiểm receipt, không chạy recovery lần nữa.
- Helper s2 PID 99579, session 24410, log prepare-shard2-resume.log. Chờ đủ 237 input s2 rồi verify/package/upload private; không gửi GPU.
- Chưa bật driver R2 trong chat hiện tại. Sau s1 verified và input-preparation-s1.json, kiểm process/intent/budget rồi chạy đúng một continue_r2.py.
- R1, audio-adapter và analysis lock đều đúng hash. Bảy test v8 đạt lại; năm test recovery bổ sung đạt. Không sửa worker, metric, cohort, ngưỡng hoặc khóa.
- Ledger vẫn 23.693539570463336/60 T4-giờ; gate 58, dự phòng 2, R2 tối đa 7, margin 25%.
- Draft PR #4 còn mô tả v5 cũ; đang chuẩn bị cập nhật trung thực theo v8. Không merge/đóng PR hoặc nhận xét.

## Snapshot lịch sử được bảo toàn

# Handoff v8-AUTO — ĐÃ TẠM DỪNG THEO NGƯỜI DÙNG

**Chỉ thị mới nhất:** “lưu handoff và dừng”, ngày 07/11/2026. Đã tạm dừng lúc 05:58:12 UTC (12:58:12 Việt Nam). Chỉ nối việc sau yêu cầu tiếp tục rõ ràng của người dùng. `STOP` tồn tại ở gốc worktree; không xóa hoặc khởi động lại do heartbeat cũ. Những mô tả tiến trình hoạt động bên dưới là snapshot lịch sử.

## Trạng thái đã kiểm khi dừng

- Đã kết thúc năm PID: driver 89271; helper s2 89193; helper s1 86855; uploader s1 88263; downloader 85139. Kiểm cả năm đã không còn tồn tại. Không có submission-intent GPU R2, chưa tạo kernel R2 và không có GPU v8 đang chạy do các script này.
- Có **305/474** receipt input; s1 đủ 237 nguồn, `inputs/verification-s1.json` đã kiểm. S2 chưa đủ, chưa đóng dataset. Không xóa audio, partial hoặc receipt.
- S1 có archive local 3.151.064.995 byte, build và upload-intent. Uploader bị dừng trước khi có `upload.json`; **chưa biết dataset remote đã được tạo hay chưa**, chưa có `verified.json`. Khi tiếp tục phải reconcile cùng ref `aajayagh/sc203-v8-inputs-20261107-s1` trước khi xem xét upload mới; không gửi trùng hoặc xóa intent cũ.
- Ledger **23.693539570463336/60 T4-giờ**; giữ 2 giờ dự phòng, gate 58. Chưa phát sinh GPU v8. R2 vẫn có trần riêng 7 và margin 25%.
- R1, audio adapter và mã tổng hợp còn đúng hash đã khóa. Bảy test v8 đạt. Chỉ mới chuẩn bị mã aggregate/report, **chưa có kết quả hoặc phán R2**; chưa thực hiện E/R4 hay train.
- Đã push đến commit `376462d` trên `research-v5-panel`; draft PR #4 vẫn mở/draft, body còn là trạng thái cũ v5, cần cập nhật khi tiếp tục/đóng gói. Không merge hoặc gửi nhận xét.

Receipt dừng: `outputs/v8_20261107T051659Z/pause-20261107T055812Z.json`, SHA256 `b0cbee209f28b41154dee16f056cd0b452c3dd654d3941b5afa9d4d99b26a6b5`. Trạng thái hiện tại trong `status.json`. Handoff trước khi dừng giữ nguyên tại `outputs/v8_20261107T051659Z/handoff-before-pause-20261107T055812Z.md`.

## Thứ tự tiếp tục sau khi người dùng cho phép

1. Đọc chỉ thị mới nhất, receipt dừng, status, ledger và khóa. Kiểm không có process/kernel mới; chỉ sau yêu cầu tiếp tục mới gỡ STOP.
2. Reconcile upload s1 qua API/metadata private cùng owner. Nếu ready, lập receipt đối chiếu build/inventory rồi xác minh; nếu thiếu/đang xử lý, giữ bằng chứng và xử lý có giới hạn theo H9. Driver chờ `upload.json` và `input-preparation-s1.json`; helper s1 đã bị dừng nên không được chỉ bật driver rồi chờ hai tệp này tự xuất hiện.
3. Resume đúng **một** downloader từ 305 receipt, giữ singleton/pacing. Lượt pacing thứ hai trước khi dừng chưa gặp 429 mới; nếu tiếp tục gặp 429 thì dừng phần tải theo H9. Khi đủ s2, verify và đóng dataset private s2.
4. Sau dataset s1 verified, kiểm lại code/hash/budget rồi nối `continue_r2.py` duy nhất. Driver chỉ tự tới hai shard verified; aggregate/R3/R4 cần agent nối theo hướng dẫn lịch sử bên dưới. Không chạy lại inference khi đã có intent/receipt mới.

## Phạm vi vẫn được khóa

Khi người dùng cho tiếp tục: R1–R4 tự động trong quy tắc, trần 60 T4-giờ, gate 58, dự phòng 2. R2 tối đa 7, margin 25%. Không bật driver B3 hoặc lịch cũ, không chia sẻ asset, không train ngoài E. Chỉ commit/push nhánh research-v5-panel và cập nhật draft PR #4.

Output: `outputs/v8_20261107T051659Z`. R1 đã khóa, mọi hash R1 còn nguyên. Ledger mở đầu 23.693539570463336; chưa có submission GPU v8 tại lần cập nhật này. Luôn đọc receipt và status thật trước khi nối việc; không gửi lại khi đã có submission-intent.

## Snapshot lịch sử trước khi dừng — các PID dưới đây đã kết thúc

- Downloader `scripts/v8/fetch_inputs.py`, PID ghi nhận 85139, session công cụ 49324; log `fetch-inputs-paced.log`. Có singleton lock, 2 worker, pacing, dừng lượt nếu HTTP 429. Lần cập nhật gần nhất 224/474 input, không có blocker mới trong lượt này. Kiểm lại PID/thời điểm và progress trước mọi thao tác.
- Helper `scripts/v8/prepare_shard_when_ready.py --index 1`, PID ghi nhận 86855, session 45013; log `prepare-shard1.log`. Chờ đủ 237 input đầu, kiểm hash/native audio, đóng gói và tạo dataset private s1. Helper này không gửi GPU. Đọc `dataset-s1/verified.json` trước submit.
- Quota API lúc 05:39 UTC: aajayagh còn 27.9716638525 giờ, lquangnhtt còn 30; không có reservation. Tách riêng với ledger khoa học.

## Bước tiếp

1. Kiểm STOP, downloader/helper và các receipt. Không chạy downloader thứ hai. Nếu lần pacing này tiếp tục 429 thì H9 đã dùng hai cách khắc phục; dừng phần tải, ghi blocker và làm phần độc lập.
2. Khi đủ 237 input s1, xác minh `inputs/verification-s1.json` và `dataset-s1/verified.json`. Nếu upload chưa ready, reconcile cùng dataset, không tạo bản trùng. Khi đủ input s2, chạy `verify_inputs_shard.py --index 2`, rồi `private_inputs_shard.py --index 2`.
3. Kiểm mã mới và test trước GPU, commit R1/runner lên nhánh đã cho phép. `submit_r2.py --index 1` build; chỉ thêm --push khi các gate/receipt đạt. Bắt buộc đối chiếu identity private/offline và ledger trước submit. Shard hard timeout 6300 giây, charge cả hai T4.
4. `collect_r2.py --index 1` thu hồi khi terminal, kiểm toàn artifact và charge đúng một lần. Dùng Python control. Không chạy lại inference khi chưa kiểm output đang có.
5. `submit_cpu_replay.py --index 1 --push` chạy private CPU/offline trên 24 nguồn đã chọn trước kết quả (giao với shard); `collect_cpu_replay.py --index 1` thu hồi. `verify_r2.py --index 1` kiểm CPU, waveform, hai công thức FAD, append registry và reproject. Nếu mismatch, giữ receipt và không công nhận giai đoạn; không nới tolerance.
6. Sau s1 verified và projection within_r2_budget mới submit s2. Chạy quy trình collect/replay/verify tương tự. Sau đó aggregate bảng/CI bootstrap 10000 theo nguồn và phán theo C; áp F trước E. Mã aggregate/report cuối chưa viết xong tại snapshot này.
7. Khảo sát R3 đã ghi `docs/v8/SCALEUP_OPTIONS.md`, bốn ứng viên và nguồn 2024–2026 đã mở. Điểm sơ bộ S1=10, S2=6, S3=3, S4=9 dựa F1; chưa quyết định E vì chưa có R2. `r3-preliminary-check.json` kiểm lại số và tổng rubric. Training là future work, chưa đủ ba điều kiện.
8. Hoàn thiện R4, báo cáo tiếng Việt, registry audit, SHA256, AUTO_AUDIT, cập nhật REPORT_v5 và draft PR #4. Không đánh dấu hoàn tất nếu còn thiếu bằng chứng.

## Môi trường và lưu ý

Python science: `../../.venv/bin/python`; PYTHONPATH cho metric: `outputs/v5_panel_20261106T025157Z/verify-deps:src`; OPENBLAS_NUM_THREADS=1 và VECLIB_MAXIMUM_THREADS=1. Python control: `../sonicmaster-kaggle/.qa/kaggle-control/bin/python`, PYTHONPATH=src. Credentials nằm ngoài repo; không in hoặc lưu token.

Native target mono ở 1125372_deg5 đã có từ dataset, không phải file hỏng. Loader mới chỉ lặp mẫu mono thành L/R trong bộ nhớ; FLAC nguyên byte. Worker/metric/PREREG R1 không sửa; wrapper mới khóa trong `audio-adapter-lock.json`. Ba test adapter/metric và thêm hai test quyết định/FAD đạt; tổng 5 test. Receipt raw/canonical hash lưu rõ. Không thay cohort hoặc score để khớp bài.

Có hai downloader sau resume; đã dừng cả hai trước khi thêm singleton/pacing. HTTP 429 được ghi B3; lượt pacing thứ hai đang tiến triển. Các log lỗi cũ giữ nguyên, có traceback đường dẫn tuyệt đối; khi đóng gói chỉ xuất bản bản log đã redact kèm hash nguồn, không ghi đè log gốc. Không đưa token/signed URL vào file.

## Snapshot tiếp tục 05:57 UTC ngày 07/11

Driver R2 duy nhất PID 89271, session 72424, log `continue-r2.log`; chờ upload s1 hoàn tất và helper đóng receipt, rồi tự submit/collect/replay/verify từng shard theo gate. Helper s2 PID 89193, session 97069, log `prepare-shard2.log`; chỉ chuẩn bị dữ liệu, không gửi GPU. Không khởi động driver/helper thứ hai. Downloader 85139 và uploader s1 88263 vẫn chạy tại snapshot. Đã commit/push R1/runner `d4a4776`.

Đã thêm `aggregate_r2.py` (bootstrap 10000 có resume, --only-fad cho từng nhóm/recipe), `report_r2.py` (chỉ dùng aggregate đã công nhận và áp F bảo thủ khi >=2 bảng chưa giải thích), thêm hai test; tổng bảy test đạt. Khóa mã ở `r2-analysis-code-lock.json`. Sau hai shard verified, chạy sáu tác vụ FAD riêng (tối đa hai process CPU), sau đó aggregate đầy đủ và report. Driver không tự chạy R3/R4; agent phải nối sau khi kiểm report/gate.
