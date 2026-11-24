# H2 — census và paired length grid hoàn tất

H2-G: **COMPLETE_DESCRIPTIVE_GEOMETRY**. H2-Q: **WIN_SHORT_GRID**,25s/29.9s qua gate;20.1s NULL. Các đoạn tiến độ bên dưới là lịch sử; xem verdict đầy đủ cuối report. Đây là bảng dựng từ số đã tính trên Kaggle, không tính lại census trên Mac. [Prereg](prereg/H2.md), [receipt kiểm](../../outputs/v30/provenance/v30-h2-geometry-r1_verified.json), [result gốc](../../outputs/v25/jobs/v30-h2-geometry-r1/collected/h2-geometry/result.json).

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

H2-Q inference đã COMPLETE/verified trên đúng16 nguồn TRAIN, grid10/20/20.1/25/29.9/30s đã khóa trước census. Mỗi part kiểm77 output hashes; reuse30s, controls alias10/20s, tám execution mới/source. [Part0](../../outputs/v30/provenance/v30-h2-length-infer-p0-r1_verified.json), [part1](../../outputs/v30/provenance/v30-h2-length-infer-p1-r1_verified.json). Scoring24shards đã commitc81ca03d22 và nay đủ24/24 proofs. Aggregate full16×6 chỉ được đóng gói sau proof cuối; package e89aaf3b1c đã được dispatcher admit. Chưa có quality verdict hoặc generality full-song; không chọn grid từ census.

Cập nhật 2026-11-19T18:23:56.267004+00:00: l30-p2/p3 đã kiểm đủ39output hashes mỗi shard và push cf1b218624/c477e2b4e9. Aggregate `aajayagh/sc203-v30-h2-length-aggregate-r1` exact-ref RUNNING;63input hashes,6source files,24same-owner mounts và16source IDs đã kiểm. [Admission](../../outputs/v31/provenance/h2_aggregate_admission_20261119T182313Z.json). Không inference/scoring lại, không đổi grid/gate hoặc chọn subset.

Khi đọc aggregate, giữ riêng từng độ dài và rule WIN_SHORT_GRID đã khóa: ít nhất2/3 độ dài mới20.1/25/29.9s qua tail superiority và cả năm whole NI, cùng hai identity controls10/20s và đủ primary/runtime mọi length. 30s reuse waveform nhưng target H2 là10s cuối common support, không tráo CI với K1+. Các CI pointwise; census hình học không xác nhận quality hoặc runtime ở bài nhạc dài.

## H2-Q — verdict đầy đủ: WIN_SHORT_GRID

Aggregate trên16 TRAIN×6 độ dài đã verified; result SHA `6d3292b4200b62bf7985a3c96579ce39ca179dbc5eca52a4f2e151aed0403472`. Missing=[]; đủ scalar primary/runtime và FAD10000 draws mỗi mode/length. Controls10/20s có alias proof đủ16. [Result](../../outputs/v25/jobs/v30-h2-length-aggregate-r1/collected/h2-length-aggregate/result.json), [proof](../../outputs/v30/provenance/v30-h2-length-aggregate-r1_verified.json), [bảng raw/aligned đầy đủ](results/H2_AGGREGATE.md).

| Độ dài(s) | Tail ΔPQ raw [CI95] | Tail ΔViSQOL raw [CI95] | Verdict raw / aligned | Whole NI |
|---|---|---|---|---|
| 10 | +0.000000 [+0.000000; +0.000000] | +0.000000 [+0.000000; +0.000000] | NULL / NULL | 5/5 cả hai mode |
| 20 | +0.000000 [+0.000000; +0.000000] | +0.000000 [+0.000000; +0.000000] | NULL / NULL | 5/5 cả hai mode |
| 20.1 | -0.000684 [-0.002683; +0.000487] | -0.000026 [-0.000048; -0.000007] | NULL / NULL | 5/5 cả hai mode |
| 25 | +0.105730 [+0.053325; +0.159933] | +0.114277 [+0.086154; +0.149086] | WIN / WIN | 5/5 cả hai mode |
| 29.9 | +0.242629 [+0.161348; +0.329863] | +0.216571 [+0.165599; +0.271322] | WIN / WIN | 5/5 cả hai mode |
| 30 | +0.222787 [+0.146230; +0.305443] | +0.225928 [+0.166761; +0.288777] | WIN / WIN | 5/5 cả hai mode |

25s và29.9s đạt gate đã khóa;20.1s NULL. 30s reuse output cũng WIN theo target10s cuối common support của H2, không tráo CI với K1+. Controls10/20s NULL là alias theo plan, không equivalence test. Rule ít nhất2/3 độ dài mới đạt đã cho WIN_SHORT_GRID; giữ toàn grid và không scale/tune thêm.

| Độ dài(s) | Paired runtime Δ giây/source [CI95] | Phạm vi |
|---|---|---|
| 10 | +0.000000 [+0.000000; +0.000000] | alias/structural |
| 20 | +0.000000 [+0.000000; +0.000000] | alias/structural |
| 20.1 | -6.062205 [-6.236902; -5.894673] | implementation gồm export; không hardware-matched causal speedup |
| 25 | -6.176752 [-6.388622; -5.981380] | implementation gồm export; không hardware-matched causal speedup |
| 29.9 | -6.187044 [-6.343010; -6.035499] | implementation gồm export; không hardware-matched causal speedup |
| 30 | -5.246857 [-6.020755; -4.162667] | implementation gồm export; không hardware-matched causal speedup |

Giới hạn:16 TRAIN đã dùng/30s đã quan sát; các CI pointwise, chưa FWER chung; FAD16 còn finite-sample bias; output chỉ prefixes≤30s. T4 được ghi ở inference H2, hardware của output30s tái dùng chưa recorded. Timing gồm export và thứ tự worker; không ghép census≈49–50% với quality hoặc speedup mọi bài. H2 không khôi phục claim K1+ tăng thêm trên PR5: H1 structural NULL ở30s giữ nguyên. Không có nghe bằng tai, true-stem hoặc official-test confirmation.
