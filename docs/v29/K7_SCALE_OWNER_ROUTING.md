# K7 scale — giữ dữ liệu trên tài khoản pilot

Quyết định 2026-11-18T09:33:31.550391+00:00, trước mọi aggregate pilot và score scale K7. Gate riêng của waveform/latent vẫn phải SCALE_TO_64 từ đủ 16 nguồn đã kiểm; chưa có gate thuận lợi tại thời điểm viết. Không tạo package stage hoặc mở compute từ tài liệu này.

Đã kiểm mã: prepare_k7_scale_stage.py còn hardcode lquangnhtt, trong khi pilot đã chạy/được kiểm trên tietietie. prepare_k7_scale_analysis.py cũ còn tự gọi embedding transport và yêu cầu owner lquangnhtt; không được chạy nguyên bản ấy. Tuyến hợp lệ phải lấy owner từ pilot đã kiểm và giữ toàn bộ stage/inference/score/aggregate trên owner đó. Không đổi cohort, gate, estimator, bootstrap, profile, nguồn/arm hoặc dùng lại nguồn pilot làm scale mới.

Stage scale tái dùng đường tải C từ revision Hugging Face và restoration PEAK timestamp đã PASS ở pilot r2: original FLAC/hash, WAV hash đích, khoảng timestamp recruitment và mọi byte ngoài field vẫn giữ nguyên. Cả 16 nguồn mỗi block phải khớp C whole-file SHA đã khóa trước inference. Giữ nguyên ba worker files đã được kiểm ở r2; không thêm remedy, comparator hoặc fixture, không mount ERROR và không chuyển audio/embedding qua Mac. Đây là áp dụng cách staging đã kiểm cho 48 nguồn còn lại, chưa phải bằng chứng hash parity trên những nguồn chưa chạy.

Giữ shared staging chỉ chạy một lần mỗi block nếu có ít nhất một gate thuận lợi; mỗi nhánh inference vẫn kiểm gate riêng. Scorer dùng decision profile như pilot. Aggregate scale, nếu được mở, sẽ mount score cùng owner và chạy chính scalar/FAD/finish contracts đã khóa tại Kaggle; cần kiểm byte hashes nguồn thống kê và giữ đủ 64/confirmation56 trước package. Chưa có quality verdict hoặc pipeline-generalisation claim.
