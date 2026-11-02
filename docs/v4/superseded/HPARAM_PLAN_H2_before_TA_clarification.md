# Hyperparameter importance — kế hoạch prospective H2

**Trạng thái: chưa chạy HPO, adaptation hoặc inference thật.** Mọi runtime/GPU-giờ dưới đây là [ASSUMED]. Không thể vừa tuân thủ “không chạy baseline” vừa cung cấp budget đã đo trên GPU; calibration là gate của phase tiếp theo. Nguồn miền và default nằm trong `configs/v4_search_space.yaml`; đọc file này như design specification, không đưa nguyên file vào `resolve_config`.

## 1. Estimand, model và không gian

Frozen baseline: Sony BS-RoFormer large, vocals/accompaniment, MUSDB18-HQ-only theo README [REPORTED]. Cấu hình inference tham chiếu là 8 s, overlap 0.5. Baseline frozen không có learning rate/LoRA: cột `baseline_adaptation_default` trong YAML là **control fine-tuning của nhóm**, không phải hyperparameter của checkpoint nguyên bản.

Có 13 biến độc lập để nghiên cứu: LoRA rank, alpha/rank ratio, vị trí layer, learning rate, microbatch, số update, MRSTFT loss weight, augmentation probability, clean-preservation weight, training chunk, conditioning type, inference chunk và overlap. Alpha thực tế = ratio × rank; grad accumulation = 4/microbatch. Log cả giá trị độc lập và derived config; importance cho ratio/rank, không gán importance riêng cho alpha collinear. `training.adapter_layers` phải resolve ra danh sách module names thật trước run. Toàn bộ backbone/vendor config, feature extractor và loss defaults phải được snapshot trước khi gọi model.

[VERIFIED source] Sony config dùng waveform weight 2 và MRSTFT weight 1, FFT `[4096,2048,1024,512,256]`, hop 147; optimizer YAML dùng AdamW, betas `[0.8,0.99]`, weight decay 0.001. [ASSUMED] Khoảng LR nhỏ hơn và chunks ngắn nhằm thích ứng 16GB. LoRA/FiLM là prior methods (`lora`, `film`, `cpjku`), không khẳng định miền search là optimum của bài. Ranges không có nguồn trực tiếp được đánh ASSUMED trong YAML.

Giữ fixed TTA off, một checkpoint, không ensemble/WPE/denoising front-end: đây là **scope H2**, các knobs H3 không được giả gán importance=0. Không thay kiến trúc backbone. Static optimizer/numerical constants là controls; nếu nhóm muốn importance của chúng, phải thêm vào preregistration và ngân sách trước khi chạy. CPU smoke dùng identity arithmetic, không liên quan chất lượng của baseline.

## 2. Sampling và ngân sách đo sau khi được phép

Khóa **N=64** trials trước HPO, scrambled Sobol ở miền numeric (log-uniform cho log dimensions), categorical được lấy balanced độc lập với thứ tự trial. Lưu toàn bộ design, Sobol seed 203, transform và config hash vào manifest trước trial đầu. Không dùng TPE để tránh importance trên vùng do optimizer thích nghi lấy mẫu. Không prune theo score; mỗi trial kết thúc ở số update đã lấy mẫu. Failed/OOM trials vẫn tính vào 64 slots, không tự thay bằng trial khác.

N=64 là screening 13 dimensions, **không bảo đảm đủ power** cho ranking hoặc interactions. Cần ≥52/64 trials hợp lệ, ≥5 observations trong mỗi categorical level dùng để kết luận, và OOF surrogate R²≥0.3. Nếu không đạt thì báo exploratory/inconclusive, không xuất ranking như sự thật. Feasibility rate theo từng knob là kết quả riêng; fit trên feasible-only subset phải ghi selection bias. Không thay failed score bằng một số phạt tùy ý rồi gọi đó là quality importance.

Calibration sau nhóm duyệt: time 200 training updates với model/config thật trên train, thêm validation timing, peak allocated/reserved memory và decoder/metric CPU time; log warm-up riêng. Đo ở cấu hình đắt nhất trong domain để kiểm tra trần **0.625 GPU-h/trial**, và frozen inference 8 s phải vừa 16GB. N không được đổi sau khi xem quality. Nếu projection vượt 97 h hoặc OOM nhiều, dừng và commit amendment (thu hẹp miền hoặc đổi budget) **trước** HPO; không dùng kết quả test để ra quyết định. Không train từ scratch để tái tạo lịch gốc hàng triệu steps.

| Hạng mục | Số lượng/giả định | GPU-h [ASSUMED] |
|---|---|---:|
| Baseline/checkpoint verification, timing, validation gap | Calibration + frozen controls; không test | 8 |
| HPO/importance | 64 × 0.625, gồm val hai conditions | 40 |
| OAT/control models | 4 configurations × 3 seeds × 2 h | 24 |
| Confirm training, config đã chốt | 3 seeds × 2 h; tách receipt khỏi HPO | 6 |
| Final locked test batch + frozen MIMO challenger | Dự toán phải time trước bằng validation | 6 |
| OOM/debug/overhead reserve | Failed runs tính vào tổng | 13 |
| **Tổng hard envelope** | Một GPU, không ẩn nhân số GPU | **97** |

Không coi Kaggle/Colab quota là guaranteed. CPU `museval`/bootstrap time và storage được báo riêng. MoisesDB là optional extension ngoài core protocol; chưa hứa tải hoặc đánh giá nếu budget không đủ. Hai degradation conditions đã đáp ứng yêu cầu stability tối thiểu của TA.

## 3. Importance, uncertainty và cross-condition stability

Mỗi checkpoint trial đánh giá cùng validation songs, cùng noise/reverb và codec seeds. Fit response là **mean song-level paired SDR gain** trên mỗi condition và average của hai condition; giữ clean-retention như constraint riêng. Không xếp hạng bằng random clip mean. Dùng `optuna.importance.FanovaImportanceEvaluator(n_trees=64,max_depth=16,seed=4203)`; export phiên bản Optuna/scikit-learn và study storage. Báo importance raw và normalized, OOF R²/MAE, domain measure, distributions, bootstrap intervals. Không lẫn effect của range rộng với thuộc tính nội tại của thuật toán.

Main effects: 200 cluster bootstrap resamples theo **trial ID**; tất cả condition observations của trial đi cùng nhau. Refit surrogate/evaluator mỗi lần; báo median và percentile 95% interval. Không bootstrap từng CSV row như independent trial. Một categorical level biến mất trong resample phải ghi missing estimate, không đổi thành zero. Metric missing/silent targets có reason riêng.

Pairwise: Optuna public evaluator trả main importances; **không giả rằng API đó trả interactions**. Dùng thư viện `fanova`/ConfigSpace và `quantify_importance((i,j))` trên cùng sampling measure, tách pure interaction khỏi main effects. Tính tất cả cặp rồi mô tả top-3 như exploratory, kèm bootstrap selection frequency và interval; không đưa p-value confirm cho top-k chọn hậu nghiệm. Nếu fanova không cài/không kiểm chứng trên runtime thì đánh interaction unavailable, không dựng heatmap giả. Smoke hiện tại chưa cài hoặc chạy các evaluator.

Đối chiếu `PedAnovaImportanceEvaluator(target_quantile=0.25,region_quantile=1.0,evaluate_on_local=False)`, theo **stable API đã mở trong phiên**. Tên `baseline_quantile` thuộc API cũ, không copy vào runner mới mà chưa kiểm tra version. Top quartile dự kiến 16/64 observations; kiểm tra actual ties/sample count. PED và fANOVA trả lời khác câu hỏi; bất đồng ranking phải diễn giải theo estimand, không chọn phương pháp cho chart “đẹp”. Báo raw bootstrap intervals trước normalization; ghi exact package version và evaluator arguments vào config.

Stability: fit riêng condition noise/reverb và codec trên cùng trial design; báo Spearman ranking correlation, top-3 overlap, bootstrap distribution của cả hai, có CI và selection frequencies. Hai conditions không thay cho hai dataset khi claim transfer across datasets. Optional MoisesDB cần protocol độc lập trước tải. Kiểm tra RF capacity sensitivity (32/64/128 trees) chỉ CPU trên study đã khóa; đây là analysis sensitivity, không thêm model trials hoặc chọn test configuration.

## 4. OAT, seeds và chọn cấu hình

Từ best **feasible validation** config, trả từng knob quan trọng về adaptation-default, giữ các knobs khác nguyên; chọn top-2 theo bootstrap ranking đã khai báo. Bốn configurations budgeted gồm best, top-1 reset, top-2 reset, adaptation-default; mỗi configuration chạy model seeds **203/1203/2203**. Ngoài OAT, các semantic controls cần cho comparison family được triển khai bằng các training runs/confirm allocation đã nêu: unconditional adaptation và bỏ clean-preservation; nếu top-2 resets không trùng hai controls đó, dùng reserve cho tối đa hai additional configurations ×3 seeds (dự toán ≤12 h). Không đủ reserve thì phải amendment trước run, không bỏ comparator rồi giữ nguyên claim.

Seed là **nuisance factor, không tối ưu seed**. Báo SD/range across seeds của từng configuration, crossed configuration×seed variance, và bootstrap interval; không tuyên bố seed importance từ HPO chỉ dùng một seed. OAT ba seeds là minimum, không bảo đảm power. Ablation path (`ablation`) có thể trình bày theo hai thứ tự reset để lộ phụ thuộc đường đi; không coi path là causal decomposition.

Chọn winner theo validation robust mean gain, chỉ trong configurations có clean mean delta≥−0.2 dB. Tie ≤0.05 dB chọn ít trainable parameters hơn rồi inference nhanh hơn, cuối cùng hash thứ tự từ điển. Mọi tie rule phải có trước score. Ba confirm seeds là fixed replicates; không chọn seed tốt nhất. Cấu hình/weights/hash/so sánh/test manifest được commit cùng **test receipt O_EXCL** trước khi mở test targets. Final test chỉ một batch cho các cấu hình đã khóa; không có “thử test rồi sửa”.

## 5. Statistics và output paper

Song là cluster. Với mỗi song, lấy median SDR qua 1-s frames, tính delta paired method–baseline theo condition, rồi average hai conditions và ba seeds (baseline deterministic chỉ evaluate một lần). Primary estimate là mean across songs. Báo riêng standard median-of-songs cSDR để so README; không tráo aggregation. 95% percentile bootstrap **10,000 song resamples**, giữ đủ conditions/seeds/methods trong cluster. CI này conditional trên ba seeds; bổ sung seed sensitivity, không coi 150 song-seed records là 150 songs.

Wilcoxon signed-rank hai phía trên 50 song deltas đã aggregate, Pratt handling cho zeros, ties/asymptotic hoặc exact mode ghi rõ theo library. Họ Holm có ba comparisons: final vs frozen; final vs unconditional LoRA; final vs no-clean-preservation. Alpha family=0.05. Report mean/median paired delta, standardized paired effect và rank-biserial effect; zero-variance/zero-rank trường hợp không xác định phải để NA. Useful effect cần Δ≥0.5 dB và CI lower>0; **CI chứa 0 ⇒ “không phân biệt được”**, không phải equivalence. Clean-retention yêu cầu lower CI>−0.2 dB, không chỉ mean constraint lúc chọn val.

Hình/bảng dự kiến: benchmark/context table chia protocol + paired ours table từ recall; bar chart fANOVA/PED với error bars; pairwise heatmap có selection frequency; learning curves với run IDs và seed bands; OAT/control table; failure slices theo corruption, silence và harmful clean cases; quality–GPU-time/RTF plot. `tools/recall.py` là cổng xuất mọi bảng **run mới**; literature values đi từ `sota_table.csv` và source receipts, budget đi từ YAML và phải ghi ASSUMED. Không biến số citation/estimate thành kết quả thực nghiệm.
