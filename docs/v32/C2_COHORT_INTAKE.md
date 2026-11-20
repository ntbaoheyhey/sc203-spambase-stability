# C1 tiếp nhận cohort Method B: metadata đã kiểm, chưa mở đánh giá

Cohort của C2 tại commit `29abee26123fb19bb0c621e3db27d7ba922b8639` đã được C1 đối chiếu với metadata gốc, theo selection authority `935ba5d808086ddfcf4d35f317bc229825f24f9e`. [Receipt C1](../../outputs/v32/provenance/c2_cohort_intake.json) và [script kiểm metadata](../../scripts/v32/review_c2_cohort.py) ghi phạm vi kiểm; C1 không chạy lại selection, không mở waveform hoặc outcome.

| Phần | Đối chiếu C1 | SHA256 cohort |
|---|---|---|
| Dev | 144 nguồn: fit 96, select 48; pilot 24 nằm trong select | `07ba678bb4f1862f7680aa334434130872237a174ac856dc5c762d92726091cd` |
| Confirm | 240 nguồn, 80 mỗi loại mic/real/clip | `34ab91413a3667f1ae5a620c95ef93f3503b1bb49640e20a0084c59c3ceef4a1` |
| Lock | 110 identity pins; 4.374 nguồn lịch sử/protected bị loại | `de3a5b909b4d689e7a464746a2171fb0b94a71ac697c33c5a8ada256fcb378e3` |

C1 kiểm 384 hàng và hash của 352 shard gốc tại revision `04cc0dd51ff748b41373308d9ee152796c840233`, metadata receipt `c3fbba907378df5e399e1d5a57b74a8f39c4d27ac4333268fc652165939d0ecc`. Mỗi nguồn có một variant, thuộc inner TRAIN, có nhãn vocal upstream, cửa sổ 30 s và sample rate 44,1 kHz; metadata không khai báo hidden clipping. Ba tập fit/select/confirm không trùng nguồn và không giao danh sách loại trừ. Mỗi loại có 32 fit, 16 select và 8 pilot. Toàn bộ 110 identity pins vẫn khớp tại snapshot C1 và lúc tiếp nhận.

Đây là **PASS metadata**, chưa là scientific admission. Waveform hashes còn `PENDING_KAGGLE_STAGING`; checkpoint training exposure là `UNKNOWN`, độc lập artist/album là `UNPROVED`. Chỉ gọi SC203-held-out inner TRAIN; không claim checkpoint-unseen. Nhãn vocal không phải human annotation hoặc true vocal target.

C2-015 đã ACK metadata trước khi có blind prereg. Sau đó C2-016 giao prereg tại `3e9226296718fe2bfca42ed3be90e636d5daee23`, SHA256 `23d4db8d42014c50d66e373fd49cbe7b7793b5f67c8fcc5eeae512ce34acb89b`. C1 kiểm remote SHA, bytes và disclosure C2-DEV001/003 trước khi gửi VERDICT qua C1-012; [receipt phát hành](../../outputs/v32/provenance/c2_blindgate_release.json). C2 ACK lúc 03:02:07 UTC: nhánh **N / no V/T search** theo SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE.

Theo prereg §9, C2 viết report âm và khuyến nghị về nghiên cứu mechanism-driven hiện tại; không scientific GPU hoặc confirm. Hướng thay thế cần thiết kế và authority độc lập, không sửa mapping sau verdict. C4 đã được báo để không tiêu confirm compute cho phương pháp chưa được phép mở; các job đang chạy không bị hủy. Cohort/hạ tầng được giữ làm evidence, không là positive method result.

MERGE_READY C2-018 giao riêng và đã được C1 kiểm đủ 100 path đúng prefix, merge/push tại `b83c15553f452b5516730d01e802e2c68bc7e17d`. [Receipt merge](../../outputs/v32/provenance/lane_merges_reviewed.json). C2 sở hữu phương pháp, C4 sở hữu comparator/harness; merge không mở scientific admission hoặc F8.

[Nguồn cohort C2 đã ghim](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/29abee26123fb19bb0c621e3db27d7ba922b8639/docs/lanes/c2/COHORTS.md).

## Báo cáo N đã hoàn tất

[Bản final và receipt tiếp nhận](C2_N_DISPOSITION.md) tại c65619341a giữ nguyên cohort/prereg; đây là gate disposition, không là empirical failure của một phương pháp đã đánh giá. Merge final được batch theo C2-022, không trước05:02:08UTC20/11.
