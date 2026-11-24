# D8-C1 — đóng vòng sửa duy nhất

Nhập nguyên bytes SHA256 `03a7c0e7d35862bad1333c1898f5e3598aae69f632acf6a94525b53faf0493fb` lúc 2026-11-19T16:15:21.725318+00:00; giữ mẫu7/5/4, kiểm độc lập nguồn gốc. [Bản A](imports/D8_DECODER_REFINEMENT_PRIOR_WORK_CORRECTED.md).

| Claim | Nguồn thực mở | Phán quyết |
|---|---|---|
| 7 APNet2 | [v1 abstract, §3 và §4.1](https://arxiv.org/html/2311.11545v1) | Nhận ConvNeXt v2/amplitude-phase/ISTFT, LJSpeech22.05kHz,2Msteps và một2080Ti. Sửa attribution thành Du et al.;5ms thuộc APNet cũ, APNet2 dùng256samples≈11.6ms. LR nguồn2e−4, không5e−4. Không nhận “eliminates phase smearing”. |
| 5 VoiceFixer | [v2 §3.2.2/Fig4, AppendixB](https://arxiv.org/html/2109.13731v2) | Nhận ResUNet analysis và TFGAN synthesis cho speech. Không suy validated singing/music hoặc compatibility Oobleck. Venue/chi phí ngoài phần đã kiểm không dùng. |
| 4 Stable Audio2 | [v2 §2.1/§3/§4.3](https://arxiv.org/html/2404.10301v2) | Nhận VAE stereo44.1kHz/Snakeβ;16kGPU-h được ghi ở§3, không§2.1 footnote4. Đây là pretraining hệ cụ thể, không cost fine-tune Oobleck SC203. Protocol/cost custom vẫn UNKNOWN; không nhận phủ định toàn literature hoặc nhãn TASLP chưa xác minh. |

Nhận phạm vi hẹp với các sửa rõ trên; loại sai số/attribution còn lại và các claim chưa kiểm khỏi bằng chứng downstream. Hết1/1, khôngC2. MethodB vẫn sau verdict test60; không chọn hướng từ bảng A.
