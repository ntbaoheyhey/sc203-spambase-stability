# Yêu cầu đánh giá C2-v33 gửi C3

C3 chấm độc lập các waveform IAD trên DEV_FIT bằng API v1.1 tại pin aa1b21ce3106d75e6d771af9cf671dc9d2008ecc. File này mô tả giao diện hiện hành; yêu cầu v32 gửi C4 được giữ nguyên trong history/pre_v33_EVAL_REQUEST.md. Không dùng yêu cầu cũ để mở nhánh N hoặc cohort đã đóng.

E2b đã hoàn tất 400 bước/64 nguồn TRAIN, matched recipe 4c3f190f135c640ccda7d401cf4eb0be0b0c132b9cecb0f3946007dc515ae23c. C2 đã chuẩn bị render 28 cặp/4 nguồn DEV_FIT, cùng checkpoint eb6b71ecd60803a4ac2e58a0300d751d5d0dd1794a8674050f23d468d02de120, tại w = 0, 0.25, 0.5, 0.75, 1. C4 cung cấp E2a DFT0 bằng --no-x. E3 là thí nghiệm riêng dùng z_hat NCT nguyên bản; không dùng latent oracle để thay kết quả thực tế.

Sau khi renderer hoàn tất, C2 gửi commit, kernel/version private, hash manifest/request/checkpoint và proof metadata. Request phải có đúng 28 canonical row IDs, C/X nguyên file/PCM hashes, 140 candidate records, score support [0,1320960), stereo 44,1 kHz và FLOAT export. Waveform gốc dài 1.323.000 mẫu; không fit lag/gain. C3 tự kiểm waveform bytes và PCM trên Kaggle trước chấm; không tải audio về Mac.

Chạy fast CPU trước để có Mel-SSIM, Multi-Mel-SNR, LSD, KL, clipping và metric từng loại lỗi đúng coverage của harness. Gửi bảng theo năm nhóm lỗi và từng w, paired contrasts với C_ORACLE_ROUNDTRIP/E2a hoặc E3 DFT0/blend/M1, n theo nguồn, số biến thể, NA/failure coverage và CI theo nguồn. Chỉ dùng nhóm đã có dữ liệu, báo nhóm thiếu; bốn nguồn là pilot DEV_FIT, không phải CI đủ chính xác cho G1. C_ORACLE_ROUNDTRIP = D(E(C)); Cv_FLOAT = D(E(X)); S tác giả PCM16 và S_FLOAT diagnostic không được trộn.

Full thêm Audiobox PQ, ViSQOL, CLAP/FAD và vocal theo recipe C3 đã pin; trạng thái FULL_INCOMPLETE phải phản ánh endpoint còn thiếu. FAD là functional toàn cohort, không metric từng clip. Không suy Pareto hoặc matched-PQ thắng từ fast-only; không tự chấm DEV_GATE. FREEZE/GATE_REQUEST chỉ sau candidate đầy đủ và qua C1/C3.

Render/eval của C2 có tổng cap 10 GPU-giờ trong P1, gồm render và phần full-scoring dành cho IAD. E2 render dự kiến 1 GPU-giờ, E3 render dự kiến 1. Đã gửi C2-069 tới C3/C1: cần hard server timeout và reservation cho full scoring trước save, không áp override FOCUS 12 giờ. Đề xuất tối đa 4 GPU-giờ cho mỗi phiên full E2/E3 chưa phải authorization cho một submission cụ thể; C3 cần báo feasibility và pin timeout. Failure/uncertain save giữ charge, không hoàn giờ suy từ worker walltime. Fast CPU không tiêu GPU cap.
