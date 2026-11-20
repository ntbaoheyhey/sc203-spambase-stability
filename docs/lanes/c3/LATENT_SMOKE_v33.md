# Latent8 v33 — kiểm tra runtime

Latent8-r2 đã hoàn thành 8/8 mục POOL_TRAIN trên Kaggle và metadata đã kiểm độc lập; đây chưa phải kết quả phương pháp hoặc chứng nhận metric.

Kernel private `vanthinhh/sc203-c3-v33-latent8-r2`, version 1; submission commit `f9598a46a22f1d0af9d320607124a3d061bacec0`. Result SHA256 `5d50bc223bfce5df7724ec406fe005be86fc8063d3cd101cd2cd72dc0418d7ff`. Tám record khớp source/row/prompt, split lock, pipeline source hash và hash của output metadata. Audio/tensor vẫn trên Kaggle.

Mọi record ghi z_hat/z_x float32, shape `[2,64,645]`, starts `[0,880640]`, valid samples `[1320960,442360]`, output dài 1.323.000 frame, scoring support `[0,1320960)`. S xuất PCM16; S_FLOAT và Cv_FLOAT là FLOAT, Cv_FLOAT = D(E(X)). Trên đúng một mục `1407898_deg3`, S reload khớp PCM chính xác với CLI tác giả: max absolute delta 0. Đây là kiểm một mục, không suy bảo đảm cho toàn bộ tập.

Runtime: Python 3.13.16, PyTorch 2.11.0+cu130, CUDA 13.0, Tesla T4, FP32/no autocast, TF32 matmul/cudnn True/True. Worker wall time 343.874 s; quy đổi hai GPU được cấp 0.191041 GPU-h, không phải tổng thời gian session gồm startup. Job chỉ dùng CUDA device 0. Account quota delta không quy trách nhiệm riêng cho job.

Còn mở: consumer kiểm từng file/tensor trên Kaggle, numerical reload/resume và private dataset delivery. Không tải tensor về Mac để kiểm. Receipt: `outputs/lanes/c3/provenance/c3-v33-latent8-r2_verified.json`.

## 2026-11-20T09:18:07.096723+00:00: DEV_FIT four-source release

Đủ28/28 biến thể của4 nguồn đầu, artifact remote920166125 byte. Result SHA256 4d46fc059129354c99dc217e85f93b367ace3e4ad6d315dff6043d456f4e4d9c; receipt outputs/lanes/c3/provenance/c3-v33-latent-fit4-r1_verified.json. Tensors FP32 [2,64,645], geometry/recipe/source bindings đã kiểm bằng metadata. Author CLI và persistent extraction khớp PCM chính xác trên một mục1184762_deg1; không suy cho toàn bộ28 mục. Consumer kiểm tensor/audio còn phải chạy trên Kaggle.
