# Cập nhật hiệu lực v28b

2026-11-18T02:59:39.677062+00:00: exact FAIL bên dưới là lịch sử. Ruling `decision_parity_v28b_ruling.json` cho PASS_NUMERICAL và cho phép release decision profile; không thêm parity/comparator. PQ quan sát tái lập tới 1 ULP float32; embedding theo atol1e-6. Gate khoa học giữ nguyên.

# Giới hạn diễn giải parity v28a

Đã mở lại audit r4 và source diff; không chạy thêm fixture, metric hoặc comparator. `outputs/v25/jobs/v26-k1plus-decision-parity-r4/collected/decision-parity/result.json` ghi tolerance0/all_pass=false: bốn giá trị PQ lệch tối đa 4,76837158203125e−07 và 15.360 thành phần embedding lệch tối đa 4,044255435750599e−08. Các mismatch scalar nằm ở S_on raw/aligned whole/tail. Đây là output Kaggle đã có, không tính lại sai khác trên Mac.

Source diff `outputs/v28/provenance/v28a_profile_source_diff.txt` giữ nguyên thân tính metric từng vùng; chỉ lọc regions, bỏ phase/chunk2 và thêm metadata. Runtime-lock của pilot p0 và parity r1 cùng ghi torch2.11.0+cu130, numpy2.1.3, CPU metrics. Chưa có bằng chứng đầy đủ về CPU/backend thực của hai lần chạy để quy nguyên nhân.

Đã đọc [PyTorch2.11 Numerical accuracy](https://docs.pytorch.org/docs/2.11/notes/numerical_accuracy.html), phần mở đầu và Batched computations or slice computations: số thực có độ chính xác hữu hạn; đổi thứ tự hoặc cách tổ chức phép toán có thể đổi bits dù phép toán tương đương. Tài liệu không bảo đảm bitwise equality qua các nền tảng. [Reproducibility2.11](https://docs.pytorch.org/docs/2.11/notes/randomness.html), phần mở đầu/Controlling sources of randomness, phân biệt seed với các nguồn nondeterminism khác.

**Suy luận, chưa chứng minh:** roundoff/backend là một khả năng hợp lý. Tài liệu chung và mức sai khác nhỏ không chứng minh đó là nguyên nhân của fixture, cũng không định lượng được tác động FAD trên cohort56/64. Không dùng tài liệu để tự nới tolerance sau kết quả, gán PASS, hoặc coi K1+/K2/K3/K5 là thất bại khoa học. Giữ parity hold và giới hạn remedies đã ghi trong DECISIONS/BLOCKED. Mọi receipt hiện tại phải tiếp tục báo exact parity FAIL.
