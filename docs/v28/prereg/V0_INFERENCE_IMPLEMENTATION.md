# V0 — ràng buộc inference trước outcome

Không thay gate, scope hoặc cohort của V0_DIAGNOSTIC. Chỉ chạy diagnostic8; pilot/scale chưa được mở.

- Decomposition và codec nhận đủ 1323000 mẫu stereo44,1kHz. F dùng posterior mode của đúng Oobleck FP32, TF32 như K; không diffusion, padding, clamp hay gain fitting. Mỗi F phải xuất 1320960 mẫu; thiếu support hoặc nonfinite là lỗi kỹ thuật, không tự cắt thêm để cứu arm.
- Decomposition HTDemucs giữ đúng checkpoint/settings T6, normalization mono mean/std và inverse normalization trên cả bốn stems. Native sum giữ nguyên; residual accompaniment là W−v. Kiểm identity float và báo native-resum error, không gọi residual identity là separator hoàn hảo.
- Tất cả mix được crop cùng 1320960 mẫu trước extractor. Reference vocal là Sep(C trên common support).vocals; không lấy vocal decomposition full30s làm reference rồi so với extractor ngắn hơn. C identity dùng đúng reference khi bytes waveform trùng. Memoization chỉ theo SHA của waveform chung và chỉ trong cùng source; không thay model hoặc settings.
- Lưu v, F(v), native accompaniment và residual accompaniment để chẩn đoán phụ; gate vẫn chỉ dùng split_residual−codec_only. Lưu raw lengths, operations và runtime theo nguồn, cùng model-load/wall-time; không suy runtime arm từ phép đếm model calls.
- Chỉ đọc runtime VAE và wheels từ mount K0, checkpoint từ T6; không mở audio test lịch sử của K0. Audio C/X đến stage TRAIN đã khóa. GPU launch cần quota/capacity/exact-ref guard và package/prereg commit chính xác.
- Worker tự kiểm source hashes, input hashes, đủ tám nguồn và đủ sáu arms/C/X, hai GPU xử lý các nguồn tách nhau. Hash và JSON/CSV nhỏ được thu; audio/model giữ private trên Kaggle. AST trên Mac không phải kết quả numerical.

Fixture gate trên Kaggle tại `outputs/v25/jobs/v28-v0-contract-tests-r1/collected/v0-contract-tests/result.json` đã COMPLETE, all_pass=true, tests=8. Đây là kiểm contract/gate, chưa chứng minh inference/scorer hoặc hiệu quả V0.
