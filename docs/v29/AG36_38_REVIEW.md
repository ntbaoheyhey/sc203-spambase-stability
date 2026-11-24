# Kiểm AGR36–38 và AGR33 giao muộn

Kiểm độc lập ngày 18/11/2026. Bản nhập giữ nguyên bytes tại `docs/v26/ag_import/20261118_v29/`; SHA và mẫu ngẫu nhiên ở `outputs/v29/provenance/ag36_38_import.json`. Không nhận SELF_CHECK làm bằng chứng. Mỗi file mới dùng đúng một yêu cầu sửa; không đổi separator, checkpoint hoặc screen v29 từ các draft này.

## AGR36 — mẫu 1, 3, 5

1. PARTIAL/FAIL citation: [bản accepted của tác giả, §2.2 và abstract](https://qmro.qmul.ac.uk/xmlui/bitstream/handle/123456789/112457/Pauwels%20Beyond%20Architecture%3A%20The%202025%20Accepted.pdf?sequence=2) xác nhận paper Khera/Pauwels/Archer-Boyd/Sandler về overlap. Dải thí nghiệm là 0–99,22%, không 0–75%; paper thảo luận đánh đổi chi phí. Link MDPI trong draft không mở được và không phải citation canonical đã xác minh. [Danh mục QMUL](https://www.seresearch.qmul.ac.uk/cfcs/publications/2025/) ghi WASPAA 2025, DOI 10.1109/WASPAA66052.2025.11230966. Không dùng số SDR trong draft khi thiếu bảng/section đúng.
2. FAIL: [Demucs apply.py](https://github.com/facebookresearch/demucs/blob/main/demucs/apply.py#L145), blob `1540f3d44fc8bbca1ce377cc80af3cd9212278be`, mặc định `overlap=0.25`, không 0.75. Không gọi HTDemucs chỉ là U-Net.
3. FAIL: [arXiv2306.05284v3](https://arxiv.org/abs/2306.05284v3) là *Simple and Controllable Music Generation* (MusicGen), không *A Study on the Generalization of Audio Separators*. Abstract không hỗ trợ claim thí nghiệm SkipChunk/stitch phase coherence. Loại claim này.

## AGR37 — mẫu hàng 1, 2, 5

1. BS-RoFormer UNVERIFIED. Link profile HF không pin weights/config. [Danh mục MSST](https://github.com/ZFTurbo/Music-Source-Separation-Training/blob/main/docs/pretrained_models.md), blob `a83dfcddebe911a4ab794ae6193986e8c7a8766e`, liệt kê nhiều checkpoint riêng; licence code không tự là licence weights. Không có nguồn đo T4 hoặc OOM cho cấu hình cụ thể trong draft.
2. Mel-RoFormer PARTIAL. [Card Kimberley, revision ac9b061](https://huggingface.co/KimberleyJSN/melbandroformer/blob/ac9b061/README.md) ghi MIT, nhưng chỉ áp dụng checkpoint đó; tên họ và link profile không xác định đúng weights. Config Kimberley đã pin trong source_index v29 dùng chunk352800/num_overlap2, khác dải chung “4–8x”. Không nhận cost/bleed khi thiếu measured setup hay issue cụ thể.
3. MDX23C UNVERIFIED. [Config MUSDB18](https://github.com/ZFTurbo/Music-Source-Separation-Training/blob/main/configs/config_musdb18_mdx23c.yaml), blob `73631f7293c8db94c55c7e1db9fdfc79c712d6e0`, có sample_rate44100, chunk261120, num_overlap4; không tự áp dụng cho checkpoint vocals10.17 trong cùng catalogue. Licence weights và cost “Smooth/Good balance” chưa có chứng cứ.

Ngoài mẫu: SCNet Apache2.0 mâu thuẫn nguồn đã kiểm tại LEARNING_v29; không dùng dòng đó. FP16/giảm overlap để cứu score trái setting v29 đã khóa, không thực thi khuyến nghị này.

## AGR38 — mẫu 2, 3, 7

1. Claim2 PARTIAL: [Wisdom và cộng sự, v1, §3.2](https://arxiv.org/html/1811.08521v1) định nghĩa mixture consistency. Kết luận resum không bound true-stem error phù hợp đại số: (v+e)+(a−e)=C. Phần giải thích “phase cancellation không phản ánh trong latent space” không có nguồn và không cần cho lập luận; loại.
2. Claim3: chỉ giữ như giới hạn logic, không là measurement hoặc paper finding từ A. Hai estimators có cùng bias không được loại trừ bởi agreement; draft không đưa source, tác giả, version hoặc section. Không có empirical claim được nhập vào paper.
3. Claim7 UNVERIFIED: không có citation cho “thiếu true stems gây map sai nguồn vào token latents”. [Stable Audio Open v2, §2.1](https://arxiv.org/html/2407.14358v2) mô tả VAE waveform với bottleneck liên tục; không hỗ trợ gán mọi Oobleck failure cho discrete tokens. Không dùng bảng phân loại quantization/attention/autoregression như chẩn đoán SonicMaster.

## AGR33 giao muộn — đóng, không thêm vòng sửa

SHA nhập `f3ef9f7da7ea30b0a0f04021c0f4d7cad0e310310b086289f9cc8721c724076a`. File có ba claims nên kiểm cả ba. Claim1/2 khớp bytes của snapshots ngày 17/11: K1+24/64, K2 p0/p1 RUNNING và mỗi nửa4/8 chỉ sau completion. Đây là lịch sử, không trạng thái ngày18/11. Claim3 không pin được revision của R2/PAPER_DECISION: hai SHA tự khai không khớp bản hiện hành đã mở; bỏ provenance claim, không dùng nó xác nhận kết luận. Vòng sửa1/1 đã hết. AGR34/35 tiếp tục closed.
