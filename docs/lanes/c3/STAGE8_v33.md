# Tám nguồn TRAIN cho oracle C2

Đã staging đủ tám nguồn đầu tiên khác nhau trong POOL_TRAIN_5000: 16 file C/X FLAC, 43.340.762 bytes, giữ trên Kaggle private. Chín file metadata tải về đã khớp hash. Chưa có model hay metric call; đây là dữ liệu cho smoke, không phải kết quả IAD.

Kernel: `vanthinhh/sc203-c3-v33-stage8-r1`, version 1. Result SHA256: `4438040c67648879d070c368beb965a90dd7a906b9858d2ce01fc72652f0f909`. Receipt: `outputs/lanes/c3/provenance/stage8_verified_v33.json`.

Mount có `c3-v33-waveforms/result.json` và `c3-v33-waveforms/items/<row_id>/record.json`, `C.flac`, `X.flac`. Mỗi record lưu source_id, row_id, prompt, types/groups, file bytes/hash và decoded float32 hash. Stereo 44.1 kHz, 1.323.000 mẫu; support chung `[0,1320960)`. Consumer kiểm hash trước decode và không coi chunk là nguồn mới. Viewer private và metadata readback đã qua trên hngnguynqucc, sirvesta128 (C2) và khanhvyk (C4): đủ chín hash metadata và 16 audio filenames. Consumer vẫn kiểm audio bytes/hash trên Kaggle trước dùng; C3 không tải audio về Mac.
