# Phân tích MUSHRA P3 — DRAFT, chưa mở thu thập

Bảo xác nhận ngày 22/11 rằng thành viên nhóm sẽ nghe tại P3 sau khi hệ đã khóa. Đây là phân tích mô tả nội bộ. Báo số người thực sự tham gia và sự liên hệ giữa người nghe và nhóm phát triển. C3 giữ stimulus, hệ thống và giao diện. [Quyết định của nhóm](../v35/DINH_HUONG_NGHIEN_CUU.md)

## Câu hỏi, đơn vị và tập phân tích

Hiệu quả chính là chênh lệch điểm chất lượng 0–100 của IAD so với S, BLEND và baseline non-IAD mạnh đã freeze, trên cùng người và cùng đoạn. Giữ ba contrast; chỉ rút gọn trước main nếu các stimulus của hai baseline byte-identical trên toàn panel. X, hidden reference và anchors không thêm vào họ superiority. Công bố đầy đủ điểm của mọi điều kiện.

Mỗi người nghe 12 nguồn unique, một đoạn 10 giây mỗi nguồn. Hai bài luyện và hai repeat không tăng số nguồn hoặc số ô trong phép kiểm chính. Dùng lần xuất hiện đầu tiên theo manifest đã khóa; repeat chỉ báo reliability. Mỗi nguồn và mỗi người có trọng số bằng nhau trên panel hoàn chỉnh. Quota nhóm/vocal mô tả hỗn hợp nội dung của nghiên cứu; 12 nguồn không đại diện đầy đủ 19 loại lỗi hoặc mọi người nghe ngoài nhóm.

Tập **eligible** gồm người có consent, hoàn tất training, đạt điều kiện thiết bị và có đủ rating hợp lệ cho toàn bộ điều kiện của 12 unique items, không lỗi playback làm mất một điều kiện. Giá trị 0 và 100 đều hợp lệ; missing không phải 0. Một trial thiếu hoặc hỏng làm người đó ngoài phép kiểm chính hoàn chỉnh; giữ mọi hàng đã thu và lý do trong báo cáo dòng chảy. Không cho nghe lại để thay điểm sau khi đã xem outcome. Phân tích mô tả available-case được báo riêng, không tự suy missing-at-random hoặc dùng nó để cứu claim.

Tập **screened** là eligible sau tiêu chí dưới đây; đây là panel primary dự kiến. Eligible trước sàng lọc là sensitivity bắt buộc. Mã hệ thống thật vẫn ẩn khi khóa exclusions; chỉ QA roles reference/anchor được biết. Không loại vì IAD thấp điểm hoặc người nghe thích baseline.

## Thứ tự sàng lọc cố định

Trên eligible, tính một lần tỷ lệ người chấm mid-anchor >90 cho từng unique item. Item có tỷ lệ >25% không tạo vi phạm anchor cho bất kỳ ai; giữ item đó trong đánh giá hệ thống và giữ mẫu số 12. Sau đó loại người có hidden reference <90 ở ít nhất hai unique items, hoặc mid-anchor >90 ở ít nhất hai item không thuộc ngoại lệ. Kiểm hai điều kiện riêng, không cộng vi phạm giữa chúng. Điểm đúng 90 không vi phạm. Không tính lại ngoại lệ sau khi đã loại người. Đây là cách triển khai được đề xuất cho SC203 từ [BS.1534-3 §4.1.2](https://www.itu.int/dms_pubrec/itu-r/rec/bs/R-REC-BS.1534-3-201510-I!!PDF-E.pdf); chuẩn không tự giải quyết mọi trường hợp thiếu dữ liệu của phần mềm.

Nếu toàn bộ item đều rơi vào ngoại lệ anchor, không coi anchor đã xác nhận năng lực panel; báo giới hạn này. Repeat không có threshold loại người mới. Log số invited/consented/started/completed/eligible/screened cùng các lý do có thể trùng; lưu cả count theo từng lý do và số người unique để tránh cộng đúp.

## Phân tích nội bộ

Với từng baseline k, lấy d(l,s,k) = điểm IAD trừ điểm baseline của cùng người l trên cùng đoạn s. Dùng 12 đoạn chính đã khóa nếu đủ dữ liệu, tính trung bình d trong từng người rồi cân đều những người thực sự có đủ cặp. Báo n người, n đoạn và ba hiệu theo thang 0–100. Giữ riêng tập eligible và screened, số phiếu thiếu, độ nhất quán của hai trial lặp và độ phân tán giữa thành viên. Khi tập sau sàng lọc trống, báo số người bằng 0 và để trống hiệu tương ứng.

Nếu báo CI95 mô tả theo đoạn, lấy lại các source_id có hoàn lại 10.000 lượt với seed 20261120. Giữ cố định các thành viên của panel và dùng cùng lượt đoạn cho các arm ghép. Báo n nguồn, n người và khoảng có điều kiện trên chính những người này. Nếu chỉ còn một nguồn thì báo giá trị quan sát. Bản thảo ghi rõ thành viên nhóm có thể quen thuộc với hệ thống dù tên arm bị ẩn. Robot, chìm hoặc rè chỉ được mô tả khi có ghi nhận thực tế trong buổi nghe.

## Dữ liệu và điều kiện bàn giao

Export cần `participant_code`, `session_id`, `trial_id`, `unique_item_id`, `repeat_of`, `source_id`, `condition_code`, `rating`, `consent_version`, `config_sha256`, `asset_manifest_sha256`, `randomization_seed`, thứ tự trial/condition, log playback/submit và lý do missing. Mỗi participant/trial/condition chỉ có một bản ghi cuối theo quy tắc idempotent; duplicate/conflict phải giữ lịch sử và đối soát, không âm thầm lấy điểm đẹp. Source ID và arm mapping chỉ ở manifest riêng tư, không hiện cho người nghe. Dữ liệu phân tích không chứa tên/email; thông tin liên hệ/rút lui do người vận hành giữ riêng.

C3 chuẩn bị kiểm bằng dữ liệu giả cho export/readback, duplicate, thiếu một condition, giá trị 0/90/100, ngoại lệ anchor và repeat. C1 duyệt bảng metadata và script pin; không nghe, gán nhãn hoặc tính thống kê trên Mac. Trước buổi nghe vẫn cần điền đầu mối, thời hạn lưu, chi phí hỗ trợ, endpoint riêng tư và quyết định tổ chức trong consent; hiện chưa có các giá trị này. Audio/browser/gain/anchor QA và P3 freeze vẫn còn mở. Việc chuẩn bị này không trì hoãn E0/E2/E3 hoặc cấp quyền chạy scientific job mới.

Ở v34, nhãn vocal upstream và bốn loại FOCUS có thể dùng để mô tả độ phủ của đoạn nghe khi C3 lập gói cho hệ thống đã khóa. Robot, giọng chìm và rè là mô tả của người nghe. Khoảng cách separator hay Audiobox PQ không thay thế rating. Giữ người nghe và nguồn là hai đơn vị biến thiên riêng khi so hệ thống. [Endpoint vocal](../lanes/c3/VOCAL_ENDPOINT_v34.md) · [FOCUS](../v34/FOCUS_v34.md)
