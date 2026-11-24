# CFW và sửa decoder ảnh

Kết luận: dùng residual có điều khiển w; không đồng nhất mọi CFW với một kiến trúc.

Nguồn: [StableSR §3.2](https://arxiv.org/html/2305.07015v2#S3.SS2), [code StableSR](https://github.com/IceClear/StableSR/blob/master/ldm/modules/diffusionmodules/model.py), [CodeFormer](https://github.com/sczhou/CodeFormer/blob/b33cc7d639d6545bfcccc7e0bc6ae51f24e79c2b/basicsr/archs/codeformer_arch.py), [TVT 2025](https://arxiv.org/html/2507.20291).

StableSR Fuse_sft_block_RRDB ghép encoder/decoder feature, qua ResBlock–RRDB–ResBlock rồi cộng w lần residual. CodeFormer Fuse_sft_block tạo scale/shift và cộng w*(decoder*scale+shift). Đây là hai công thức khác nhau. AutoencoderKLResi đóng băng backbone, mở fusion/discriminator; config dùng LPIPSWithDiscriminator, w=1 khi train. Dữ liệu gồm latent do diffusion đã tạo cùng cặp LQ/GT, nên train chỉ trên E(C) không chứng minh transfer sang latent sinh.

TVT thay độ nén VAE và huấn luyện decoder rồi encoder để giữ cấu trúc nhỏ; đây là tiền lệ sửa codec ảnh, không phải bằng chứng cho IAD audio.

Áp dụng: bottleneck Conv1d rộng 32, không RRDB lớn, zero-init lớp output để giữ decoder gốc tại bước 0. Zero-init là quyết định của C2, không gán cho code StableSR. Quét w sau train. Hai oracle arm chỉ kiểm headroom; E3 mới kiểm restoration. Chưa thêm cổng/vocal trước G1.
