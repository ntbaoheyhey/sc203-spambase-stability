# Handoff SC203 v5 Phase C

Cập nhật ngày 2026-11-06 khoảng 14:33 UTC, 21:33 giờ Việt Nam. Đường dẫn dưới đây tính từ gốc worktree `research-v5-panel`.

## Tiếp tục lúc 14:33 UTC

- Chỉ dẫn mới nhất theo A9: dừng chia sẻ, dùng API/SDK với credential riêng ngoài repo, đối chiếu username và tạo asset private trong từng tài khoản cá nhân; không dùng group trong ảnh.
- `sweep-a3` đã COMPLETE, collector PID 37080 đang tải 2198 artifact. Carry tải về ghi 1652/3264 clip nhưng còn chờ kiểm. Tiến trình nối bước PID 68277 (`b2/advance-a3-a4.py`, log cùng tên) đợi collector hạch toán, rồi tự chạy verifier, projection và gửi duy nhất `sweep-a4` nếu đạt các gate; sau submit nó chạy collector a4. Kiểm tiến trình này và active-run trước thao tác để tránh gửi trùng.
- `lquangnhtt` đã xác thực lại qua SDK, còn 30 GPU-giờ. Đang tạo bản model và development private; wheelhouse đã bắt đầu tải từ owner gốc để chuẩn bị bản private có hash giữ nguyên. Log và receipt dưới `accounts/`. Chưa có mapping đủ kiểm chứng cho tài khoản mới.
- Thêm `sonic_panel.kaggle_accounts`, các tùy chọn account/asset-map/resume-dataset ở submit, collector tự dùng account của active-run. `personal_assets.py` chuẩn bị và tạo dataset private, kiểm owner và inventory. Transport hỗ trợ archive offline/carry `.bin`, vẫn kiểm các hash khoa học trước inference.
- Bộ Kaggle đạt 55 test; hash các file scientific trong sweep-spec và PREREG giữ nguyên. Receipt `accounts/code-verification.json`. Kiểm local này chưa thay thế việc kiểm remote dataset và run thật.
- Truyền asset PID 67199, 67311, 66808 được SIGSTOP tạm để ưu tiên download a3; tiến trình `accounts/resume-transfers.log` tự SIGCONT sau khi `b2/downloads/sweep-a3/transfer.json` xuất hiện. Kiểm `accounts/transfer-resume.json`; nếu tiến trình chờ bị ngắt, xác minh PID/command rồi SIGCONT thủ công. Không để các transfer này tạm dừng sau khi a3 tải xong.
- Chỉ chạy shard tiếp theo sau khi collector, verifier và projection đạt. Tài khoản chính vẫn đủ quota cho một shard hai giờ tiếp theo; có thể chạy trong khi tài khoản mới chuẩn bị asset. Chỉ dùng tài khoản mới khi mapping/receipt/carry private đầy đủ.

## Chỉ dẫn mới nhất

Người dùng đã yêu cầu “tiếp tục công việc nhé” sau handoff. Trạng thái công việc là ACTIVE theo A8. Lịch khôi phục hằng giờ `sc203-v5-nh-c-ti-p-t-c-m-i-gi` đã được xác nhận ACTIVE qua công cụ Automations. Tiếp tục kiểm chứng, dự toán và chạy các bước đã được cho phép theo A1 và trần A5.

Hai shard `sweep-a1` và `sweep-a2` đã tải đủ, hạch toán và kiểm chứng local. Tiến độ 1240/3264 clip. Shard `sweep-a3` đã được gửi lúc 12:31:49 UTC và đang RUNNING. Đọc `b2/active-run.json` và submission receipt trước mọi thao tác gửi để tiếp tục đúng phiên.

## Khóa và phạm vi

- Worktree `.worktrees/research-v5-panel` tính từ repo chính, nhánh `research-v5-panel`, draft PR #4.
- Root output `outputs/v5_panel_20261106T025157Z`.
- Tiền đăng ký SHA256 `d523f6fd15bb4a21b8bb4543fb127654d41e0cc9ae2c9ee7152e488991177151`.
- Final lock lịch sử SHA256 `6daaf44d54f8b66a8c3387ce18cfdc2530362d4bf237b9b5eded1d7889ecb774`.
- Trần toàn phase 36 T4-giờ theo A5. B2 gồm 48 cấu hình, ba baseline repeat, 64 nguồn, tổng 3264 clip. B3 gồm baseline và tối đa hai cấu hình chọn trên validation, 128 nguồn held-out, ba seed.
- CP1 và CP2 hoàn tất, đã kiểm chứng. A1 cho phép tự kiểm checkpoint rồi chuyển bước. Projection vượt trần cần quyết định mới.
- Held-out đã kiểm disjoint, chấm điểm chờ CP3. Giữ evidence cũ, lưới, ngưỡng và các hash khoa học đã khóa.

## Shard đã kiểm chứng và ngân sách hiện tại

- Hai shard `sweep-a1`, `sweep-a2` đã kiểm tổng 1240 clip. Receipt mới nhất `outputs/v5_panel_20261106T025157Z/b2/verifications/sweep-a2.json` có SHA256 `ab2f8b4889650624991e79504663fcd78b959d3bb326bd96de81434bdd6199e6`.
- Carry mới nhất `outputs/v5_panel_20261106T025157Z/b2/downloads/sweep-a2/outputs/v5_panel_20261106T025157Z/b2/sweep-a2/b2-carry.json`, SHA256 `1490502c35e834a31fe26805b85abcd92f95aa1feee7f89376871e4d942984b4`.
- Shard `sweep-a2` chạy từ commit GPU `308e69ec5356fa6ca323ba731855d1422e3a21d5`, có 466 clip mới và 1864 giá trị paired đã tính lại.
- Ledger tổng 9.851064195 T4-giờ, còn 26.148935805 trong trần 36.
- Projection `outputs/v5_panel_20261106T025157Z/b2/remaining-budget-after-sweep-a2.json` dự toán B2 còn 17.391738653 T4-giờ cộng reserve B3 ba giờ, quyết định `within_cap_conditional_b3`.
- Quota tài khoản sau thu hồi còn 8.567084167 GPU-giờ, reserve 0, reset 2026-11-07 00:00 UTC.
- Shard `sweep-a3` đang RUNNING, collector PID 37080, log `b2/collect-sweep-a3.log`. GPU code commit `86ccd37`, remote identity đã kiểm. Resume từ kernel `aajayagh/sc203-v5-b2-sweep-20261106-a2` và hash carry mới nhất, timeout tối đa 7200 giây. Kiểm active-run và submission receipt để tránh gửi trùng.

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
