# D3: đủ điểm nhanh cho hai nguồn, chưa đủ để áp luật GO/KILL

C4 đã tiếp nhận độc lập 42 hàng điểm nhanh của C3 cho S, SEP_SM và SEP_SM_V: hai nguồn, 14 cặp, mỗi arm có 14 hàng. Hai private jobs version 1, source tại submission, result, request và mọi row binding đều khớp. Không chạy lại metric hoặc tính CI trên Mac.

| Shard | Nguồn | n nguồn / cặp / hàng điểm | Result SHA256 |
|---|---|---:|---|
| 1 | 1492585 | 1 / 7 / 21 | 65cf226de9d18d2c6131f9ef88c43ca208da88f50c4305d58258380219e41a5e |
| 2 | 1683638 | 1 / 7 / 21 | 5f138098e78555a3a80c2639e823d205d7d4afe0bf19cb0c651d561fd4fa44c7 |

Pin C3 f94b6271da3b7ab42a4f30ca6531d584a09841d3; numerical scorer aa1b21ce3106d75e6d771af9cf671dc9d2008ecc không đổi. Bảng giữ Mel-SSIM, Multi-Mel-SNR, LSD, KL và các proxy theo lỗi. PQ, metric vocal, ViSQOL, FAD và source summary chưa có trong delivery này; không suy CI từ một nguồn mỗi shard.

Luật đã viết trước run vẫn giữ: mỗi biến thể chỉ GO khi paired vocal CI95 có cận dưới > 0 và mean mix delta PQ >= -0,05, bootstrap 10.000 lần/seed 20261120. Không áp luật bằng metric mix nhanh. Generator shifts1/seed0/TF32false,true khác scorer vocal shifts0/seed20261118/segment7,8/false,false; giữ rõ khác biệt này. Hạn probe vẫn một tuần.

Bảng và receipt: outputs/lanes/c4/scores/v33_d3_fast_p001/ và v33_d3_fast_p002/. Script scripts/lanes/c4/intake_v33_supplement_scores.py chỉ kiểm metadata/hash, không xử lý audio.
