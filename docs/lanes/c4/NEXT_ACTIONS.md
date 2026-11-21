# Công việc C4 trên DEV_FIT32

C4 đã giao toàn bộ waveform và cấu hình đã khóa. C3 sở hữu các bảng metric và ghép PQ còn thiếu trên DEV_FIT32.

| Trạng thái | Hạng mục | Phạm vi và hành động |
|---|---|---|
| DONE | Split, G0, E0 và E2 | Dùng kết quả C3 và luật C1. G0 là DIFFERENTIATE. E2 chỉ là thí nghiệm oracle trên bốn nguồn. |
| DONE | BLEND và M1 | Tám shard cũ có 2.688 waveform (11 mức α và M1). Năm mức bổ sung có 1.120 waveform. Lưới 16 mức α và M1 đã đủ 224 cặp. |
| DONE | Huấn luyện E3 | DFT0 có 78.122.626 tham số học, 2.000 bước, 147 nguồn, checkpoint a4ab42e15c0d. C2 và C3 đã có IAD thực dụng cùng panel. |
| DONE | H0 và B1 | DFT0 đủ 224 cặp. POST gồm 28 cặp E2 và 196 cặp cohort, đủ 32 nguồn. C3 nhận C4-v34-007 cho DFT0 và C4-v34-008 cho BLEND/M1/POST. |
| DONE | D3 | C3-v34-045 đã chấm đủ vocal/PQ trên hai nguồn. C1-108 đã đưa KILL của hai arm vào bản thảo. Verdict trong D3_VERDICT_v34.md có giới hạn n=2. Panel ≥10 chưa thực hiện. |
| DONE | H-C2 | SEPARATOR_NOTE_v34.md chọn HTDemucs chính và SCNet-small dự phòng. Thời gian có hai clip X đo trên T4, độ bền theo mức nén chưa có benchmark. |
| DONE | B2 | DeepAFx-ST đã render 17/17 cặp EQ đơn trên 16 nguồn theo ngân sách định trước. C3 đã nhận yêu cầu C4-v34-004. |
| DONE | FREEZE C4 | C4-v34-005 đã giao cho C1 và C3 commit 314f0566aa, checkpoint, lưới 16 mức α và cấu hình. G1 do C1 quản lý. |

| Trạng thái ngoài C4 | Bước tiếp theo |
|---|---|
| IN PROGRESS | C3 xử lý yêu cầu chấm FOCUS, DFT0 và BLEND/M1/POST. C4 dùng bảng do C3 giao nếu cần diễn giải kết quả. |
| NOT STARTED | C1 quyết định thời điểm và cỡ mẫu G1 sau E0. C4 đã gửi FREEZE ở 314f0566aa. |
