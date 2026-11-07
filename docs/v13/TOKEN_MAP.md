# Token map — kiểm local, không ghi secret

Receipt: `outputs/v13_20261107T155058Z/token-json-map-local.json` và `credential-discovery-local.json`.

| Thư mục/nguồn | Username/nhãn | Phạm vi |
|---|---|---|
| `<HOME>/.kaggle/` | Không có kaggle.json tại lượt kiểm | Không dùng token mặc định |
| `<HOME>/.config/sc203/`, profile kaggle-token | aajayagh (nhãn local, chưa xác minh lại remote v13) | SC203 |
| `<HOME>/.config/sc203/`, profile kaggle-token-secondary-20261106 | lquangnhtt (nhãn local, chưa xác minh lại remote v13) | SC203 |

Quét 171508 thư mục, bỏ Library/.Trash/node_modules/.git, không tìm thấy kaggle.json; 2 PermissionError nên không khẳng định toàn home không có token khác. KAGGLE_CONFIG_DIR/KAGGLE_USERNAME chưa đặt ở lượt kiểm. Không đọc secret của 6 tài khoản dự án khác, không gọi API/quota của chúng.

Mã SC203 dùng bearer token trong profile riêng, không phải kaggle.json. Mọi lệnh mới đặt KAGGLE_CONFIG_DIR tường minh về thư mục profile trên, chọn đúng bearer theo tên tài khoản rồi xác minh username từ IntrospectToken; không sửa/di chuyển/tạo lại credential. Chỉ xuất username và metadata an toàn. Kết quả đọc config tương đương `kaggle config view` được lọc qua buffer, không in toàn cấu hình vì có thể chứa secret.

**Giả thuyết token mặc định gây 403 chưa xác minh.** Không có kaggle.json mặc định, và helper cũ đã chọn bearer theo profile; nhãn profile không tự chứng minh quyền dataset. Cần receipt remote 3a.
