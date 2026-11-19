# D10 — kiểm độc lập, correction duy nhất1/1

Nhập nguyên bytes SHA256 `337ae4302efa0c041ff8398c62787920e84f1ac9a2e555677a7dbfd2de7d0bc9`. Mẫu8/2/4 bằng random.Random(file SHA256).sample(range(1,9),3), độc lập SELF_CHECK của A. [Bản gốc](imports/D10_LONGFORM_CHUNK_PRIOR_WORK.md).

| Claim | Nguồn đã mở ngày19/11 | Kết quả kiểm |
|---|---|---|
| 8 FreeAudio | [v1 §3.2, §4.2 và AppendixB](https://arxiv.org/html/2507.08557v1) | Timing planning và latent segment overlap có thật. Long-form evaluation dùng subwindows chồng lấp, CLAP fusion đầu/giữa/cuối; có subjective temporal coherence. Không gọi tất cả metric full-track hoặc cửa sổ2.56–5.12s. Không thấy scalar riêng cho đoạn đuôi trong các phần này; đó là giới hạn tìm kiếm, không chứng minh literature absence. |
| 2 SaFa | [v1 §2.1–2.3/§3.2/Table2 và AppendixB](https://arxiv.org/html/2502.05130v1) | Latent averaging gây mất chi tiết overlap và paper nêu monotonous tails; swap có thật. Evaluation chia cửa sổ10s rồi bình quân FD/FAD/KL, có Intra-LPIPS/Intra-CLAP cho cross-view coherence. Phần A ghi chỉ full-sequence và section4/5 không đúng bản v1. Không đồng nhất acoustic decay tails với final redundant input chunk SC203. |
| 4 stable-audio-tools | [exact autoencoders.py@3241adba](https://github.com/Stability-AI/stable-audio-tools/blob/3241adba4fc2a85cf5b29d9eb68d42f40a28e820/stable_audio_tools/models/autoencoders.py), decode_audio | Anchor cửa sổ cuối vào cuối latent, crop half-overlap được xác nhận trong helper. Không suy mọi pipeline của repo không padding; line-number cần lấy từ raw exact source. Comment empirical diff không chứng minh không có benchmark ở nơi khác. |

Loại kết luận “zero published works” và “unexplored evaluation dimension”: khảo sát này không exhaust literature; các prior work đã đo coherence/overlap theo cách khác. K1+ effect không tự chứng minh novelty. Chỉ giữ khác biệt cụ thể: stopping policy và paired final-tail evidence ở implementation ghim, credit clock PR5 tách riêng. Một correction yêu cầu sửa scope/citations, không giao thêm compute hoặc vòng sửa2.
