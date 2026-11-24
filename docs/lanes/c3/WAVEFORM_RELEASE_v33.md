# Bàn giao C/X v33

Hai gói private v1 đã hoàn tất đúng membership và hash metadata trên Kaggle; C2/C4 có thể bắt đầu consumer và E2 theo ngân sách đã khóa.

| Gói | Nguồn | Cặp C/X | FLAC | SHA256 result.json |
|---|---:|---:|---:|---|
| vanthinhh/sc203-c3-v33-stage64-r1 | 64 | 64 | 128 | 4826f1529c1fc4565b68046d8632eb856c0d8eb6cc3ff66592a06b56f4e13808 |
| vanthinhh/sc203-c3-v33-stage-fit-r3 | 150 | 1050 | 2100 | 357fb5498711043fb691ebacc14d11de8f3224d8b3d5668a5bfea3003757d6ff |

TRAIN64 là 64 nguồn khác nhau đầu tiên của thứ tự POOL_TRAIN đã khóa, mỗi nguồn lấy biến thể đầu tiên có trong manifest; không chọn theo outcome. DEV_FIT giữ cả 7 biến thể của 150 nguồn. Result ở `c3-v33-waveforms/result.json`, records tại `c3-v33-waveforms/items/<row_id>/record.json`; consumer tìm mount theo hash, không suy tên thư mục Kaggle.

Mỗi file giữ FLAC, decoded float32 PCM SHA256, stereo44.1k, full1323000 frames, scoring support[0,1320960). Split lock6ad25f1cb7d886edb7010421208c6a81cb4cdd92bb7aa6b7bfc6f63e1308f571; dataset revision04cc0dd51ff748b41373308d9ee152796c840233. Không có model hoặc metric call trong hai gói staging.

hngnguynqucc, sirvesta128, khanhvyk và hoangan269 đều đọc lại đúng hash result manifest và liệt kê đủ audio; owner/private/version/source giữ nguyên qua canonical lock. Đây là metadata readback, chưa phải bằng chứng consumer đã kiểm PCM/audio. Audio không tải về Mac. Receipts: outputs/lanes/c3/provenance/c3-v33-stage{64-r1,fit-r3}_{verified,private_result_readback}.json.
