# H1 — hợp đồng thực thi trước scorer

Khóa trước outcome H1 ngày 19/11/2026 UTC. Prereg H1 bất biến. Bốn inference packages đã commit535e27830f; chưa có numerical H1 verdict. Localisation test60 giữ ưu tiên admission cao nhất.

16 scorer shards ×4 source theo thứ tự TRAIN64; dùng đúng decision worker từ `v26-k1plus-score-scale-p0-p2-r1`, không sửa công thức, weights hoặc tolerance và không viết fixture mới. C/X/S_off/S_on/P5 được chấm trên common1320960; raw/aligned, head/tail/whole của K4 contract. P5K1 không chấm lại: alias metadata đã kiểm từ inference. Các unit tests lịch sử trong worker được giữ nguyên. Registry scorer kế thừa seed instrumentation20261117; seed model0 và H1 bootstrap20261119 được ghi riêng.

Baseline/K1+ inference được tái dùng. H1 chấm các waveform này dưới support aligned chung có thêm P5, không ghi đè score K. Raw cũng chấm cùng job để có một mapping/evaluator đồng nhất; không dùng score test60. Các primary distances/metric của v29 không bị thay bởi H1.

Aggregate mount16 scorer outputs trên aajayagh; runtime metadata từ bốn old/new inference receipts đã xác minh. Đủ64, không interim decision. Một ma trận10000×64, numpy default_rng20261119, dùng cho mọi scalar/runtime/FAD và hai mode. FAD tái dùng `pinned_fad.py` nguyên source từ owner aggregate K1+, resample C/S_off/S_on/P5 theo cùng chỉ số. Không mean per-clip FAD, không transport hoặc đổi estimator. Thiếu primary source/embedding/runtime giữ INCOMPLETE; group/domain chỉ mean mô tả với counts, không gate.

Hai câu hỏi tách riêng: P5K1−P5 là NULL_STRUCTURAL_IDENTICAL_PLAN sau xác minh đủ64; delta0/CI[0,0] là identity đại số, không bootstrap giả. P5−S_off dùng raw tail OR PQ/ViSQOL và cả5 whole NI của prereg. Aligned báo sensitivity. S_on−P5 chỉ descriptive, không chọn cấu hình. Tất cả bảng bao gồm CI/counts/missingness.

Runtime cũ không ghi hardware trong inference result; báo metadata này và không gọi paired runtime là speedup đã đối chiếu cùng hardware khi thiếu pin. PR5 giữ carry encode cuối, baseline không; mọi số runtime mô tả đường triển khai có I/O. Bản báo cáo không biến phần2040 mẫu ngoài support thành evidence chất lượng.

Tất cả audio/model/metric/bootstrap ở Kaggle. Mac chỉ package/AST/metadata/hash và rendering receipt; private exact refs, package commit trước submit, một dispatcher/caffeinate, không rerun COMPLETE.
