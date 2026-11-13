# Kiểm kê dung lượng SC203

## Phiên 2026-11-13T02:15:53.148746+00:00

Đã kiểm: `df -h /` báo khoảng 95 GiB trống; phép đo bytes: 100,718,477,312 bytes (100.718 GB). Ngưỡng cứng: 50 GB.

`du` cộng block của từng đường dẫn; APFS clone có thể chia sẻ block. Không coi tổng này là lượng dung lượng có thể thu hồi. Không suy từ đuôi `.partial` rằng file chưa hoàn chỉnh.

| Đường dẫn | Bytes theo du | Phân loại | Quyết định |
|---|---:|---|---|
| `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel` | 337,145,815,040 | KEEP | Tổng lồng nhau; giữ code, docs, thay đổi cũ và bằng chứng chưa sao lưu. |
| `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/.git` | 4,096 | KEEP | Git và con trỏ worktree. |
| `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs` | 332,465,635,328 | BACKUP-THEN-DELETE | Chỉ xoá từng file khi đối chiếu bản sao từ xa, size và SHA256; hiện chưa xoá. |
| `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/.qa` | 4,586,180,608 | BACKUP-THEN-DELETE | Chỉ xoá từng file khi đối chiếu bản sao từ xa, size và SHA256; hiện chưa xoá. |
| `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/tmp` | 6,303,744 | BACKUP-THEN-DELETE | Chỉ xoá từng file khi đối chiếu bản sao từ xa, size và SHA256; hiện chưa xoá. |
| `/Users/bao/Documents/ChatGPT/sc203/.git` | 2,490,785,792 | KEEP | Git và con trỏ worktree. |
| `/Users/bao/sc203-spambase-stability` | 1,260,814,336 | BACKUP-THEN-DELETE | Chỉ xoá từng file khi đối chiếu bản sao từ xa, size và SHA256; hiện chưa xoá. |
| `/Users/bao/Downloads/run1400_handoff_light` | 26,816,512 | BACKUP-THEN-DELETE | Chỉ xoá từng file khi đối chiếu bản sao từ xa, size và SHA256; hiện chưa xoá. |
| `/Users/bao/Downloads/run1400_handoff_light.zip` | 14,589,952 | BACKUP-THEN-DELETE | Chỉ xoá từng file khi đối chiếu bản sao từ xa, size và SHA256; hiện chưa xoá. |

Tệp chưa theo dõi (không gồm ignored): 97,480 tệp / 1,552,855,713 bytes — KEEP cho tới khi phân loại và có bản sao.
Tệp ignored: 437,969 tệp / 324,120,504,771 bytes; đây không đồng nghĩa toàn bộ là download.

| Nhánh outputs | Bytes theo du | Phân loại |
|---|---:|---|
| `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/v14_20261107T161546Z` | 314,388,480 | KEEP metadata/kết quả nhỏ; BACKUP-THEN-DELETE audio/weights/download |
| `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/v7b_20261107T042646Z` | 16,351,232 | KEEP metadata/kết quả nhỏ; BACKUP-THEN-DELETE audio/weights/download |
| `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/v16_20261108T162135Z` | 237,731,647,488 | KEEP metadata/kết quả nhỏ; BACKUP-THEN-DELETE audio/weights/download |
| `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/v5_panel_20261106T025157Z` | 61,579,235,328 | KEEP metadata/kết quả nhỏ; BACKUP-THEN-DELETE audio/weights/download |
| `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/v13_20261107T155058Z` | 311,296 | KEEP metadata/kết quả nhỏ; BACKUP-THEN-DELETE audio/weights/download |
| `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/v8_20261107T051659Z` | 12,408,619,008 | KEEP metadata/kết quả nhỏ; BACKUP-THEN-DELETE audio/weights/download |
| `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/v11_20261107T134644Z` | 514,420,736 | KEEP metadata/kết quả nhỏ; BACKUP-THEN-DELETE audio/weights/download |
| `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/v12_20261107T142957Z` | 3,293,208,576 | KEEP metadata/kết quả nhỏ; BACKUP-THEN-DELETE audio/weights/download |
| `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/v15_20261107T234821Z` | 16,607,440,896 | KEEP metadata/kết quả nhỏ; BACKUP-THEN-DELETE audio/weights/download |

NEVER: mọi dự án ngoài SC203, token, `~/.kaggle`, `~/.config/sc203`, cache pip/HF dùng chung và conda. Không đo/xoá các vùng này. Không tìm thấy cache `amaai-lab/*` dưới đường dẫn HF cache mặc định; không suy rằng mọi cache khác đều không có.

### Bản sao đã khảo sát

- Drive `SC203-mac-offload-2026-11-08`: https://drive.google.com/drive/folders/1Nqjq2-5YkiDYIRq8NPK5aZeDD5xEWatf . Chứa các gói cũ và hồ sơ khôi phục; chưa có bằng chứng bao phủ output B1 hiện tại.
- Drive `SC203-cold-backup-2026-11-09`: https://drive.google.com/drive/folders/1AUjUe6ygtZLYyl1Z1Wsj3GkQLbxwCLB- . Chỉ thấy README dọn cũ; không coi README là bản sao dữ liệu.
- Báo cáo dọn ngày 12/11 xác nhận đã giữ dữ liệu nghiên cứu và thay bản trùng bằng APFS clone; không coi clone cùng ổ đĩa là backup từ xa.
- Kaggle `lquangnhtt/sc203-frozen-assets-20261106`: đã đọc trực tiếp tên và size 15 file; còn cần xác minh hash nội dung từ xa trước khi xoá bản local.

### Quyết định phiên này

0 tệp bị xoá ở bước kiểm kê đầu. Không dùng sparse-checkout vì phần lớn dữ liệu lớn là ignored/untracked, không đủ điều kiện.
B1 local-only (~188 GB cho fixed và selected) phải giữ vì chưa xác minh backup; không đồng nhất chúng với download.
Dung lượng download kế thừa chưa chứng minh <60 GB; khoá download audio/model mới, tiếp tục đối chiếu các gói Kaggle đã tải. Chỉ đọc metadata nhỏ để hoàn tất kiểm tra.
Nhật ký xoá sẽ ghi path, bytes, bản sao, SHA256 và UTC sau mỗi thao tác đã xác minh.
