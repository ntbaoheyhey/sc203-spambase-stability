# Cohort train / staging — học trước lấy audio mới

Câu hỏi: lấy nguồn train mới, loại cohort cũ và chứng minh đúng revision mà không tải dataset/audio về Mac thế nào?

Nguồn đã mở 15/11/2026:
- [Hugging Face HfApi](https://huggingface.co/docs/huggingface_hub/package_reference/hf_api): revision phải cố định, tên repo/branch không đủ provenance.
- [PyArrow ParquetFile](https://arrow.apache.org/docs/python/generated/pyarrow.parquet.ParquetFile.html): đọc columns/row groups vẫn có thể truyền cả row group, không mặc định chỉ một row audio.
- [SoundFile info](https://python-soundfile.readthedocs.io/en/latest/#soundfile.info): kiểm frames/SR/channels/subtype trước model.
- `src/sonic_refine/data.py:viewer_row/extract`: metadata viewer phải khớp id/source/split/prompt; URL cached-assets phải chứa đúng revision 04cc0dd5 và row index, sai thì dừng; không fallback về unpinned main.
- `v21/fgd-data-v2/audit.json` và `phase-r-extension-v1/combined-manifest.json`: tái dùng exclusion và hash metadata, không tìm lại/scoring cohort cũ.

Áp dụng: Mac chỉ đọc/đối chiếu metadata và đóng gói điều phối; 200 nguồn train candidate theo hash seed, loại FGD pools/Phase R/teammate trước chọn. Không dùng vocalinstrumental hay outcome để chọn. T6 trên C cho nhãn rồi khóa cohort K1 và A riêng biệt theo seed yêu cầu. Kaggle CPU pilot4 C trước batch, kiểm URL revision và header/hash; bản lớn lưu private Kaggle. Chỉ tải C của một variant/source ở bước label, X lấy sau khi khóa cohort, giới hạn bytes thực tế.

Loại bỏ: chọn mẫu từ test metric, ghép ba bản sao một clip thành long-form, coi duration track metadata là có full audio. Nếu mỗi source chỉ có một interval thì ghi long-form unavailable, không bịa liên tục.

Pilot: `train-c-pilot-r1` COMPLETE, 4/4 nguồn đúng metadata/revision/header/hash; 13.254.289 bytes audio truyền trên Kaggle, 72,6715s. Tiêu chí: 4/4 đúng id/split/revision, stereo44100Hz/1323000frames, xuất hash FLAC/FLOAT; không metric/model. Các stage không thay câu hỏi nghiên cứu.

Batch 200 giữ nguyên pool đã khóa, mount và kiểm hash 4 C của pilot để tái dùng; chỉ tải 196 còn lại trên Kaggle, cap 3 GB, CPU timeout 2h. Không phân tích audio trên Mac; chưa chạy T6 train hay chốt cohort K1/A.
