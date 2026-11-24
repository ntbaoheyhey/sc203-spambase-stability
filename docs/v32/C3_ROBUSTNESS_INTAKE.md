# C1 tiếp nhận robustness và raw Mel/KL của C3

Ngày 2026-11-20T04:11:23.596066+00:00, C1 nhận C3-013/014 tại commit `b4586170bac38bc645eaf8c0179eae9958782b9c`. [Receipt](../../outputs/v32/provenance/c3_robustness_c4_intake.json) kiểm 29 input pins, source tại từng submission, AST/payload, output hashes và hai exact refs COMPLETE/private version1/source SHA khớp. Không tính metric/bootstrap hoặc đọc waveform trên Mac.

## Độ nhạy sau outcome

Tám vector K1/H1 × raw/aligned × tail PQ/ViSQOL, mỗi vector64 nguồn, giữ cận dưới percentile dương ở mọi leave-one-out và ở các lần loại1/2/4/8 effect lớn nhất. C3 dùng10000 draws và seeds20263240/20263241/20263242; các seed này thuộc audit sau outcome, không thay seed của nghiên cứu gốc. [Báo cáo tại pin](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b4586170bac38bc645eaf8c0179eae9958782b9c/docs/lanes/c3/ROBUSTNESS_AUDIT.md).

Đây là độ nhạy mô tả của tail superiority, chưa kiểm độ bền của toàn bộ năm NI gates hay compound WIN. Loại nguồn theo effect đã thấy không cho coverage sau selection; không diễn giải thành xác nhận độc lập mới. Hai dòng power n16 là Gaussian paired-t design sensitivity, không observed power, exact bootstrap power hoặc power của OR/NI/composite. 64source IDs/clean-byte hashes riêng chưa chứng minh artist/album independence; chưa xác lập perceptual noise floor.

## C4 raw Mel-SSIM/KL

Hai fixed TRAIN1430325/1622914 × năm arm C/X/S_off/S_on/P5 × whole/head/tail cho30hàng, tức30Mel-SSIM và30KL MATCH_INDEPENDENT ở relative tolerance1e-9 đã khóa của C3. KL theo chiều candidate→clean. C1 kiểm10row files độc lập C3 tải trùng hash C4 và nguyên bytes rows H1 gốc; remote result ghi10waveform proofs và support pins đã kiểm trên Kaggle. [Báo cáo C3 tại pin](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b4586170bac38bc645eaf8c0179eae9958782b9c/docs/lanes/c3/C4_SCALAR_VERIFICATION.md).

C3 dùng original-author recipe và cài libraries riêng có hash. Mã ban đầu được push trước khi đọc wrapper; revision r2 sửa wheel Python3.13 và chiều KL sau inspection đã được công bố, không thay tolerance. Không import C1/C4 modules. Phạm vi không gồm PQ/ViSQOL, aligned lag/support, FAD, vocal, full harness, FREEZE hay confirm. Harness C4 vẫn pin đã merge `07ee6d87fb44b01ccc1d66aaf038aa7866607ef1` từ `8c0027edf41313208c5c379edeabaf7f7b20fd73`.

## Sửa phép kiểm provenance của C1

Phiên84338 thoát1 trước khi tạo receipt vì đòi mã `verify_waveforms.py` tại pin intake phải giống submission cũ. Sau submission raw Mel/KL, C3 thêm mirror Armadillo giữ checksum cho job waveform khác. C1 sửa kiểm theo đúng source/hash tại submission; lưu diff revision về sau trong receipt và kiểm AST của frozen run vẫn trùng source đãsubmit. Không sửa lane/package/output, không chấm lại và không đổi điều kiện khoa học. [Script metadata](../../scripts/v32/review_c3_robustness_c4.py).

N/no V/T search, test60 NO_DOMINANT_STAGE và ba FAD point discrepancies giữ nguyên. Tiếp nhận bằng commit pin chưa là merge C3, full harness admission hay mở F8. Bản PDF/report đãreviewed bất biến.
