"""Build the Vietnamese report from completed, measured outputs only."""
import csv
from pathlib import Path
root = Path(__file__).resolve().parents[1]
out = root / 'results/full'
rows = list(csv.DictReader((out/'summary.csv').open()))
assert len(rows) == 7 and all(int(r['M']) == 100 for r in rows)
base = float(rows[0]['stability'])
all_higher = all(float(r['stability']) > base for r in rows[1:])
table = '\n'.join('| {method} | {s:.4f} | [{lo:.4f}, {hi:.4f}] | {k:.2f} | {sec:.1f} |'.format(
    **r, s=float(r['stability']),lo=float(r['lower']),hi=float(r['upper']),
    k=float(r['mean_features']),sec=float(r['seconds'])) for r in rows)
comparison = 'Cả sáu cấu hình Stability Selection có ước lượng độ ổn định cao hơn LASSO.' if all_higher else 'Không phải mọi cấu hình Stability Selection đều có độ ổn định cao hơn LASSO.'
report = f'''# Báo cáo baseline SC203 — Spambase

## Câu hỏi và trạng thái

Khi thay đổi mẫu dữ liệu, Stability Selection có chọn đặc trưng nhất quán hơn LASSO không?

Đã hoàn tất 100 bootstrap cho bảy cấu hình. Đây là thí nghiệm điều chỉnh theo Figure 12(a) của Nogueira, Sechidis & Brown (2018), không phải bằng chứng tái lập chính xác toàn bộ thí nghiệm gốc.

## Dữ liệu và phương pháp

Spambase gồm 4.601 email, 57 đặc trưng số và nhãn spam/không spam. Kiểm tra dữ liệu không thiếu và giữ thứ tự/tên 57 cột trong mọi lần chạy. Không dùng văn bản thô, TF-IDF hoặc LLM. Dùng toàn bộ dữ liệu cho nghiên cứu độ ổn định; không báo cáo accuracy trên test set.

Mỗi bootstrap lấy có hoàn lại 4.601 dòng. Logistic LASSO dùng alpha=1, chuẩn hóa trong glmnet, CV 10-fold theo nhãn, deviance và lambda.1se; bỏ intercept khi xác định tập đặc trưng. Stability Selection dùng glmnet.lasso conservative, family=binomial, MB sampling, assumption=none, B=100. Các lần lấy mẫu bên trong dùng nửa dữ liệu của bootstrap hiện tại. Hai ngưỡng 0,60/0,90 kết hợp q=√(0,8×57)×{{1;1,5;2}}.

Bảy cấu hình dùng chung mẫu bootstrap bên ngoài. Seed gốc 1; bootstrap i dùng 1+10000i. Các mẫu SS bên trong được sinh riêng cho từng cấu hình; lưu RNG trước mỗi cấu hình. Các bản sao của cùng dòng gốc có thể ở nhiều CV folds: điểm CV phục vụ chọn mức phạt, không được diễn giải là đánh giá tổng quát hóa độc lập.

## Kết quả thực tế

| Cấu hình | Stability | CI 95% | Số đặc trưng trung bình | Tổng thời gian cấu hình (giây) |
|---|---:|---:|---:|---:|
{table}

{comparison} Đây là so sánh điểm ước lượng; báo cáo chưa thực hiện kiểm định chênh lệch nên không gán kết luận “có ý nghĩa thống kê”. Khoảng tin cậy là xấp xỉ tiệm cận theo bài, giữ nguyên cả khi vượt miền lý thuyết.

![Kết quả và đối chiếu](../results/full/comparison.png)

Thời gian đồng hồ của đợt chạy: {(out/'wall-time.txt').read_text().strip()}. Tổng thời gian từng cấu hình cộng qua các tiến trình không phải thời gian chờ của người dùng.

## Đối chiếu bài gốc

Figure 12(a), trang in 28: LASSO xấp xỉ 0,50; sáu cấu hình SS lần lượt khoảng 0,84; 0,73; 0,76; 0,81; 0,79; 0,79. Đây là số đọc trực quan và làm tròn từ hình, không phải dữ liệu số do tác giả cung cấp. CI đọc từ hình cũng chỉ xấp xỉ. Tệp `paper-visual-estimates.csv` lưu các giá trị dùng vẽ biểu đồ; không dùng chúng làm ngưỡng pass/fail.

Chênh lệch có thể liên quan lựa chọn logistic/deviance, phân chia CV, chuỗi RNG, phiên bản thư viện và chi tiết thực nghiệm chưa công bố trong script Spambase. Các yếu tố này là giả thuyết giải thích, chưa được tách riêng bằng ablation. Repo tham khảo chỉ có script Housing nên không khẳng định biết chính xác cấu hình Spambase của tác giả.

## Kiểm chứng và khả năng tái tạo

- Hàm độ ổn định của nhóm được viết độc lập và đối chiếu với hàm R tác giả trên 18 ma trận ngẫu nhiên và bảy ma trận kết quả thực tế; sai số <10⁻⁸ cho estimate, variance và hai cận CI.
- Tập chọn cố định không rỗng/không đầy đủ cho stability=1. Luôn rỗng hoặc luôn chọn tất cả được đánh dấu suy biến, trả NA.
- Bảy ma trận đầu ra đều có kích thước 100×57 và giá trị nhị phân.
- Năm kết quả pilot chạy tuần tự trùng với năm kết quả tương ứng trong full chạy song song; một bootstrap chạy lại độc lập cũng trùng indices, folds, RNG và tập đặc trưng.
- Kết quả từng bootstrap được ghi nguyên tử; kiểm tra manifest trước khi tiếp tục. Phiên bản R/thư viện và cấu hình được lưu cùng kết quả.

Nhật ký kiểm chứng: `results/tests.log` và `results/verification.log`. Không dùng các kết quả pilot 5 mẫu làm kết quả cuối.

## Hạn chế và bước tiếp theo

Độ ổn định cao không đồng nghĩa dự đoán tốt hoặc tìm đúng các đặc trưng nhân quả. Các phương pháp chọn số lượng đặc trưng khác nhau; báo cáo kèm số lượng để hỗ trợ diễn giải. Chưa đánh giá accuracy, chưa tái lập dấu kiểm định xanh và chưa đánh giá trên dataset khác. Bài Bulinski (2024) chỉ ra vấn đề về tính đơn điệu được tuyên bố cho các thước đo; báo cáo này dùng công thức Nogueira theo mục tiêu đối chiếu, không khẳng định mọi tính chất lý thuyết ban đầu còn nguyên vẹn.

Nhóm có thể trình bày kết quả này như baseline một dataset, kèm các sai khác rõ ràng. Cần xác nhận rubric và phạm vi với giảng viên. Sau baseline mới thiết kế mở rộng TF-IDF hoặc thước đo có trọng số, không trộn vào kết quả này.

## Tài liệu tham khảo

1. Nogueira, S., Sechidis, K., & Brown, G. (2018). On the Stability of Feature Selection Algorithms. Journal of Machine Learning Research, 18(174), 1–54. https://jmlr.org/papers/v18/17-514.html
2. Mã nguồn tác giả: https://github.com/nogueirs/JMLR2018 (commit e3a056636619bb78311a5ea22b76e9ea1ebd3f0d).
3. Spambase. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/94/spambase
4. Bulinski, A. V. (2024). Stability Properties of Feature Selection Measures. Theory of Probability & Its Applications, 69(1), 25–34. https://doi.org/10.1137/S0040585X97T991726
'''
(root/'docs/report.md').write_text(report)
outline = f'''# Nội dung trình bày nhóm — 6 phần

## 1. Vấn đề
Thay đổi mẫu dữ liệu có làm thay đổi tập đặc trưng? Giới thiệu Nogueira et al. 2018 và mục tiêu đối chiếu Figure 12(a).

## 2. Dữ liệu và giả thuyết
Spambase: 4.601 email, 57 đặc trưng. Giả thuyết: Stability Selection ổn định hơn LASSO. Không dùng LLM.

## 3. Thiết kế
100 bootstrap bên ngoài; CV 10-fold cho LASSO; 100 lần lấy nửa mẫu bên trong SS. Sáu cấu hình ngưỡng × q. Phân biệt hai vòng lấy mẫu.

## 4. Kết quả
Dùng `results/full/comparison.png`. LASSO stability={base:.4f}. {comparison} Trình bày CI và số đặc trưng; không nói có ý nghĩa thống kê khi chưa kiểm định.

## 5. Kiểm chứng và sai khác
Hàm nhóm khớp hàm tác giả <10⁻⁸; kết quả tái tạo được. Script gốc Housing, nhóm điều chỉnh binomial cho Spambase. Điểm tham khảo trên hình chỉ là ước lượng.

## 6. Kết luận và hướng tiếp
Nêu kết quả trong phạm vi một dataset. Stability không thay thế accuracy. Đề xuất mở rộng riêng sau khi giảng viên xác nhận baseline.
'''
(root/'docs/presentation-outline.md').write_text(outline)
print('Created docs/report.md and docs/presentation-outline.md')
