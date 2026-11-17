# K7a — thu và tổng hợp pilot trước dữ liệu

17/11/2026. Bổ sung triển khai, giữ nguyên cohort, arms, targets, seed và selection/confirmation trong K7.md và K7_WAVEFORM_IMPLEMENTATION.md. Chưa có cohort hoặc metric K7.

`prepare_stitch_score.py` chỉ mở sau inference16/16 và identity2/2 PASS, đóng gói16 CPU parts cùng owner lquangnhtt, mỗi part một nguồn90s và đủ8 arms gồm C/X. Giữ source hashes/scorer giống nhau giữa parts, raw/aligned cùng đồng hồ reference. Chỉ metadata/hash/AST thực hiện trên Mac.

`stitch_aggregate.py` xác minh source coverage16, không duplicate source/arm/alignment/window, và hash mọi file trên Kaggle trước thống kê. `blend_mean` yêu cầu đủ chín windows mỗi nguồn; thiếu một window thì primary nguồn đó NA. Chọn variant ở8 nguồn đầu và chỉ xác nhận variant đó ở8 nguồn sau. Không chọn lại bằng confirm, aligned hoặc whole metrics.

Giữ mọi contrast trong `all-clock-diagnostics.jsonl` với scope cụ thể. `mechanism-contrasts.jsonl` loại mọi window/context giao[29,31) hoặc[59,61); heatmap cơ chế che các windows đó. `whole-contrasts.jsonl` vẫn giữ ảnh hưởng splices. Phase profile loại samples của splice trên đồng hồ reference. Cohort FAD pilot chỉ point estimate, không per-source FAD hoặc WIN; scale vẫn phải CI10000 bằng pinned implementation. Runtime E10 gồm L10 cộng restitch/export; input assembly và model setup báo riêng.

Bốn fixtures mới trên Kaggle kiểm duplicate rejection, eligibility không được gán sai, whole giữ splices trong khi mechanism loại, và paired source/missing/nonfinite handling. Fixtures9/9 đã PASS cho scorer/selection giữ nguyên; đây là kiểm bổ sung cho aggregator mới, không chạy lại scientific pilot đã DONE. Package thật chỉ tạo sau toàn bộ gate; latent K7b chưa triển khai.
