# Rà lại các bài trích SonicMaster

## Verified

Rà ngày 08/11/2026 bằng tìm kiếm tên/ID bài, danh mục citation và nội dung toàn văn. Danh mục [mlsanity](https://mlsanity.com/paper/2508.03448/) ghi dữ liệu đến 04/11/2026 và liệt kê bảy bài; đã kiểm đủ cả bảy trong bảng dưới. Đây là độ bao phủ của danh mục đã mở, không là chứng minh tìm hết mọi trích dẫn trên Internet.

| Bài | Bằng chứng toàn văn | Vai trò của SonicMaster |
|---|---|---|
| ALARM | [2603.09556](https://arxiv.org/html/2603.09556), mục dữ liệu và references | Dữ liệu nhạc cho audio-language reasoning; không đánh giá restoration |
| Probing Low-Level Acoustic Attribute Encoding in CLAP | [2607.03806](https://arxiv.org/html/2607.03806), §3.1, §4.2 | Dùng clean target của dataset, chia theo bài để probe thuộc tính |
| Single-Step Controllable Music Bandwidth Extension | [2601.14356](https://arxiv.org/html/2601.14356), references | Bối cảnh phục hồi/chỉnh sửa nhạc; tác vụ riêng bandwidth extension |
| Multi-Stage Music Source Restoration | [2603.04032](https://arxiv.org/html/2603.04032), phần huấn luyện | Dataset huấn luyện restorer; không tái lập inference SonicMaster của ta |
| Music Source Restoration with Ensemble Separation and Targeted Reconstruction | [2603.16926](https://arxiv.org/html/2603.16926), introduction/references | Phân biệt phục hồi mixture với phục hồi stem |
| HAIM | [2606.01686](https://arxiv.org/html/2606.01686), §3.2 | SonicMaster là bước mastering trong quy trình tạo dữ liệu |
| Agentic Music Post-Production | [2610.29093v1](https://arxiv.org/html/2610.29093v1), §6/references | Related work về xử lý nhạc; bài này đã tính ở v14, không cộng lại |

Ngoài danh mục trên, toàn văn đã tải còn xác nhận trích dẫn trong [RIME](https://arxiv.org/html/2607.19605), [Diptych](https://arxiv.org/html/2609.39963) và [MSRBench](https://msrchallenge.com/MSRBench.pdf). RIME và Agentic Music Post-Production là hai bài khác nhau; không gộp chúng theo từ khóa “agentic”. MSRBench đã có ở vòng trước. LLM2Fx-Tools được kiểm như ứng viên liên quan; tìm chuỗi SonicMaster trong [bản toàn văn đã mở](https://arxiv.org/html/2512.01559) không có kết quả, nên không ghi nhận như citation đã xác minh.

Receipt tìm/mở nguồn: `outputs/v15_20261107T234821Z/literature/citation-search-resume.json`, `mixagent-open-resume.json`, `citation-find-resume.json`; bản đọc/hash còn ở `citation-audit/`, `citers/`, `additions/` và `reviewed.json`. Phạm vi đọc có chọn lọc được ghi trong LIT_REVIEW_v15; không nhận đã đọc mọi trang. Số nguồn mới của WS7 giữ nguyên 21, không cộng các lần mở lại hoặc bài đã có.

## Assumed

Citation graph có thể chậm cập nhật hoặc thiếu bài. Một bài dùng dataset hoặc dẫn related work không phải bằng chứng xác nhận hiệu quả SonicMaster, tính hợp lệ của metric hay kết quả nghe trên SC203. Không dùng số citation để mở gate nghiên cứu.
