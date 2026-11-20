# BLEND/M1 mở rộng đã render đầy đủ

Bảy shard BLEND/M1 đã COMPLETE và C4 xác minh độc lập đủ 2.352 output trên 196 cặp thuộc 28 nguồn DEV_FIT mới. Đây là render và kiểm tính toàn vẹn; chưa có điểm chất lượng hoặc CI cho cohort mới.

| Phạm vi | Nguồn | Cặp | Output | Endpoint PCM bindings |
|---|---:|---:|---:|---:|
| Mỗi shard p002–p008 | 4 | 28 | 336 | 56 |
| Toàn cohort mở rộng | 28 | 196 | 2352 | 392 |

Cohort giữ canonical offset 28, toàn bộ biến thể của từng nguồn, không giao bốn nguồn E2 ban đầu. Tất cả nguồn khoa học đồng byte với shard1: 11 alpha 0..1, M1 40 bước Adam/lr0.05/weights0.1, fit Cv→S rồi áp X; không đọc clean để fit. S PCM16 được đọc lại; output FLOAT dài1320960, stereo44100Hz. Hai endpoint hash PCM trùng prefix S/X. Chưa chọn alpha, không thêm điểm matched-PQ.

Trong delivery này, `Cv_FLOAT.wav` là codec roundtrip của input bị lỗi X: worker C3 tạo `z_x = E(X)`, decode `z_x`, rồi clamp/crossfade/trim theo cấu hình gốc. C4 gọi tín hiệu này là V trong hàm M1. Nó không phải clean C hoặc `C_ORACLE_ROUNDTRIP` của E2; fit V→S rồi áp vào X không đọc clean để tối ưu DSP.

Mọi job nằm trên vyonle ở private version1; ref Kaggle dùng blend-m1, còn folder local dùng blend_m1. Shard7 từng bị chặn trước save khi đủ năm CPU; chỉ admission sau slot trống, giữ log và không có uncertain-save retry. C1-069 đã tạo bảy canonical locks để C3 tiếp tục guarded readback/grants.

Có 14 request fast/full dưới outputs/lanes/c4/requests/v33_blend_m1_p002_fast.json đến p008_full.json, từng request đã qua pinned C3 validator aa1b21ce3106d75e6d771af9cf671dc9d2008ecc. Các request full là giao diện dữ liệu, không tự mở thêm GPU budget. C3 giữ scorer và mọi thống kê.

Bằng chứng tổng: outputs/lanes/c4/provenance/devfit196_baseline_complete_v33.json; từng shard giữ coverage proof, verified receipt, manifest và result nguyên bytes. Audio vẫn trên Kaggle; Mac chỉ nhận metadata. CI95 chưa có vì chưa có điểm của cohort này.

## Phủ loại lỗi theo metadata

Các nhãn lỗi và nhóm có thể chồng lấp trên cùng nguồn; không cộng các hàng thành n độc lập. Đây là đếm membership đã khóa, chưa là bảng metric hoặc kiểm định.

| Loại lỗi | Nguồn | Cặp |
|---|---:|---:|
| airy | 9 | 13 |
| big | 8 | 10 |
| boom | 4 | 4 |
| bright | 8 | 10 |
| clarity | 10 | 14 |
| clip | 18 | 28 |
| comp | 21 | 32 |
| dark | 8 | 9 |
| mic | 15 | 19 |
| mix | 13 | 17 |
| mud | 6 | 7 |
| punch | 6 | 7 |
| real | 23 | 41 |
| small | 10 | 10 |
| stereo | 15 | 28 |
| vocal | 7 | 8 |
| volume | 18 | 28 |
| warm | 4 | 5 |
| xband | 15 | 18 |

Cohort mở rộng phủ 19 loại lỗi và 5 nhóm. Coverage chi tiết nằm trong outputs/lanes/c4/provenance/devfit196_type_coverage_v33.json.
