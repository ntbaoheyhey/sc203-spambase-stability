# POST v33: đủ bốn nguồn đã render và xác minh

POST đã tạo đủ 28 waveform trên bốn nguồn DEV_FIT, giữ nguyên Apollo configuration 2 và S PCM16 đầu vào. C3 mới có điểm fast cho nguồn đầu tiên; chưa đủ số chất lượng/CI để kết luận toàn panel.

Verifier đã đọc lại private version/source/result của cả bốn kernel, đối chiếu nguyên bộ source hashes, weights, cấu hình, precision và đúng thứ tự 28 cặp đã khóa. Xử lý đủ 1.323.000 frames rồi lấy support [0,1.320.960); xuất FLOAT, không chỉnh cấu hình sau outcome.

| Shard | Nguồn | n cặp | Worker giây | Result SHA256 |
|---|---|---:|---:|---|
| p001 | 1184762 | 7 | 132.176 | 738fe49c196c76b31c8547a1f488f10542cf7f996bf03f9405a2c8f4da119fd5 |
| p002 | 1290444 | 7 | 110.388 | 32bb2e9017bf23698951234e9bb0aae22da24e6d8d57ee2c677e64c659db8dc7 |
| p003 | 1492585 | 7 | 132.890 | d99e51b3400e2ece4173f5fc09dd8a2cc750ddca9bcf8b17bad2097d6bc425ac |
| p004 | 1683638 | 7 | 116.248 | ad81c6386ab78ab4df59c482aef4eed5667d8414e028479c80f953510f2e4d75 |

Bằng chứng tổng: outputs/lanes/c4/provenance/post_all4_verified_v33.json. Verifier: scripts/lanes/c4/verify_v33_post_coverage.py. Worker wall không phải GPU-giờ quy thuộc; không suy chi phí từ quota account có job đồng thời.

Các requests outputs/lanes/c4/requests/v33_post_p001 đến v33_post_p004, mỗi shard có fast/full, đều qua metadata validator C3 pin aa1b21ce3106d75e6d771af9cf671dc9d2008ecc. C3 sở hữu việc chấm và ghép paired source statistics.

Kết quả fast hiện có: 14 hàng S/POST, 7 cặp, nguồn 1184762, C3 pin 7a09d9f230d8fb5f18c28b1b57078bb3e90eb4d4; result SHA 0a952c4bf60810ba1a9ae1c649ab5d71b47c36c82597a562f1b67fbd6a2fbd04. Bảng sao đã kiểm ở outputs/lanes/c4/scores/v33_post_fast_p001/. Có Mel-SSIM, Multi-Mel-SNR, LSD, KL và proxy theo lỗi; chưa có PQ/ViSQOL/vocal/FAD cho POST, chưa CI toàn panel.

Giữ nguyên các failure transport: p002–004 r1 trên gianghuongtruong chưa submit và đã authenticated-absent/park; p002-r2 từng bị chặn trước save vì recipient metadata. R2 trên hoangan269 chỉ sửa access context; khoa học nguyên bytes. Không xóa evidence hoặc tạo attempt mới sau save được chấp nhận.
