# K2/K3/K5/K6 — thống kê xác nhận 56 nguồn

17/11/2026, trước các aggregate pilot. Không đổi hypotheses, variant selection, endpoint, margin hoặc seed. Mã này thực thi phần thống kê đã ghi trong prereg từng item.

`prepare_heldout_analysis.py` yêu cầu đủ 64 nguồn, gồm pilot 16 nguyên trạng và ba block 16 mới, cùng model/core/adapter và scorer source hashes. Factory chỉ đọc metadata/hash và đóng gói, không tính CI trên Mac. `heldout_scalar_worker.py` xuất bảng mô tả all64 bằng worker hiện có, đồng thời tính target/whole và runtime trên đúng source_ids[8:] gồm 56 nguồn. K3 giữ cả common/full và dùng full last3s cho quyết định. Aligned có ghi arm set và khác biệt giao support giữa pilot và scale, chỉ là sensitivity.

Whole embeddings C/candidate/baseline của 56 nguồn được đóng gói lossless float32; kiểm round-trip từng giá trị trước submit, từ chối mọi làm tròn. Mỗi shard giữ cả raw/aligned, cùng thứ tự nguồn và cùng 10.000 draws seed 20261117, chia 10 parts x 1.000 draws. Pinned FAD giữ nguyên byte từ acceptance 9/9; không dùng thin-SVD. Package cap 1 MB vẫn là guard; chưa kiểm với embeddings64 thật.

Merge từ chối thiếu/trùng draw hoặc part, thay source order, selection8 lọt vào confirm56, thay cohort/evaluator/embedding/contract/pilot-gate/arm binding hoặc nonfinite. CI percentile 95% từ đủ 10.000 paired draws. Final WIN cần một primary raw có CI lower > 0, mọi whole CI NI đạt margins đã khóa và runtime đầy đủ; dữ liệu thiếu trả INCONCLUSIVE, dữ liệu đủ không đạt trả NULL. Không chọn lại variant ở scale hoặc theo aligned.

Hai mươi fixtures mới trên Kaggle kiểm các cổng và sự ghép cặp FAD trên dữ liệu tổng hợp; mã AST PASS trên Mac chưa phải fixtures đã chạy. Factory GPU/scorer/analysis/final chỉ mở sau gate và bằng chứng bắt buộc. K7 có proxy/embedding contract riêng, chưa được ghép vào executor 30s này.
