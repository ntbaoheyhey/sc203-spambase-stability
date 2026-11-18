# Kiểm bản sửa AGR36–38 và bản đầu AGR39

Đã nhập nguyên bytes ngày 18/11/2026; SHA256, đường dẫn nguồn và ba claim lấy mẫu ngẫu nhiên mỗi file ở `outputs/v29/provenance/agr36_39_import.json`. Không ghi vào thư mục A. AGR36–38 đã dùng hết vòng sửa 1/1; không yêu cầu sửa tiếp. SELF_CHECK không thay bằng chứng.

| File / mẫu | Kiểm độc lập | Quyết định |
|---|---|---|
| AGR37, hàng 1 BS-RoFormer | Link vẫn là profile ZFTurbo, không checkpoint/config/revision; không có nguồn cho weights MIT hoặc T4/OOM cụ thể. | UNVERIFIED; loại dòng như bằng chứng triển khai. |
| AGR37, hàng 3 HTDemucs | [Tác giả, issue327](https://github.com/facebookresearch/demucs/issues/327#issuecomment-1134828611) phân biệt weights scientific-use với code MIT. [apply.py](https://github.com/facebookresearch/demucs/blob/main/demucs/apply.py#L145), blob1540f3d44fc8bbca1ce377cc80af3cd9212278be, mặc định overlap0.25. Bảng không pin checkpoint cho “4s / Factor2–4” hoặc nguồn đo “Smooth/Low bleed”. | FAIL licence và provenance; dùng bindings đã kiểm của v29, không bảng này. |
| AGR37, hàng 5 MDX23C | [Config MUSDB18](https://github.com/ZFTurbo/Music-Source-Separation-Training/blob/main/configs/config_musdb18_mdx23c.yaml), blob73631f7293c8db94c55c7e1db9fdfc79c712d6e0, có chunk261120, sample_rate44100. Link repo không xác định checkpoint vocals hoặc quyền weights. | UNVERIFIED các claim chung; không nhận “4–8s / Factor2”, weights MIT hay cost. |
| AGR38, claim2 | Citation “ISMIR2023 Consistency-Analysis” không có URL/tác giả/định danh. [Wisdom et al., v1 §3.2](https://arxiv.org/html/1811.08521v1) là nguồn độc lập về mixture consistency. Lập luận (v+e)+(a−e)=C là đại số, không chứng minh lời giải thích latent-space của A. | Loại citation và giải thích của A; giữ giới hạn logic đã ghi trong LEARNING_v29. |
| AGR38, claim3 | “WASPAA2024 Benchmark-Report” không truy được tới nguồn từ bản giao. Agreement không loại shared bias là giới hạn logic; từ “thường” cần phép đo mà file không cung cấp. | UNVERIFIED empirical claim; loại. |
| AGR38, claim9 | “Interspeech2024 Causality-Limit” thiếu tác giả/URL/version; không có bằng chứng cho cơ chế tokens/hidden-state trên Oobleck. | UNVERIFIED; loại. |
| AGR36, claim2 | “SDX2023 Reports/GitHub/Source-Separation” không chỉ paper/report, URL hoặc setup; không kiểm được từ “bắt buộc”. | UNVERIFIED; loại. |
| AGR36, claim3 | Đã mở lại Demucs apply.py trên, overlap0.25 đúng. Không lấy mô tả U-Net làm mô tả đầy đủ HTDemucs. | PARTIAL; giữ riêng default overlap đã kiểm. |
| AGR36, claim5 | [MusicGen v3, abstract](https://arxiv.org/abs/2306.05284v3) đúng title và single-stage token LM; bản sửa đã bỏ liên hệ thực nghiệm SkipChunk. | PASS phạm vi hẹp, không bằng chứng generality. |
| AGR39, claim1 | [AudioSR pipeline.py](https://github.com/haoheliu/versatile_audio_super_resolution/blob/d312fbab9f0e94087d9f2802d03cf184353cc805/audiosr/pipeline.py#L205), blob17056835136d42a67c040923841c5cfdd0ff240e, dùng range/zero padding và Hann halves. Bản giao ghi infer.py/sliding_window/commit ngắn không URL. | FAIL provenance; không nhận artifact claim. |
| AGR39, claim2 | [Resemble inference.py](https://github.com/resemble-ai/resemble-enhance/blob/8e978149bfe8abab3eb77d965d579a111afdb0ff/resemble_enhance/inference.py#L77), blob6e78a11fdf134bcc182e5c9ef0cf81e02c64850b, ghép waveform và ước lượng offset log-mel. Không thấy latent carry giữa chunks trong đường gọi đã đọc. | FAIL cơ chế/provenance; không nhận jitter claim. |
| AGR39, claim5 | A ghi runtime T4 UNKNOWN; không cung cấp measurement. | Chấp nhận trạng thái chưa biết, không coi là số đo hay chứng minh rẻ. |

AGR39 được đúng một vòng sửa qua AGR40. Không để review này đổi separator, arm, cohort hoặc scientific gates. AGR33/34/35 vẫn đóng; không làm lại những reviews đó.
