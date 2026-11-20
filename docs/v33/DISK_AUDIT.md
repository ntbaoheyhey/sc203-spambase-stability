# Audit đĩa SC203 v33

Đĩa đã hồi phục trên 289 GB; giới hạn 50/60 GB không còn chặn lượt này. Số đo du (KiB) lúc 2026-11-20T07:57:18.832817+00:00. Thư mục cha chứa thư mục con; không cộng các dòng.

| Thư mục từ root SC203 | GiB đã chiếm | Phân loại/quyết định |
|---|---:|---|
| `.worktrees` | 99.263 | Thư mục cha hoặc dữ liệu hỗn hợp; không xóa gộp. |
| `.worktrees/research-v5-panel` | 49.781 | Thư mục cha hoặc dữ liệu hỗn hợp; không xóa gộp. |
| `.worktrees/research-v5-panel/outputs` | 47.975 | Evidence/model; chưa chứng minh backup đầy đủ, giữ. |
| `.worktrees/sonicmaster-kaggle` | 35.069 | Worktree lịch sử; backup/process chưa xác nhận, giữ. |
| `.worktrees/sonicmaster-kaggle/.qa` | 35.014 | Worktree lịch sử; backup/process chưa xác nhận, giữ. |
| `.worktrees/lane-c2-method-b` | 11.340 | Lane khác; chỉ audit, không dọn. |
| `.worktrees/lane-c2-method-b/outputs` | 11.247 | Lane khác; chỉ audit, không dọn. |
| `checkpoints` | 4.039 | Evidence/model; chưa chứng minh backup đầy đủ, giữ. |
| `.git` | 3.921 | Git objects; giữ nguyên, không gc/prune. |
| `.git/objects` | 3.921 | Git objects; giữ nguyên, không gc/prune. |
| `cleanup` | 3.632 | Evidence/model; chưa chứng minh backup đầy đủ, giữ. |
| `cleanup/2026-11-10-archives` | 3.522 | Evidence/model; chưa chứng minh backup đầy đủ, giữ. |
| `cleanup/2026-11-10-archives/preserved-members` | 3.512 | Evidence/model; chưa chứng minh backup đầy đủ, giữ. |
| `.worktrees/lane-c3-verify` | 2.875 | Lane khác; chỉ audit, không dọn. |
| `.worktrees/lane-c3-verify/outputs` | 2.778 | Lane khác; chỉ audit, không dọn. |
| `v2` | 1.784 | Thư mục cha hoặc dữ liệu hỗn hợp; không xóa gộp. |
| `v2/repository` | 1.707 | Thư mục cha hoặc dữ liệu hỗn hợp; không xóa gộp. |
| `.worktrees/research-v5-panel/.qa` | 1.703 | Cache/venv có thể tái tạo; giữ shared v15 và nguồn chưa phân loại. |
| `v2/repository/.git` | 1.513 | Git objects; giữ nguyên, không gc/prune. |
| `.venv` | 0.733 | Venv có thể tái tạo; ngoài venv C1 đã kiểm, giữ. |

Đã dọn riêng `.qa/v14-device` của C1 (1.053.446.053 byte logic, 105 package có danh sách tái tạo) và 11 cache bytecode thuộc C1, sau khi kiểm không có process và không có direct/local package. Đĩa trống tăng quan sát từ 289.174.917.120 lên 289.714.225.152 byte; không quy toàn bộ chênh lệch cho file đã xóa vì APFS và process khác cùng hoạt động. [Receipt](../../outputs/v33/provenance/cache_cleanup.json), [danh sách package](../../outputs/v33/provenance/v14_device_rebuild_requirements.txt).

Chưa xác định artifact evidence nào chỉ còn trên Mac; giữ toàn bộ evidence chưa chứng minh bản sao khớp hash. `outputs/v16_20261108T162135Z` khoảng 40,25 GiB trong đo trước, có nhiều file untracked. Không áp sparse-checkout: remote HEAD C1 đã xác nhận nhưng sparse-checkout không giải quyết file untracked, và chưa chứng minh toàn bộ đường đọc của process. Không đụng audio, latent, checkpoint hoặc interpreter `.qa/v15-remote`.
