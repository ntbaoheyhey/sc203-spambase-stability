# Thiết kế đánh giá nghe - chưa tuyển, chưa chạy

## Verified - Nguồn phương pháp

[ITU-R BS.1534-3](https://www.itu.int/rec/R-REC-BS.1534) là phương pháp chất lượng âm thanh mức trung gian; trang ITU đã mở, bản 10/2015 ghi In force. [webMUSHRA](https://www.audiolabs-erlangen.de/resources/webMUSHRA) hỗ trợ hidden reference, anchor, chuyển mẫu chính xác và cấu hình YAML. Trang công cụ đã mở; không gọi URL PDF lỗi 404 là toàn văn đã đọc.

Lechler, Moradi, Balic, [Crowdsourcing MUSHRA](https://arxiv.org/html/2506.00950), §2-5, mô tả qualification, chia block, screening và sai khác nền tảng; không đưa cỡ mẫu phổ quát cho nhạc. [Rethinking MUSHRA](https://arxiv.org/html/2411.12719) và [MUSHRA-1S](https://arxiv.org/html/2509.19219) nhắc rủi ro anchor, ceiling và reference. Đây là căn cứ thiết kế; số người phía dưới do power sensitivity quyết định, không trích thành yêu cầu của ITU.

## Assumed - Protocol dự kiến, phải khóa trước dữ liệu người nghe

- Câu hỏi chính: so với SonicMaster, blend/M3 có giữ nội dung và cải thiện chất lượng cảm nhận? Bài nghe hỏi chất lượng tổng thể tương đối với reference; câu hỏi fidelity/artifact riêng là endpoint phụ, không gộp điểm sau khi xem số.
- Dùng 24 nguồn mới có giấy phép, mỗi nguồn một clip 8-12 giây. Loại toàn bộ nguồn thuộc cohort 474, validation 64, test cũ 128, pilot và mọi consumed source bằng ID/PCM/fingerprint trước khi sinh stimuli. Không lấy đoạn khác cùng bài để giả là độc lập. Chưa có roster audio mới; đây là dependency thực.
- Sáu điều kiện ẩn: hidden reference, low-pass anchor, copy-input, SonicMaster, blend cố định chọn bằng validation trước, M3 đã khóa nếu gate đạt. Reference hiển thị riêng. Nếu M3 thiếu, protocol phải được sửa trước thu thập; không thay bằng oracle dùng target. Anchor 3,5 kHz là lựa chọn dự kiến, cần kiểm suitability trên tập calibration mới; không dùng làm kết quả thuật toán.
- Một gain chung cho tất cả điều kiện của từng clip, không cân loudness riêng làm mất sai khác cần đo. Kiểm clipping, format và đồng bộ support. Randomize điều kiện và thứ tự clip, cân block, giữ mã hệ thống khỏi người nghe. Ghi seed mapping riêng, chỉ giải mù sau QA.
- Hai buổi mỗi người, mỗi buổi 12 clip, dự kiến 20-30 phút kèm nghỉ. Headphone check, hướng dẫn và clip huấn luyện ngoài test; hỏi đồng ý, thiết bị, kinh nghiệm âm nhạc và khả năng nghe tự báo cáo. Không thu tên/email trong dữ liệu điểm.
- Loại trước phân tích: không đồng ý; lỗi playback làm thiếu block; không qua headphone/huấn luyện. Với người chấm hidden reference dưới 90 ở hơn 15% clip, ghi sensitivity có/không loại theo quy tắc dự kiến này; phải đối chiếu đầy đủ phụ lục ITU và khóa trước tuyển. Không loại chỉ vì thích copy hoặc không đồng ý thứ hạng kỳ vọng. Công khai số loại và lý do.

## Cỡ mẫu và power, không giả định đã đủ

Kế hoạch khởi đầu: pilot phương sai độc lập 8-12 người, 8 clip calibration mới; main dự kiến 36 người hợp lệ, 24 clip mới. Pilot không dùng chọn phương pháp. Mục tiêu chính 5 điểm trên thang 0-100, power 80%, family alpha 0,05 cho ba đối chiếu: SonicMaster-copy, blend-SonicMaster, M3-SonicMaster. Đây là design targets, không phải kết quả nghe.

`listening-power-sensitivity.csv` ở output v14 dùng mô hình hiệu ứng chéo cho **paired difference**: Var(mean)=sigma_listener²/L + sigma_clip²/C + sigma_interaction²/(L*C); normal known-variance approximation, Bonferroni alpha/3 để lập kế hoạch bảo thủ cho Holm. Quét L={24,36,48,72}, C={12,24,36,48} với ba mức SD giả định. Số dòng không phải số người. Khi SD tăng, 36×24 không bảo đảm 80%; không tăng L thay thế C nếu clip variance chi phối. Sau pilot phải mô phỏng mô hình chéo với finite-sample uncertainty và khóa main N trước thu thập. Nếu nguồn lực không đủ, hạ claim thành pilot, không hạ effect/p threshold sau số.

Phân tích chính: mô hình condition cố định, intercept/slope người nghe và nguồn khi khả định; CI bootstrap hai chiều người×nguồn, đối chiếu Holm trong family đã khóa. Báo điểm, paired effect, CI và sensitivity screening; không coi L×C rating là độc lập. Kiểm robust bằng permutation cấp người/nguồn phù hợp. Liên hệ metric-người dùng chỉ trên nguồn mới với CI theo nguồn; FAD là cấp tập, không tính tương quan FAD từng clip. Không dùng PQ thay cho điểm người nghe.

## Mẫu biểu

`listening-form.csv` là schema trống; không có phản hồi giả. Các trường: anonymous_id, consent, hearing_self_report, device, music_experience, session, block, clip_id, condition_blinded, score_0_100, replay_count, playback_error, elapsed_s, optional_artifact_note. Khóa mã điều kiện riêng và retention data trước tuyển. Công cụ dự kiến webMUSHRA local, chưa triển khai public. Cần người dùng/TA duyệt nguồn audio, protocol, chi phí và tổ chức tuyển; phiên này không mời hoặc liên hệ ai.
