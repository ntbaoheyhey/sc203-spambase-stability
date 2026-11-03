> **Cập nhật 03/11/2026:** TA/nhóm đã đồng ý đề tài và chọn official SonicMasterDataset, GPU Kaggle T4 ×2. Nội dung MUSDB/chờ duyệt/ngân sách dưới đây là lịch sử, không dùng để chạy. Protocol và code hiện hành: [Kaggle runbook](../kaggle/README.md), [amendment](../kaggle/AMENDMENT.md).

# Hyperparameter importance — SonicMaster residual refinement

Bản hiện hành theo clarification của TA; thay H2 plan đã lưu trong superseded/. Paper gốc: SonicMaster, ICML2026 A*. Method/head chưa triển khai, chưa training/inference/HPO. Toàn bộ domains của head là **ASSUMED design**, không gán cho paper. Fixed baseline inference lấy từ source/published protocol; kiểm chứng mapping trước reproduction.

Core data: MUSDB18-HQ mixtures,86train/14validation/50test songs, theo DATA_PROTOCOL mô tả trong TOPIC_PROPOSAL/PREREGISTRATION. Số paper trên SonicMasterDataset không thay local baseline. Full author data505.6GB không nằm trong core download plan.

## Search space và design

configs/v4_search_space.yaml định nghĩa 10 biến head: width, depth, learning rate, MRSTFT loss weight, attribute loss weight, identity-preservation weight, residual bound, gate temporal smoothing, prompt conditioning, training chunk. Frozen SonicMaster không có default cho head mới; head-control defaults được ghi riêng. Backbone solver/steps/guidance không tối ưu trong core HPO: paper đã ablate chúng, và cache phải giữ cùng settings để so head fair.

Lấy **32 fixed trials** bằng scrambled Sobol numeric và balanced categorical độc lập, seed203; không TPE, không pruning, không thay trial failed/OOM. Chốt trial/config manifest trước scores. Cache baseline y, x, reference và prompt embedding theo source_id/clip/condition/hash một lần. Mỗi trial dùng cùng training/validation source IDs. 32 trials/10 dimensions là exploratory screening; không bảo đảm power cho ranking/interactions.

Điều kiện diễn giải importance: ≥26 valid trials, ≥5 samples mỗi categorical level được phân tích, và OOF surrogate R²≥0.3. Không đạt thì báo inconclusive; không ép chart thành evidence. Failed trials vẫn có registry row, phân tích feasibility riêng, không imputing một score phạt tùy ý. Fit trên feasible-only phải disclose selection bias. Không thay N sau khi đã nhìn score; amendment trước trial mới nếu cần tăng budget.

## Importance và stability

Dùng Optuna FanovaImportanceEvaluator với 64 trees/max_depth16/seed4203. Fit objective theo paired song-level mel-SSIM gain; phân tích restoration-retention constraint riêng. Model selection là constrained objective, không trộn arbitrary penalty vào scientific response.

200 bootstrap resamples theo trial ID; toàn bộ conditions của cùng trial đi cùng nhau. Refit evaluator mỗi lần; báo median/95% percentile intervals, raw/normalized importances, OOF R²/MAE. Feature biến mất trong resample ghi NA, không zero. Scope importance phụ thuộc distributions/ranges đã đăng ký.

Đối chiếu PedAnovaImportanceEvaluator(target_quantile=0.25,region_quantile=1.0,evaluate_on_local=False), đúng stable API đã mở. API cũ dùng baseline_quantile phải version-pin/adapt, không copy mù. Với32trials, good quartile≈8; cần kiểm actual ties/count và tối thiểu5.

Optuna public fANOVA chỉ main importances; pairwise dùng fanova/ConfigSpace quantify_importance((i,j)), tách pure interaction. Báo top3 exploratory interactions, bootstrap interval và selection frequency; không dùng private Optuna API giả. Chưa cài/chạy fanova ở phase này; không bịa heatmap khi runtime chưa hỗ trợ.

Fit riêng EQ và dynamics/multi-degradation validation groups trên cùng design. Báo rank correlation, top3 overlap và bootstrap uncertainty. Conditions không tự tương đương cross-dataset generalization; dataset thứ hai chỉ sau protocol/budget amendment.

## OAT, seeds và confirm

Từ validation winner, reset top2 independent knobs về head-control defaults, giữ các biến khác. Winner+2 resets, mỗi config3seeds203/1203/2203:9fits trong18GPU-h dự kiến. No-preservation semantic control là bắt buộc cho comparison family; nếu không trùng reset, reserve tối đa6GPU-h cho3seeds. No-prompt là optional diagnostic trong reserve còn lại, không được giữ claim prompt benefit khi thiếu comparator.

Seed là nuisance, không chọn lucky seed. Báo SD/range và config×seed variance từ crossed design, không giả seed-importance từ HPO một seed. Confirm tái sử dụng runs đúng config/seed/hash nếu đã có; không cần train trùng để tăng n giả.

Chọn winner chỉ trên validation: maximize SSIM dưới ≥95% retained attribute benefit; near-tie≤0.005 ưu tiên ít params rồi thấp RTF. Compare thêm best scalar blend dưới đúng constraint. Test chỉ một locked batch sau receipt.

## Statistics

Aggregate trong source/song trước, paired methods/conditions/seed theo cùng source ID. Bootstrap10000 source clusters, seed3203; CIs conditional trên fixed training seeds, kèm seed sensitivity. Wilcoxon signed-rank hai phía + Holm family3: ours−frozen; ours−best scalar blend; ours−no-preservation. Effect sizes: paired mean/median và rank-biserial; degeneracy để NA/p=1 theo rule đã chốt.

Useful threshold ours−frozen≥0.03 SSIM và lower95%CI>0; ours−scalar blend≥0.02; restoration constraint giữ≥95% benefit. CI chứa0 ⇒ không phân biệt được. Không tăng SSIM bằng cách sao chép input mà bỏ task. FAD là distributional: recompute trên source-cluster resamples nếu cầnCI, không có per-clip FAD giả. PQ/reference score không là upper bound.

## Resource budget [ASSUMED]

| Hạng mục | GPU-h |
|---|---:|
| Baseline verification, calibration và cached outputs |30|
| 32 head trials ×0.75h incl validation |24|
| Winner+2OAT ×3seeds ×2h |18|
| Locked final inference/evaluation |8|
| Failures, semantic controls và overhead reserve |12|
| Tổng |92|

Budget không phải phép đo. Sau duyệt, đo batch1VRAM/RTF và một head-fit timing trên train/val; projection theo toàn bộ audio duration, variants và metric cost phải≤92h (hard group cap100h). Không train backbone từ scratch. Không tải3.45GB weights trong phase này. CPU/storage ghi riêng. Thiếu memory/budget ⇒ amendment, không lén giảm test/trials sau scores.

## Logging và outputs

Giữ runlog infrastructure đã qua41tests và hai smoke records. Head mới cần versioned campaign config/registry schema bổ sung các columns refiner.* **trước real run**, không rewrite header/history của registry cũ. Đây là bước integration tương lai, không claim runner đã implement. External/vendor defaults, every seed, hashes và intermediate gates phải xuất đầy đủ. Report local-run tables chỉ qua recall; paper numbers có source receipts.

Paper figures dự kiến: matched baseline/ours table; restoration–preservation Pareto plot; fANOVA/PED bar charts có intervals; interaction heatmap có uncertainty; learning curves; OAT/seed table; failure slices theo mild/compound degradation/no-op. Không vẽ kết quả chưa chạy.
