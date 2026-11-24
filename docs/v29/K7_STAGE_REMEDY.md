# K7 stage — remedy 1/3: chỉ timestamp container

Lập 2026-11-18T06:54:58.365561+00:00, trước r2. R1 ERROR ở assertion clean WAV SHA, trước X staging/model/metric. Giữ hai metadata outputs và log của r1; không mount ERROR kernel, không ghi đè ref.

Đã kiểm từ hai bộ `train-stage/result.json`: cả16 FLAC SHA256/bytes trùng recruitment, cùng PCM_16, frames1323000/rate44100/stereo, cùng FLOAT output và cùng WAV bytes; cả16 whole-WAV SHA khác. Chưa quy khác biệt cho tín hiệu. Mã chính thức [libsndfile wavlike.c](https://github.com/libsndfile/libsndfile/blob/master/src/wavlike.c#L1260), blob d2f74b89d0227d5641b57f0edd8297edc5db0709, ghi thời gian hiện tại vào PEAK timestamp; đây là giả thuyết nguyên nhân cần r2 chứng minh, chưa phải measurement.

R2 tải C từ cùng revision/FLAC source đã pin trên tietietie. Bản C export mới vẫn giữ nguyên trong train-stage. Trên một bản copy, helper chỉ được sửa đúng bốn byte timestamp của duy nhất một RIFF PEAK version1; tìm trong khoảng start/end của job recruitment đã commit (đệm5–6s, tối đa1800s). Mọi byte ngoài field này giữ nguyên. Chỉ nhận copy nếu whole-file SHA256 bằng chính SHA recruitment/cohort; không nới tolerance, không đổi expected hash hoặc waveform. Không tìm được timestamp thì FAIL và giữ evidence; không fallback.

Đây là sửa serialization của input staging, không comparator/parity metric mới; không waveform metric, bootstrap, inference hay selection. Toàn bộ header/hash search trên Kaggle, không audio trên Mac. Sau khi cả16 C khớp exact bytes mới tải48 X và cho phép chuẩn bị inference. Hash lookup chỉ tìm metadata lịch sử, không tối ưu theo score. Receipt ghi before/after SHA, offset, timestamps, số byte thay đổi và every_other_byte_unchanged. Cohort64/192 variants và settings K7 bất biến. Tối đa ba infrastructure remedies; r2 là remedy đầu sau một attempt ERROR.


## 2026-11-18T07:08:19.395628+00:00 — r2 COMPLETE, hypothesis đã kiểm trên container

Dispatcher thu r2 COMPLETE. Sáu metadata output hashes và launch/source bindings đã kiểm; worker Kaggle tái tạo đúng cả16 whole-file SHA đã khóa bằng field PEAK timestamp tại offset60, mỗi file thay ba byte trong field bốn byte, mọi byte khác bất biến. Cả48 X rows khớp danh sách variants đã khóa. Không nới hash target, không waveform metric/model call và không đổi recruitment/cohort. Receipt `outputs/v29/provenance/k7_stage_r2_verified.json`; audio không tải về Mac. Đây là xác nhận serialization cause cho16 files này, không phải kết quả quality. Package inference pilot16/sáu arms trên tietietie đã chuẩn bị theo stage-attempt2, commit trước launch/quota/exact-ref.
