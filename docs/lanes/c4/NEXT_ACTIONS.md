# Công việc C4 trên DEV_FIT32

DFT0 E3 đã huấn luyện đủ 2.000 bước trên 147 nguồn TRAIN. Ưu tiên là render checkpoint này trên đúng 224 cặp và hoàn thành POST trên 196 cặp cohort.

| Trạng thái | Hạng mục | Phạm vi và hành động |
|---|---|---|
| DONE | Split, G0, E0 và E2 | Dùng kết quả C3 và luật C1. G0 là DIFFERENTIATE. E2 chỉ là thí nghiệm oracle trên bốn nguồn. |
| DONE | BLEND và M1 | Tám shard, 32 nguồn, 224 cặp, 11 mức α và một M1 cho tổng cộng 2.688 waveform. C3 đã xử lý quyền của p002–006. |
| DONE | Huấn luyện E3 | DFT0 có 78.122.626 tham số học, 2.000 bước, 147 nguồn, checkpoint a4ab42e15c0d. C2 và C3 đã có IAD thực dụng cùng panel. |
| IN PROGRESS | H0 và B1 | Render DFT0 trên 32 nguồn. POST đã có 28 cặp E2 và điểm PQ/ViSQOL. Render thêm 196 cặp với cùng Apollo trên S. Gửi hai yêu cầu chấm gộp. |
| DONE | D3 | C3-v34-045 đã chấm đủ vocal/PQ trên hai nguồn. C1-108 đã đưa KILL của hai arm vào bản thảo. Verdict trong D3_VERDICT_v34.md có giới hạn n=2. Panel ≥10 chưa thực hiện. |
| DONE | H-C2 | SEPARATOR_NOTE_v34.md chọn HTDemucs chính và SCNet-small dự phòng. Thời gian có hai clip X đo trên T4, độ bền theo mức nén chưa có benchmark. |
| IN PROGRESS | B2 | C1 đã khóa dark, xband, comp, volume và panel vocal ở 0096927e26. Chọn hệ thực sự phù hợp cơ chế, viết ngân sách trước khi chạy và ghi cả thất bại. |
| NOT STARTED | FREEZE C4 | Khóa cấu hình và lưới thực nghiệm trước G1. C1 vẫn giữ gate count 0. |
