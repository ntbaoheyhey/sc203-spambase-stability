# Handoff hiện hành · Kaggle / official data

Đề tài đã được TA/nhóm đồng ý; user yêu cầu chuẩn bị chạy trên data của dự án, GPU **T4 ×2**. Bộ chuẩn bị hiện hành nằm trên nhánh `codex/sonicmaster-kaggle`, worktree `.worktrees/sonicmaster-kaggle`.

- [Runbook tiếng Việt](../kaggle/README.md): 4 notebook, private inputs, Secrets, export/resume.
- [Amendment](../kaggle/AMENDMENT.md): bỏ MUSDB; official train/val/test; scope, constraints và thay đổi phương pháp.
- [Verification](../kaggle/VALIDATION.md): những gì đã chạy và chưa chạy, không đồng nhất CPU fixtures với model results.
- Code mới `src/sonic_refine`, manifest/config `configs/kaggle`, notebook `notebooks/kaggle` và đóng gói `scripts/kaggle`.

Đã audit 175.000 metadata rows, 25.000 source, không overlap official splits. Một cặp audio train kiểm PCM khớp bản Parquet; không train/infer model thật. Cần nhóm tự cấp quyền VAE/HF Secret, chạy calibration trên Kaggle, sau đó mới biết VRAM/RTF và chất lượng. Không còn chờ xin duyệt lại đề tài; không tự chạy jobs hoặc publish data thay nhóm.

Code/results/registry cũ được giữ nguyên. `FILE_MANIFEST.csv` dirty từ worktree research-v4-rescope được để nguyên tại đó; ledger mới tách ở `docs/kaggle`.

---

# Snapshot handoff trước khi có xác nhận Kaggle (lịch sử)

# SC203 v4 handoff — bản hiện hành sau clarification

**Phase v4-A/B/C/D xong; chờ nhóm chọn hướng và duyệt ngân sách trước khi chạy baseline.** Paper và đề tài khuyến nghị đã chọn: **SonicMaster (ICML 2026, A*) → Selective Residual Refinement for Content-Preserving Music Restoration**. Đây là hoàn tất search/selection/proposal/logging fixture, không phải research đã hoàn tất.

Người dùng đã làm rõ A/A* là rank venue xuất bản của **paper gốc**, không phải nơi nhóm dự định nộp bài. Khuyến nghị H2/target ICME ban đầu đã supersede; xem AMENDMENT_PAPER_FIRST.md và snapshots trong superseded/. Không có model experiment nào chạy dưới plan cũ.

## Cập nhật dataset theo TA — 03/11/2026, 21:40 ICT

Người dùng gửi góp ý TA: không dùng MUSDB để train; tìm dataset gần domain SonicMaster. Xem [DATASET_FOLLOWUP_20261103.md](DATASET_FOLLOWUP_20261103.md). **Các mô tả MUSDB86/14train/val trong kế hoạch cũ không còn là phương án để thực thi.** Chưa chốt train dataset/subset mới; khuyến nghị subset song-disjoint của SonicMaster official train trước, MTG-Jamendo để tạo thêm paired data khi cần, FMA/DeepAFx là external-evaluation candidates có điều kiện. Không train/tuning trên MUSDB trong phương án tiếp theo.

Đã mở nguồn chính thức: SonicMaster paper/card, MTG-Jamendo/Zenodo và code mastering, FMA paper/README, DeepAFx paper/downloader, JamendoMaxCaps paper/card, SigSep/MedleyDB. Có căn cứ cần chỉnh diễn đạt: không được khẳng định toàn bộ MUSDB chưa mastering; SigSep tutorial ghi mastered với DAW. Tất cả dataset counts/sizes là metadata hoặc REPORTED, chưa tải/đo audio; corpus quality/overlap và subset budget chưa audit. Budget92GPU-h của plan MUSDB cần tính lại nếu đổi data. Main bibliography47 và SOTA118 không bổ sung score rows trong lượt này.

Artifacts mới: DATASET_FOLLOWUP_20261103.md và hai source-access receipts dataset_followup_20261103_web.json/extra.json; append16queries vào search_log.csv. Hai shell failures mới: exit2 do thiếu text cache và exit1 do quoting script validation, đã log và sửa; HTTP404/403 và arXiv lookup không liên quan đã loại và ghi receipts. Không chạy model/test mới. FILE_MANIFEST.csv có thay đổi từ trước lượt này (xóa dòng TA_APPROVAL_BRIEF); giữ nguyên, không stage thay đổi đó.

## Checkpoint heartbeat — 2026-11-03T02:57:05.402358+07:00

[VERIFIED] Trigger UTC 2026-11-02T19:45:39.535Z; kiểm tra trên nhánh research-v4-rescope tại commit 123f3be5f0f7cade71577f237ddd69e7c695b689. Worktree sạch trước checkpoint, không có tiến trình fetch/smoke/test SC203 đang chạy. Counts giữ nguyên: 47 tài liệu verified, 118 score rows REPORTED, 0 model runs thật; không có command failure mới. Đã cập nhật handoff và xóa lịch định kỳ vì phase được giao đã hoàn tất, bước tiếp theo cần nhóm duyệt paper/đề tài, download/VAE và ngân sách GPU. Không chạy baseline, training hoặc tải dữ liệu/checkpoint. Đây không phải tuyên bố nghiên cứu hoàn tất.

## Bản gửi TA — 2026-11-03T10:52:02.306231+07:00

[VERIFIED] Đã tổng hợp [TA_APPROVAL_BRIEF.md](TA_APPROVAL_BRIEF.md) theo yêu cầu mới: link paper/rank/code/checkpoint/dataset, input/output, gap, protocol, đầu ra và các quyết định xin TA duyệt. Nội dung dùng lại evidence đã xác minh; không mở rộng search hoặc chạy model/test mới. Bản này ghi rõ số paper là REPORTED, head/gain/budget là ASSUMED; phân biệt train/eval reference với inference input, và MUSDB extension với paper headline protocol. Repo private: gửi file/nội dung nếu TA chưa có quyền đọc, không đổi permissions.

Base của lượt tổng hợp là commit `f583a075a0c400e933a9b8b1e294178adeea71e0`, nhánh `research-v4-rescope`. **Trạng thái mới kiểm chứng trên GitHub:** PR #3 đã MERGED vào `orchestrator-sc203` lúc `2026-11-03T03:40:20Z`, merge commit `f7a63a1fab1276510002206b63bbbbbefe11b533`; không còn draft như checkpoint trước. Lượt này không thực hiện merge, chỉ cập nhật tài liệu v4 và ledger/manifest trên nhánh được phép; code, smoke và kết quả cũ không đổi. Lượt này có hai command nonzero: rg no-match và inline Python quoting; đã xử lý và ghi ledger. Bước tiếp theo vẫn là nhóm/TA duyệt proposal, protocol, dependency/download và GPU budget; chưa chạy baseline. GitHub receipt có trong session/commands.jsonl.

## Đọc trước

1. PAPER_SELECTION.md — publication/rank evidence, so finalists, baseline/gap/compute.
2. TOPIC_PROPOSAL.md — method, shortcut controls, hypothesis và success/failure criteria.
3. CODEX_DEEP_SEARCH_PROMPT.md — prompt copy dùng lại đúng ý TA.
4. DIRECTION_MEMO.md, HPARAM_PLAN.md, PREREGISTRATION_v4.md và configs/v4_search_space.yaml — kế hoạch hiện hành.
5. LOGGING.md, SOURCE_METHOD.md và FILE_MANIFEST.csv — hạ tầng, nguồn, toàn bộ file tạo/sửa.

## Khuyến nghị trong 10 dòng

1. [VERIFIED] Paper: SonicMaster, ICML2026; PMLR https://proceedings.mlr.press/v306/melechovsky26a.html .
2. [VERIFIED] ICML A* theo CORE2023/ICORE2026, đúng acronym; URL/UTC trong venues/source receipts.
3. [VERIFIED metadata] Public baseline HF amaai-lab/SonicMaster revision93c7fa73c4dd446c9e656af34524b5f6a416afda, model.safetensors3.452GB, cardApache-2.0.
4. [REPORTED] Table3 published PDFp8, All snippets: FAD-CLAP0.073, mel-SSIM0.609, PQ7.705; chưa reproduce.
5. Input tương ứng0.106/0.777/7.026: restoration/perception tốt hơn nhưng fidelity chưa giữ được đồng thời.
6. [VERIFIED source] Section6/A.10 thừa nhận latent artifacts; theoretical SSIM headroom0.391 không phải achievable gain.
7. [ASSUMED] Head≤2Mparams, backbone freeze/cache, init tại baseline output; học correction có gate/prompt/loss preservation.
8. Useful target+0.03SSIM và giữ≥95% attribute benefit; phải hơn best scalar blend để tránh copy-input/simple-tuning shortcut.
9. [ASSUMED] 32 head trials, fANOVA+PED, OAT≥3seeds, source-cluster statistics, một locked test batch;92GPU-h envelope.
10. Paper/đề tài đã đề xuất; chưa chứng minh novelty/effectiveness/16GBfit. Không chọn venue nộp bài thay cho chọn anchor.

**Data feasibility update:** Full SonicMasterDataset505.5957GB không dùng làm core download. Core protocol là MUSDB18-HQ mixtures22.6567GB,86train/14val/50test songs, corruption theo recipe đã khóa. Đây là extension/OOD evaluation; không gọi paper headline là reproduced baseline trên MUSDB. VAE README/LICENSE endpoints trả401, access/terms còn gate chưa giải quyết; không bypass.

## Git, automation và bảo toàn

Worktree: /Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v4-rescope. Branch research-v4-rescope tạo từ origin/orchestrator-sc203 tại3a77b8370c8bd00d2b4b1beffd87bcf1a7bd27a3. [PR#3](https://github.com/ntbaoheyhey/sc203-spambase-stability/pull/3) từng được tạo draft vào orchestrator-sc203; kiểm tra mới ngày03/11/2026 cho thấy đã MERGED như receipt trên. Agent không merge trong lượt tổng hợp này; chỉ commit/push research-v4-rescope, không main/force-push/publish public. Implementation SHA9ab323406dffff316f73a12f0bc602e1cc007426 là SHA trong smoke records; revision sau đó chỉ research/docs/evidence.

715 file thuộc results/pilot_*,results/v2,results/v3,demo giữ nguyên hash. Checkout v2/repository có thay đổi v3 chưa commit đã được để nguyên. Raw HTML/PDF cache mới chỉ local trong docs/v4/sources và không commit full papers; relevant metadata/snapshots/access hashes đã giữ.

Automation **sc203-v4-ghi-handoff-v-ti-p-t-c-m-i-gi** đã được **xóa** tại checkpoint heartbeat ngày 03/11/2026: phần công việc được giao đã bàn giao và hiện cần nhóm duyệt trước baseline, nên không còn bước nghiên cứu được phép để tiếp tục theo lịch. Receipt/history ở session/automation_receipt.json và session/heartbeat_20261102T194539Z.json. Không thay đổi automation của chat khác.

## Counts và files

**47 tài liệu verified**, **2 candidate UNVERIFIED bị loại** khỏi bibliography/BibTeX/SOTA. Coverage A1/A2/A3/A4/A5/A6=8/10/10/7/7/5. Một arXiv ID tra nhầm không liên quan đã loại. SOTA có **118 rows verified về nguồn/vị trí; cũng chính118 rows đều REPORTED-only**,0 locally reproduced model scores. Không cộng hai count.

Files tạo/sửa đầy đủ ở FILE_MANIFEST.csv, phân biệt committed artifacts và local verification cache:
- docs/v4/: literature/search/bibliography/BibTeX, SOTA/baseline/dataset/venue CSVs, paper_selection.csv, paper/topic memo, prompt, importance/preregistration/logging/source-method docs, handoff/amendment, receipts và superseded history.
- configs/v4_search_space.yaml: prospective search-space hiện hành; không là direct runlog input.
- src/msr_lab/runlog.py, tools/recall.py, tools/v4_smoke.py và tests/test_runlog*.py mới.
- src/msr_lab/models.py, src/msr_lab/study_audio.py sửa: resolved WPE/chunk/overlap/guard config, event callback và duration-based RTF.
- results/v4/registry.csv và hai run directories bên dưới. Không sửa bytes của hai smoke records trong revision paper-first.

## Verification và recall

Lệnh pytest cuối:
    /Users/bao/Documents/ChatGPT/sc203/.venv/bin/python -m pytest tests/test_runlog.py tests/test_runlog_audio.py tests/test_pipeline.py tests/test_numerics.py tests/test_order.py -q

**[VERIFIED] Exit0;41passed; pytest7.06s; command wall7.643386s.** Gồm21runlog/config-propagation và20legacy CPU fixture regressions. Tests gồm append-only, concurrency, failed/dirty registration, all config columns, stable hash qua hai runs, SIGTERM/SIGKILL recovery và hardcoded-hparam scanner. Code/tests không đổi sau lần pass; revision sau chỉ docs/catalog. session/test_receipt.json cũng được successful smoke snapshot/registry secondary metrics giữ.

Bảng dưới sinh nguyên văn từ tools/recall.py --query 'purpose==smoke' --format markdown:

| run_id | purpose | model | seed | primary_metric | primary_value | status | wall_seconds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 20261102T174756Z-9ab32340-d712cd69 | smoke | identity_fixture | 203 | fixture_mse | 9.999999999999982e-05 | ok | 0.17673725000349805 |
| 20261102T174810Z-9ab32340-d712cd69 | smoke | identity_fixture | 203 |  |  | failed | 0.22946145800233353 |

Cả hai dưới30giâyCPU;4synthetic items,1artificial step mỗi run. Failed run là intentional exception có traceback và dirty reason; không phải test suite thất bại. Fixture MSE không là research result. ID base tra được bằng recall; thư mục có suffix-smoke.

    python tools/recall.py --run-id 20261102T174756Z-9ab32340-d712cd69
    python tools/recall.py --query 'model==identity_fixture & seed==203'

Recall kiểm tra hashes/config/manifest/artifacts. Published SonicMaster Table3p8 đã kiểm trực quan; CSV/bib/source-key/topic minimum/YAML budget checks pass. Full-branch git diff --check pass sau normalize whitespace của source snapshots v4 mới.

## Lịch sử command nonzero (12), không che lỗi

1. Initial git fetch + show-ref origin/orchestrator-sc203: exit128, chưa tạo tracking ref; explicit refspec fetch đã sửa trước tạo worktree.
2. Inline Python metadata inspection: exit1 UnicodeDecodeError ở scholarly response; response không dùng làm evidence, metadata còn lại đọc riêng.
3. HTDemucs/SCNet inline extraction attempt1: exit1 SyntaxError từ literal backslash-n; chưa đổi file.
4. Extraction/error-ledger attempt2: exit1 cùng lỗi quoting; cả hai được ghi, rerun bằng multiline template.
5. Inline protected-file/catalog audit: exit1 SyntaxError từ literal backslash-n; rerun pass, protected bytes không đổi.
6. tools/v4_smoke.py ... --fail-fixture: exit1 có chủ ý; registry failed/traceback được xác minh.
7. git diff --check origin/orchestrator-sc203: exit2 trailing whitespace ở source snapshots/BibTeX EOF; normalize chỉ v4 mới, sửa generator, rerun pass.
8. git rev-parse HEAD origin/research-v4-rescope: exit128 vì restricted fetch refspec không có local tracking ref dù push thành công. git ls-remote origin refs/heads/research-v4-rescope xác minh remote SHA; final verification dùng direct remote ref.

9. Lượt tổng hợp gửi TA ngày 03/11/2026: `rg --files -g AGENTS.md` trả exit1 vì không có match, khiến chuỗi đọc tài liệu dừng. Đã đọc lại bằng lệnh riêng exit0; không phải lỗi test.
10. Inline Python cập nhật handoff/manifest/ledger trả exit1 SyntaxError do literal backslash-n; script chưa thực thi. Chuyển sang script multiline và ghi cả hai nonzero commands.

11. Lượt tìm dataset tối03/11/2026: đọc text cache SonicMaster không tồn tại, rg exit2; đã dùng primary HTML và metadata thay thế.

12. Script validation inline trả exit1 SyntaxError do literal backslash-n; chạy lại script multiline và xác minh receipts/search rows thành công.

Chi tiết argv/errors/resolution ở session/command_errors.jsonl; successful command ledger riêng. Source failures gồm IEEE420/202empty, guessed HF validation401, SemanticScholar429, SCImago/ACM403, guessed PMLR PDF404 (đã mở đúng PDF từ actual landing-page link). Browser challenges/empty content không là verified paper. access.jsonl/web receipts giữ từng URL/UTC/status.

## Chưa làm và bước tiếp theo

Chưa tải dataset/checkpoint, chạy baseline/model, train/refiner/HPO/fANOVA/PED thật, measure GPU, test held-out, viết submission hoặc publish. Chưa chứng minh method mới hơn toàn bộ literature hoặc hiệu quả thực tế. Source paper A* không có nghĩa đề tài của nhóm sẽ được accept A*.

Nhóm cần duyệt paper/đề tài, download model3.45GB+VAE+dataset/storage, license/dependency access và budget92GPU-h giả định. Cap2GB trong phase này được tuân thủ: không tải weights/audio. 16GBfit/RTF và unique source-ID split cần calibration/audit sau duyệt.

Sau duyệt: pin exact model/vendor/metric configs, verify weights/IDs, thiết kế versioned refiner campaign registry schema không rewrite smoke registry, nối runner với runlog, calibration train/val, rồi fixed HPO/ablation/confirm. Cấu hình chỉ chọn bằng validation; exclusive receipt trước một test batch. Không dùng kế hoạch H2 trong superseded/ để chạy.

**Phase v4-A/B/C/D xong; chờ nhóm chọn hướng và duyệt ngân sách trước khi chạy baseline.**
