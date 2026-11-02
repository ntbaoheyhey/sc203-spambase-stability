# Cập nhật sau làm rõ yêu cầu TA

**Đang sửa phần chọn paper/đề tài.** Rank A/A* là rank venue đã xuất bản của paper gốc; khuyến nghị H2/target ICME bên dưới thuộc bản cũ, không còn là quyết định hiện hành. Đọc AMENDMENT_PAPER_FIRST.md. Automation mỗi giờ đã ACTIVE trong đúng chat. Không chạy model thật.

---

# SC203 v4 handoff

**Phase v4-A/B/C/D xong; chờ nhóm chọn hướng và duyệt ngân sách trước khi chạy baseline.** Đây là hoàn tất phần tra cứu/thiết kế/hạ tầng của prompt, không phải nghiên cứu hay paper đã hoàn tất.

Nhánh `research-v4-rescope` được tạo từ `origin/orchestrator-sc203`, base `3a77b83`, trong worktree riêng để bảo toàn thay đổi v3 chưa commit ở checkout cũ. Implementation commit: `9ab323406dffff316f73a12f0bc602e1cc007426`. Hai smoke runs ghi đúng SHA này. Đã push và mở [draft PR #3](https://github.com/ntbaoheyhey/sc203-spambase-stability/pull/3) vào `orchestrator-sc203`; metadata nằm trong `session/pr_receipt.json`. Không merge, không push main, không force-push hoặc publish public.

## Khuyến nghị trong 10 dòng

1. [ASSUMED] Chọn **H2**, robust vocals dưới degradation, LoRA/FiLM + clean-preservation có controls.
2. [VERIFIED source] Baseline **Sony BS-RoFormer large 72.2M**, `bsroformer_large.zip`, release v1.0.0; archive SHA trong YAML.
3. [REPORTED] **11.40 dB vocals**, MUSDB18-HQ test, museval median-of-medians; không phải score nhóm tái lập.
4. [ASSUMED] Mục tiêu **paired Δ≥0.5 dB**, clean retention margin −0.2 dB; chưa có điểm dự đoán tuyệt đối.
5. Gap corruption **chưa đo**; calibration validation phải thấy ≥1 dB operational headroom ở cả hai conditions.
6. IRM/IBM là diagnostic, không upper bound mọi model; SDR không có trần hữu hạn.
7. [VERIFIED rank] Target **ICME A** (CORE2023/ICORE2026); CFP 2027 deadline 30/12/2026 AoE; page limit UNVERIFIED.
8. Backup stretch **ACM Multimedia A***; chưa có bằng chứng đủ mạnh để cam kết A* trong budget hiện tại.
9. H1 vướng prior art LoRA/pre-post và 45/46 cross-stem RawStems overlaps; H3 novelty thấp hơn.
10. [ASSUMED] 64 trials, budget envelope **97 GPU-h**, phải đo throughput/memory trước HPO; không train-from-scratch.

## Literature và files

**43 tài liệu verified**, **2 candidates UNVERIFIED bị loại** khỏi bibliography/BibTeX/SOTA; một ID không liên quan cũng bị loại. Coverage A1/A2/A3/A4/A5/A6 = **8/9/8/6/7/5**. SOTA có **104 dòng verified về nguồn/vị trí**, và **cũng chính 104 dòng đó là REPORTED-only chưa tái lập**; 0 dòng model score do nhóm chạy. Không cộng hai count thành 208. Blocked HTTP endpoints và page-without-content không được dùng để nâng verification.

Danh sách đầy đủ file tạo/sửa trong `FILE_MANIFEST.csv` (diff với base), gồm:

- Research: `bibliography.csv`, `refs_v4.bib`, `search_log.csv`, `sota_table.csv`, `baselines.csv`, `datasets.csv`, `venues.csv`, `direction_scores.csv`, `unverified_sources.csv`, `catalog_audit.json`, `build_catalog.py` trong `docs/v4/`.
- Tài liệu: `LIT_REVIEW.md`, `DIRECTION_MEMO.md`, `LOGGING.md`, `HPARAM_PLAN.md`, `PREREGISTRATION_v4.md`, `SOURCE_METHOD.md`, `HANDOFF.md`; `configs/v4_search_space.yaml`.
- Code mới: `src/msr_lab/runlog.py`, `tools/recall.py`, `tools/v4_smoke.py`; tests `test_runlog.py`, `test_runlog_audio.py`.
- Code sửa: `src/msr_lab/models.py`, `src/msr_lab/study_audio.py` — đưa WPE/chunk/overlap/guard vào config, thêm intermediate callback, tính RTF theo duration.
- Evidence: `docs/v4/sources/` có access/search/GitHub receipts, metadata roster/config snapshots; `docs/v4/session/` có command/error/test/protected-file receipts; `fixture_manifest.json`, `smoke_recall.md`.
- Run outputs: `results/v4/registry.csv` và hai `<run_id>-smoke/` bên dưới, mỗi run có metadata, metrics, events, summary và integrity receipt.

**715 file** kế thừa thuộc `results/pilot_*`, `results/v2`, `results/v3`, `demo/` giữ nguyên SHA256. Không chỉnh file kết quả cũ hoặc mở rộng rubric/orchestrator. HTML/PDF source cache chỉ giữ local trong docs/v4 và không commit full papers; access hashes và reviewed transcriptions đã commit. Local Git exclude chỉ dành cho cache này và registry lock file.

## Test và smoke receipts

Lệnh kiểm tra cuối:

```bash
/Users/bao/Documents/ChatGPT/sc203/.venv/bin/python -m pytest tests/test_runlog.py tests/test_runlog_audio.py tests/test_pipeline.py tests/test_numerics.py tests/test_order.py -q
```

**[VERIFIED] Exit 0; 41 tests passed; pytest 7.06 s, command wall 7.643386 s.** Trong đó 21 tests runlog/config propagation, 20 regression numeric/ordering fixtures. Bao gồm append-only/concurrency, failed registration, full config columns, stable hash qua hai runs, dirty refusal, SIGTERM/SIGKILL recovery và scanner hardcoded hyperparameters. `session/test_receipt.json` ghi argv/stdout/timing; snapshot của receipt và các số test cũng được successful smoke lưu vào config/secondary metrics, recall được từ registry.

| run_id | purpose | model | seed | primary_metric | primary_value | status | wall_seconds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 20261102T174756Z-9ab32340-d712cd69 | smoke | identity_fixture | 203 | fixture_mse | 9.999999999999982e-05 | ok | 0.17673725000349805 |
| 20261102T174810Z-9ab32340-d712cd69 | smoke | identity_fixture | 203 |  |  | failed | 0.22946145800233353 |

Bảng numerical tự động từ recall nằm trong `smoke_recall.md`; không chỉnh value của bảng đó. Hai runs đều dưới 30 giây CPU, không torch/model inference hoặc training. Fake step được đánh `fixture_only=true`; fixture MSE không phải audio research result. Đường dẫn thư mục là `results/v4/<ID>-smoke/`.

```bash
python tools/recall.py --run-id 20261102T174756Z-9ab32340-d712cd69
python tools/recall.py --query 'model==identity_fixture & seed==203'
python tools/recall.py --query 'purpose==smoke' --format markdown
```

Recall kiểm tra config/manifest/artifact hashes; integration receipt xác nhận clean successful preflight, đầy đủ file, failed trace và elapsed cap. `git diff --check` pass. Preregistration/test-receipt enforcement cho real H2 runner **mới là kế hoạch**, chưa có training runner/adaptation implementation.

## Mọi command failure và source-access failure

`session/command_errors.jsonl` giữ **7 command failures**, gồm:

1. `git fetch origin orchestrator-sc203 && git show-ref --verify refs/remotes/origin/orchestrator-sc203 ...`: **exit 128**; fetch không tạo remote-tracking ref do refspec. Explicit fetch `refs/heads/orchestrator-sc203:refs/remotes/origin/orchestrator-sc203` đã thành công trước tạo worktree.
2. Inline Python HTML metadata inspection: **exit 1, UnicodeDecodeError**, scholarly response không decode UTF-8; bỏ response khỏi usable evidence, đọc các metadata còn lại riêng.
3. Inline Python HTDemucs/SCNet table extraction attempt 1: **exit 1, SyntaxError**, literal backslash-n trong `if` suite; chưa thay file.
4. Inline Python extraction/error-ledger attempt 2: **exit 1, SyntaxError**, cùng lỗi quoting trong `with` suite; đã ghi cả hai lần và rerun bằng multiline template.
5. Inline Python protected-file/catalog-count audit: **exit 1, SyntaxError**, literal backslash-n trong `with`; rerun thành công, không đổi protected bytes.
6. `tools/v4_smoke.py --test-receipt docs/v4/session/test_receipt.json --allow-dirty --dirty-reason ... --fail-fixture`: **exit 1 có chủ ý**, RuntimeError fixture; đây là test failure path đã được ghi `failed`, không phải test suite thất bại.
7. `git diff --check origin/orchestrator-sc203`: **exit 2**, trailing whitespace trong source snapshots và blank EOF của BibTeX; đã normalize whitespace ở các file v4 mới, sửa generator và rerun check thành công. Không đổi source facts hoặc protected files.

Source access: IEEE Apollo HTTP420 (paper xác minh qua arXiv); guessed validation URLs HTTP401 (đúng alias MSRBench được tìm sau); Semantic Scholar HTTP429; SCImago/ACM DOI HTTP403; web tool chặn CORE/CVF/DOI ở một số lượt (CORE/CVF đọc được qua direct HTTP). OpenReview HTTP200 browser challenge và một IEEE HTTP202 empty body không xác nhận nội dung paper. CVF candidate có abstract nhưng chưa có allowed identifier verified; candidate đó và Enhance Then Separate nằm trong unverified table. Chi tiết mỗi URL/UTC/status ở access/web receipts; không suy diễn 401 thành quyền truy cập hoặc sự tồn tại của private dataset.

## Chưa làm và quyết định cần nhóm

Chưa tải dataset/checkpoint, train/fine-tune, inference model, HPO/fANOVA/PED thật, measure GPU, run held-out test, viết paper submission hoặc public release. Không claim cải thiện chất lượng, SOTA, A* feasibility hay novelty đã chứng minh.

Nhóm cần chọn H2 hoặc hướng khác, duyệt **97 GPU-h giả định** và GPU 16GB, duyệt MUSDB18-HQ **22.6567 GB** + checkpoint **0.2708 GB** (challenger optional **0.2664 GB**), storage/output budget và license/provenance gate. MoisesDB optional 30–60 GB là estimate chưa đo. Không cần RawStems 187.5 GB/MSRBench 28.4 GB cho H2 core.

Sau duyệt: nối model runner với runlog; khóa resolved vendor configs và data manifest; calibration train/val; nếu vượt budget hoặc gap không đủ thì amendment trước HPO; chốt config trên validation; claim exclusive test receipt trước một locked test batch. SCImago quartiles, separate Sony weight license và exact Moises download size còn UNVERIFIED. ICME là target A có chứng cứ rank; acceptance vẫn phụ thuộc kết quả và novelty.
