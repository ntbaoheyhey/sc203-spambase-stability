# Học v27

Chỉ đánh dấu đã học khi thực sự mở phần nguồn đã nêu. Không coi tóm tắt của Antigravity là bằng chứng.
C3–C9 học trước công việc tương ứng hoặc trong thời gian Kaggle chạy. Không chặn scorer đã PREPARED.

## C1 — Paired experiments nhanh và đủ tin cậy (17/11)
1. Đã đọc [Engstrom et al., ICLR 2020](https://arxiv.org/abs/2005.12729), abstract: chi tiết implementation có thể thay đổi cả hiệu quả và cơ chế; không quy gain cho tên thuật toán.
2. Đã đọc [repo chính thức](https://github.com/implementation-matters/code-for-paper), README phần ablation và PARAMS: toggle rõ từng thành phần, cấu hình tái tạo và bảng kết quả là sản phẩm chính.
3. Đã đọc [SciPy bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html), paired/method/rng: dùng cùng chỉ số resample cho các arm; ghim method và seed, không đổi CI theo kết quả.
4. Áp dụng SC203: tối thiểu kiểm cohort/arm identity, hash kết quả, completeness, evaluator binding và đúng gate prereg; baseline equality trước hook inference là kiểm tra có ích.
5. Fixture cần khi có nguy cơ sai clock/shape/identity/quyết định; code đã có fixture PASS và byte không đổi chỉ cần đối chiếu hash, không viết lại fixture tương đương.
6. Thu terminal → aggregate trên Kaggle → verdict ngay; heatmap và mở rộng literature không chặn scorer hoặc pilot gate đã sẵn sàng.
7. Đây là quy tắc vận hành suy ra cho SC203, không phải tuyên bố mọi lab dùng một checklist này. Câu hỏi mở: scorer position chiếm bao nhiêu phần thời gian so với chỉ số quyết định?

## C2 — Thống kê cho quyết định (17/11)
1. Đã đọc [SciPy bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html), paired và percentile: resample nguồn cùng chỉ số giữa arms; nhiều cửa sổ trong một nguồn không thành nhiều mẫu độc lập.
2. Đã đọc [Lakens 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5502906/), abstract và phần dẫn nhập/TOST: p không nhỏ không chứng minh tương đương; TOST cần cả hai giới hạn được định trước.
3. Đã đọc [statsmodels ttost_paired](https://www.statsmodels.org/stable/generated/statsmodels.stats.weightstats.ttost_paired.html), giả thuyết/đầu ra: kiểm mean paired difference nằm giữa low và upp; non-inferiority chỉ là một hướng, không gọi là equivalence.
4. Đã đọc [multipletests](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html), methods/notes: Holm kiểm family-wise error; BH/BY kiểm FDR với giả định phụ thuộc khác nhau, không đổi family sau khi thấy p.
5. Đã đọc [TTestPower.solve_power](https://www.statsmodels.org/stable/generated/statsmodels.stats.power.TTestPower.solve_power.html), paired/effect_size/nobs: n là số cặp nguồn, hiệu ứng chuẩn hóa là mean delta chia SD delta, không dùng SD từng arm.
6. Áp dụng: giữ nguyên percentile CI95/10.000 draws/seed20261117 đã khóa; lựa chọn first8, xác nhận second8; scale dùng56 ngoài selection theo prereg. Pilot chưa là WIN.
7. K4 pointwise windows chỉ khám phá. Tuyên bố tổng hợp qua nhiều K cần family và Holm được ghi trước phân tích xác nhận; chưa gán các CI chưa hiệu chỉnh là family-wise.
8. Báo raw delta và CI theo đơn vị PQ/ViSQOL trước standardized effect; power từ pilot chỉ là dự báo với effect/variance không chắc chắn, không là phép hợp thức hóa post-hoc.
9. Câu hỏi mở: n64 có đủ cho CI non-inferiority FAD không? Chỉ tính trên Kaggle từ pilot và nhiều effect giả định; không tự nới margin hoặc chọn tăng n sau mỗi lần nhìn p.

Bổ sung C2 đã kiểm: [implementation ttost_paired](https://www.statsmodels.org/stable/_modules/statsmodels/stats/weightstats.html#ttost_paired) trừ x1−x2, thực hiện hai t-test một phía và lấy max p. Đã mở thân hàm, không chỉ docstring có chữ “independent” chép nhầm ở mô tả tham số.

## C9 — Yêu cầu đọc có thể kiểm chứng (17/11)
1. Đã đọc [FActScore](https://arxiv.org/abs/2305.14251), abstract: một đoạn có thể trộn fact đúng và sai, nên đơn vị kiểm là claim nguyên tử, không phải nhãn đúng/sai toàn file.
2. Đã đọc [ALCE](https://arxiv.org/abs/2305.14627), abstract: tính đúng của nội dung và mức citation hỗ trợ là hai khía cạnh riêng; có URL không tự chứng minh câu viết được hỗ trợ.
3. Đã đọc [FActScore implementation](https://github.com/shmsw25/FActScore), README phần CLI/evaluate: gắn topic, knowledge source và facts; cached facts chỉ dùng lại khi đúng dữ liệu gốc.
4. Áp dụng AGR-12 trở đi: một hàng/claim, commit/version, file:line hoặc phần/trang, trích ngắn đúng nguồn, phân loại code fact / báo cáo người dùng / giả thuyết / kết quả SC203.
5. File nhập giữ SHA; lấy ba claim ngẫu nhiên có seed ghi receipt, kiểm thêm claim quyết định hướng nếu cần. Ba PASS không chứng minh phần còn lại đúng.
6. Tối đa một vòng sửa mỗi file; claim vẫn FAIL bị loại. Không nâng abstract thành đã đọc toàn paper, không mở chuỗi AGR sửa vô hạn.
7. Câu hỏi mở: tỷ lệ lỗi citation có giảm khi giới hạn mỗi file mười claim có dẫn chứng ngắn? Chưa đo trên Antigravity.
