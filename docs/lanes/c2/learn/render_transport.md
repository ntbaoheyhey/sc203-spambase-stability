# Render và vận chuyển sang C3

Kết luận: giữ chunking PR5, waveform đủ chiều dài gốc và pin record C3; chỉ chấm common support. Không dùng flatten latent để bỏ qua overlap.

Nguồn đã đọc: [SonicMaster](https://arxiv.org/html/2508.03448v1), helper PR5 được vendored tại src/lanes/c2/iad/vendor/fullsong_chunking.py (SHA256 203076095061775920f80de43e3bcc34ef8637f71fb28db54277f00a8de35fcb), API và implementation C3 ở pin 891ca3bf4eba11483ea0c76f4e56011718217148: docs/lanes/c3/SCORING_API_v33.md, src/lanes/c3/eval/{manifest_v33,devfit_score_worker}.py. Đây là ba lớp nguồn: bài báo, chunking tác giả và hợp đồng evaluator hiện hành.

Với 1.323.000 mẫu, hai chunk bắt đầu tại 0 và 880.640, có 1.320.960 và 442.360 mẫu thật. Decode từng chunk, clamp trước crossfade rồi trim đúng chiều dài gốc. Điểm common support kết thúc ở 1.320.960; không fit lag/gain theo clean. C_ORACLE_ROUNDTRIP dùng E(C), còn Cv_FLOAT của C3 dùng E(X). Không đổi tên hai reference này cho nhau. DFT0 sau fine-tuning không có w=0 reference của decoder gốc.

Áp dụng: renderer ghi FLOAT, reload và so byte PCM float32; request giữ toàn bộ canonical DEV_FIT metadata, C/X file+PCM hashes và hash record.json. C3 kiểm lại reference, membership và tất cả candidate arms. No-X chỉ lập đường dẫn X cho scorer; decoder không mở waveform X. Metadata tests chạy trên Mac, phép tensor/render chỉ chạy Kaggle. Test synthetic không thay kiểm rendering thật và không chứng nhận chất lượng. Full profile thiếu separator vẫn là FULL_INCOMPLETE theo C3.

Cập nhật consumer NCT: hợp đồng C3 dea74aace2f8d6df6441180431afc9988cc76ed97dd03cc09e110cf9408bfd81, latent8 result5d50bc223bfce5df7724ec406fe005be86fc8063d3cd101cd2cd72dc0418d7ff. Giữ chỉ số chunk và cửa sổ native trong fixed probe/resume; không flatten overlap, không đọc z_x ở DFT0. E3 render kiểm C/X hash của latent record với waveform record evaluator, rồi dùng z_hat từng chunk nguyên bản. w0 gọi IAD_SONIC_w0000, không lẫn clean oracle hoặc S PCM16. API đã nâng pin aa1b21ce3106d75e6d771af9cf671dc9d2008ecc, v1.1; metadata request tests3/3 pass, consumer tensor chưa chạy.
