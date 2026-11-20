# Prefix latent TRAIN có thể dùng

C2/C4 đã được cấp viewer và đọc lại manifest của 147 mục đầu tiên trong POOL_TRAIN, gồm đúng 64 nguồn/biến thể của stage64; có thể dùng prefix này sau consumer file/tensor checks trên Kaggle.

Release: vanthinhh/sc203-c3-v33-latent-train-p000-r1, private v1. Result SHA256: 8ac81e656e6c1214caadeb7982015c75c5760e95e6abb64b8022b78f8fbeb42d. Gói được yêu cầu 200 mục, dừng ở checkpoint 3.600 giây sau 147 mục, không có item failure; còn 53 mục. Không gọi toàn shard là hoàn tất. Bản kê outputs/lanes/c3/provenance/train_p000_usable_prefix_v33.json giữ thứ tự row_id, coverage đủ 19 tên loại lỗi và 5 nhóm, cùng đối chiếu first64 với stage64.

Tensor FP32 NCT [2,64,645]; starts [0,880640]; valid_samples [1320960,442360]. DFT0 chỉ đọc z_hat; không flatten hai chunk có overlap. Recipe SM5/PR5, Euler10, guidance1, seed0, TF32true/true không đổi. C/X/S/S_FLOAT/Cv_FLOAT và tensor giữ trên Kaggle; Cv_FLOAT=D(E(X)), không phải clean codec oracle.

hngnguynqucc, sirvesta128, khanhvyk và hoangan269 đều đọc đúng result hash, thấy 147 NPZ và 736 audio filenames (gồm author CLI control). Đây là metadata/inventory readback; chưa phải recipient numerical consumer. Không cần chạy lại 147 mục để bắt đầu huấn luyện.

DEV_FIT shard kế tiếp cementtttt/sc203-c3-v33-latent-fit-p001-r1 đã giữ 191/196 mục, không item failure, còn 5 mục; result SHA82684c452e0334f1ddefdd1a5e1919672e4366d20af41e6b368e67cd39a2bdaa. Chuẩn bị resume tự chứa và kiểm toàn bộ file trước dùng lại.

Theo C2-057, C3 đã phát hành hai manifest COMPLETE cho phạm vi prefix cố định tại `outputs/lanes/c3/releases/train_prefix64_v33.json` (SHA256 `c8f7f99c436128cfb77eb7818a4dc3693151c13a5c7accecb207f3a0e9e39a36`) và `train_prefix147_v33.json` (SHA256 `0e123ce98eeedba12e6912a680951023c8d4e368c5066d05e3a7f3ab9b93e9ee`). COMPLETE chỉ áp dụng membership 64 hoặc 147 đã đủ; parent 200 vẫn PARTIAL_CHECKPOINT. Các item, record và file hashes giữ nguyên. Trường provenance giữ nguyên parent result SHA, số hoàn tất, thời gian và artifact bytes; không gán runtime toàn shard cho prefix.

Worker của C2/C4 có thể nhúng nguyên bytes manifest prefix và trỏ data root tới thư mục `c3-v33-latents` trong output gốc. Loader vẫn phải kiểm record, tensor và PCM trên Kaggle. Không copy audio, không inference lại, không thay split hoặc config.
