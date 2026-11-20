# Việc tiếp theo của C1

## DONE

- Split theo nguồn đã khóa, SPLIT_SHA bắt đầu bằng `6ad25f1c`. G0 kết luận DIFFERENTIATE sau 32 thẻ. Xem G1_RULE và G0_NOVELTY.
- E0 thăm dò có bốn nguồn. E2 IAD và DFT0 đã huấn luyện và có điểm nhanh trên cùng bốn nguồn. E3 IAD hoàn tất 2.000 bước với 147 nguồn TRAIN. C2-097 đã tích hợp tại bcbc8404b2.
- C4 đã render blend và M1 trên 28 nguồn bổ sung. C3 đã chấm nhanh đủ bảy shard tại a99d300362. Kết quả POST hiện có bốn nguồn.

## IN PROGRESS

- Khởi động C1-v34, công bố phụ lục giao thức, lập hàng đợi A và gửi AT1.
- C1 viết trước tiêu chí FOCUS, đối chiếu số baseline và đếm nguồn theo manifest. C3 giữ bảng IAD theo loại cho tới khi nhận SHA khóa.
- E3 render IAD, E3 DFT0, E2 full/vocal, FAD toàn hàm, EXT-r3, BLEND full-s1 và D3 có thông báo đang xử lý ở phiên trước. D3 đã render 14 cặp trên hai nguồn. Chỉ cập nhật kết quả khi có sản phẩm do lane giao.
- G1 còn ở bản nháp, số lần mở DEV_GATE bằng 0. Thu E0 DEV_FIT32 từ C3 để cố định cỡ mẫu, biên NI và luật so với blend ở PQ khớp trước cổng.
- Nhận MERGE_READY của C4-117 theo đúng pin. C3-083 đã tích hợp. Cập nhật paper, F8, MUSHRA và VENUES theo thứ tự v34.

## NOT STARTED

- Đường Pareto đầy đủ trên DEV_FIT32, so khớp PQ, IAD-S và IAD-shuffle, endpoint vocal của IAD, DEV_GATE và xác nhận.
- Báo cáo hai phần cho thầy Triết và anh Quân, AT4 và AT6.
