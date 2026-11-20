# Kế hoạch FAD whole-functional trên DEV_FIT gốc

Gói CPU này sẽ trả FAD và sensitivity từ bốn nguồn đã có clean CLAP và reference X/S/Cv_FLOAT; chưa có FAD IAD hoặc kết luận cổng. C1-073/C2-091 cho phép tiếp tục từ dữ liệu hiện có, không cấp thêm GPU/model rerun.

Primary dùng 28 clean vectors (mỗi nguồn lặp bảy lần) đối chiếu 28 candidate vectors, với sample covariance ddof=1, float64 và candidate-first cutoff theo src/lanes/c3/fad_cutoff_diagnostic.py đã pin. Đây là convention reference lặp theo variant đang có ở C1, không phải 28 nguồn độc lập. Bốn nguồn mang trọng số bằng nhau; bảy variant mỗi nguồn được giữ cùng nhau trong mọi draw.

Bootstrap 10.000 draw nguồn, seed 20261120; cùng index cho mọi arm/design/anchor repeat. Tính lại toàn bộ FAD và contrast FAD(arm,C)−FAD(S,C) trong từng draw; percentile CI95 pointwise. Draw suy biến theo source vẫn giữ nếu covariance hợp lệ; mọi undefined phải được báo, không lọc âm thầm. Không gán FAD cho từng source, không center một per-source difference giả. Null calibration, joint-GO và matched-PQ vẫn mở.

Hai sensitivity chạy cùng lúc, không chọn sau outcome: clean deduplicated (4 clean so với 28 candidate) và source-mean (4 clean so với 4 mean candidate embeddings). Thay đổi này tác động covariance/estimand; báo cả ba. Báo mọi subset 2/3/4 nguồn để thấy phụ thuộc cỡ mẫu của finite pool; không ngoại suy vô hạn từ n=4. So sánh cutoff với SVD không cutoff tại điểm gốc, giữ primary không đổi.

Anchor sensitivity dùng đúng một S đầu tiên của mỗi nguồn đã lặp trong clean-CLAP job: FAD trước/sau lặp với cùng bốn clean, delta và source-bootstrap CI. Giữ embedding drift gốc; không suy pass margin từ hai đại lượng khác đơn vị. Không sửa model, waveform hoặc scorer.

Mọi input là private version 1, result hash và score/reference/PCM/scorer bindings được kiểm trước tính. Source code được commit/push trước package/save. Mac chỉ kiểm metadata/hash/AST và render số; kết quả/bootstrap NPZ ở Kaggle. Nguồn học: learn/D4_FAD_functional.md.
