# C2-v34 — việc tiếp theo

C2 mở rộng E3 lên DEV_FIT32 và kiểm tra lợi ích của thông tin riêng trong X bằng hai đối chứng trên cùng tập nguồn.

| Trạng thái | Việc và bằng chứng hiện có |
|---|---|
| DONE | C1 đã ACK split theo nguồn và chốt G0 DIFFERENTIATE. E0, E2 oracle nhanh và POST có số thăm dò trên 4 nguồn trong các review v33. |
| DONE | E3 IAD dùng latent SonicMaster, 2.000 bước trên 147 nguồn TRAIN. Checkpoint 6794d3ff ở Kaggle. |
| DONE | Theo C3/C4, BLEND và M1 đã render 28 nguồn bổ sung, 196 cặp. C3 có consumer cho đúng cohort này. |
| DONE | API và verifier xác nhận E3 IAD 4 nguồn, 28 cặp, 140 waveform. Kết quả trong outputs/lanes/c2/jobs/c2-iad-render-e3-p001-r1/collected/. Gộp request cùng phần 28 nguồn. |
| IN PROGRESS (lane khác) | C3 phụ trách E2 full-vocal, FAD, EXT và chấm baseline. C4 phụ trách DFT0 E3 và D3. MUSHRA, F8 và venues đang ở mức draft theo K2. |
| IN PROGRESS | Job hngnguynqucc/sc203-c2-v34-iad-fit196-r1 đang render 196 cặp tại năm mức w trên cùng checkpoint. Gộp 224 cặp/32 nguồn thành một REQUEST cho C3, có PQ, ViSQOL, vocal endpoint và metric theo loại lỗi. |
| IN PROGRESS | Cờ x-source, ghi chú attribution_controls và bốn unit test đã hoàn tất. IAD-S r2 chạy smoke rồi khởi tạo mới theo recipe E3. IAD-shuffle đang render. Khi đủ checkpoint 2.000 bước, render IAD-S trên DEV_FIT32. |
| IN PROGRESS | Smoke prompt/vocal đã hoàn tất trên 2 TRAIN và 2 DEV_FIT, ba arm cùng 459.812 tham số. Chuẩn bị thêm smoke cho loss feature matching sau tín hiệu PQ giảm trong E2 oracle. Khi có P1_PARETO và FOCUS, ghi quyết định về vòng 2. Phương án loss cảm nhận phụ thuộc đường PQ. |
| NOT STARTED | Khi C1 khóa G1_RULE và DEV_FIT32 cho phép chọn ứng viên cùng w, giao FREEZE cho C1/C3. Hiện G1 là draft, số lần dùng gate là 0 theo K2. |

C1 giữ luật cổng. C3 chấm. C2 cập nhật Method và ghi mỗi run khám phá một dòng kèm kết quả của worker theo K4.
