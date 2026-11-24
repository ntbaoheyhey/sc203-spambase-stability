# v9 — năm quyết định cần người dùng

**Chưa phê duyệt; chưa chạy Phase B/R2.** Căn cứ: [receipt Phase A](../../outputs/v8_20261107T051659Z/reconcile-readonly-20261107T131115Z.json), SHA256 `fdf0725b986388e386eb71b91926ce9d3519b97792627f8000674f3dd96bb455`, lúc 20:11 ngày 07/11/2026. Dưới đây là đề xuất, không phải đồng ý đã nhận.

| Mục cần trả lời | Khuyến nghị cụ thể |
| --- | --- |
| **1. Quyền tài khoản** | Cho phép dùng **aajayagh** để đọc API đối soát, upload dataset **private** theo mục 2, và GPU R2 theo mục 3. **Không cần lquangnhtt** trong kế hoạch hiện tại; không dùng tài khoản này. Chỉ thực hiện nếu bạn đồng ý bằng chữ. |
| **2. Recovery hay ref mới** | **Giữ ref cũ, không tạo ref mới.** Đối soát remote trước; hoàn tất sẵn thì chỉ đóng receipt. Nếu cần truyền lại và quyền/session được xác minh: tối đa **một lượt bổ sung mỗi shard**, tuần tự s1 rồi s2. S1 đã dùng 1/2 H9 nên đây là **recovery #2/2**; s2 là **#1/2**. Guard hiện tại s1 đã hết 1/1: không chạy lại script cũ, không xóa recovery-1-intent, không phát lại intent cũ; phải có kế hoạch/receipt riêng trước hành động. Gặp 403/429/hash lệch thì dừng, không dùng lượt còn lại để retry. Nếu bạn chỉ cho phép một recovery **tổng cộng** mỗi shard, s1 không còn lượt mới. |
| **3. Ngân sách/gate** | **Giữ trần 36, dự phòng 2, gate 34; không nâng.** Ledger 23,693540; còn 10,306460 tới gate. R2 ≤7 đã gồm margin 25%; tổng dự toán ≤30,693540. Trước chạy, tạo `gate-amendment` ghi lý do người dùng đặt trần 36, hash trước/sau và chỉ thay trường gate cùng hash phụ thuộc; không đổi worker/metric/cohort/ngưỡng. Phải sửa các gate vận hành hard-code tương ứng; chỉ sửa ledger sẽ chưa đủ. Phase A chưa sửa gate. |
| **4. Metadata 403** | **Bạn kiểm quyền token/owner trên Kaggle**, không gửi token vào chat. Chờ đơn thuần chưa có bằng chứng sẽ giải quyết lỗi. Sau đồng ý mục 1 mới đọc API; bất kỳ 403 mới nào cũng dừng H9, không đổi tài khoản/ref để né. |
| **5. Phạm vi kết quả** | **Chấp nhận tái lập một phần trên cohort khóa 474 nguồn**, hai shard 237; không gọi là full official test, không reweight, không thay mẫu/ngưỡng. Chấp nhận kết quả âm nếu có; giữ quy tắc F. `COHORT_DIAGNOSTIC` chỉ mô tả, không phải nguyên nhân đã giải thích. |

Hãy trả lời riêng **1–5**; có thể ghi “đồng ý khuyến nghị” cho từng mục và nêu ngoại lệ. Task 3 chỉ được xem xét sau xác nhận bằng chữ **1–3**; mục 4 phải đủ điều kiện để API không bị 403, và phạm vi mục 5 được giữ rõ. Đồng ý ngân sách không đồng nghĩa quyền tài khoản hoặc recovery. Kế hoạch không bao gồm E/train ngoài khóa.
