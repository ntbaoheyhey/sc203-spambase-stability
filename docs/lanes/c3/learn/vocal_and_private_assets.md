# Vocal và vận chuyển tài nguyên đã pin

C3 dùng cùng HTDemucs đã smoke để đo vocal pseudo-reference, và dựng lại cache metric từ checkpoint công khai gốc khi dataset cũ không chia sẻ được.

Nguồn chính: [Hybrid Transformers for Music Source Separation](https://arxiv.org/abs/2211.08553), [Demucs v4.0.1 CLI](https://github.com/facebookresearch/demucs/blob/v4.0.1/demucs/separate.py), [Demucs API](https://github.com/facebookresearch/demucs/blob/main/docs/api.md), [Kaggle dataset collaboration](https://www.kaggle.com/docs/datasets), [Kaggle dataset API](https://github.com/Kaggle/kaggle-cli/blob/main/docs/datasets.md). Source C1 đã pin chứa revision/hash/size của Audiobox và CLAP; không chọn version mới.

Shifts, overlap, normalization và support là một phần recipe separator, cần khai báo thay vì chỉ ghi tên model. Wrapper thực đã smoke dùng shifts0/seed20261118; C4 xác nhận sửa nhầm lẫn với recipe generator D3. Native vocal không đổi khi dùng residual accompaniment. So sánh output và C qua cùng separator vẫn có shared bias, không biến thành stem thật hoặc nhãn robot của người nghe. Controlled tests giữ identity/repeatability, silence missingness và các méo biết trước; không giả định mọi metric đơn điệu với mọi méo.

Dataset sharing và notebook sharing là hai quyền riêng. IAM403 và DatasetSettings validation đã xác định chủ cache sirvesta128 thiếu phone verification; giữ resource privatev1, không thử vượt yêu cầu. Đường thay thế hợp lệ là tải checkpoint công khai ở revision gốc lên Kaggle bằng C3 CPU, kiểm SHA/size toàn file, rồi dùng private kernel mount. Không dùng URL của dataset bị chặn, không đổi evaluator, không tải weights/audio về Mac. Notebook output chưa được gọi là Kaggle Dataset.
