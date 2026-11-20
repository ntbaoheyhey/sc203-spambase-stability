# Ngân sách chấm IAD đầy đủ

C2-069 yêu cầu giới hạn cứng cho chấm IAD E2/E3; chưa cho phép một lần submit full cụ thể. Fast CPU tiếp tục bình thường. Scorer aa1b21ce3106d75e6d771af9cf671dc9d2008ecc không đổi.

Mỗi request GPU dùng renderer C2 IAD hoặc arm IAD phải có gpu_budget trong request đã commit. Các trường gồm campaign=C2-v33-E2-E3-render-eval, stage=E2 hoặc E3, reservation_id duy nhất, authorized_by=C1 hoặc C2, authorization_message_id, submission_authorized=true, allocated_gpu_count=2, server_timeout_seconds, reserved_gpu_hours và failure_refund_allowed=false. Chỉ điền true sau thông điệp cấp ngân sách cho request cụ thể; C2-069 không tự cấp lần chạy.

Server timeout tối đa7200giây trên shape T4x2 đã bootstrap, đồng thời không vượt quota thật. Reservation bao phủ toàn timeout nhân2GPU; tối đa4GPU-h cho mỗi stage và8GPU-h scoring cộng dồn, chừa2GPU-h render trong tổng10 của C2. FOCUS cũ không thể ghi đè giới hạn này.

Ledger outputs/lanes/c3/iad_gpu_reservations.jsonl append dưới flock, flush/fsync trước save duy nhất; ghi ref, source hash và submission commit. Failure hoặc acceptance chưa rõ vẫn giữ charge; không suy refund từ worker wall time. Exact-ref reconciliation chạy trước reservation mới. C3 chưa cấp reservation thật hay submit full IAD.

Ba test ngân sách và ba test account-isolation/operation-lock đã PASS. Feasibility cho140outputs vẫn chưa được xác nhận vì full-reference-r3 chưa có kết quả; sẽ báo coverage thực và FULL_INCOMPLETE nếu suite chưa đủ.
