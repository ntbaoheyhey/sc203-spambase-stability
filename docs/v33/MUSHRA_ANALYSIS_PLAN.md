# Phân tích MUSHRA P3 — DRAFT, chưa mở thu thập

Bản này cụ thể hóa phần còn thiếu của MUSHRA_PACKAGE để C3 chuẩn bị triển khai sau freeze P3. Không có người nghe, rating, power result hoặc quyền truy cập CONFIRM mới. Hệ thống, audio và giao diện vẫn do C3 sở hữu; người thật vận hành. Các lựa chọn dưới đây phải được kiểm bằng dữ liệu giả/hiệu chuẩn remote và khóa trước main.

## Câu hỏi, đơn vị và tập phân tích

Hiệu quả chính là chênh lệch điểm chất lượng 0–100 của IAD so với S, BLEND và baseline non-IAD mạnh đã freeze, trên cùng người và cùng đoạn. Giữ ba contrast; chỉ rút gọn trước main nếu các stimulus của hai baseline byte-identical trên toàn panel. X, hidden reference và anchors không thêm vào họ superiority. Công bố đầy đủ điểm của mọi điều kiện.

Mỗi người nghe 12 nguồn unique, một đoạn 10 giây mỗi nguồn. Hai bài luyện và hai repeat không tăng số nguồn hoặc số ô trong phép kiểm chính. Dùng lần xuất hiện đầu tiên theo manifest đã khóa; repeat chỉ báo reliability. Mỗi nguồn và mỗi người có trọng số bằng nhau trên panel hoàn chỉnh. Quota nhóm/vocal mô tả hỗn hợp nội dung của nghiên cứu; 12 nguồn không đại diện đầy đủ 19 loại lỗi hoặc mọi người nghe ngoài nhóm.

Tập **eligible** gồm người có consent, hoàn tất training, đạt điều kiện thiết bị và có đủ rating hợp lệ cho toàn bộ điều kiện của 12 unique items, không lỗi playback làm mất một điều kiện. Giá trị 0 và 100 đều hợp lệ; missing không phải 0. Một trial thiếu hoặc hỏng làm người đó ngoài phép kiểm chính hoàn chỉnh; giữ mọi hàng đã thu và lý do trong báo cáo dòng chảy. Không cho nghe lại để thay điểm sau khi đã xem outcome. Phân tích mô tả available-case được báo riêng, không tự suy missing-at-random hoặc dùng nó để cứu claim.

Tập **screened** là eligible sau tiêu chí dưới đây; đây là panel primary dự kiến. Eligible trước sàng lọc là sensitivity bắt buộc. Mã hệ thống thật vẫn ẩn khi khóa exclusions; chỉ QA roles reference/anchor được biết. Không loại vì IAD thấp điểm hoặc người nghe thích baseline.

## Thứ tự sàng lọc cố định

Trên eligible, tính một lần tỷ lệ người chấm mid-anchor >90 cho từng unique item. Item có tỷ lệ >25% không tạo vi phạm anchor cho bất kỳ ai; giữ item đó trong đánh giá hệ thống và giữ mẫu số 12. Sau đó loại người có hidden reference <90 ở ít nhất hai unique items, hoặc mid-anchor >90 ở ít nhất hai item không thuộc ngoại lệ. Kiểm hai điều kiện riêng, không cộng vi phạm giữa chúng. Điểm đúng 90 không vi phạm. Không tính lại ngoại lệ sau khi đã loại người. Đây là cách triển khai được đề xuất cho SC203 từ [BS.1534-3 §4.1.2](https://www.itu.int/dms_pubrec/itu-r/rec/bs/R-REC-BS.1534-3-201510-I!!PDF-E.pdf); chuẩn không tự giải quyết mọi trường hợp thiếu dữ liệu của phần mềm.

Nếu toàn bộ item đều rơi vào ngoại lệ anchor, không coi anchor đã xác nhận năng lực panel; báo giới hạn này. Repeat không có threshold loại người mới. Log số invited/consented/started/completed/eligible/screened cùng các lý do có thể trùng; lưu cả count theo từng lý do và số người unique để tránh cộng đúp.

## Mô hình và kiểm định dự kiến

Với baseline k, đặt d(l,s,k) = rating IAD − rating baseline k. Fit riêng từng contrast:

`d ~ 1 + (1 | listener_id) + (1 | source_id)`

Hai random intercept nằm trên **difference**: chúng cho phép hiệu quả IAD khác nhau giữa người và giữa nguồn, không chỉ khác nhau về mức chấm chung. Residual là biến thiên người × nguồn còn lại; một ô có một difference nên không thêm một random interaction trùng với residual. Ba mô hình không cần giả độc lập với nhau để dùng Holm.

Đề xuất REML, Kenward–Roger SE/df cho intercept, kiểm hai phía H0: mean difference = 0; Holm alpha 0,05 cho family đã freeze. Báo mean difference, SE, df, CI95 pointwise, p raw/p Holm và số người/nguồn. Chỉ gọi superiority khi mean dương và kiểm đã điều chỉnh đạt; CI pointwise không được gọi simultaneous. Cỡ effect đáng quan tâm phải được nhóm chốt trước main; chưa gán 5 điểm thành ngưỡng cảm nhận hợp lệ. [lmerTest](https://www.jstatsoft.org/article/view/v082i13) và [pbkrtest](https://hojsgaard.github.io/pbkrtest/) là lựa chọn triển khai cần pin phiên bản, không phải phần mềm đã cài/chạy trong lượt này.

Ghi hội tụ, singularity, variance components và warnings cho cả ba mô hình. Không tự bỏ source effect, đổi estimator, đổi random effects hoặc chọn p nhỏ nhất khi fit khó. Trước main, C3/C1 kiểm phương án với dữ liệu giả; nếu chưa có estimator đáng tin cậy thì giữ kết quả mô tả và báo không đủ cơ sở claim. Variance bằng 0 không tự chứng minh người hoặc nguồn không quan trọng. [Tài liệu lme4](https://lme4.github.io/lme4/reference/isSingular.html) nêu các giới hạn suy luận của fit ở biên.

## Bootstrap và power phải kiểm trước main

Sensitivity hai chiều dùng 10.000 draw, seed 20261120: lấy mẫu lại listener IDs và source IDs độc lập, có hoàn lại; giữ mọi occurrence và cùng draw cho các contrast, toàn bộ paired arms và panel đã khóa. Không resample từng rating hoặc deduplicate source draw. Báo CI percentile như sensitivity cho mean difference, không thay p primary sau khi xem số. Trọng số nhân hai chiều có cơ sở từ [Owen–Eckles](https://arxiv.org/html/1106.2125v3) nhưng có thể bảo thủ và không sửa selection/missingness; với 12 nguồn cần kiểm độ bao phủ, không tự nhận 95% đã được bảo đảm.

24 người hợp lệ và tối đa 30 người tuyển vẫn là dự toán. Pilot 3–5 người riêng kiểm giao diện/thời lượng và cung cấp dải variance, không dùng để chọn model/audio tốt cho IAD. C3 đề xuất mô phỏng remote theo listener/source/residual components, tương quan ba contrast và bounded ratings; báo cả null type-I/FWER lẫn detect power sau Holm. Lưới effect 0/3/5/10 điểm chỉ là sensitivity thiết kế, không outcome hoặc margin đã xác lập. Giữ source count 12 trong thiết kế hiện tại; so listener counts 18/24/30 dưới dải variance rộng. [Westfall và cộng sự](https://pubmed.ncbi.nlm.nih.gov/25111580/) cho thấy tăng người có thể vẫn bị giới hạn bởi mẫu stimulus.

Khóa n, rule dừng, effect mục tiêu và số người tối đa trước main. Không tuyển thêm sau khi nhìn p/hiệu quả IAD. Nếu ngân sách đã khóa không đủ power, giữ giới hạn nghiên cứu thăm dò hoặc sửa thiết kế trước main bằng quyết định riêng; bản này không mở thêm nguồn CONFIRM. Việc theo dõi eligibility trước unblind chỉ dùng quy tắc đã khóa, không điều khiển tuyển theo superiority.

## Dữ liệu và điều kiện bàn giao

Export cần `participant_code`, `session_id`, `trial_id`, `unique_item_id`, `repeat_of`, `source_id`, `condition_code`, `rating`, `consent_version`, `config_sha256`, `asset_manifest_sha256`, `randomization_seed`, thứ tự trial/condition, log playback/submit và lý do missing. Mỗi participant/trial/condition chỉ có một bản ghi cuối theo quy tắc idempotent; duplicate/conflict phải giữ lịch sử và đối soát, không âm thầm lấy điểm đẹp. Source ID và arm mapping chỉ ở manifest riêng tư, không hiện cho người nghe. Dữ liệu phân tích không chứa tên/email; thông tin liên hệ/rút lui do người vận hành giữ riêng.

C3 chuẩn bị kiểm bằng dữ liệu giả cho export/readback, duplicate, thiếu một condition, giá trị 0/90/100, ngoại lệ anchor và repeat. C1 duyệt bảng metadata và script pin; không nghe, gán nhãn hoặc tính thống kê trên Mac. Trước tuyển vẫn cần điền đầu mối, thời hạn lưu, chi phí hỗ trợ, endpoint riêng tư và quyết định tổ chức trong consent; hiện chưa có các giá trị này. Audio/browser/gain/anchor QA và P3 freeze vẫn còn mở. Việc chuẩn bị này không trì hoãn E0/E2/E3 hoặc cấp quyền chạy scientific job mới.

Ở v34, nhãn vocal upstream và bốn loại FOCUS có thể dùng để mô tả độ phủ của đoạn nghe khi C3 lập gói cho hệ thống đã khóa. Robot, giọng chìm và rè là mô tả của người nghe. Khoảng cách separator hay Audiobox PQ không thay thế rating. Giữ người nghe và nguồn là hai đơn vị biến thiên riêng khi so hệ thống. [Endpoint vocal](../lanes/c3/VOCAL_ENDPOINT_v34.md) · [FOCUS](../v34/FOCUS_v34.md)
