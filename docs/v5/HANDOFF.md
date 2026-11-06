# Handoff SC203 v5 Phase C

Cập nhật ngày 2026-11-06 khoảng 11:30 UTC, 18:30 giờ Việt Nam. Đường dẫn dưới đây tính từ gốc worktree `research-v5-panel`.

## Chỉ dẫn mới nhất

Người dùng đã yêu cầu “tiếp tục công việc nhé” sau handoff. Trạng thái công việc là ACTIVE theo A8. Lịch khôi phục hằng giờ `sc203-v5-nh-c-ti-p-t-c-m-i-gi` đã được xác nhận ACTIVE qua công cụ Automations. Tiếp tục kiểm chứng, dự toán và chạy các bước đã được cho phép theo A1 và trần A5.

Shard đầu tiên `sweep-a1` đã tải đủ, hạch toán và kiểm chứng local. Tiến độ 774/3264 clip. Shard `sweep-a2` đã được gửi lúc 10:16:32 UTC, đang RUNNING. Collector PID 9806 chờ thu hồi. Đọc `b2/active-run.json` để xác định trạng thái hiện tại trước mọi thao tác.

## Khóa và phạm vi

- Worktree `.worktrees/research-v5-panel` tính từ repo chính, nhánh `research-v5-panel`, draft PR #4.
- Root output `outputs/v5_panel_20261106T025157Z`.
- Tiền đăng ký SHA256 `d523f6fd15bb4a21b8bb4543fb127654d41e0cc9ae2c9ee7152e488991177151`.
- Final lock lịch sử SHA256 `6daaf44d54f8b66a8c3387ce18cfdc2530362d4bf237b9b5eded1d7889ecb774`.
- Trần toàn phase 36 T4-giờ theo A5. B2 gồm 48 cấu hình, ba baseline repeat, 64 nguồn, tổng 3264 clip. B3 gồm baseline và tối đa hai cấu hình chọn trên validation, 128 nguồn held-out, ba seed.
- CP1 và CP2 hoàn tất, đã kiểm chứng. A1 cho phép tự kiểm checkpoint rồi chuyển bước. Projection vượt trần cần quyết định mới.
- Held-out đã kiểm disjoint, chấm điểm chờ CP3. Giữ evidence cũ, lưới, ngưỡng và các hash khoa học đã khóa.

## Shard đã kiểm chứng và ngân sách hiện tại

- Kernel `aajayagh/sc203-v5-b2-sweep-20261106-a1`, attempt `sweep-a1`, đã hoàn tất.
- Commit GPU `9f319f8f1c26bed816b23743859d502e5676a598`.
- Receipt `b2/verifications/sweep-a1.json`, SHA256 `c71e5a0c3198d6dd7e365c23c73b41405cc15c00033e55a1add0513639d97c08`.
- Carry trong `b2/downloads/sweep-a1/outputs/v5_panel_20261106T025157Z/b2/sweep-a1/b2-carry.json`, SHA256 `0f71938de3107dcc66fc65808e18baf5101fdb45b5a0a5fd5c09a1ed5ec01dec`.
- Đã kiểm 774 clip và tính lại 3096 giá trị paired, tất cả đạt dung sai 1e-7.
- Ledger đã hạch toán tổng 6.099817495 T4-giờ, còn 29.900182505 giờ trong trần 36.
- Projection `b2/remaining-budget-after-sweep-a1.json` dự toán 22.000157776 T4-giờ B2 còn lại cộng reserve B3 ba giờ, quyết định `within_cap_conditional_b3`.
- Quota tài khoản sau thu hồi còn 10.957012193 GPU-giờ, reserve 0, reset 2026-11-07 00:00 UTC.
- Shard `sweep-a2` dùng kernel `aajayagh/sc203-v5-b2-sweep-20261106-a2`, commit GPU `308e69e`, timeout 7200 giây, resume từ kernel và carry trên. Chi phí allocation tối đa là bốn T4-giờ, chờ session receipt để hạch toán.
- Kaggle đã nhận đúng version 1. Phép đọc trạng thái sau submit gặp enum QUEUED bị lược khi serialize. Đã đối chiếu receipt, mã remote, private và Internet tắt rồi khôi phục active-run. Mã điều khiển đã sửa sang `.status.name`, bộ Kaggle đạt 48 test. Commit sửa `c178a69` đã push lên draft PR.
- Collector PID 9806, command `scripts/v5/collect_panel.py --wait`, log `b2/collect-sweep-a2.log`.

## Mã và kiểm chứng đã làm trong phiên

- Commit `e66aba9` thêm dự toán theo clip thực còn lại, worker imbalance, timing mean cộng hai standard error, floor preflight và margin 25%. Bộ test khi đó đạt 41 test.
- Đã chuẩn bị `scripts/v5/prepare_heldout.py`, `project_heldout.py`, `analyze_heldout.py`, `src/sonic_panel/final_analysis.py` cùng phần mở rộng transport/collector/verifier và runner. CLI mặc định là B2.
- B3 yêu cầu khóa CP3. Archive audio được chuẩn bị local sau CP3, metadata dùng license `other`. Upload private và xác nhận metadata là bước sau. B3 GPU còn chờ thực hiện.
- A6 ghi cách lấy mean FAD của ba seed và bootstrap theo nguồn với chung chỉ số. Hàm FAD sample-subspace giữ hai tolerance eigenvalue của recipe gốc. Đối chiếu 20 mẫu bootstrap validation B1 đạt sai số tối đa 2.55351295663786e-15. Receipt `b2/final-statistics-validation-equivalence.json`.
- Bộ Kaggle liên quan đạt 45 test ở lần kiểm trước handoff. Log cuối ở `b2/tests-pause-handoff.log`. Mọi source v5 đã qua biên dịch.
- Toàn repo trước phiên này có 198 pass và một lỗi fixture WPE cũ thiếu `audio_config`, chi tiết `b2/tests-complete.log`. Phiên này chỉ chạy lại bộ Kaggle liên quan.
- Mở rộng B3 đã kiểm bằng fixture và validation-only equivalence. End-to-end Kaggle B3, upload audio mới, report cuối cần kiểm/hoàn thiện sau khi có sweep đầy đủ. CP3 lock writer đã được bổ sung và có kiểm thử gate ở phiên tiếp tục.

## Chuẩn bị báo cáo và kiểm thống kê cuối lúc 11:30 UTC

- Đã mở rộng `scripts/v5/report.py` để lấy importance, CI bootstrap thứ hạng, sensitivity và cấu hình từ CP3 lock đã kiểm. Bảng held-out và kết luận yêu cầu receipt thống kê cuối. Các trạng thái còn chờ được ghi riêng.
- `scripts/v5/analyze_heldout.py --verify` rehash evidence B3 và tính lại từng phép bootstrap, Wilcoxon, Holm trước khi tạo `b3/analysis-verification.json` immutable. Sau khi đã khóa receipt, script từ chối ghi đè.
- Bộ Kaggle đạt 53 test, bao gồm fixture kiểm gate báo cáo, thay đổi artifact và thống kê. Log `b2/tests-final-report-preparation.log`, receipt `b2/final-report-code-verification.json`. Đây là kiểm local bằng fixture. Phân tích CP3 và held-out thực nghiệm còn chờ sweep.
- Shard `sweep-a2` tiếp tục RUNNING khi kiểm 11:25 UTC. Collector PID 9806 vẫn hoạt động. Chưa thu đủ evidence của shard này.

## Thứ tự tiếp tục sau chỉ dẫn của người dùng

1. Đọc chỉ dẫn mới nhất, checkpoint, amendments và active-run. Kiểm kernel, collector, download/verification receipt và ledger.
2. Nếu collector còn chạy, để nó hoàn tất. Nếu đã thoát, đối chiếu `b2/downloads/<attempt>/transfer.json`, session và ledger. Chỉ gọi lại collector khi cần, script có guard tránh charge cùng attempt hai lần.
3. Chạy `scripts/v5/verify_panel.py` để kiểm hash, carry, registry và tính lại toàn bộ metric paired mới. Receipt immutable `b2/verifications/<attempt>.json`. Nếu đã có receipt, kiểm hash và dùng lại.
4. Chạy `scripts/v5/project_sweep.py` với `--steady outputs/v5_panel_20261106T025157Z/b2/verifications/preflight-steady-a1.json`, `--carry` trỏ tới carry đã kiểm, và `--output-name remaining-budget-after-<attempt>.json`. Script cập nhật projection pointer trong ledger.
5. Nếu projection cộng reserve nằm trong trần còn lại và quota đủ, commit runner trước submit attempt mới kế tiếp, tối đa 7200 giây, cùng sweep spec. Truyền kernel trước làm resume source và hash carry đã kiểm. Entry `sonic_panel.b2`, merge `sonic_panel.merge_b2`, job arg `--max-seconds=__MAX_SECONDS__`. Tiếp tục tuần tự theo cùng quy tắc.
6. Đủ 3264 clip thì chạy `scripts/v5/analyze_sweep.py`. Optuna 4.2.1 có ở `b2/analysis-deps`. Phân tích gồm fANOVA/PED-ANOVA, CV năm fold, 1000 bootstrap mỗi metric và sensitivity baseline. Tự kiểm CP3, ghi checkpoint và tạo lock immutable.
7. CP3 lock mà mã B3 chờ gồm `status=verified_selected`, `selected`, `baseline_config`, `heldout_rows_sha256`, `heldout_verification_sha256`, `analysis_sha256`, `b2_carry_sha256`, `timing_projection_path`, `timing_projection_sha256`. Dùng `scripts/v5/lock_cp3.py` sau khi kiểm chứng và dự toán lại đủ 3264 clip. Nếu tập chọn rỗng, hoàn thiện báo cáo dừng tại CP3 theo tiền đăng ký.
8. Nếu chọn được cấu hình, chuẩn bị B3, dự toán bằng `project_heldout.py`, đối chiếu trần 36 giờ và quota rồi mới upload private/chạy. B3 dùng `--phase b3` ở submit/collect/verify. Carry giữ tên `b2-carry.json` do dùng chung merger. Kiểm riêng chuẩn bị, đóng gói và metadata offline trước lần gửi đầu.
9. Sau khi B3 đã đủ và kiểm, chạy `analyze_heldout.py`, rồi chạy lại với `--verify` để khóa receipt thống kê. Dự toán B3 cuối với carry đầy đủ, sau đó hoàn thiện báo cáo tiếng Việt bằng `report.py`, hash, draft PR và trạng thái cuối. Lịch đã ACTIVE theo A8. Khi toàn bộ công việc hoàn tất có bằng chứng, tạm dừng lịch.

## Môi trường local

Từ gốc worktree, Python khoa học là `../../.venv/bin/python`. Dùng `PYTHONPATH=outputs/v5_panel_20261106T025157Z/verify-deps:src` để ghim NumPy 1.26.4, SciPy 1.14.1 và scikit-image 0.25.2. Thêm `outputs/v5_panel_20261106T025157Z/b2/analysis-deps` cho Optuna khi phân tích B2. `OPENBLAS_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1` phù hợp kiểm thống kê local.

Python có Kaggle SDK là `../sonicmaster-kaggle/.qa/kaggle-control/bin/python`, với `PYTHONPATH=src` cho collector/submit. Credential được script đọc từ cấu hình local và đưa vào environment. Log lưu trong output cần loại đường dẫn local tuyệt đối.
