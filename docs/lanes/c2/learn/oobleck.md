# Oobleck và SonicMaster

Kết luận: adapter phải bám lớp Diffusers đang chạy, không thay backend bằng stable-audio-tools.

Nguồn đã đọc: [Oobleck gốc](https://github.com/Stability-AI/stable-audio-tools/blob/3241adba4fc2a85cf5b29d9eb68d42f40a28e820/stable_audio_tools/models/autoencoders.py), [Diffusers 0.35.1](https://github.com/huggingface/diffusers/blob/v0.35.1/src/diffusers/models/autoencoders/autoencoder_oobleck.py), [SonicMaster](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/infer_single.py), [tài liệu Oobleck](https://huggingface.co/docs/diffusers/api/models/autoencoder_oobleck).

Encoder dùng convolution có weight norm, ba residual unit với dilation 1/3/9 và Snake tại mỗi block. Stride [2,4,4,8,8] cho hop 2048; posterior có mean và softplus(scale)+1e-4. SonicMaster lấy mode, không lấy sample; latent được chuyển B,T,C sang B,C,T trước decode. Không thêm hệ số latent của Stable Diffusion ảnh.

Decoder đảo các stride thành [8,8,4,4,2]. Với cấu hình kênh 128 và multiples [1,2,4,8,16], các đầu ra block có 1024/512/256/128/128 kênh. Đặc trưng X đối ứng lấy sau encoder block 3/2/1/0 và conv1. Không nội suy để che lệch chiều. Final convolution không tanh; wrapper SonicMaster clamp sau decode, cần báo riêng raw/clamped.

Áp dụng: zero-init residual sau mỗi block, encoder/decoder đóng băng. Config và weights phải khớp hash trong base_assets_binding.json trước chạy; tải config trực tiếp từ HF bị 401, nên xác minh bytes qua mount private trên Kaggle. Bản nguồn và hash ở outputs/lanes/c2/literature/v33/sources.json.
