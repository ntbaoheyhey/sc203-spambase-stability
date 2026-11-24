# DEV_FIT196: receipt cho bảy shard baseline tiếp theo

Đầu vào baseline phải dùng S PCM16 và Cv FLOAT đã đọc lại thật, cùng metadata C/X gốc của evaluator; bản ghi latent không thay thế bản ghi staged reference.

Ba nguồn nội bộ đã đọc tại pin 5540148c349f32a6e8c93af0087fcb9392b45cd8: docs/lanes/c3/LATENT_CONTRACT_v33.md mô tả geometry, precision và representation; src/lanes/c3/latent_consumer_v33.py kiểm bytes, decoded PCM, subtype và tensor finite/shape; src/lanes/c3/latent/transport.py, hàm validate_staged_record, yêu cầu record C/X có channels/frames và đúng hai file. Triển khai baseline src/lanes/c4/baselines/v33_transforms.py và scripts/lanes/c4/v33_fit_worker.py giữ nguyên từ shard đầu đã verify.

Áp dụng: consumer196 đã COMPLETE/PASS trên Kaggle, source immutable đã pin dù manifest tại pin còn PREPARED. C4 xác minh live private/source/version và result trực tiếp; mọi receipt đối chiếu lại canonical offset28/196 biến thể/28 nguồn. Bảy shard là số2–8 của kế hoạch đã commit trước outcome, không chọn nguồn theo điểm. Chỉ X/S/Cv đi vào BLEND/M1; C được giữ cho C3 scoring. C/X latent mount có cùng file và PCM hash với staged reference, giữ cả locator gốc.

Giữ input1323000/support1320960, starts[0,880640], valid_samples[1320960,442360], tensor[2,64,645]. S_author_reference chỉ bắt buộc khi record thật khai báo. Mount private stage-fit-r3 và latent-fit-p001-r2, kiểm recipient/version/source trước package. Mac chỉ đọc JSON/source; numerical consumer và baseline execution ở Kaggle. Không thay 11 alpha hoặc M1 40 bước/lr0,05.

Trong v34, ghép 28 và 196 cặp theo đúng thứ tự để tạo DEV_FIT32. Hai điểm BLEND liên tiếp ở vùng α từ 0 đến 0,5 cách nhau 0,05 sau đợt render bổ sung.

Blau và Michaeli mô tả đánh đổi giữa độ trung thực và chất lượng cảm nhận. C4 giữ từng điểm BLEND đo được và các khoảng không giao khi so với IAD ở PQ khớp. [Bài CVPR 2018](https://arxiv.org/abs/1711.06077)
