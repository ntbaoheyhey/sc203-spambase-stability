# Prompt Codex — chọn paper A/A* rồi đề xuất đề tài có thể cải thiện baseline

Copy khối dưới đây vào Codex. Ngôn ngữ trả lời: tiếng Việt; thuật ngữ kỹ thuật giữ English.

---

Bạn là research engineer cho SC203. Hãy **thực hiện deep literature search có kiểm chứng, chọn một paper gốc rồi đề xuất một đề tài cụ thể để cải thiện baseline của paper đó**. Không chỉ viết kế hoạch tìm kiếm hoặc liệt kê bài.

## Hiểu đúng lời TA

Paper gốc hiện tại được TA đánh giá rank B và cần thay. **Paper mới được chọn phải đã xuất bản/accepted ở venue A hoặc A***, được xác minh từ proceedings/official acceptance page và CORE2023 hoặc bản mới nhất. Đây KHÔNG phải yêu cầu chọn venue mà nhóm dự định nộp paper tương lai. Một paper có arXiv ID và claim “submitted to ICML” chưa đủ. Rank cao cũng không tự chứng minh baseline tốt.

TA yêu cầu: (1) mọi con số/tham số trung gian của experiments phải recall được từ log; (2) phải phân tích hyperparameter importance; (3) anchor paper A/A*; (4) baseline đủ mạnh, recognized/SOTA hoặc gần SOTA trong đúng task/protocol, nhưng chưa gần hoàn hảo đến mức không đo được improvement. Không chọn một baseline yếu chỉ vì dễ thắng.

## Bối cảnh và giới hạn

Ưu tiên audio/music restoration, enhancement hoặc related audio ML; có thể đề xuất chuyển task nếu evidence/compute tốt hơn nhưng phải giải thích trade-off. Pilot MSR pre/post restoration cũ không là evidence cho method mới: sample nhỏ, song-ID chưa xác minh, không train. Không mặc định giữ đề tài cũ, H1/H2/H3 hay một kỹ thuật LoRA/FiLM trước khi chọn paper.

Repo private `ntbaoheyhey/sc203-spambase-stability`. Worktree hiện hành `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v4-rescope`, branch `research-v4-rescope`, draft PR #3 vào `orchestrator-sc203`. Kiểm tra state trước; **reuse branch/worktree đã tồn tại**, không reset/recreate làm mất việc. Nếu bắt đầu fresh chưa có branch, tạo từ `origin/orchestrator-sc203`. Chỉ commit/push nhánh này, PR draft vào orchestrator-sc203. Không main/merge/force-push/quyền repo/mời người/email/publish public.

Giữ nguyên byte `results/pilot_*`, `results/v2`, `results/v3`, `demo/`. Research output mới trong `docs/v4/`; experiment output tương lai trong `results/v4/<run_id>/`. Không mở rộng rubric/orchestrator/checkers của paper cũ. Dùng hạ tầng `runlog.py`/`recall.py` đã có, sửa chỉ khi cần.

Budget mặc định: 1 GPU 16GB, ≤100 GPU-h; không coi quota Colab/Kaggle là guaranteed. **Không chạy training/inference model thật trong lượt này**, không tải dataset/checkpoint >2GB; chỉ đọc paper/code metadata/README/model cards/license, và CPU fixture nhỏ nếu cần. Chưa có measured GPU timing thì ghi ASSUMED và đặt calibration gate, không bịa runtime.

## 1. Tìm và sàng lọc paper trước

Tìm systematic theo task và failure mode trên arXiv, PMLR, OpenReview, ISCA, ACL/IEEE/DOI, official GitHub/HF. Ưu tiên 2023–2026; giữ bài nền tảng khi thật sự cần. Lập shortlist ít nhất 5 candidate đáng xem, rồi deep-read 3 candidate mạnh nhất; không pad danh sách bằng bài không liên quan chỉ để đủ số.

Mỗi paper ghi: title, authors, year, actual publication venue/type, DOI/arXiv/proceedings URL, accessed_utc, official publication evidence, CORE rank/source/version, task/dataset/split, primary metric đúng định nghĩa/aggregation, reported score với table/page/section, extra training data, code URL, exact checkpoint/revision/hash nếu có, license, required dependency weights, dataset/checkpoint sizes, memory/compute evidence và failure modes.

Phải **mở nguồn thật**. Phân biệt `[VERIFIED]` source/metadata/command, `[REPORTED]` author performance, `[ASSUMED]` estimate/hypothesis. Nguồn không mở được → UNVERIFIED, không vào verified bibliography/SOTA. 200 browser challenge hoặc 202 empty response không phải verified paper. Không suy đoán author/year/venue từ trí nhớ. Log query, engine, UTC date, actual returned hits, retained count; API không trả counts thì ghi NA, không chế số.

## 2. Baseline strength và “vừa đủ gap”

Với mỗi finalist, kiểm tra baseline paper có còn strong so với các công trình 2025–2026 trên **cùng protocol** không. Không dùng rank thay cho chất lượng baseline, hoặc lấy score paper gán cho checkpoint khác. Chỉ so số cùng dataset/split/metric/aggregation; khác protocol phải tách/flag.

Định nghĩa headroom cụ thể: metric maximum khi có ý nghĩa, clean/reference comparator, oracle giới hạn một estimator family, hoặc failure subset được paper xác nhận. Phân biệt theoretical gap với achievable gap trong budget. SDR unbounded; IRM không là upper bound mọi neural model; score của AI quality predictor trên reference không là trần tuyệt đối. Không kết luận một chênh lệch metric chính là audible improvement/hallucination.

Loại paper nếu: không đủ publication/rank evidence; không có artifact để reproduce; baseline đã quá yếu; benchmark quá saturated; gap chỉ do metric/protocol/leakage; compute/rights không phù hợp. Với uncertainties có thể giải quyết bằng calibration sau duyệt, nêu gate và fallback rõ ràng.

## 3. Chọn một paper, rồi suy ra một đề tài

Chấm candidates theo baseline strength, meaningful headroom, paper eligibility A/A*, reproducibility/checkpoint, data/identity/license, 16GB/100h feasibility và hyperparameter-importance suitability. Chọn một paper có tên đầy đủ và official publication link; giải thích vì sao hơn các finalist khác.

Từ limitations/ablations/failure cases của paper đã chọn, đề xuất một method hoặc research question **đo được**. Viết tên đề tài, hai câu contribution dự kiến, baseline exact, block/method cần thay, metrics, dataset split, controls, hypotheses, minimum useful effect, failure criteria và compute budget. Tìm prior art trực tiếp của method proposed; không gọi LoRA, FiLM, gating, changing solver hoặc pre/post ordering là novelty tự thân. Phân biệt “chưa thấy trong search này” với “chưa ai làm”. Nếu chỉ có tuning-only novelty yếu, nói thẳng.

Cần controls cho shortcuts: input-copy, simple blend/postprocessing, same-data/same-budget adaptation và semantic ablations phù hợp. Một method tăng fidelity bằng cách bỏ restoration không phải thắng. Mọi improvement chỉ là mục tiêu cho tới khi measured.

## 4. Logging, importance, preregistration

Giữ run ID, resolved config/defaults, git/status/dirty reason, argv, tất cả seeds, data hashes/song identities, checkpoint revisions, package/hardware, per-step/per-item/intermediates, status/traceback, append-only registry và recall. Run lỗi không bị xóa. Không sửa kết quả cũ. Nếu method mới cần schema mới, thiết kế migration/versioned campaign trước real runs; không rewrite registry cũ hoặc nhét knobs ẩn ngoài config.

Lập search space có source/default/range và phân biệt domain giả định. Fixed N random/Sobol trước khi thấy score; fANOVA + PED-ANOVA với đúng API version, main effects và pairwise interactions qua API hỗ trợ, bootstrap theo trial, surrogate diagnostics; OAT các knobs quan trọng ≥3 seeds. Kiểm tra stability qua ≥2 datasets hoặc ≥2 conditions. Seed là nuisance, không chọn lucky seed.

Chọn config trên validation; paired statistics theo song/source/speaker đúng task, không clip pseudoreplication. Bootstrap 95%, Wilcoxon+Holm cho family khai báo trước, effect sizes và useful threshold. CI chứa 0 thì không phân biệt được. Test dùng một locked batch sau exclusive receipt. Budget ≤100h, gồm cache/reproduction/HPO/ablations/seeds/confirm/errors; chưa đo timing thì budget ASSUMED và cần calibration gate.

## 5. Deliverables và kiểm tra cuối

Cập nhật `PAPER_SELECTION.md`, `TOPIC_PROPOSAL.md`, `DIRECTION_MEMO.md`, bibliography/BibTeX, search log, source-backed score table, baseline/dataset/venue metadata, `HPARAM_PLAN.md`, search-space YAML và preregistration. Archive/đánh superseded những quyết định dựa trên cách hiểu sai về rank; không để H2 cũ trông như recommendation còn hiệu lực.

Trong chat: nêu paper được chọn + publication/rank evidence, baseline score/protocol, gap thật và giới hạn, đề tài cụ thể, method/controls, compute/rights gates; link tài liệu đầy đủ. Báo verified/unverified counts, tests nếu có, mọi command failures, những gì chưa chạy. Không tuyên bố research DONE hoặc đã cải thiện baseline.

Đã có source-grounded candidate **SonicMaster (ICML 2026)** trong repo: PMLR https://proceedings.mlr.press/v306/melechovsky26a.html. Xem Table 3 p8 và Appendix A.10, checkpoint public 3.45GB chưa tải. Candidate này là điểm xuất phát, **không được khóa lựa chọn nếu deep search tìm thấy option tốt hơn**. Lịch của phase đã bàn giao có thể đã được dọn; kiểm tra trạng thái hiện tại trước khi thay đổi automation và không tạo lịch trùng. Luôn đọc yêu cầu mới nhất của người dùng trước handoff/continuation.
