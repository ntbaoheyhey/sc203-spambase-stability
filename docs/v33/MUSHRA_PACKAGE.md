# Kế hoạch MUSHRA P3 — chỉ chuẩn bị

P3 là buổi nghe nội bộ sau khi khóa hệ thống. Thành viên nhóm nghiên cứu tự nguyện nghe và chấm. C3 phụ trách stimulus và giao diện, C1 phụ trách thống kê. Tại thời điểm lập kế hoạch chưa có phiếu chấm. [Quyết định ngày 22/11](../v35/DINH_HUONG_NGHIEN_CUU.md) · [Tài liệu phương pháp](learn/MUSHRA.md)

## Thiết kế đề xuất để nhóm duyệt

| Mục | Quyết định dự kiến |
|---|---|
| Câu hỏi chính | IAD có nâng chất lượng tổng thể mà người nghe đánh giá so với S, blend và baseline mạnh đã khóa không? Không yêu cầu người nghe đoán nguyên nhân codec/transformer. |
| Người nghe | Mời thành viên của nhóm ba người tham gia tự nguyện sau khi hệ thống đã khóa. Báo số đồng ý, hoàn tất, đủ điều kiện và qua sàng lọc thực tế, cùng vai trò của họ trong nghiên cứu. |
| Kiểm trước buổi nghe | Kiểm phần mềm, anchor và thời lượng bằng phần luyện. Lưu riêng phản hồi kỹ thuật. Các điểm dùng để mô tả hệ thống bắt đầu ở các trial chính đã khóa. |
| Clip | 12 nguồn khác nhau, mỗi đoạn 10 giây; hai nguồn mỗi nhóm của 5 nhóm, thêm hai nguồn vocal theo quy tắc hash khóa trước. Bao gồm ít nhất sáu nguồn có vocal nếu metadata cho phép. Không chọn theo score/output đẹp. |
| Split/crop | Chọn ID từ CONFIRM trước khi mở outcome bằng rule metadata đã commit; crop 10 giây ở tâm vùng hợp lệ, giống mọi arm. Không tạo một cohort confirm thứ hai; 12 nguồn là subset được khai báo của lần confirm duy nhất. |
| Hệ thống | X, S, IAD(w*), BLEND(alpha*) và baseline non-IAD mạnh nhất đã chọn trên DEV_FIT theo rule trước freeze. Nếu baseline đó là DFT0 thì không thêm bản trùng. |
| Reference/anchor | C công khai; C ẩn; low-pass 3,5 kHz và 7 kHz từ C. X là hệ thống có tên ẩn, không thay hai anchor. Filter response và resampling được C3 pin/kiểm trên Kaggle. |
| Số màn hình | 2 training không tính điểm; 12 main và 2 trial lặp để mô tả reliability. Có break giữa hai block, dự kiến 30–45 phút, pilot xác nhận. |
| Randomization | Mã hệ thống ẩn, đổi thứ tự arm từng trial/người, thứ tự clip theo seed participant được lưu; source identity không hiển thị. Người phân tích chỉ unblind sau khóa exclusion. |
| Thiết bị | Tai nghe stereo, môi trường yên, browser được C3 kiểm; người nghe đặt âm lượng thoải mái bằng calibration rồi giữ ổn định. Không hướng dẫn tăng âm lượng để nghe artefact. |
| Export/level | C3 khóa sample rate, common support, alignment và gain policy chung; không normalize từng arm theo output quality. Ghi mọi gain và clipping; loudness là một phần task nên phải tách deviation nếu chuẩn hóa làm mất khác biệt amplitude. |

## Sàng lọc trước khi mở tên hệ thống

Người tổ chức kiểm training, playback hoàn tất, đồng ý tham gia và điều kiện thiết bị. Khóa tiêu chí trước main. Với 12 item unique, >15% nghĩa là ít nhất hai item: hidden reference <90, hoặc mid-anchor >90, theo BS.1534-3. Nếu >25% panel chấm mid-anchor của một item >90, loại item đó khỏi phép sàng lọc anchor, không loại những người đó chỉ dựa trên item ấy. Công bố cả phân tích full eligible panel và screened panel.

Hai trial lặp dùng mô tả độ tin cậy; không tự tạo ngưỡng loại sau khi xem kết quả. Không loại người vì thích baseline hoặc không đồng ý đa số. Lỗi kỹ thuật có log được tách khỏi sở thích thật; thiếu điểm không thay bằng 0. Ghi số invited, consented, completed, excluded theo lý do và n nguồn/người còn lại. Bản công bố mô tả đây là buổi nghe nội bộ kiểu MUSHRA và ghi mức kinh nghiệm thực tế của thành viên.

## Phân tích và cỡ mẫu

Ba hiệu ghép là IAD trừ S, blend và baseline mạnh. Tính chênh điểm trên cùng người và cùng đoạn, trung bình trong người rồi cân đều người thực sự tham gia. Báo số người và số đoạn thực, độ phân tán giữa thành viên, kết quả trước và sau sàng lọc. CI95 theo đoạn giữ cố định panel người nghe. [Phân tích nội bộ](MUSHRA_ANALYSIS_PLAN.md#phân-tích-nội-bộ)

Buổi nghe nhằm mô tả nhận xét nội bộ của những thành viên đã biết dự án. Nhóm chốt lịch, đồng thuận, thứ tự mù và cách xử lý thiếu trước khi phát stimulus. Bản công bố nêu quan hệ giữa người nghe và tác giả cùng phạm vi suy rộng của nhận xét.

## Gói C3 cần bàn giao và phiếu đồng ý mẫu

Package cần source/system/config hashes, waveform hashes (trên Kaggle), manifest ID/crop/level, webMUSHRA commit/config, randomization seed, hướng dẫn, consent, raw CSV schema và script phân tích đã khóa. Không publish sample nếu license hoặc quyền chia sẻ chưa rõ. C1 chỉ duyệt metadata; không nghe/đánh nhãn audio.

**Phiếu đồng ý dự thảo:** “Tôi được giải thích rằng nghiên cứu so sánh chất lượng các bản nhạc được xử lý bằng máy tính. Tôi từ 18 tuổi, tham gia tự nguyện và có thể dừng bất kỳ lúc nào. Thời lượng dự kiến 30–45 phút, có nghỉ; tôi giữ âm lượng thoải mái và dừng nếu khó chịu. Nghiên cứu lưu mã ngẫu nhiên, đánh giá chất lượng, thông tin thiết bị và kinh nghiệm nghe; không cần tên thật trong dữ liệu phân tích. Điểm của tôi được báo tổng hợp. Tôi được biết đầu mối liên hệ, cách yêu cầu xóa dữ liệu trước khi dữ liệu được ẩn danh tổng hợp, thời hạn lưu giữ và mức hỗ trợ chi phí trước khi đồng ý.”

Nhóm điền đầu mối, thời hạn lưu, khoản hỗ trợ và yêu cầu phê duyệt của trường trước khi dùng phiếu. Đây là chỗ cần quyết định tổ chức ở P3, không tự nhận nghiên cứu đã được xét duyệt. Không gửi lời mời trong giai đoạn chuẩn bị này.

## Đối chiếu cấu hình C3 ngày 20/11

C1 đã kiểm hash và metadata của hai cấu hình Việt/Anh tại C3 `02b035a9cdb0ab8efd591b2548b571426b2616d2`. Gói chưa có audio/source ID thật hoặc chức năng gửi kết quả, nhưng chưa khớp thiết kế ở trên: C3 dùng 20 nguồn, đoạn 12 giây và crop ngẫu nhiên; thiếu hai trial lặp; bốn candidate X/S/BASELINE/IAD không giữ BLEND riêng nếu baseline được chọn là hệ khác. Đây là khác biệt thiết kế cần sửa trước khi gọi gói đã sẵn sàng.

C1 giữ đề xuất 12 nguồn, đoạn 10 giây/crop ở tâm, hai luyện và hai trial lặp; yêu cầu C3 đồng bộ template và hướng dẫn, đồng thời có BLEND rõ ràng. Nếu hai hệ thống đã freeze tạo chính xác cùng stimulus thì chỉ giữ một, khai báo family contrast đã rút gọn trước P3. Không tính hai contrast trùng như hai bằng chứng. Số đoạn và thời lượng là dự kiến của bản nháp thời điểm đó; không mở CONFIRM, tuyển hoặc nghe từ thay đổi template này. Xem [receipt review](../../outputs/v33/provenance/mushra_c1_draft_review_v33.json).

## Bản sửa C3 đã kiểm metadata

C1 đã kiểm lại bản C3 `c1735e80fc69d4c74308a933b4131934afdfaf6b`: dựng trong sandbox riêng cho kết quả byte-identical với cả hai cấu hình và layout receipt. Bản sửa có hai bài luyện, 12 nguồn unique và hai repeat, chia hai block bảy trial; crop 10 giây ở tâm; đủ X/S/IAD/BLEND/BASELINE. Hai repeat dùng đúng placeholder của nguồn gốc ở block còn lại, không tăng n. Reference ẩn và hai anchor do upstream đã pin bổ sung; trang cuối generic không gửi kết quả.

Các khác biệt ghi ở mục trước đã được giải quyết ở mức cấu trúc draft. Chưa chọn nguồn CONFIRM hoặc audio, chưa có browser/audio QA, recruitment hay chấp thuận P3. Nhóm khóa consent, gain/anchor, endpoint riêng tư và kiểm export bằng dữ liệu giả trước buổi nghe nội bộ. [Receipt C1 của bản sửa](../../outputs/v33/provenance/mushra_c1_revision_review_v33.json).

## Phân tích cụ thể trước main

Kế hoạch hiện hành quy định ba hiệu ghép, hai tập eligible/screened, cách xử lý phiếu thiếu, tách trial lặp và CI95 có điều kiện theo đoạn. Số người báo trong bài lấy từ buổi nghe thực tế sau freeze. [Kế hoạch phân tích](MUSHRA_ANALYSIS_PLAN.md)
