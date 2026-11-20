# Quyết định v32

## 2026-11-20T01:46:02.781137+00:00 — v32: C1 tích hợp, B là paper chính

Người dùng quyết định20/11 08:37VN: Method B do C2 là paper chính hướng ISMIR2027; A là audit trung thực với kết quả âm, tích hợp hoặc bài ngắn. C1 không viết METHOD_B_DESIGN. C3 nhận committed H evidence để tái tính; test60 chỉ gửi sau full VERDICT. Lease v1 đúng G1, không residual C1 trên C2/C3. Owner mới chỉ thuộc C1; submit đọc lại lease và live owner inventory gồm QUEUED. Dispatcher không gọi choose_account/ready_accounts nên không reload.

REQUEST_v32 giữ nguyên bytes. Hook bỏ qua đúng literal placeholder backtick `/Users/...` trong ví dụ; host path thật/secret vẫn bị chặn và được test. Không đổi gate/scorer/cohort/kết quả. [Authority](REQUEST_v32_LANES.md), [receipt](../../outputs/v32/provenance/c1_resume.json).

## 2026-11-20T01:57:12Z — khóa IAM dùng chung; không đổi dispatcher

ACK C3-004: mọi lane dùng cùng inode lock do C1 tạo trong `outputs/account-onboarding/20261119/access/` của worktree C1. Tên lock là20 ký tự đầu SHA256 UTF-8 `kind:ref`, cộng `.lock`; kind là `dataset` hoặc `kernel`. Lane mở read-only, lấy `fcntl.flock(LOCK_EX)`, không unlink/replace; resource chưa có lock thì gửi CHANGE_REQUEST để C1 tạo. Receipt/intent vẫn nằm trong prefix của lane. Lock dataset metric wheels hiện có là `c4afaf1e482a6086f939.lock`. C2 cũng nhận INFO C1-005. Giữ add-only/private và readback owner/version/source hash cùng mọi role/member cũ; không thay account leases hoặc IAM trong quyết định này.

Hai bundle core đã COMPLETE theo exact-ref API; sole dispatcher25688/caffeinate25690 giữ nguyên. Automation cùng ID ACTIVE15phút/promptv32. Không dùng nội dung hold lịch sử trong handoff làm chỉ thị mới; REQUEST_v32 là authority hiện hành, bốn STOP vắng. Đĩa57,9GB: chỉ file nhỏ mới. [Receipt resume](../../outputs/v32/provenance/resume_20261120T015708Z.json).

## 2026-11-20T01:58:02Z — H6 chỉ kiểm identity metadata

Inventory798 nguồn/5586 item được kiểm hash và identity mapping, chưa đủ official1000/7000 hoặc exact-config reuse. Không dùng score fields để chọn dữ liệu, method hay baseline. Giữ DRAFT/F8 trống và không tạo official job; [audit](H6_METADATA_AUDIT.md).
