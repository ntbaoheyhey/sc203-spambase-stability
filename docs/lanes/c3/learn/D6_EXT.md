# D.6 — EXT ngoài Jamendo

Đã tìm được code tạo lỗi chính thức, nên không cần tự viết lại các hiệu ứng có sẵn. [SonicMaster A.4](https://arxiv.org/html/2508.03448v3) mô tả 19 loại; [dataset_scripts ở pin ab32b2d](https://github.com/AMAAI-Lab/SonicMaster/tree/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts) chứa cả hàm và pipeline/prompt, Apache-2.0. Bundle nguyên bytes/hash đã lưu trong provenance. Chưa execute trên Mac.

[MUSDB18-HQ chính thức](https://zenodo.org/records/3338373) cho phép mục đích giáo dục, cấm thương mại nếu chưa có phép; có mixture và vocal stem gốc stereo 44,1 kHz. [MoisesDB](https://github.com/moises-ai/moises-db) ghi CC BY-NC-SA 4.0 và [trang chủ](https://music.ai/research/) giới hạn nghiên cứu phi thương mại. Chọn MUSDB18-HQ 1.0.0 cho bản EXT đầu vì download có checksum, 100 nguồn trong thư mục train có thể dùng toàn bộ **chỉ để đánh giá**; tên train của dataset gốc không cấp phép huấn luyện SC203.

Chưa coi EXT đã tạo. Phone microphone IR và 12 real RIR trong code trỏ tới folder ngoài repo; phải pin asset và license trước khi tuyên bố cùng đầy đủ 19 loại. Không thay asset bằng hiệu ứng tùy ý rồi gọi tái lập. Các dependency, thứ tự glob và tham số thực tế cần ghi trong manifest. Code có thể khác mô tả paper; ghi khác biệt, không sửa ngầm.
