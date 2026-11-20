# Tiếp nhận FAD reference mà không đổi estimator

C4 chỉ xác minh metadata và chép kết quả FAD do C3 tính trên Kaggle; chưa có outcome FAD lúc chuẩn bị script. Mục đích là nối đúng bốn nguồn reference vào B1/R0, không lấy FAD reference làm bằng chứng IAD/Pareto.

Ba nguồn nội bộ đã đọc: `docs/lanes/c3/FAD_FUNCTIONAL_PLAN_v33.md` tại C3 `ec81bc94de6b3373e9a8eb4d385bc10258ec64a1`; implementation `src/lanes/c3/fad_functional_v33.py` và metadata validator `scripts/lanes/c3/verify_fad_functional_v33.py` cùng pin; `docs/lanes/c2/learn/fad_small_cohort.md` tại C2 `4b4c32a95966362dd616be568b9fb5d8d0f93ce2` giúp phân biệt input shape, trọng số nguồn và bootstrap multiplicity. Đây là hướng dẫn tiếp nhận, không thêm estimator hoặc nghiên cứu ngoài kế hoạch.

Primary dùng 28 candidate vectors và mỗi clean vector lặp bảy lần, n vẫn là bốn nguồn. Mọi draw nguồn giữ trọn bảy variant và giữ multiplicity nếu nguồn được lấy lại. `point` trong `fad_cutoff_diagnostic.py` tính covariance riêng nên sensitivity clean 4/candidate 28 có thể dùng shape khác; đó là sensitivity đã nêu trước số, không thay primary. `source_mean` thay estimand và được giữ riêng. C4 không chạy các hàm này tại Mac.

Intake cần đối chiếu 84 original row hashes, source membership, clean/reference results, recipe/scorer, chín bảng của ba design, 11 subset, anchor repeat và private/source/version/result qua API. Bootstrap NPZ và embeddings ở Kaggle/C3; C4 không tải artifact mảng. C4 giữ source hash của implementation đã thực sự chạy và original result bytes. Chưa chạy intake cho đến khi có immutable COMPLETE và result SHA từ C3; AST không được gọi là kiểm numerical.
