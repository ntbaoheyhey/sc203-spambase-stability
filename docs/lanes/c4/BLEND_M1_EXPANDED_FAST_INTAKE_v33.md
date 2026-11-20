# BLEND/M1 mở rộng: kiểm nhận điểm fast

C4 đã kiểm nhận độc lập sáu shard p002–p007, gồm 2.016 dòng điểm trên 168 cặp và 24 nguồn mới. Chưa có bảng tổng hợp theo nguồn, CI95, PQ hoặc kết luận Pareto cho cohort mở rộng. Snapshot 2026-11-20T14:58:10.467093+00:00.

| Shard | n nguồn | n cặp | Dòng điểm | C3 commit | Result SHA256 |
|---|---:|---:|---:|---|---|
| p002 | 4 | 28 | 336 | `80ed23b1245ac14b8c3d787da2a613868d326c6b` | `f8e42f7923a93749dbfb8bfd0b06067b3452602ed48c3479c3ba670698547c94` |
| p003 | 4 | 28 | 336 | `80ed23b1245ac14b8c3d787da2a613868d326c6b` | `7754657224067e6dd9a9d0669d0e7c5410996cc13e34eee75e118d0cbdcb9d34` |
| p004 | 4 | 28 | 336 | `b2b61147fead1925695098363ab2f31b83cf4890` | `2742b1389a5d10eabed464f3f211d557f0fc144532f3a9ce19c13f7d61c94ce8` |
| p005 | 4 | 28 | 336 | `b2b61147fead1925695098363ab2f31b83cf4890` | `46bdc9468e89cad70c8624ab6e6557a3ffe5bee12afe2c18915a4d2e46e65ee1` |
| p006 | 4 | 28 | 336 | `b2b61147fead1925695098363ab2f31b83cf4890` | `912f91c10b929490f2a2df9bc3ab41311c239f40cc74ebac891cbe251568ff47` |
| p007 | 4 | 28 | 336 | `c440717b4cea10256efd0a885317a7a6680da0e7` | `cc8ecdb32623017eb8d339db988c6abe3b5fa5ebd0c8eee07e2c189293af09b1` |

Coverage metadata của sáu shard gồm 19 loại lỗi và 5 nhóm chồng lấn. Cohort này tách hoàn toàn bốn nguồn E2; p008 còn chờ kết quả immutable để hoàn tất 28 nguồn/196 cặp.

Mỗi intake đã đối chiếu live private v1/COMPLETE, source tại submission commit, result nguyên bytes từ Kaggle, request C3 và request C4, từng audio/reference binding, raw support [0,1320960), 44,1 kHz, đủ 11 alpha và M1. Không align, fit gain hoặc đổi cấu hình. Portable rows giữ nguyên scalar values; không lưu embeddings, đọc audio hay tính metric/thống kê tại Mac.

p004–p005 gặp timeout khi đọc bảng. Helper metadata hiện làm mới signed URL tối đa ba lần cho lỗi transport, giữ giới hạn dưới 5 MB và hash bắt buộc; không retry lỗi integrity và không save job. Năm kiểm tra hạ tầng bằng bytes giả PASS; hai intake sau đó thành công. Dữ liệu và proof nằm tại `outputs/lanes/c4/scores/v33_blend_m1_fast_p002/` đến `p007/`.

Fast chưa đo Audiobox PQ, ViSQOL, CLAP/FAD hoặc vocal. C3 tiếp tục chấm p007–p008 rồi chạy source-balanced summary trên Kaggle: 10.000 bootstrap, seed 20261120, giữ coverage và missingness. Không cộng các nhóm chồng lấn thành n độc lập; không chọn alpha hoặc kết luận thắng chất lượng từ các bảng raw này.

Bộ nhận summary prospective ở `scripts/lanes/c4/intake_v33_cohort_summary.py` nhận `--pin` và `--result-sha256`. Nó chỉ chạy khi cả bảy raw intake đã có; kiểm original row/audio/request chains, 28 nguồn/196 cặp, phân mảnh bảng có hash dưới 4,8 MB, coverage/missingness/CI schema và remote bytes. Các hàm metadata được giới hạn ở nguồn C3 1658554614; không chạy worker tính thống kê. Hiện chỉ AST và nạp các hàm metadata đã PASS; chưa thực thi intake trên outcome thật.

p007 kiểm nhận 2026-11-20T15:06:31.865386+00:00: status API lần đầu HTTP429, bounded retry read đã thành công; không suy absent hoặc lặp save. Sáu shard là 24 nguồn mới; p008 là phần còn lại.
