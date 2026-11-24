# D10-C1 — đóng correction1/1, không tuyên bố absence toàn literature

Nhập SHA256 `0e2252abd2905f5f1ebbcbdf3bf378b92739c689ed1acf10123232b02a17723f`; giữ mẫu8/2/4. [Bản A](imports/D10_LONGFORM_CHUNK_PRIOR_WORK_CORRECTED.md). Kiểm19/11/2026.

| Claim | Nguồn gốc đã mở | Kết luận cuối |
|---|---|---|
| 8 FreeAudio | [v1 §3.5/§4.2](https://arxiv.org/html/2507.08557v1) | Nhận latent trim/concat và long-form subwindow metrics. CLAP dùng **feature fusion** ba crop10s đầu/giữa/cuối, không bình quân ba score như một số câu A. Intra-LPIPS/Intra-CLAP thuộc ablation RG26s; giữ phạm vi đó và subjective coherence. Không nhận section3.2 cho long-form helper. |
| 2 SaFa | [v1 §2.2–2.3/§3.2](https://arxiv.org/html/2502.05130v1) | Đã sửa đúng cửa sổ10s, FD/FAD/KL bình quân và cross-view Intra metrics. Paper nói detail loss/monotonous tails ở overlap; không đồng nhất với final redundant chunk hoặc coi diễn giải reverb cụ thể của A là cơ chế đã chứng minh. |
| 4 Stable Audio | [decode_audio@3241adba](https://github.com/Stability-AI/stable-audio-tools/blob/3241adba4fc2a85cf5b29d9eb68d42f40a28e820/stable_audio_tools/models/autoencoders.py#L1032) | Nhận anchor cuối và midpoint crop trong helper, không toàn repo. Không lấy comment diff làm bằng chứng không có benchmark nơi khác. |

Không nhận câu tổng hợp “SonicMaster chunks beyond signal end”: start của chunk dư vẫn ở **trong** input, nhưng support đã được chunk trước phủ. Giữ đóng góp được kiểm: stopping policy và paired tail evidence ở implementation ghim; credit PR5 clock riêng. Các hàng chưa kiểm không tự thành fact. Correction1/1 kết thúc, khôngC2.
