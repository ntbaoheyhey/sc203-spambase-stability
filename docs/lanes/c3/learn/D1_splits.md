# D.1 — Chia dữ liệu theo nguồn

Chia theo nguồn nhạc trước khi chọn biến thể để mọi đầu ra của một nguồn chỉ thuộc một tập. C3 tự nghiên cứu vì Antigravity hiện không sẵn.

Nguồn: [bài SonicMaster v3, §3.1 và A.4](https://arxiv.org/html/2508.03448v3), [dataset chính thức](https://huggingface.co/datasets/amaai-lab/SonicMasterDataset), [code tác giả](https://github.com/AMAAI-Lab/SonicMaster/tree/main/dataset_scripts). Bản cài đặt chọn nguồn tham khảo trong repo là `scripts/lanes/c2/lock_cohorts.py`; C3 viết bộ chia riêng và giữ nguyên cohort của C2.

Metadata có bảy biến thể mỗi nguồn: bốn đơn, hai đôi, một ba. Dataset trên Hugging Face chỉ có một split ngoài tên train; phải kiểm `meta.split` để loại val/test. Không ghép vị trí giữa `degradations` và `degradations_specifics`: thứ tự hai danh sách trong metadata có thể khác nhau. Ánh xạ loại lỗi sang nhóm dùng taxonomy cố định 10 EQ, 2 Dynamics, 4 Reverb, 2 Amplitude và 1 Stereo; kiểm tập nhóm với metadata.

Áp dụng cân bằng phân cấp: số nguồn neo bằng nhau giữa năm nhóm, và gần bằng nhau giữa các loại trong mỗi nhóm. Không thể đồng thời đồng đều tuyệt đối 19 loại và năm nhóm vì số loại mỗi nhóm khác nhau. Báo cả macro theo 19 loại và theo năm nhóm, không dùng số biến thể làm cỡ mẫu độc lập. Mỗi nguồn có một neo lỗi đơn không hidden clipping; lưu cả bảy biến thể để phủ đơn/đôi/ba và ghi rõ hidden clipping ở biến thể phụ. Panel vocal là nguồn có nhãn metadata vocal, không phải nhãn nghe hay stem thật.

Không nhập dev144/confirm240 của C2: cohort cũ tập trung mic/real/clip, phục vụ câu hỏi Method B, không cân bằng D1. Giữ nguyên cả 384 nguồn ngoài mọi tập v33 để tránh đổi vai trò hồi cứu. Không mở score của cohort cũ. Các nguồn TRAIN đã nằm trong dữ liệu huấn luyện checkpoint SonicMaster; split mới chỉ độc lập với việc huấn luyện adapter và lựa chọn SC203, không chứng minh nhạc chưa thấy hoặc độc lập nghệ sĩ.
