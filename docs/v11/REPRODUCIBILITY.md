# Tái lập v11

Nhánh research-v5-panel. Phase L commit 337c1fc, bổ sung split trước khóa 1b5e4b3; PREREG commit 85e4d58; pilot code/launch commit 198c7eb; kết quả pilot 28a7129. Launch receipt ghi hash script thực và commit cho từng phase. `registry/runs.jsonl` nối catalog F1 lịch sử, không sửa registry cũ.

Lệnh từ gốc worktree, dùng Python của venv dự án đã có NumPy/SciPy/sklearn/Optuna/soundfile; dependencies pin ở receipt `pilot-inputs.json`:

```bash
export PYTHONPATH=src:outputs/v5_panel_20261106T025157Z/verify-deps:outputs/v5_panel_20261106T025157Z/b2/analysis-deps
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -m pytest tests/v8 tests/v11 -q --tb=short -p no:cacheprovider
python scripts/v11/pilot.py
python scripts/v11/importance.py
python scripts/v11/audit_pilot.py
python tools/make_figures_v11.py
python scripts/v11/paper_bundle.py
python tools/registry_check.py
```

**Không chạy lại vào output này.** Các script ghi receipt bằng mode `x`, do đó từ chối overwrite. Tái lập cần checkout/output mới, đổi OUT trước khi khóa kế hoạch mới; không xóa receipt để vượt guard. Pilot chính đã dùng env venv của root dự án, không python hệ thống thiếu dependencies. Seed11203; bootstrap10000 theo nguồn, 200 theo trial; không GPU mới. Không có lệnh Kaggle trong v11. Không khởi động launcher cũ 60/58.

Mạng dùng: công cụ web đọc tài liệu/venue; GitHub fetch PR4, push nhánh và update body theo người dùng. Không gửi tin, comment, publish, merge hoặc đổi draft. Danh sách URL/level đọc ở LIT_REVIEW/VENUES. Tài liệu không truy cập được ghi rõ, không điền theo trí nhớ.

Lỗi mã tự viết trước launch: split floor nhóm hiếm sửa một lần (receipt giữ bản đầu); syntax pilot/common sửa một lần; syntax importance sửa một lần. Chưa có trial thất bại hoặc retry computation trong pilot. Test final sau package là kiểm bổ sung vì có code mới; không broaden test baseline ngoài phạm vi.


## Đóng gói và kiểm cuối

Các bước thực chạy sau importance: `scripts/v11/audit_pilot.py`, `tools/make_figures_v11.py`, `scripts/v11/paper_bundle.py`, `scripts/v11/compile_paper.py`, `scripts/v11/audit_package.py`. Interpreter thực là `../../.venv/bin/python` từ gốc worktree; env như trên. PDF nguồn `paper/v11/main.tex` giữ nguyên, bản `render.tex` chỉ thay font TeX Gyre thiếu bằng Times New Roman/Arial đã cài. Receipt lỗi font đầu và repair1/2 giữ riêng; không cài thư viện hoặc tải font.

Wrapper Python inline của lần compile đầu đã ghi nhầm hash generator như hash wrapper. `compile-launch-correction.json` nêu hash wrapper lúc launch chưa xác minh; registry có failed run riêng, S8 FAIL. Không sửa receipt gốc hoặc dựng hash launch ngược. Contact-sheet lần đầu dùng Python hệ thống thiếu PIL, sửa bằng venv có sẵn (1/2), không cài hoặc chạy lại nghiên cứu.

`tests-final.log`: 39 PASS; `registry-final.json`: clean62 dòng. `final-local-audit.json`: 60 check số hình/bảng, 24 ô bản thảo, 48 hash WAV; không tái tính phổ F6/learned PQ-CLAP. PDF đã xem đủ5 trang và8 hình, không clipping/overlap nhận thấy. Hash artifact đầu vào/đầu ra ở registry/manifest. CPU accounting chỉ tổng các phase đo được, chưa gồm interpreter teardown, shell, web, compiler child hoặc test.

Mã snapshot sửa lỗi macOS `Python` viết hoa, receipt helper-process-correction trong handoff; các snapshot cũ không chứng minh PID56693 vắng. Không restart reminder hoặc signal process. Script vẫn `PUSH_MODE=none`, không launchd.
