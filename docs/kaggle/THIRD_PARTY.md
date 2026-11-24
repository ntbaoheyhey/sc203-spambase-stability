# Nguồn và điều kiện sử dụng

| Thành phần | Nguồn | Pin |
|---|---|---|
| Paper | https://proceedings.mlr.press/v306/melechovsky26a.html | SonicMaster, ICML 2026 |
| Code | https://github.com/AMAAI-Lab/SonicMaster | ab32b2d456e461b6bbc188d666caf2eabefa2f31 |
| Model | https://huggingface.co/amaai-lab/SonicMaster | 93c7fa73c4dd446c9e656af34524b5f6a416afda |
| Dataset | https://huggingface.co/datasets/amaai-lab/SonicMasterDataset | 04cc0dd51ff748b41373308d9ee152796c840233 |
| VAE | https://huggingface.co/stabilityai/stable-audio-open-1.0 | f21265c1e2710b3bd2386596943f0007f55f802e |
| T5 | https://huggingface.co/google/flan-t5-large | 0613663d0d48ea86ba8cb3d7a44f0f65dc596a2a |

`vendor/sonicmaster` giữ nguyên các file nguồn đã lấy ở commit trên, kèm LICENSE của upstream. Hash từng file trong `vendor_receipt.json`. Code được dùng qua adapter riêng, không sửa code vendor. Model card ghi Apache-2.0; không suy ra từ đó rằng VAE, dataset hay mọi bản nhạc dùng cùng license. Các thành phần giữ điều kiện riêng của nguồn.

VAE có access gate: tài khoản của nhóm cần quyền hợp lệ và tự chấp nhận terms. Gói không bao gồm trọng số hay audio. Dùng Kaggle input/output riêng tư cho nghiên cứu nhóm; trước khi chia sẻ audio hoặc checkpoint derivative rộng hơn, đọc dataset card và điều kiện của từng dependency/nguồn nhạc. Không dùng bộ chuẩn bị này làm chứng nhận quyền tái phân phối.

Checkpoint chính: 3.452.039.648 bytes, SHA256 `d6af20753f79824321b62a797780ff04ff277590804793f56bd83a2f3b7a5ed4`. Hạ tầng kiểm byte hash khi tải. Pin revision của VAE/text trong assets receipt; không mang HF credential vào ZIP.
