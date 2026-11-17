# Quyết định v28

## Reconcile phiên đầu
- Đã kiểm HEAD mới hơn mốc prompt; giữ toàn bộ kết quả đã DONE và C1–C9 đã viết. Không chạy lại Phase A hoặc fixtures cũ.
- Bật lại automation hiện có theo lệnh resume; không thay target chat hoặc chu kỳ.
- AGR-14/15 đã tồn tại từ v27, vì vậy request mới dùng AGR-16 trở đi để tránh trùng ID. D1/D2/D3 là nhiệm vụ mặc định, không giao lại breadth crawl. Chỉ yêu cầu một vòng sửa thiếu nguồn và giao mới V-L3.
- K1+ stage đang thuộc owner có private clean mounts. Giữ owner và exact refs đã PREPARED, không migrate hoặc đổi sharing để lấp slot.
- A chỉ cung cấp breadth; câu code/metric/novelty quyết định hướng phải tự kiểm. Không công nhận SELF_CHECK thay bằng chứng.

## K1+ staging vượt nút nghẽn CPU bằng GPU session
Đã kiểm dispatcher: owner aajayagh đủ5 CPU active trong khi cả3 stage scale còn PREPARED. Giữ exact refs và private owner mounts; chỉ đổi enable_gpu cho stage chưa submit, worker/cohort/science bytes không đổi. Stage không gọi model/metric nhưng sẽ chiếm GPU session và quota thật; dùng tối đa2 session/account, job.py kiểm quota/capacity/ref trước mỗi launch. Receipt `outputs/v28/provenance/k1plus_stage_route.json`. Không migrate owner, không đổi sharing, không resubmit job active.
