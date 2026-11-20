# Gói D3 với allocation riêng

C1-080 phân bổ 2 GPU-giờ cho một session D3; quyền save cuối chưa được cấp. Allocation gốc tại C1 af197c8f7d60cfc87039a453bda749e4c3721583 được mirror nguyên bytes trong provenance/d3_allocation_c1_080_v33.json. Reservation C1-v33-D3-full-vocal-r1, campaign C4-v33-D3-probe-eval, ref vanthinhh/sc203-c3-v33-d3-full-vocal-r1. C1 giữ allocation và C3 ghi mirror cùng ID trước save, không cộng thêm vào IAD hoặc DFT0.

Thay đổi chỉ ở wrapper/resource guard: main2700, vocal600, parent3300, server3600 giây, hai T4. d3_full_vocal_session_v33 dùng nguyên physical_gpu_inventory/run_components của wrapper E2 và nguyên numerical workers. Contract khóa request9d5be2ce, đúng14 items/order/ba arm/42 hàng mỗi component. Wrapper E2 và iad_gpu_budget.py không đổi.

prepare_d3_full_vocal_v33 chỉ tạo gói sau audit97 assets PASS đã commit và reconciliation hai full-r2 cũ đã commit. Mounts phải bằng mounts đã audit. Gói giữ source cố định để C1 duyệt. Budget trong payload mô tả allocation và yêu cầu approval riêng; nó không tự tuyên bố có quyền save.

Guard d3_gpu_budget.py cần file provenance/d3_final_authorization_v33.json đã commit, chỉ là pin tới receipt do C1 push trong outputs/v33/provenance/. Pin chứa source_commit/source_path/sha256; commit phải nằm trên origin/research-v5-panel đã fetch. Receipt C1 cần submission_authorized=true, authorized_by=C1, authorization_message_id, campaign, reservation_id, kernel_ref, script_sha256, request_sha256, audit_result_sha256 và các field allocated_gpu_count=2/server_timeout_seconds=3600/minimum_session_seconds=3600/reserved_gpu_hours=2/failure_refund_allowed=false/automatic_retry=false. Vì approval nằm ngoài payload, C1 có thể cấp quyền đúng source hash đã review mà không cần đổi source.

job_c3 nhận diện mọi SEP_SM/SEP_SM_V GPU package qua guard riêng, nên các full-r2 cũ không lọt qua đường FOCUS. IAD vẫn qua guard cũ. Ledger D3 chỉ cho đúng một entry, ghi trước save; lỗi/acceptance mơ hồ giữ nguyên charge và không retry/refund. Trước save vẫn bắt buộc đủ full owner inventory gồm QUEUED, quota mới >=1 session-hour, STOP/disk/lease và exact-ref absence.

Năm test D3 bảo vệ approval/source/audit/request/resource bindings, old-package routing, quota không rút session, single-save ledger và real request order/deadlines. Bốn IAD, sáu process và tám full-vocal metadata regressions đều PASS. Đây là kiểm hạ tầng, chưa numerical D3 hoặc quyền save.
