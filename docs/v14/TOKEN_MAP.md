# TOKEN_MAP v14

Đối chiếu local: `outputs/v14_20261107T161546Z/token-map.json`. Chỉ chiếu trường username; không xuất, sao chép, sửa hoặc di chuyển key/token. Mọi lệnh Kaggle mới đặt KAGGLE_CONFIG_DIR tường minh.

| Nguồn | Username | Nhãn |
|---|---|---|
| `<HOME>/.config/sc203/kaggle-token` | aajayagh (nhãn profile) | SC203 |
| `<HOME>/.config/sc203/kaggle-token-secondary-20261106` | lquangnhtt (nhãn profile) | SC203 |

## Verified — Đã xác minh
- Token legacy mặc định: không có kaggle.json; không gán chủ sở hữu giả.
- Lượt quét có 2 lỗi quyền/đọc; không khẳng định các vị trí không đọc được trống. Không gọi API tài khoản OTHER.
- Receipt v12 xác minh username aajayagh qua IntrospectToken trước metadata 403 lúc 14:40:05Z. Helper tại commit v12 dùng bearer profile SC203, không dựa token mặc định.
- mtime credential/profile đều trước lỗi v12; chưa có bằng chứng credential đã thay đổi. Không được dùng C.1 để gọi lại ref cũ bằng cùng token.

## Assumed — Chưa xác minh
- Nhãn local lquangnhtt cần xác minh remote trước API phụ thuộc.
- Nguyên nhân 403 cụ thể chưa xác minh. Giả thuyết token mặc định khác chủ KHÔNG được bằng chứng hiện có ủng hộ.
- Nhánh NEW_PRIVATE_REF chỉ xem xét với receipt owner-token 403 cho đúng shard; giữ nguyên ref/intent cũ.
