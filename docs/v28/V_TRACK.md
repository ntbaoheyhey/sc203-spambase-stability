# Track V — đang chấm diagnostic, chưa verdict

Đã kiểm: scope EQ/Reverb nominal và cohort TRAIN72 giữ nguyên; diagnostic8 hoàn tất staging/inference trên Kaggle. Result `outputs/v25/jobs/v28-v0-inference-diagnostic-r1/collected/v0-inference/result.json`: n_sources=8, common support=1320960, wall_s=330.68360157200004. Không diffusion/training/test; chưa có metric quality hoặc gate verdict.

Sáu arms trên C/X và reference Sep(C trên common support).vocals đã xuất; tất cả metadata thu về khớp SHA. Bốn scorer dùng CPU FP32, mỗi part hai nguồn: p0/p1 đã chạy ở CPU session; p2 đã submit private version1 ở GPU session nhưng giữ nguyên worker CPU; p3 đã submit và RUNNING theo receipt `outputs/v28/provenance/resume_live_20261117T1648Z.json`. Route receipt: `outputs/v28/provenance/score_session_route.json`. Numeric fixtures gate8/8 PASS không thay cho kết quả diagnostic. Tất cả model/waveform/scoring/bootstrap trên Kaggle; không nghe bằng người.

Gate cố định ở `prereg/V0_DIAGNOSTIC.md`: chỉ split_residual so codec_only quyết định GO/KILL; raw whole dùng để screen, aligned và controls để giải thích. Nếu đủ dữ liệu nhưng không qua gate thì đóng tuyến đã thử; missingness thành INCONCLUSIVE_TECHNICAL. Không mở pilot trước GO. Khi có verdict phải cập nhật audit, R2, CHAT_OUTBOX và handoff.
