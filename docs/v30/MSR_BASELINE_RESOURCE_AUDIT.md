# MSR: nguồn code và checkpoint cho phần prior art của B

Đọc20/11/2026 giờ Việt Nam; **RESOURCE_METADATA_VERIFIED, BASELINE_NOT_REPRODUCED**. Đây là bổ sung L3, chưa chọn baseline hoặc thiết kế Method B trước verdict test60. Chỉ đọc văn bản, tree và metadata; không tải weights/audio, chạy model hoặc tạo package Kaggle. [Receipt](../../outputs/v31/provenance/msr_baseline_resources_20261119T201340Z.json).

## Repo đúng của hệ CUPAudioGroup

[Paper v1, abstract và §2](https://arxiv.org/html/2603.16926v1) dẫn repo `xinghour/Music-source-restoration-CUPAudioGroup`, khác repo MSR gốc của `yongyizang` từng xuất hiện trong D7. Pin hiện kiểm là `3f397ce126647abf25e55dc9f02b3c4fc9ddfe05`. Paper mô tả separation ensemble rồi restoration theo từng loại nguồn; đây là prior art trực tiếp cho kiến trúc “tách rồi sửa”, không baseline đã tái lập trong SC203.

[README exact pin](https://github.com/xinghour/Music-source-restoration-CUPAudioGroup/blob/3f397ce126647abf25e55dc9f02b3c4fc9ddfe05/README.md) có hai môi trường AoMSS/MSRKit và các liên kết BSRoformer, DrumSep, MSRChallengeBaseline. API tree đầy đủ không có filename chứa LICENSE/LICENCE/COPYING/NOTICE; GitHub license metadata là null. Điều này chỉ mô tả evidence tại pin, chưa xác lập quyền cho toàn bộ code/phụ thuộc. Không gán licence của repo gốc hoặc model card cho tất cả thành phần CUPAudioGroup.

## Checkpoint metadata kiểm được

| Resource | Evidence đã mở | Giới hạn còn lại |
|---|---|---|
| MSRChallengeBaseline | [Model card](https://huggingface.co/yongyizang/MSRChallengeBaseline) khai báo apache-2.0; revision `e3d2e56b96ff861468492a0eac1b7694edb83a9d`; API có tám MelRNN weights và config | LFS hashes là metadata nhà cung cấp, chưa kiểm bytes checkpoint hoặc compatibility |
| Vocal MelRNN | `melrnn/Vocals.pth`,22514585bytes, advertised LFS SHA `7206d45c657f02b10becfa1f0d5626636793a5529ece5dcd23e89b383a4c1e6c` | Không suy size thành VRAM hoặc thời gian inference |
| MelRNN config | [Exact revision](https://huggingface.co/yongyizang/MSRChallengeBaseline/blob/e3d2e56b96ff861468492a0eac1b7694edb83a9d/melrnn/config.yaml):48kHz, window2048/hop512, hidden128,4layers/4groups | Không tự resample/chỉnh config hoặc dùng48kHz làm clock SC203 |
| BSRoformer | [Release v1.0.12](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/tag/v1.0.12) có config asset209603348 và checkpoint209597731,527385512bytes | API digest=null; weights/licence cụ thể chưa kiểm đầy đủ |
| DrumSep | Exact release API `repos/jarredou/models/releases/tags/DrumSep` trả404 tại lần đọc | Không kết luận mọi mirror/checkpoint không tồn tại; chưa đủ resource pin cho toàn hệ |

## Những gì wrapper thực sự làm

[AoMSS inference](https://github.com/xinghour/Music-source-restoration-CUPAudioGroup/blob/3f397ce126647abf25e55dc9f02b3c4fc9ddfe05/AoMSS/inference.py) đọc sample rate từ config, resample trước separation và về rate gốc khi export; normalization/TTA phụ thuộc settings. [BSRoformer shell](https://github.com/xinghour/Music-source-restoration-CUPAudioGroup/blob/3f397ce126647abf25e55dc9f02b3c4fc9ddfe05/AoMSS/BSRoformer_infer.sh) có các path khác README (`BSRofomer`, `data../MSRKit/...`); thư mục output cũng cần đối chiếu với input của stage2. Đó là vấn đề port/config có thể quan sát từ source, chưa phải runtime failure đã đo.

[MSRKit inference](https://github.com/xinghour/Music-source-restoration-CUPAudioGroup/blob/3f397ce126647abf25e55dc9f02b3c4fc9ddfe05/MSRKit/inference.py) chọn checkpoint theo thư mục instrument, bỏ Percussions và bỏ nhóm thiếu checkpoint. Khi stem có maxabs<1e−4, wrapper thử thay input bằng original mixture tương ứng rồi mới đưa qua generator. Vì vậy phép so một vocal restorer phải ghi rõ fallback và coverage; không nhận mọi output là chỉ xử lý separated vocal. Wrapper đưa toàn tensor vào generator ở mức hàm này; chưa có measurement cho VRAM/runtime hoặc long-form support.

Suy luận áp dụng của Codex: paper và code hiện đủ để credit prior art và nêu một comparator cần xét sau verdict test60. Chúng chưa đủ để gọi toàn hệ “sẵn chạy”, tự bỏ các stage thiếu resource, hoặc gán kết quả MSR có true stems cho pseudo-stem localisation SC203. Khi thiết kế B được mở, phải pin riêng semantics/data/clock/weights trước pilot TRAIN; không chọn sửa wrapper dựa test60. D7-C1 vẫn đóng1/1, các claim thiếu evidence của bản A vẫn bị loại; đây là kiểm nguồn trực tiếp bổ sung, không vòng correction mới.
