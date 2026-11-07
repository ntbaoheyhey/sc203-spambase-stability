# PREREG v13 — bổ sung prospective

Khóa ngày 07/11/2026, trước near-duplicate, R2-alt và mọi output R2. Không thay PREREG v11/v12, worker R2, metric, cohort 474, ngưỡng khoa học hay split đã khóa. Prompt v13 mở quyền cho aajayagh và lquangnhtt; trần tổng 60, gate 58. Ledger cũ và mọi intent giữ nguyên. SHA256 và commit của tài liệu này được ghi riêng trước chạy.

## Near-duplicate

Kiểm toàn bộ nguồn input/target hiện có của cohort 474 và 64 validation v5 cùng metadata split; không đọc metric test để chọn. Kiểm nhận dạng dữ liệu không phải chấm test. Một fingerprint cho mỗi target ở 11025 Hz mono: chroma 12 chiều và MFCC 20 chiều trung bình, FFT2048/hop512. Danh sách ứng viên nếu cosine chroma ≥0,995 và khoảng cách cosine MFCC ≤0,01; đồng thời thêm ứng viên có hash PCM trùng. Không chỉnh ngưỡng theo kết quả.

Xác minh ứng viên trên waveform target mono 4000 Hz bằng tương quan chéo chuẩn hóa theo năng lượng phần chồng, dịch tối đa ±2 giây, phần chồng tối thiểu 20 giây; tối ưu gain bằng least squares. Cờ nghi trùng khi |rho|≥0,98 và residual RMS/target RMS≤0,20. Đây là heuristic, không chứng minh cùng bản thu. Cặp qua split phải được liệt kê trước FROZEN_SELECTION; amendment riêng có thời điểm chỉ cách ly thành viên test của cụm liên thông có train/val/consumed, không chuyển sang train hay reweight. Chưa áp dụng loại trừ nếu chưa có kết quả. Cohort R2 vẫn 474.

## R2-alt trên Mac (DEVIATION thiết bị)

Chỉ mở nếu đường Kaggle bị chặn với receipt; không gọi R2-alt là R2. Chọn 8 nguồn từ validation v5 có output T4, theo thứ tự SHA256(source_id + "v13-device-audit"); 2 nguồn đầu làm pilot ≤1800 giây wall. Giữ prompt, seed, steps, guidance, waveform, checkpoint và cấu hình worker đã khóa. Ưu tiên MPS; nếu lỗi MPS, một đường CPU được phép, ghi lỗi gốc, không sửa tham số khoa học. Không chạy đồng thời job CPU nặng khác; máy cắm điện và dưới caffeinate.

Trước chạy lớn, so metric của output Mac với metric của output T4 trên cùng target: mọi nguồn trong 8 phải có |delta mel-SSIM|≤0,005, |delta MR-STFT|≤0,01, |delta LSD|≤0,10. Đây là dung sai tương đương thiết bị mới, chặt hơn ngưỡng thực tiễn v11; không áp ngược vào kiểm CLAP hoặc quyết định cải thiện. Hash waveform khác là giả định, không tự coi là lỗi. Báo cả giá trị từng nguồn, max và mean, không bỏ outlier. Đo wall/RTF, peak RSS và thermal-pressure nếu hệ điều hành cung cấp; không có cảm biến thì ghi không xác minh nhiệt độ.

Gate full: cả 8 đạt dung sai và dự toán 474 nguồn với margin 25% ≤14 giờ wall, đủ bộ nhớ/đĩa. Nếu trượt, dừng nhánh với receipt. Full nếu mở: tuần tự theo 2 shard, progress sau mỗi nguồn, exclusive-create output/receipt, resume chỉ nguồn chưa có intent/output hoàn chỉnh. Không chấm test chọn cấu hình. Mọi metric báo cột R2-alt riêng.

## Chẩn đoán CLAP có giới hạn

Tối đa 3600 CPU-giây cho chẩn đoán; torch tối đa 2 thread, ghi CPU/wall thực. Trên mẫu mismatch đã có (không chọn mẫu mới theo kết quả): chạy đường CLAP gốc 3 lần, ghi dtype, phiên bản, resampler, lengths, crop/batch order và seed; so với cache T4. Một đường float64 làm trọng tài số học nếu chạy được trong giới hạn; kiến trúc/weights dùng chung phải khai, không gọi là kiểm độc lập kiến trúc. Không nới dung sai 1e-4. P13 lịch sử và kiểm CLAP lần này vẫn FAIL, dù tìm được nguyên nhân. Mọi bảng FAD-CLAP có cờ "kiểm độc lập lệch 1,07e-4". Không có sửa recipe sau số.

## Research và M4

Research mở ≥30 nguồn full text mới so với danh mục v11/v12, ≥15 nguồn 2024–2026; 10 chủ đề theo prompt. Full text chỉ tính khi thực sự tải/mở đọc được, có URL/receipt/hash; abstract không tính. Không đổi PREREG v12 hay ngưỡng theo research. Chấm rubric 7 mục×0–3 cho 5–7 hướng, phân biệt cơ chế giả định và bằng chứng đã kiểm.

M4 dùng riêng v5-64, v7b-F1-48 và R2 nếu có; không gộp các tập. Bootstrap ghép cặp theo source 10000 lần, seed13007, CI95 percentile. Pareto từ mean chỉ là mô tả, không là significance. No-op thắng dùng hướng metric đã khóa; tie ghi riêng. Mức suy giảm xác định từ nhãn thuộc tính và tỷ số RMS(input−target)/RMS(target), không dùng metric đang kiểm; quan hệ là mô tả, không nguyên nhân. FAD theo n∈{16,24,32,48,64} và thêm n có sẵn trong R2; 200 bootstrap source/size, cùng indices cho mọi hệ thống; embedding khác chỉ nếu offline có thật. Không tạo FAD theo từng nguồn.

Kiểm độc lập ≥5% dùng cài đặt/thư viện khác khi khả thi; nêu chính xác các primitive/weights còn dùng chung. Dung sai aggregate1e-10, waveform metric1e-7, FAD1e-7, learned1e-4 giữ nguyên. Mismatch dừng nhánh và ghi FAIL, không retry/tuning. Nghe thử chỉ thiết kế 24 clip và form, không tuyển/mời/gửi.
