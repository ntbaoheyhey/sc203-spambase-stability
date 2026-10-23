# SC203 — Spambase feature-selection stability baseline

Thí nghiệm đã triển khai theo kế hoạch: logistic LASSO so với sáu cấu hình Stability Selection; 100 bootstrap bên ngoài, mỗi cấu hình SS có 100 lần lấy nửa mẫu bên trong. Không dùng LLM.


## Bắt đầu cho ba thành viên

**Trạng thái:** baseline seed 1 đã hoàn tất; kiểm tra seed 2/3 và chạy lại trên máy thành viên khác là việc tuần tới, chưa hoàn tất.

- [Kế hoạch 7 ngày và prompt AI cho từng người](docs/week-2-plan.md)
- [Bảng phân công và trạng thái nhiệm vụ](docs/tasks.md)
- [Cách làm việc bằng nhánh và pull request](CONTRIBUTING.md)
- [Nhật ký đóng góp và sử dụng AI](docs/work-log.md)
- [Báo cáo thực nghiệm](docs/report.md) · [Bảng số liệu](results/full/summary.csv)

![Đối chiếu kết quả với Figure 12(a)](results/full/comparison.png)

Repo chứa **kết quả tham khảo đã chạy**. Muốn thực sự chạy lại từ đầu, dùng bản clone riêng, đổi tên `results/` thành `results-reference/` và tạo `results/` trống trước khi chạy. Không dùng việc runner bỏ qua checkpoint làm bằng chứng tái tạo độc lập.

## Chạy từ đầu

Mở terminal tại thư mục chứa README này. Cần R và công cụ biên dịch tương ứng (Mac: Command Line Tools và Fortran; Homebrew `r` cung cấp các thành phần chính). Bản chạy được ghi trong `results/full/session-info.txt`.

```sh
Rscript scripts/setup.R
Rscript tests/test.R
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 Rscript scripts/run.R pilot
Rscript scripts/summarize.R pilot
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 Rscript scripts/run.R full 4
Rscript scripts/summarize.R full
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 Rscript scripts/run.R replay
Rscript tests/verify_runs.R
python3 scripts/report.py
```

`4` là số tiến trình bootstrap song song trên macOS/Linux; dùng `1` trên Windows. Mỗi tiến trình có RNG xác định riêng. Thời gian chạy lại được phép khác; kết quả chọn đặc trưng phải giống trong cùng môi trường.

Các thư viện cài vào `.R-library/`, không vào thư viện R toàn cục. `package-lock.csv` ghi phiên bản; setup tải đúng phiên bản, dùng CRAN Archive nếu cần. Đã cài R bằng Homebrew trên máy này để thực hiện thí nghiệm.

## Tiếp tục khi bị ngắt

Chạy lại đúng lệnh `run.R` trước đó. Chỉ bootstrap đã có checkpoint hoàn chỉnh mới được bỏ qua. Manifest kiểm tra cấu hình, checksum dữ liệu, mã xử lý, R và phiên bản hai thư viện chính; nếu khác, dừng để tránh trộn kết quả. Muốn thí nghiệm khác, sao chép thư mục dự án và dùng thư mục kết quả mới. Không sửa config giữa một đợt chạy.

`pilot` chạy 5, `full` chạy 100, `replay` chạy 1 bootstrap từ đầu vào thư mục riêng. Full thực sự chạy lại các bootstrap, không sao chép kết quả pilot. Seed gốc là 1; mỗi bootstrap i dùng seed `1 + 10000*i`, khác chuỗi RNG nối tiếp của script tác giả. Toàn bộ indices, folds và RNG được lưu trong RDS.

## Các đầu ra

- `docs/report.md`: báo cáo tiếng Việt với kết quả thực tế và giới hạn.
- `docs/presentation-outline.md`: nội dung trình bày nhóm, không phải file PowerPoint.
- `results/full/summary.csv`: bảy cấu hình, stability, CI 95%, số đặc trưng và thời gian cộng dồn.
- `results/full/comparison.png` và `.svg`: đối chiếu với số đọc xấp xỉ Figure 12(a).
- `results/full/*-selections.csv`: bảy ma trận 100 × 57, tên cột giữ nguyên đặc trưng.
- `results/full/bootstrap-*.rds`: indices, folds, RNG, tập chọn, tần suất chọn của stabs, tham số và thời gian.
- `results/tests.log`, `results/verification.log`: kiểm tra công thức, dữ liệu và tái tạo.
- `results/full/config.txt`, `stabs-defaults.txt`, `session-info.txt`: cấu hình và môi trường.

## Thiết kế và diễn giải

Dùng toàn bộ Spambase để nghiên cứu độ ổn định qua bootstrap. Không có test set cho accuracy và không báo cáo chất lượng dự đoán. CV 10-fold được dùng để chọn lambda. Các bản sao của cùng quan sát có thể nằm ở nhiều CV folds; đây là lựa chọn bootstrap/CV theo dòng, cần ghi rõ khi diễn giải và không dùng điểm CV như kết quả tổng quát hóa.

Logistic LASSO: `family='binomial'`, `alpha=1`, `standardize=TRUE`, CV deviance, `lambda.1se`. SS: `glmnet.lasso`, `type='conservative'`, MB sampling, assumption none, B=100, cùng family và chuẩn hóa. Các mặc định solver còn lại được khóa theo phiên bản thư viện. Giá trị q được truyền trực tiếp bằng số thực như script gốc; xem q thực tế do stabs trả trong checkpoint.

Hàm độ ổn định được viết độc lập trong `R/core.R`, kiểm tra với `vendor/getStability.R` trên cùng ma trận. CI là xấp xỉ tiệm cận, không cắt về [0,1]. Trường hợp luôn rỗng/toàn bộ trả NA kèm trạng thái, không ép điểm. Không suy ra p-value chỉ từ việc hai CI không giao nhau; bản baseline này chưa tái lập dấu kiểm định trong hình gốc.

Đây là điều chỉnh có kiểm soát để đối chiếu, không tuyên bố tái lập chính xác: repo gốc cung cấp script Housing, chưa xác nhận đầy đủ cấu hình Spambase. Các khác biệt được ghi trong báo cáo. Không chỉnh seed để ép khớp hình.

## Nguồn

- Nogueira, S., Sechidis, K., & Brown, G. (2018). On the Stability of Feature Selection Algorithms. JMLR, 18(174), 1–54. https://jmlr.org/papers/v18/17-514.html
- Mã tham khảo: https://github.com/nogueirs/JMLR2018 — commit và nguồn dữ liệu ghi tại `vendor/PROVENANCE.md`.
- Spambase, UCI Machine Learning Repository: https://archive.ics.uci.edu/dataset/94/spambase

Tài liệu đồng bộ trong `sources/` không được thay đổi.
