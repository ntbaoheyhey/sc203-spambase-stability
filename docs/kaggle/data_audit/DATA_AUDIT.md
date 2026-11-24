# Kiểm kê metadata SonicMasterDataset

Sinh bằng `scripts/kaggle/audit_profiles.py`; không đọc audio hoặc điểm mô hình.

Dataset: `amaai-lab/SonicMasterDataset` · revision `04cc0dd51ff748b41373308d9ee152796c840233`.

Toàn bộ: 175,000 hàng / 25,000 nguồn; 0 nguồn trùng split chính thức.
Đủ điều kiện subset: 54,981 hàng / 24,110 nguồn. Một nguồn có thể có nhiều variant đủ điều kiện; manifest chỉ chọn một.

| Profile | Split | Số bài | EQ | Dynamics | Phút audio mỗi bản |
|---|---|---:|---:|---:|---:|
| starter | train | 64 | 32 | 32 | 32 |
| starter | validation | 16 | 8 | 8 | 8 |
| starter | test | 32 | 16 | 16 | 16 |
| research | train | 128 | 64 | 64 | 64 |
| research | validation | 128 | 64 | 64 | 64 |
| research | test | 128 | 64 | 64 | 64 |

## starter

| Attribute | Train | Validation | Test |
|---|---:|---:|---:|
| airy | 3 | 0 | 1 |
| boom | 2 | 0 | 1 |
| bright | 1 | 0 | 1 |
| clarity | 4 | 2 | 0 |
| comp | 22 | 7 | 11 |
| dark | 4 | 1 | 1 |
| mic | 4 | 0 | 4 |
| mud | 4 | 0 | 0 |
| punch | 10 | 1 | 5 |
| vocal | 3 | 0 | 2 |
| warm | 4 | 3 | 4 |
| xband | 3 | 2 | 2 |

Attribute có trong test nhưng vắng ở validation: `['airy', 'boom', 'bright', 'mic', 'vocal']`.
Attribute validation có dưới 3 bài: `{'clarity': 2, 'dark': 1, 'punch': 1, 'xband': 2}`. Không đủ để kết luận chắc chắn theo từng attribute.
Phân bố genre và SHA256 manifest: xem `audit.json`.

## research

| Attribute | Train | Validation | Test |
|---|---:|---:|---:|
| airy | 3 | 4 | 4 |
| boom | 9 | 3 | 6 |
| bright | 5 | 5 | 6 |
| clarity | 7 | 5 | 3 |
| comp | 44 | 49 | 48 |
| dark | 7 | 4 | 2 |
| mic | 7 | 7 | 7 |
| mud | 6 | 7 | 6 |
| punch | 20 | 15 | 16 |
| vocal | 4 | 6 | 7 |
| warm | 4 | 10 | 10 |
| xband | 12 | 13 | 13 |

Attribute có trong test nhưng vắng ở validation: `[]`.
Attribute validation có dưới 3 bài: `{}`. Không đủ để kết luận chắc chắn theo từng attribute.
Phân bố genre và SHA256 manifest: xem `audit.json`.

## Giới hạn

Hai profile trùng nguồn theo split: `{'train': 64, 'validation': 16, 'test': 32}`. Không coi profile research là test mới nếu đã xem test starter.
Official source IDs bảo đảm disjoint theo metadata, không chứng minh không trùng nhạc qua phiên bản/artist hoặc không nằm trong pretraining của VAE. Chưa làm audio fingerprint toàn tập.
Kiểm kê test ở đây chỉ đọc metadata để kiểm thiết kế. Chưa mở audio test hoặc xem score. Không thay manifest để có điểm tốt hơn.
