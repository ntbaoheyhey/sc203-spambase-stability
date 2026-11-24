# Registry: bất biến và supersede

Từ v13, file đã được registry ghim hash không sửa tại chỗ nếu không có dòng supersede append trong cùng commit. Ưu tiên file mới có hậu tố phiên bản. Không sửa/xóa dòng cũ; mỗi dòng chỉ có một successor, lịch sử kiểm bằng blob commit đầy đủ và hash, successor kiểm file hiện tại. Thay đổi khoa học vẫn phải theo prereg, không dùng supersede để sửa số.

Pre-commit: `git -c core.hooksPath=.githooks commit ...`; hook chạy `tools/precommit_integrity.py`, quét toàn bộ staged text tìm đường dẫn tuyệt đối/secret và kiểm file được ghim. Không đặt hook toàn máy. Các file local-only lớn vẫn được kiểm bởi `tools/registry_check.py` trước checkpoint.

S8 lịch sử giữ FAIL; amendment v13 ở `outputs/v13_20261107T155058Z/registry-supersede-amendment.json`, giữ claims blob tại commit1192370 và kiểm claims hiện tại. Receipt test/checker nằm cùng thư mục.
