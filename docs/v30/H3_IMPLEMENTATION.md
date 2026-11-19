# H3 — đường thực thi đã khóa

Ba model/cohort16/settings/margins theo prereg H3. Parent chỉ khôi phục môi trường và tải weight đúng SHA trên Kaggle; hai T4 chia source rời nhau. Child AudioSR chạy với cwd của runtime để dùng tokenizer/config offline đã pin. Resemble giữ inference_chunk/merge_chunks; Apollo giữ native starts và ghi alias. Không thay padding, normalization, offset, crossfade hoặc seed. Partial result của cả hai child được giữ khi lỗi.

Scorer H3 dẫn từ H2 decision worker: giữ nguyên thân metric, raw/aligned/common intersection, whole ViSQOL ba crops, PQ/CLAP/SSIM/KL. Chỉ đổi study/model identity và support28s (1234800); head0–10s, tail18–28s. Bốn shard/model, bốn nguồn/shard. Owner riêng giữ embeddings tại chỗ; aggregate cùng owner,16nguồn/10000draws/seed20261119 và margins H3. Runtime paired cùng worker, setup riêng; không gộp absolute quality thành ranking.

Đã đọc exact source và AST-check toàn code. Chưa chạy numerical/parity/comparator fixture mới; không dùng AST làm bằng chứng runtime PASS. Environment CPU, inference và score mỗi phase chỉ được gọi verified sau COMPLETE/end_utc/hash đủ. Package phải commit trước dispatcher admission. Localisation routing không đổi. Summary toàn nghiên cứu chỉ sau ba model full-cohort aggregate; không mở F8 hoặc MethodB từ kết quả H3.
