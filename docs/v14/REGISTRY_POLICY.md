# Tính bất biến và phân đoạn v14

S8 đã được sửa ở commit v13 `041d0e2`: dòng `v13_claims_supersede_1` supersedes `v12_paper` (dòng257), ghim bản cũ ở commit1192370 và hash bản hiện tại. Không nối một successor thứ hai gây fork. Checker kiểm chuỗi lịch sử và artifact hiện hành; kiểm thử v14 bổ sung chống việc supersede một artifact làm mất bảo vệ các artifact khác trong cùng run.

Ba dòng registry chưa commit kế thừa được giữ byte-for-byte trong local `registry/runs.jsonl`; một dòng có đường dẫn tuyệt đối. Vì D.7 cấm sửa dòng và D.10 cấm push đường dẫn, v14 không stage ba dòng này. Đây là giới hạn đóng gói kế thừa, không được báo checker toàn local sạch. `registry/v14-runs.jsonl` là phân đoạn append-only mới, liên kết baseline commit/hash và snapshot local trong `registry-segment-link.json`. Không xóa hay che lỗi cũ.

Pre-commit `git -c core.hooksPath=.githooks commit` kiểm cả hai registry và nội dung index. Chỉ dùng staged bytes; việc sửa worktree sau staging không làm lọt log. File đã ghim không sửa, trừ supersedes cùng commit với historical blob kiểm được. Raw log mới lưu local và chỉ đẩy derivative `.redacted.log`. Manifest ghi hash original và derivative, chỉ rõ original nào đã có ở remote eb63c7c; không viết lại lịch sử.

Verified/Assumed: có mã và receipt kiểm thử; mọi kết luận checker cần trỏ đúng snapshot. Việc dùng segment mới là giải pháp bảo toàn cả hai luật, không phải sửa dữ liệu thí nghiệm hoặc bỏ qua mismatch.
