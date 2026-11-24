# D6 — kiểm độc lập 3 dòng, correction1/1

Nhập nguyên bytes SHA256 `4799dd46db53b132a1edf04ef5d17df05f873254030b25540cf420b95432c27a`; [bản A](imports/D6_CHUNK_POLICY_CENSUS.md). Mẫu1/6/13, đọc exact commit19/11/2026, receipt `outputs/v30/provenance/a_d6_d7_d9_imports.json`.

| Dòng | Nguồn thực đọc | Phán quyết |
|---|---|---|
| 1 Demucs | [apply.py@e976d93](https://github.com/facebookresearch/demucs/blob/e976d93ecc3865e5757426930257e200846a520a/demucs/apply.py#L257), 257–320 | Xác nhận range start<length, overlap và weighted OLA. Chỉ là candidate pattern; chưa có bằng chứng bỏ chunk giữ chất lượng hoặc đây là bug. |
| 6 DAC | [base.py@c7cfc5d](https://github.com/descriptinc/descript-audio-codec/blob/c7cfc5d2647e26471dc394f95846a0830e7bec34/dac/model/base.py#L188), 188–216 | Không nhận label CÓ cùng lớp lỗi: chunked mode bỏ padding, có delay hai đầu và hop=get_output_length(n_samples). Input-window coverage không phải valid-output coverage; cần kiểm output-support trước nhận chunk dư. |
| 13 stable-audio-tools | [autoencoders.py@3241adb](https://github.com/Stability-AI/stable-audio-tools/blob/3241adba4fc2a85cf5b29d9eb68d42f40a28e820/stable_audio_tools/models/autoencoders.py#L1032), 1032–1074 | Xác nhận decoder anchor window cuối vào cuối latent và crop half-overlap. Chỉ kết luận cho decode_audio chunked, không toàn generation pipeline. |

Không dùng20repo như prevalence estimate hoặc20independent replications. Không biến `unfold`/`fold`/STFT/overlap-save thành âm tính tự động: cần phân biệt input context với valid output. Correction duy nhất yêu cầu sửa taxonomy output coverage, giữ pins và đánh dấu UNKNOWN khi chưa chứng minh. H3 không phải đợi A để đọc các candidate nguồn gốc đã biết; không chọn model dựa vào hiệu ứng chưa chạy.
