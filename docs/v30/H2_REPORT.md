# H2 — census độ dài hoàn tất; inference grid đã kiểm, đang chấm scoring

H2-G: **COMPLETE_DESCRIPTIVE_GEOMETRY**. H2 toàn bộ: **INCOMPLETE_H2_Q_SCORING**. Đây là bảng dựng từ số đã tính trên Kaggle, không tính lại census trên Mac. [Prereg](prereg/H2.md), [receipt kiểm](../../outputs/v30/provenance/v30-h2-geometry-r1_verified.json), [result gốc](../../outputs/v25/jobs/v30-h2-geometry-r1/collected/h2-geometry/result.json).

Catalog FMA có106574 ID;106558 duration hợp lệ,16 duration bằng0 được giữ trong danh sách invalid. Không dùng audio. Archive SHA1 tác giả đã được worker kiểm; SHA256 archive `d9527a5297a65da31c5676484d5047c3e2b8a8060ce72a46e26158be736bf265`, tracks.csv `f73260fd112b8cd42bcd4f7c8918fc66b19d9d4c7b97f4faedce524b59e95d6b`. Census CSV8.509.495 bytes giữ trên Kaggle; dispatcher đã stream kiểm SHA256 `09d8e8bfce2a3c8eb96fff44af3572de525f695cbe42bf4013f707432727080f`, khớp result.

| Clock | Dịch duration | Có chunk dư /106558 | Tỷ lệ | Calls dư / calls gốc | Tỷ lệ calls dư |
|---|---:|---:|---:|---:|---:|
| legacy_nominal | −1s | 52263 | 49.0465% | 52263/1525588 | 3.4258% |
| pr5_native | −1s | 52554 | 49.3196% | 52554/1531247 | 3.4321% |
| legacy_nominal | 0 | 52531 | 49.2980% | 52531/1530782 | 3.4316% |
| pr5_native | 0 | 53484 | 50.1924% | 53484/1537835 | 3.4779% |
| legacy_nominal | +1s | 53505 | 50.2121% | 53505/1537430 | 3.4802% |
| pr5_native | +1s | 53650 | 50.3482% | 53650/1542759 | 3.4775% |

Nominal clock chunk1323000/stride882000; native PR5 clock1320960/880640. Tỷ lệ chính lần lượt49,2980% và50,1924% catalog có một chunk dư; tỷ lệ calls dư chỉ khoảng3,43% và3,48%. Không biến tỷ lệ bài bị ảnh hưởng thành tỷ lệ runtime tiết kiệm. Nominal geometry không chữa decoded shortfall2040.

| Bin duration gốc | n | Nominal bị ảnh hưởng | Native PR5 bị ảnh hưởng |
|---|---:|---:|---:|
| (0,30] | 2140 | 693 (32.3832%) | 658 (30.7477%) |
| (30,60] | 3446 | 1008 (29.2513%) | 1483 (43.0354%) |
| (60,180] | 32959 | 15925 (48.3176%) | 16195 (49.1368%) |
| (180,300] | 40290 | 20542 (50.9854%) | 20667 (51.2956%) |
| (300,inf) | 27723 | 14363 (51.8090%) | 14481 (52.2346%) |

Đây là census một catalog, không mẫu đại diện mọi nhạc hoặc mọi input SonicMaster; duration metadata không là số mẫu chính xác. Sensitivity±1s không là confidence interval. Bins giữ theo duration gốc khi dịch. Count hình học không đo chất lượng hoặc GPU speedup. Không có audio access/model/metric/bootstrap ở H2-G.

H2-Q inference đã COMPLETE/verified trên đúng16 nguồn TRAIN, grid10/20/20.1/25/29.9/30s đã khóa trước census. Mỗi part kiểm77 output hashes; reuse30s, controls alias10/20s, tám execution mới/source. [Part0](../../outputs/v30/provenance/v30-h2-length-infer-p0-r1_verified.json), [part1](../../outputs/v30/provenance/v30-h2-length-infer-p1-r1_verified.json). Scoring24shards đã commitc81ca03d22; dispatcher sẽ admit khi còn slot sau H1. Aggregatefull16 đã viết và rà soát metadata/AST, chỉ mở sau đủ24proof. Chưa có quality verdict hoặc generality full-song; không chọn grid từ census.

Tiến độ 2026-11-19T17:22:44.098285+00:00: 14/24 score proofs đã verified, bốn scorer RUNNING và sáu PREPARED theo snapshot. Giữ đủ sáu độ dài ×16 nguồn trước aggregate, không đọc subset để đổi grid/gate. [Snapshot trước proof Apollo p1](../../outputs/v31/provenance/progress_20261119T172124Z.json), [proof Apollo p1](../../outputs/v30/provenance/v30-h3-apollo-score-p1-r1_verified.json), [audit exact refs](../../outputs/v31/provenance/wake_reconcile_20261119T171914Z.json).

Tiến độ 2026-11-19T17:52:52.491009+00:00:20/24score proofs verified; {"COMPLETE": 20, "RUNNING": 4}. Full16/sáu độ dài giữ nguyên; chưa quality verdict. [Snapshot](../../outputs/v31/provenance/progress_20261119T175252Z.json), [audit25exactrefs](../../outputs/v31/provenance/wake_reconcile_20261119T175017Z.json).

Tiến độ2026-11-19T18:10:11.038198+00:00:21/24 score proofs đã verified; ba scorer l30-p1/p2/p3 còn chạy, chưa aggregate. Cần đủ24proof trước khi đóng gói full16×sáu lengths, không chấm subset hoặc sửa grid. [Snapshot](../../outputs/v31/provenance/progress_20261119T180707Z.json).
