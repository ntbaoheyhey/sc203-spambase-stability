# PREREG v14 — bổ sung prospective

Khóa trước mọi output R2, R2-alt và kiểm near-duplicate v14. V14 ưu tiên hơn v13; không đổi PREREG v11/v12, recipe metric, cohort R2 474, split 247/82/83 + 62 consumed, tiêu chí chọn hay Pareto. Số pilot cũ đã biết; phân tích v14 trên cache được ghi là thăm dò. Không đọc metric test cũ 128 hoặc chấm test mới 83 để chọn.

## Căn cứ đã mở

SonicMaster (Melechovsky, Mehrish, Herremans, 2025), https://arxiv.org/html/2508.03448v1, phần Dataset/Method: dữ liệu ghép suy giảm và prompt. Ellis, Cotton, Mandel (ICASSP 2008), https://www.ee.columbia.edu/~cvcotton/pubs/icassp08_musicsim.pdf, §2: chroma/MFCC theo thời gian và cross-correlation; tương đồng âm nhạc không tự chứng minh cùng bản thu. Ngưỡng dưới đây là heuristic thiết kế của dự án, KHÔNG là ngưỡng được các nguồn chứng minh. Không điều chỉnh theo kết quả sắp có.

## Near-duplicate

Kiểm metadata và waveform target của toàn bộ 474 nguồn cùng 64 validation v5; việc kiểm nhận dạng dữ liệu không phải scoring test. Exact PCM hash dùng receipt v12 đã kiểm. Fingerprint: mono 11025 Hz, chuẩn hóa RMS về 1 trước feature để bất biến gain; chroma 12 chiều và MFCC 20 chiều, FFT2048/hop512, lấy trung bình theo thời gian. Ứng viên khi cosine chroma ≥0,995 VÀ cosine-distance MFCC ≤0,01; thêm mọi cặp exact-PCM. Khi phương sai bằng 0, chỉ dùng exact-hash và ghi riêng, không chia 0.

Xác minh ứng viên trên mono 4000 Hz bằng normalized cross-correlation trên phần chồng, dịch tối đa ±2 giây, phần chồng tối thiểu 20 giây. Chọn lag có |rho| lớn nhất, tie lag có |lag| nhỏ nhất rồi lag nhỏ; gain least-squares. Cờ nghi trùng nếu |rho|≥0,98 VÀ residual RMS/target RMS≤0,20. Không tuyên bố đã loại mọi remix, cover, pitch/tempo change hay đoạn dịch ngoài miền tìm.

Cặp qua split được ghi timestamp trước FROZEN_SELECTION. AMENDMENT riêng chỉ cách ly thành viên test trong thành phần liên thông giao train/val/consumed; không đổi sang train, không reweight và không thay manifest/split gốc. Cohort inference R2 vẫn 474; nếu loại khỏi test, báo rõ n test thực tế và lý do trước scoring. Không có cặp thì không tạo loại trừ giả.

## R2-alt: DEVICE DEVIATION

Chỉ mở khi Kaggle bị chặn cho shard với receipt. Chọn 8 nguồn validation v5 có output T4 theo SHA256(source_id + "v13-device-audit"), giữ selection seed/ID rule v13 đã commit; 2 đầu làm pilot. Giữ checkpoint, seed, steps10, Euler, guidance1, prompt gốc, 30 giây, adapter và recipe metric đã khóa. MPS ưu tiên; lỗi MPS được giữ nguyên và chỉ một CPU fallback. Pilot giới hạn 1800 giây wall; model setup/runtime được đo riêng. Không tự đổi precision/solver/steps để qua gate.

Từng nguồn trong 8 phải có chênh lệch metric output Mac so output T4 trên cùng target: |Δmel-SSIM|≤0,005, |ΔMR-STFT|≤0,01, |ΔLSD|≤0,10. Không chọn lại nguồn hay bỏ outlier. Ghi waveform hash (khác nhau có thể xảy ra), dtype, versions, thiết bị, RTF và peak RAM. Dung sai này không thay tolerance CLAP1e-4 hoặc practical thresholds v12.

Full chỉ khi cả8 đạt và dự toán inference/scoring474 có margin25%≤14 giờ wall, đủ RAM/đĩa, cắm điện, caffeinate, không heavy CPU worker khác. Chạy tuần tự theo shard; intent trước mỗi nguồn, progress.json từng nguồn, output/receipt exclusive-create. Intent dở chỉ reconcile, không phát lại. Kết quả luôn cột DEVICE DEVIATION riêng, không thay Kaggle R2 hoặc trộn tập.

## Chẩn đoán CLAP

Tối đa3600 CPU-giây, torch≤2thread. Chỉ mẫu mismatch v12 đã xác định; chạy đường gốc3 lần, ghi versions/dtype/resampler/length/batch order, kiểm bitwise/delta. Trọng tài float64 hoặc implementation khác; khai mọi architecture/weights/primitive dùng chung. Trọng tài số học không được gọi là model độc lập. Kết luận cause verified/suspected/unknown. P13 vẫn FAIL theo ngưỡng1e-4. Mọi bảng FAD-CLAP phải gắn cờ kiểm độc lập lệch0,000107280921027. Không sửa cache hay dung sai hồi tố.

## M4 trên cache, không phụ thuộc R2

Tách v5-64, v7b-F1-48, M3-pilot, R2/R2-alt; không pool. Bootstrap paired theo source10000 lần, seed13007, CI95 percentile; CI mô tả cho các cấu hình đã chọn bằng validation. Frontier raw mean không tương đương significance; target/oracle chỉ cận trên dùng target, không là phương pháp triển khai. Khóa tiêu chí Pareto v12 giữ nguyên.

No-op thắng theo hướng metric, tie riêng. Mức suy giảm độc lập metric được định nghĩa RMS(input−target)/RMS(target), bins cố định <0,1; [0,1;0,3); [0,3;1); ≥1; đồng thời báo nhãn metadata group/specifics đầy đủ. Không tìm cutoff sau số. Nhóm có n<8 vẫn hiển thị thăm dò và không khẳng định cải thiện. Reference metric vẫn có thể tương quan với RMS do chung target; "độc lập định nghĩa" không có nghĩa độc lập thống kê.

FAD theo n∈{16,24,32,48,64},200 bootstrap source/size, cùng index giữa hệ thống. CLAP flag như trên; embedding offline thứ hai chọn trước khi xem số: MFCC20 (mean+std theo thời gian) từ recipe11025Hz/FFT2048/hop512; nhãn FAD-MFCC diagnostic, không gọi metric perceptual đã được xác nhận hoặc thay metric khóa. Không tạo FAD từng nguồn. Nêu empirical distribution thay vì population estimate; bootstrap có replacement, nghiên cứu bias n là mô tả.

Kiểm độc lập ≥5% giá trị mỗi phân tích bằng scalar Python/scipy khác implementation chính, không shared fitting code. Với learned embedding phải nêu shared weights và phạm vi. Tolerance aggregate1e-10, FAD1e-7, waveform metric1e-7, learned1e-4. Mismatch dừng nhánh kiểm, giữ receipt, không tune. Tính đủ đối chiếu đã khóa một batch không phải retry.

Listening: chỉ thiết kế, clip mới ngoài cohort/test/pilot, không nghe giả hoặc tuyển người. Cỡ mẫu từ nguồn methodology và power sensitivity, không gọi thiết kế cố định đã đủ power khi chưa có variance độc lập.

## Remote và cổng

Chỉ aajayagh/lquangnhtt; tổng ledger+1,25×estimate≤58, riêng account theo quota mới−1; nếu không đọc được dùng cap bảo thủ28 trừ mức dùng như prompt. Không split dưới shard. C.1 chỉ khi có bằng chứng đổi credential; token owner đã xác minh ở lỗi v12 thì không giả vờ là token khác. NEW_PRIVATE_REF cần owner-token403 đúng shard; một private ref/upload cho shard, hash phải khớp archive đã khóa. Không sửa driver khoa học để mở quyền vận hành. Không FROZEN_SELECTION khi các cổng khoa học chưa đạt; test chỉ một lần sau commit freeze thật.
