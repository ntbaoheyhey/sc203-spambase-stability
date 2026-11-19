# D8 — ba mẫu độc lập, yêu cầu correction1/1

Nhập SHA256 `58aa342761a384b3bf9fe862d9ef64d47e8e907b6661e10ee11c16784d2b0be4`; mẫu7/5/4 bằng random.Random(fileSHA).sample(range(1,9),3). [Bản A](imports/D8_DECODER_REFINEMENT_PRIOR_WORK.md). Nguồn mở19/11/2026.

| Claim | Bằng chứng thực đọc | Kết luận |
|---|---|---|
| 7 APNet2 | [arXiv2311.13470](https://arxiv.org/abs/2311.13470) | FAIL attribution: đây là bài Cahn–Hilliard–Keller–Segel/tumor growth, không APNet2. Loại toàn bộ training/hardware/quality numbers chưa có nguồn đúng. |
| 5 VoiceFixer | [v2 §3.2.2/Fig4 và AppendixB](https://arxiv.org/html/2109.13731v2) | Nhận analysis→TFGAN synthesis cho speech restoration. Không gộp TFGAN/HiFi-GAN tùy ý hoặc suy studio-quality singing restoration; chưa xác nhận100+epochs từ phần đã mở. |
| 4 Oobleck | [arXiv2404.14356v1](https://arxiv.org/html/2404.14356v1) và [autoencoders exact source](https://github.com/Stability-AI/stable-audio-tools/blob/3241adba4fc2a85cf5b29d9eb68d42f40a28e820/stable_audio_tools/models/autoencoders.py) | FAIL attribution: arXiv là legal compliance automation. Decoder class không chứng minh protocol freeze-encoder/50k–100ksteps/1–4A100 hoặc cải thiện vocal; các số này bị loại. |

Correction duy nhất phải thay sai citation bằng paper/repo/version/section thực đọc, phân biệt reconstruction từ mel/token với fine-tuning decoder nhận latent Oobleck đã khóa. Không coi vocoder speech là validated music restoration, không claim loại hết artifact hoặc compatibility tự động. Cost thiếu nguồn ghi UNKNOWN. Method B chưa chọn hoặc chạy trước verdict test60.
