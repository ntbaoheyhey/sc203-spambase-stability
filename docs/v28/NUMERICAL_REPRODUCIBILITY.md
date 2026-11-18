# Numerical reproducibility và cohort có hai profile scorer

Đã đọc ngày 18/11/2026 trước khi có kết quả scale từ profile decision. Đây là ghi chú học theo v28b; không chạy comparator, fixture, metric hoặc bootstrap mới trên Mac.

## N1 — Báo cáo tương xứng số học

[PyTorch 2.11 Numerical accuracy](https://docs.pytorch.org/docs/2.11/notes/numerical_accuracy.html), phần mở đầu và Batched computations: thứ tự phép toán và backend có thể làm kết quả khác bit dù biểu thức toán học giống nhau. Tài liệu không xác nhận nguyên nhân cụ thể của sai khác SC203.

[torch.testing.assert_close](https://docs.pytorch.org/docs/2.11/testing.html#torch.testing.assert_close), định nghĩa và bảng tolerance: phép so là `abs(actual−expected) ≤ atol + rtol*abs(expected)`. Cấu trúc/dtype/device có kiểm riêng; NaN phải có chính sách rõ. Default float32 là atol1e−5 và rtol1.3e−6. SC203 dùng ruling cụ thể với rtol0, không tự lấy default làm gate khoa học.

[Goldberg 1991](https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html), Floating-point Formats và Relative Error and Ulps: ULP phụ thuộc độ lớn và định dạng. Do đó cùng sai khác tuyệt đối không có cùng số ULP ở mọi giá trị. PQ khoảng7.87 trong r4 có sai khác1 ULP float32; không gọi mọi component CLAP là1 ULP.

[Shanmugavelu et al. 2024, v1](https://arxiv.org/html/2408.05148v1), §II-A/II-B: paper ghi hardware/software và dùng cả relative variation lẫn tỷ lệ phần tử khác. Đếm nhiều phần tử khác không tự cho biết mức ảnh hưởng khoa học. Không suy rằng mọi sai khác floating-point đều an toàn; paper cũng nêu tính nhạy của pipeline.

[Pineau et al., JMLR2021](https://www.jmlr.org/papers/v22/20-303.html), abstract: reproducibility program gồm code policy, replication và checklist. Phần đã đọc không quy định một ngưỡng ULP phổ quát cho mọi paper ML.

Áp dụng: ghi phiên bản runtime, nguồn/hash, dtype, fixture scope, số mismatch, max tuyệt đối, atol/rtol và các field exact; giữ nguyên receipt exact FAIL cạnh ruling PASS_NUMERICAL. Tách tái lập số học khỏi CI theo nguồn, validity metric và gate WIN/KILL. Ruling được đặt sau khi thấy r4 nhưng trước decision-scale outcomes; không trình bày như tolerance prereg trước r4.

Câu hỏi mở: sai khác backend còn phụ thuộc tín hiệu/phần cứng nào ngoài một nguồn pilot đã kiểm? Một fixture không chứng minh bound trên mọi nguồn hoặc mọi phép FAD.

## N2 — Gộp profile mà không đổi estimator

[SciPy bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html), paired/method/rng: paired resampling dùng cùng chỉ số cho mọi mảng. Tài liệu có nhiều phương pháp CI; SC203 giữ percentile/10.000 draws/seed20261117 đã khóa, không chuyển sang default BCa.

[Clean-FID](https://www.cs.cmu.edu/~clean-fid/), abstract và preprocessing: đổi preprocessing có thể đổi metric dù tên metric vẫn giống. Đây là bằng chứng trên ảnh, không phải phép định lượng sai lệch scorer audio SC203. Suy ra cần pin toàn bộ metric path, không chỉ tên metric.

[PyTorch 2.11 Reproducibility](https://docs.pytorch.org/docs/2.11/notes/randomness.html), phần mở đầu và RNG: seed giống nhau không bảo đảm đồng nhất giữa platform/release. Suy ra provenance phải ghi cả implementation và môi trường; bootstrap seed cố định không chữa version bias.

Áp dụng SC203: mỗi source giữ toàn bộ paired arms từ cùng scorer profile. Estimator vẫn là trung bình các delta theo nguồn với trọng số như prereg; không trung bình các shard means, không cân bằng lại số nguồn giữa profile, không hồi quy bỏ profile effect, không đổi selection/confirmation. Chỉ gộp head/tail/whole raw/aligned chung; riêng K3 giữ last3 vì đó là primary. K1+ dùng đủ64; K5 dùng confirmation56 loại selection8; K2 pilot phải đủ16 trước chọn limiter và xác nhận.

FAD vẫn tính từ tập whole embeddings của đúng cohort/arms, resample cùng source indices cho cả candidate/baseline/reference. Không lấy trung bình FAD theo shard hoặc theo profile. Aggregate chạy trên owner có dữ liệu, không transport.

Registry `outputs/v28/SCORER_RUN_REGISTRY.csv` giữ từng run/source với cột `scorer_profile`, hash CSV gốc và manifest; incoming CSV không sửa. Source maps chỉ cho phép paired-score worker đã pin khác nhau; metric implementations và thân tính từng vùng đã đối chiếu. Lịch sử K1+24 position/40 decision, K5 16/48, K2 8/8 là cấu trúc dự kiến khi đủ score, không phải số lượng đã hoàn tất.

Giới hạn: profile gắn với thời điểm chạy và nhóm nguồn, không phân ngẫu nhiên. Pairing có thể loại một offset chung cho hai arms, nhưng không chứng minh triệt tiêu interaction profile×arm. CI lấy mẫu không bao gồm systematic version error. Tương xứng trên một nguồn và source-body identity hỗ trợ quyết định kỹ thuật, không chứng minh mọi estimator không lệch; phải nêu giới hạn này trong paper.

Câu hỏi mở: kết quả xác nhận cuối có đủ khoảng cách với các margin đã khóa để kết luận trong phạm vi chứng cứ hiện có không? Chỉ trả lời sau aggregate hợp lệ; không nới margin nếu sát ngưỡng.
