# Handoff SC203 v5 Phase C

Cập nhật khi khôi phục ngày 2026-11-06 khoảng 09:33 UTC, 16:33 giờ Việt Nam. Đường dẫn dưới đây tính từ gốc worktree `research-v5-panel`.

## Chỉ dẫn mới nhất

Người dùng đã yêu cầu “tiếp tục công việc nhé” sau handoff. Trạng thái công việc là ACTIVE theo A8. Lịch khôi phục hằng giờ `sc203-v5-nh-c-ti-p-t-c-m-i-gi` đã được xác nhận ACTIVE qua công cụ Automations. Tiếp tục kiểm chứng, dự toán và chạy các bước đã được cho phép theo A1 và trần A5.

Shard Kaggle đã gửi trước yêu cầu tạm dừng đang chạy tới timeout tối đa hai giờ. Collector PID 67286 vẫn hoạt động lúc 09:29 UTC. Log 09:28 UTC ghi 595/3264 clip. Kiểm chứng local chờ shard xuất output.

## Khóa và phạm vi

- Worktree `.worktrees/research-v5-panel` tính từ repo chính, nhánh `research-v5-panel`, draft PR #4.
- Root output `outputs/v5_panel_20261106T025157Z`.
- Tiền đăng ký SHA256 `d523f6fd15bb4a21b8bb4543fb127654d41e0cc9ae2c9ee7152e488991177151`.
- Final lock lịch sử SHA256 `6daaf44d54f8b66a8c3387ce18cfdc2530362d4bf237b9b5eded1d7889ecb774`.
- Trần toàn phase 36 T4-giờ theo A5. B2 gồm 48 cấu hình, ba baseline repeat, 64 nguồn, tổng 3264 clip. B3 gồm baseline và tối đa hai cấu hình chọn trên validation, 128 nguồn held-out, ba seed.
- CP1 và CP2 hoàn tất, đã kiểm chứng. Khi người dùng tiếp tục, A1 cho phép tự kiểm checkpoint rồi chuyển bước. Projection vượt trần cần quyết định mới.
- Held-out đã kiểm disjoint, chấm điểm chờ CP3. Giữ evidence cũ, lưới, ngưỡng và các hash khoa học đã khóa.

## Tiến trình đang chạy

- Kernel `aajayagh/sc203-v5-b2-sweep-20261106-a1`, attempt `sweep-a1`.
- Gửi lúc 2026-11-06T07:56:53.905761Z, timeout 7200 giây, private, Internet tắt, T4×2. Hết timeout dự kiến khoảng 09:57 UTC, 16:57 giờ Việt Nam, phụ thuộc lúc session thực bắt đầu.
- Commit GPU `9f319f8f1c26bed816b23743859d502e5676a598`.
- Spec SHA256 `1bc80c8399bfb25c994f4e0ad1ee0eef8c4d634d59a480bb86c5c302be13ea27`.
- Script SHA256 `00d401970794f961c1fc05ee3f891c7f5f149b48fd77cbfe9250672be192b70d`.
- Log lúc 08:19 UTC có 98 clip, worker 0 có 50 và worker 1 có 48. Đây là tiến độ từ log, kiểm waveform/metric/receipt local chờ xuất output.
- Collector PID 67286, command `scripts/v5/collect_panel.py --wait`. Nó poll mỗi phút, tải output, hạch toán ledger rồi thoát. Tiến trình có thể mất khi máy hoặc app đóng. Kiểm lại PID và receipt khi khôi phục.
- File `b2/active-run.json` trong root output là trạng thái cập nhật gần nhất. Đọc trước khi chạy collector, verifier hoặc submit để tránh trùng.

## Ngân sách khi tạm dừng

Ledger `b2/budget-ledger.json` đã hạch toán B0, B1 và hai preflight tổng 2.333165971716112 T4-giờ, còn 33.66683402828389 giờ. Shard đang chạy sẽ được cộng sau khi có session/quota. Giới hạn allocation shard này là bốn T4-giờ.

Projection `b2/steady-budget-projection-a5.json` dự toán B2 26.712186973 giờ cộng reserve B3 ba giờ. Đây là dự toán trước shard đầu. Mỗi shard hoàn tất phải có projection mới theo clip còn lại và timing đã kiểm. B3 được dự toán lại theo cấu hình tại CP3. Quota tài khoản tách biệt trần phase, reset gần nhất được API ghi là 2026-11-07 00:00 UTC.

## Mã và kiểm chứng đã làm trong phiên

- Commit `e66aba9` thêm dự toán theo clip thực còn lại, worker imbalance, timing mean cộng hai standard error, floor preflight và margin 25%. Bộ test khi đó đạt 41 test.
- Đã chuẩn bị `scripts/v5/prepare_heldout.py`, `project_heldout.py`, `analyze_heldout.py`, `src/sonic_panel/final_analysis.py` cùng phần mở rộng transport/collector/verifier và runner. CLI mặc định là B2.
- B3 yêu cầu khóa CP3. Archive audio được chuẩn bị local sau CP3, metadata dùng license `other`. Upload private và xác nhận metadata là bước sau. B3 GPU còn chờ thực hiện.
- A6 ghi cách lấy mean FAD của ba seed và bootstrap theo nguồn với chung chỉ số. Hàm FAD sample-subspace giữ hai tolerance eigenvalue của recipe gốc. Đối chiếu 20 mẫu bootstrap validation B1 đạt sai số tối đa 2.55351295663786e-15. Receipt `b2/final-statistics-validation-equivalence.json`.
- Bộ Kaggle liên quan đạt 45 test ở lần kiểm trước handoff. Log cuối ở `b2/tests-pause-handoff.log`. Mọi source v5 đã qua biên dịch.
- Toàn repo trước phiên này có 198 pass và một lỗi fixture WPE cũ thiếu `audio_config`, chi tiết `b2/tests-complete.log`. Phiên này chỉ chạy lại bộ Kaggle liên quan.
- Mở rộng B3 đã kiểm bằng fixture và validation-only equivalence. End-to-end Kaggle B3, upload audio mới, CP3 lock writer và report cuối cần kiểm/hoàn thiện sau khi có sweep đầy đủ.

## Thứ tự tiếp tục sau chỉ dẫn của người dùng

1. Đọc chỉ dẫn mới nhất, checkpoint, amendments và active-run. Kiểm kernel, collector, download/verification receipt và ledger.
2. Nếu collector còn chạy, để nó hoàn tất. Nếu đã thoát, đối chiếu `b2/downloads/sweep-a1/transfer.json`, session và ledger. Chỉ gọi lại collector khi cần, script có guard tránh charge cùng attempt hai lần.
3. Chạy `scripts/v5/verify_panel.py` để kiểm hash, carry, registry và tính lại toàn bộ metric paired mới. Receipt immutable `b2/verifications/sweep-a1.json`. Nếu đã có receipt, kiểm hash và dùng lại.
4. Chạy `scripts/v5/project_sweep.py` với `--steady outputs/v5_panel_20261106T025157Z/b2/verifications/preflight-steady-a1.json`, `--carry` trỏ tới carry đã kiểm, và `--output-name remaining-budget-after-sweep-a1.json`. Script cập nhật projection pointer trong ledger.
5. Nếu projection cộng reserve nằm trong trần còn lại và quota đủ, commit runner trước submit `sweep-a2`, tối đa 7200 giây, cùng sweep spec. Truyền kernel trước làm resume source và hash carry đã kiểm. Entry `sonic_panel.b2`, merge `sonic_panel.merge_b2`, job arg `--max-seconds=__MAX_SECONDS__`. Tiếp tục tuần tự theo cùng quy tắc.
6. Đủ 3264 clip thì chạy `scripts/v5/analyze_sweep.py`. Optuna 4.2.1 có ở `b2/analysis-deps`. Phân tích gồm fANOVA/PED-ANOVA, CV năm fold, 1000 bootstrap mỗi metric và sensitivity baseline. Tự kiểm CP3, ghi checkpoint và tạo lock immutable.
7. CP3 lock mà mã B3 chờ gồm `status=verified_selected`, `selected`, `baseline_config`, `heldout_rows_sha256`, `heldout_verification_sha256`, `analysis_sha256`, `b2_carry_sha256`, `timing_projection_path`, `timing_projection_sha256`. Chỉ ghi sau kiểm chứng. Nếu tập chọn rỗng, hoàn thiện báo cáo dừng tại CP3 theo tiền đăng ký.
8. Nếu chọn được cấu hình, chuẩn bị B3, dự toán bằng `project_heldout.py`, đối chiếu trần 36 giờ và quota rồi mới upload private/chạy. B3 dùng `--phase b3` ở submit/collect/verify. Carry giữ tên `b2-carry.json` do dùng chung merger. Kiểm riêng chuẩn bị, đóng gói và metadata offline trước lần gửi đầu.
9. Hoàn thiện báo cáo tiếng Việt, hash, draft PR và trạng thái cuối. Chỉ bật lại lịch khi chỉ dẫn tiếp tục cho phép khôi phục workflow đó.

## Môi trường local

Từ gốc worktree, Python khoa học là `../../.venv/bin/python`. Dùng `PYTHONPATH=outputs/v5_panel_20261106T025157Z/verify-deps:src` để ghim NumPy 1.26.4, SciPy 1.14.1 và scikit-image 0.25.2. Thêm `outputs/v5_panel_20261106T025157Z/b2/analysis-deps` cho Optuna khi phân tích B2. `OPENBLAS_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1` phù hợp kiểm thống kê local.

Python có Kaggle SDK là `../sonicmaster-kaggle/.qa/kaggle-control/bin/python`, với `PYTHONPATH=src` cho collector/submit. Credential được script đọc từ cấu hình local và đưa vào environment. Log lưu trong output cần loại đường dẫn local tuyệt đối.
