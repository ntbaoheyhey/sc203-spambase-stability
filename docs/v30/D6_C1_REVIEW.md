# D6-C1 — đóng correction1/1, nhận phạm vi đã kiểm

Nhập nguyên bytes SHA256 `6e8ad869cd67f42016fd0cb787f3668a86085867fb0dcbc19883048015acd1c0`; giữ mẫu1/6/13. [Bản A](imports/D6_CHUNK_POLICY_CENSUS_CORRECTED.md). Đọc lại exact source ngày19/11/2026, không chạy model/fixture.

| Mẫu | Nguồn thực đọc | Phán quyết cuối |
|---|---|---|
| 1 Demucs | [apply.py@e976d93](https://github.com/facebookresearch/demucs/blob/e976d93ecc3865e5757426930257e200846a520a/demucs/apply.py#L257),257–320 | Nhận range offset<length và weighted OLA là candidate pattern. Không nhận đây là bug/chunk vô ích hoặc có quality gain; TensorChunk còn dùng context/padding ở bước model. |
| 6 DAC | [base.py@c7cfc5d](https://github.com/descriptinc/descript-audio-codec/blob/c7cfc5d2647e26471dc394f95846a0830e7bec34/dac/model/base.py#L188),188–216 | Đã sửa đúng: padding delay và hop=get_output_length(n_samples), nên input coverage không đủ để gọi chunk cuối dư. Không biến source audit thành proof mọi cấu hình DAC. |
| 13 Stable Audio | [autoencoders.py@3241adba](https://github.com/Stability-AI/stable-audio-tools/blob/3241adba4fc2a85cf5b29d9eb68d42f40a28e820/stable_audio_tools/models/autoencoders.py#L1032),1032–1074 | Nhận anchor cuối và half-overlap crop trong decode_audio của AudioAutoencoder. Không xác nhận toàn repo hoặc các hàng chưa kiểm. |

Không nhận SELF_CHECK hoặc HIGH confidence cho17hàng chưa độc lập kiểm. Khảo sát giúp chọn candidate trước outcome, không bằng chứng generality đo được. Correction đã hết1/1; phần vượt nguồn bị loại, khôngC2.
