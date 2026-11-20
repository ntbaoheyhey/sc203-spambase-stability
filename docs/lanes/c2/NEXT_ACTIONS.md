# C2-v34 — việc tiếp theo

C2 mở rộng E3 lên DEV_FIT32 và kiểm tra lợi ích của thông tin riêng trong X bằng hai đối chứng trên cùng tập nguồn.

| Trạng thái | Việc và bằng chứng hiện có |
|---|---|
| DONE | C1 đã ACK split theo nguồn và chốt G0 DIFFERENTIATE. E0, E2 oracle nhanh và POST có số thăm dò trên 4 nguồn trong các review v33. |
| DONE | E3 IAD dùng latent SonicMaster, 2.000 bước trên 147 nguồn TRAIN. Checkpoint 6794d3ff ở Kaggle. |
| DONE | Theo C3/C4, BLEND và M1 đã render 28 nguồn bổ sung, 196 cặp. C3 có consumer cho đúng cohort này. |
| DONE | API và verifier xác nhận E3 IAD 4 nguồn, 28 cặp, 140 waveform. Kết quả trong outputs/lanes/c2/jobs/c2-iad-render-e3-p001-r1/collected/. Gộp request cùng phần 28 nguồn. |
| IN PROGRESS (lane khác) | C3 phụ trách E2 full-vocal, FAD, EXT và chấm baseline. C4 phụ trách DFT0 E3 và D3. MUSHRA, F8 và venues đang ở mức draft theo K2. |
| DONE | E3 IAD đủ 32 nguồn, 224 cặp, 1.120 waveform. Gói C3 full ở outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json, gồm PQ, ViSQOL, endpoint vocal và metric từng lỗi. |
| DONE | Hai điều kiện IAD-S và shuffle đã qua bốn unit test. Shuffle đủ 32 nguồn. C3-v34-024 đã giao hệ số nguồn cho và hai hiệu MSE trên 224 cặp ở từng w. |
| DONE | IAD-S đủ 2.000 bước / 147 TRAIN từ r2 và r3. Checkpoint cuối 3620ef3b nằm trên Kaggle. |
| IN PROGRESS | Kaggle đã nhận render IAD-S DEV_FIT32 r1. Khi đủ 224 cặp, giao C3 một gói gồm so cùng w và cùng PQ. Điểm PQ/fidelity còn do C3 thực hiện. |
| IN PROGRESS | Smoke prompt/vocal đã hoàn tất trên 2 TRAIN và 2 DEV_FIT, ba arm cùng 459.812 tham số. Smoke feature matching cũng đã hoàn tất trên 2 TRAIN và 2 DEV_FIT. Giữ cả hai bản smoke ở mức kỹ thuật tới khi có E3 DEV_FIT32. Khi có P1_PARETO và FOCUS, ghi quyết định về vòng 2. Phương án loss cảm nhận phụ thuộc đường PQ. |
| NOT STARTED | Khi C1 khóa G1_RULE và DEV_FIT32 cho phép chọn ứng viên cùng w, giao FREEZE cho C1/C3. Hiện G1 là draft, số lần dùng gate là 0 theo K2. |

C1 giữ luật cổng. C3 chấm. C2 cập nhật Method và ghi mỗi run khám phá một dòng kèm kết quả của worker theo K4.

C2-103 đã giao gói E3 tại `9354778c61`. C2-105 đã giao [gói chấm shuffle](../../../outputs/lanes/c2/requests/v34_shuffle_devfit32_full.json) tại `1771d7feed`. Hai tài khoản chấm của C3 có quyền viewer trên ba bộ waveform. C3 dùng lại điểm E3 theo từng w, đo fidelity với C, PQ và hệ số chép nguồn cho trên 1.320.960 mẫu stereo.

Render IAD-S dùng hai T4 cho tám nhóm nguồn, thời hạn phiên 5.500 giây. Nếu worker giao đủ tám nhóm, dùng `request_devfit32.py c2-v34-iads-fit32-r1 --output-name v34_iads_devfit32_full.json`. Nếu chỉ có một phần, dùng `--resume-job c2-v34-iads-fit32-r1` với cùng `--x-source s_reencode --training-job c2-v34-iads-train-r3` trên ref mới, rồi đưa mọi phần đã xong vào một gói. C1-098 đã chuẩn bị lock để cấp viewer private cho C3.

Khi giao IAD-S, C3 cần cả hiệu ở cùng w và hai hiệu ở cùng Audiobox PQ. Gói chấm lấy từng điểm E3 đúng X làm đích, nội suy giữa các w kề nhau của IAD-S và báo số lượt bootstrap thiếu giao trên toàn bộ 32 nguồn và trên hợp FOCUS/vocal.
