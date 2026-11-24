# Phase A — tiến độ và số mô tả đã kiểm

Cập nhật 2026-11-17T02:38:23.929741+00:00. Đã kiểm allocation: {'COMPLETE': 13}. Đã phân tích 32 cấu hình, mỗi cấu hình đủ 64 nguồn TRAIN; joint = 11/40. Chưa chọn cấu hình tốt nhất; chưa có method WIN hoặc kết luận nhân quả.

## Hợp đồng giữ nguyên
62 cấu hình × 64 nguồn official TRAIN, tách biệt theo nguồn; 22 cấu hình OFAT gồm O00 và 40 cấu hình joint. Matrix SHA `ab9b615d6fd2691b95ad6d7b53ae5415207a03074d463f2e5da421d74877f1fb`. EXACT FP32 là reference; pinned CPU FP32 evaluator, T8 NOT ADOPTED. Audio suy luận và chấm điểm chỉ ở hai tài khoản đã có dữ liệu Phase A. Metadata phân tích được chép riêng tư sang tài khoản còn chỗ chạy CPU; không thử lại staging audio trên sáu tài khoản đã loại.

Reservation lịch sử bảo thủ là **31.186251956944446 Kaggle quota-hours**, gồm pilot, thất bại và các phép kiểm sửa lỗi; không phải thời gian thực đã dùng. Theo REQUEST_v25j_FOCUS.md, trần 32 giờ và các trần quota dự án theo pilot/session đã được bỏ. Mỗi lần mở GPU vẫn phải đọc quota thật, giữ tối đa 2 GPU và 5 CPU đang chờ hoặc đang chạy trên mỗi tài khoản. Manifest giữ quota trước/sau và phạm vi chênh lệch toàn tài khoản.

Bốn đầu ra pilot đã chấm khớp duy nhất với O00 theo tham số, item và SHA waveform; O01 dùng 5 bước. Reuse-score-r1 đã bị thay thế trước khi gửi; r2 chấm 32 đầu ra O01–O08 còn thiếu, không suy luận hoặc chấm lại bốn đầu ra O00.

## Số mô tả đã tính trên Kaggle
CI 95% dùng bootstrap theo cặp nguồn: 10.000 lần cho scalar và 2.000 lần cho FAD; chưa điều chỉnh multiplicity, không phải WIN gate. FAD đo trên tập hữu hạn; bootstrap không loại sai lệch do cỡ mẫu. Mỗi hàng gồm 64 nguồn TRAIN.

| Config | PQ [CI95] | ViSQOL [CI95] | FAD [CI95] | Bằng chứng |
|---|---|---|---|---|
| J01 | 7.782967 [7.639159; 7.908107] | 3.855577 [3.802520; 3.906078] | 0.459680 [0.436750; 0.531253] | `outputs/v25/jobs/a-analysis-j01-r1/collected/a-analysis/J01.json` |
| J02 | 7.319499 [7.127248; 7.497056] | 3.341838 [3.178941; 3.495433] | 0.497209 [0.488492; 0.606592] | `outputs/v25/jobs/a-analysis-p03-r1/collected/a-analysis/J02.json` |
| J06 | 7.804675 [7.670529; 7.924993] | 3.844165 [3.773325; 3.908574] | 0.464004 [0.450157; 0.542278] | `outputs/v25/jobs/a-analysis-mixed-next4-r1/collected/a-analysis/J06.json` |
| J09 | 7.642003 [7.481648; 7.786124] | 3.699097 [3.621915; 3.770573] | 0.458272 [0.443518; 0.533821] | `outputs/v25/jobs/a-analysis-j09-r1/collected/a-analysis/J09.json` |
| J11 | 7.742543 [7.598825; 7.870500] | 3.818108 [3.759295; 3.874654] | 0.455572 [0.437244; 0.526083] | `outputs/v25/jobs/a-analysis-p03-r1/collected/a-analysis/J11.json` |
| J13 | 7.796591 [7.655491; 7.918580] | 3.818252 [3.762164; 3.871514] | 0.470690 [0.448612; 0.543809] | `outputs/v25/jobs/a-analysis-mixed-next4-r1/collected/a-analysis/J13.json` |
| J16 | 7.668086 [7.505165; 7.812609] | 3.724094 [3.647005; 3.793922] | 0.341769 [0.337327; 0.401130] | `outputs/v25/jobs/a-analysis-p00-p05-r1/collected/a-analysis/J16.json` |
| J19 | 7.595108 [7.395231; 7.771929] | 3.590233 [3.451822; 3.712480] | 0.378148 [0.372785; 0.450860] | `outputs/v25/jobs/a-analysis-mixed-next4-r1/collected/a-analysis/J19.json` |
| J20 | 7.803550 [7.661156; 7.925816] | 3.823313 [3.769787; 3.874666] | 0.322546 [0.314338; 0.379132] | `outputs/v25/jobs/a-analysis-p00-p05-r1/collected/a-analysis/J20.json` |
| J34 | 7.823059 [7.683580; 7.945847] | 3.817310 [3.755316; 3.877267] | 0.476407 [0.461466; 0.551254] | `outputs/v25/jobs/a-analysis-o00-j34-r1/collected/a-analysis/J34.json` |
| J39 | 7.664775 [7.501776; 7.815513] | 3.692312 [3.586943; 3.786586] | 0.468383 [0.457810; 0.547664] | `outputs/v25/jobs/a-analysis-p00-p05-r1/collected/a-analysis/J39.json` |
| O00 | 7.869249 [7.733935; 7.985246] | 3.916908 [3.857624; 3.971755] | 0.320883 [0.312799; 0.375524] | `outputs/v25/jobs/a-ofat-seed-full5-r1/collected/a-ofat/O00.json` |
| O01 | 7.871940 [7.739102; 7.986165] | 3.919916 [3.860959; 3.974622] | 0.322576 [0.313471; 0.377518] | `outputs/v25/jobs/a-ofat-ofat-first7-r1/collected/a-ofat/O01.json` |
| O02 | 7.866441 [7.728659; 7.984215] | 3.918314 [3.858783; 3.973377] | 0.318737 [0.310358; 0.372933] | `outputs/v25/jobs/a-ofat-ofat-first7-r1/collected/a-ofat/O02.json` |
| O03 | 7.865366 [7.726964; 7.984088] | 3.919034 [3.859637; 3.974040] | 0.318024 [0.309759; 0.371253] | `outputs/v25/jobs/a-ofat-ofat-first7-r1/collected/a-ofat/O03.json` |
| O04 | 7.864620 [7.725235; 7.984009] | 3.918138 [3.858639; 3.973115] | 0.317225 [0.308775; 0.370858] | `outputs/v25/jobs/a-ofat-ofat-first7-r1/collected/a-ofat/O04.json` |
| O05 | 7.864171 [7.724173; 7.983586] | 3.919027 [3.859761; 3.973974] | 0.315897 [0.307621; 0.369088] | `outputs/v25/jobs/a-analysis-mixed-next4-r1/collected/a-analysis/O05.json` |
| O06 | 7.749032 [7.579427; 7.898988] | 3.812861 [3.715719; 3.897558] | 0.331870 [0.326149; 0.390638] | `outputs/v25/jobs/a-ofat-ofat-first7-r1/collected/a-ofat/O06.json` |
| O07 | 7.595207 [7.394711; 7.772926] | 3.613208 [3.486815; 3.724951] | 0.374759 [0.370153; 0.445121] | `outputs/v25/jobs/a-ofat-ofat-first7-r1/collected/a-ofat/O07.json` |
| O08 | 7.235660 [6.997540; 7.459196] | 3.220972 [3.054084; 3.376817] | 0.494229 [0.483357; 0.606968] | `outputs/v25/jobs/a-ofat-ofat-first7-r1/collected/a-ofat/O08.json` |
| O09 | 7.869249 [7.733935; 7.985246] | 3.916908 [3.857624; 3.971755] | 0.320883 [0.312799; 0.375524] | `outputs/v25/jobs/a-ofat-seed-full5-r1/collected/a-ofat/O09.json` |
| O10 | 7.869249 [7.733935; 7.985246] | 3.916908 [3.857624; 3.971755] | 0.320883 [0.312799; 0.375524] | `outputs/v25/jobs/a-ofat-seed-full5-r1/collected/a-ofat/O10.json` |
| O11 | 7.869249 [7.733935; 7.985246] | 3.916908 [3.857624; 3.971755] | 0.320883 [0.312799; 0.375524] | `outputs/v25/jobs/a-ofat-seed-full5-r1/collected/a-ofat/O11.json` |
| O12 | 7.869249 [7.733935; 7.985246] | 3.916908 [3.857624; 3.971755] | 0.320883 [0.312799; 0.375524] | `outputs/v25/jobs/a-ofat-seed-full5-r1/collected/a-ofat/O12.json` |
| O13 | 7.867154 [7.731860; 7.982603] | 3.917948 [3.859738; 3.971795] | 0.466985 [0.441752; 0.538973] | `outputs/v25/jobs/a-ofat-ofat-next3-r1/collected/a-ofat/O13.json` |
| O14 | 7.869293 [7.733620; 7.985342] | 3.916970 [3.857809; 3.971858] | 0.318872 [0.310614; 0.372926] | `outputs/v25/jobs/a-ofat-ofat-next3-r1/collected/a-ofat/O14.json` |
| O15 | 7.866621 [7.730703; 7.982370] | 3.917917 [3.859713; 3.971779] | 0.467037 [0.441780; 0.537439] | `outputs/v25/jobs/a-ofat-ofat-next2-r1/collected/a-ofat/O15.json` |
| O16 | 7.867788 [7.731770; 7.984506] | 3.915486 [3.856017; 3.970366] | 0.319950 [0.311637; 0.374723] | `outputs/v25/jobs/a-ofat-ofat-next2-r1/collected/a-ofat/O16.json` |
| O17 | 7.893788 [7.761399; 8.006044] | 3.888166 [3.831491; 3.942494] | 0.316356 [0.306856; 0.372163] | `outputs/v25/jobs/a-ofat-ofat-next4-r1/collected/a-ofat/O17.json` |
| O18 | 7.857343 [7.717059; 7.977148] | 3.911581 [3.852782; 3.965845] | 0.320920 [0.312805; 0.375314] | `outputs/v25/jobs/a-ofat-ofat-next4-r1/collected/a-ofat/O18.json` |
| O20 | 7.843470 [7.709064; 7.962071] | 3.886652 [3.825706; 3.944309] | 0.344822 [0.336490; 0.403055] | `outputs/v25/jobs/a-ofat-ofat-next4-r1/collected/a-ofat/O20.json` |
| O21 | 7.806747 [7.669950; 7.927935] | 3.849669 [3.780285; 3.913024] | 0.358080 [0.353290; 0.419906] | `outputs/v25/jobs/a-ofat-ofat-next4-r1/collected/a-ofat/O21.json` |

## Cổng phân tích còn thiếu
- O00 đủ 64 nguồn trong phân tích: có; OFAT còn thiếu: O19. Seed 0–4: đủ 5 × 64 nguồn, đã phân tích.
- fANOVA/PED-ANOVA đang chờ, n joint = 11/40. Không fit importance từ phần joint chưa đủ.
- Runtime từng cấu hình là một outcome; coverage và bảng thời gian đã kiểm nằm bên dưới. Không suy thông lượng phiên từ độ trễ từng item.
- Các nhánh cần detector giữ INCONCLUSIVE khi tai chưa qua kiểm chứng. Verdict đã có từ các batch nằm bên dưới; không dùng TEST hoặc panel 192 để fit.

## Dụng cụ đã kiểm và bước tiếp
A-stats 6/6 PASS; identity 8/8 PASS, gồm từ chối match không duy nhất; importance 7/7 PASS trên Kaggle (9,483965825 giây, Optuna 4.5.0 / sklearn 1.7.2 / numpy 2.2.6 / scipy 1.15.3). Fixture PASS kiểm dụng cụ, không phải importance thực. Hash mã nguồn nằm trong manifest tương ứng.

Khóa full importance: giữ các mức categorical trong matrix; 40 cấu hình là 40 trials; RF 64 cây / depth 64 / seed 20261116. LOOCV theo cấu hình, baseline là trung bình 39 cấu hình còn lại; chỉ diễn giải nếu MSE và MAE đều tốt hơn baseline, không tune. PED xét top 25%, gồm ties, trên global space và đúng chiều outcome; lưu raw và normalized riêng. Seed floor là percentile 95 của 10 chênh lệch trung bình tuyệt đối theo cặp nguồn giữa 5 seeds. Seed floor làm tròn bằng 0 cho mọi metric ở cấu hình này. Engine dùng VAE mode và inference_flow bắt đầu Euler từ latent đã mã hóa; dòng khởi tạo latent ngẫu nhiên bị comment. Vì vậy seed không cung cấp một noise estimate cho đường suy luận này; độ bất định cần diễn giải là CI bootstrap theo nguồn. Giữ nguyên các giá trị raw rất nhỏ của evaluator.

Mốc chốt R1: 19/11/2026 lúc 18:00 VN. Chỉ chạy fANOVA/PED-ANOVA nếu đủ 40/40 joint trước mốc này. Kết quả đến muộn thuộc phụ lục bổ sung có ngày; không sửa âm thầm bản đã chốt. Phương pháp và nguồn: `docs/v25/learn/{A,A_FINAL}.md`; giả thuyết: `docs/v25/HYPOTHESES.md`. Giả định chưa kiểm: surrogate dự đoán đủ tốt; không dùng seed floor bằng 0 để suy ý nghĩa thực tế của hiệu ứng.

## Định danh dữ liệu mẫu giữa các seed — đã kiểm trên Kaggle
Kiểm RIFF trên 316 WAV: 60/60 nguồn đủ năm seed có cùng bytes định dạng và dữ liệu mẫu; 64/64 nguồn giống nhau trên toàn bộ seed sẵn có (ít nhất seed 1–4). SHA toàn container không giống nhau ở nguồn nào; các chunk khác nhau: PEAK. PEAK là metadata, có trường timestamp; khác SHA toàn file không chứng minh audio khác. Bốn baseline pilot nằm ở owner khác, nên không khẳng định kiểm trực tiếp đủ năm seed cho bốn nguồn này. Không inference hoặc chấm metric lại. Bằng chứng: `outputs/v25/jobs/a-analysis-seed-bytes-r1/collected/a-seed-bytes/result.json`.

## Mức dao động giữa năm seed — đã kiểm trên Kaggle
Năm seed 0–4 trên cùng 64 nguồn; 10 cặp seed. Pinned inference_flow giữ latent đầu vào, không khởi tạo random latent; với VAE mode, seed không tạo một lần lấy mẫu ngẫu nhiên mới. Seed floor là 0 ở độ chính xác báo cáo và không phải ước lượng nhiễu. Bảng dưới giữ raw float: PQ khoảng 1,49e-8, FAD khoảng 1,70e-9; ba metric còn lại bằng 0. CI bootstrap theo nguồn mới là độ bất định của hiệu ứng. Không suy kết luận này sang cấu hình VAE sample hoặc mô hình khác.

| Outcome | Percentile 95 của chênh lệch tuyệt đối | Đơn vị |
|---|---:|---|
| ssim | 0 | chênh lệch trung bình theo cặp nguồn |
| kl_x1000 | 0 | chênh lệch trung bình theo cặp nguồn |
| pq | 1.49011611938e-08 | chênh lệch trung bình theo cặp nguồn |
| visqol | 0 | chênh lệch trung bình theo cặp nguồn |
| fad | 1.70394032217e-09 | FAD của cùng tập 64 nguồn |

Mức dao động gần 0 không tự làm hiệu ứng có ý nghĩa thực tế. Không chia hiệu ứng cho mức 0; vẫn báo CI và giới hạn thiết kế. Thiếu cấu hình hoặc detector không xóa một điều kiện bác bỏ đã đo được. Bằng chứng: `outputs/v25/jobs/a-ofat-joint-next16-r1/collected/a-ofat/seed_floors.json`.

## Giả thuyết — verdict đã tính trong từng batch
Chép trực tiếp verdict từ Kaggle. Mỗi batch chỉ dùng các cấu hình nó chứa; INCONCLUSIVE ở batch thiếu cấu hình không phủ định bằng chứng FALSIFIED của batch khác. H-A5 là claim precision không đáng kể: chỉ một contrast vượt tolerance đã khóa cũng đủ bác bỏ. Các nhánh cần tai hợp lệ tiếp tục INCONCLUSIVE.

Các nhánh cần tai trong batch mới nhất: H-A1 = INCONCLUSIVE; H-A2 = INCONCLUSIVE; H-A3 = INCONCLUSIVE; H-A4 = INCONCLUSIVE; H-A6 = INCONCLUSIVE. Bằng chứng: `outputs/v25/jobs/a-ofat-joint-next16-r1/collected/a-ofat/hypotheses.json`; thiếu phép đo từ tai được chấp nhận, không thay bằng metric chất lượng tổng quát.

| Batch / giả thuyết | Verdict | Phạm vi và bằng chứng |
|---|---|---|
| a-ofat-seed-full5-r1 / H-A5 | INCONCLUSIVE | Cannot confirm without all precision contrasts and validated E1/E2/E5/E6/E9; `outputs/v25/jobs/a-ofat-seed-full5-r1/collected/a-ofat/hypotheses.json` |
| a-ofat-seed-full5-r1 / H-A7 | INCONCLUSIVE | Missing configs or fewer than two metadata-eligible sources; `outputs/v25/jobs/a-ofat-seed-full5-r1/collected/a-ofat/hypotheses.json` |
| a-ofat-ofat-first7-r1 / H-A5 | INCONCLUSIVE | Cannot confirm without all precision contrasts and validated E1/E2/E5/E6/E9; `outputs/v25/jobs/a-ofat-ofat-first7-r1/collected/a-ofat/hypotheses.json` |
| a-ofat-ofat-first7-r1 / H-A7 | INCONCLUSIVE | Missing configs or fewer than two metadata-eligible sources; `outputs/v25/jobs/a-ofat-ofat-first7-r1/collected/a-ofat/hypotheses.json` |
| a-ofat-ofat-next3-r1 / H-A5 | FALSIFIED | Measured quality contrast exceeds locked tolerance; `outputs/v25/jobs/a-ofat-ofat-next3-r1/collected/a-ofat/hypotheses.json` |
| a-ofat-ofat-next3-r1 / H-A7 | INCONCLUSIVE | Missing configs or fewer than two metadata-eligible sources; `outputs/v25/jobs/a-ofat-ofat-next3-r1/collected/a-ofat/hypotheses.json` |
| a-ofat-ofat-next2-r1 / H-A5 | FALSIFIED | Measured quality contrast exceeds locked tolerance; `outputs/v25/jobs/a-ofat-ofat-next2-r1/collected/a-ofat/hypotheses.json` |
| a-ofat-ofat-next2-r1 / H-A7 | INCONCLUSIVE | Missing configs or fewer than two metadata-eligible sources; `outputs/v25/jobs/a-ofat-ofat-next2-r1/collected/a-ofat/hypotheses.json` |
| a-ofat-ofat-next4-r1 / H-A5 | INCONCLUSIVE | Cannot confirm without all precision contrasts and validated E1/E2/E5/E6/E9; `outputs/v25/jobs/a-ofat-ofat-next4-r1/collected/a-ofat/hypotheses.json` |
| a-ofat-ofat-next4-r1 / H-A7 | NOT_CONFIRMED | Neither locked gain satisfies the predicted reduction; `outputs/v25/jobs/a-ofat-ofat-next4-r1/collected/a-ofat/hypotheses.json` |
| a-ofat-joint-next16-r1 / H-A5 | INCONCLUSIVE | Cannot confirm without all precision contrasts and validated E1/E2/E5/E6/E9; `outputs/v25/jobs/a-ofat-joint-next16-r1/collected/a-ofat/hypotheses.json` |
| a-ofat-joint-next16-r1 / H-A7 | INCONCLUSIVE | Missing configs or fewer than two metadata-eligible sources; `outputs/v25/jobs/a-ofat-joint-next16-r1/collected/a-ofat/hypotheses.json` |

## Chuẩn hóa đầu vào và độ lệch RMS — H-A7
Endpoint đã khóa là |20 log10(RMS đầu ra / RMS bản sạch)| trên các nguồn Amplitude/clip, không phải điểm chất lượng hoặc độ lệch có dấu. Chênh lệch dưới đây là cấu hình chuẩn hóa trừ O00; số dương nghĩa là độ lệch tuyệt đối lớn hơn.

Đã kiểm 8/8 nguồn đủ RMS dương hữu hạn; seed floor trên đúng tập con = 0 dB. Nguồn được khóa bằng metadata, không chọn lại từ kết quả.

| Config | Δ độ lệch tuyệt đối [CI95], dB | Đạt dự đoán giảm |
|---|---|---|
| O20 | 7.457330 [6.694919; 8.304347] | không |
| O21 | 15.358861 [9.965111; 20.646840] | không |

Verdict Kaggle: **NOT_CONFIRMED**. CI95 mô tả theo nguồn, chưa điều chỉnh multiplicity; không phải method WIN hoặc suy rộng ngoài tám nguồn này. Bằng chứng: `outputs/v25/jobs/a-ofat-ofat-next4-r1/collected/a-ofat/hypotheses.json`.

## Hiệu ứng đổi một yếu tố so với O00
Chỉ chép paired contrasts và diễn giải đã tính trên Kaggle; không tính lại thống kê trên Mac. CI95 chưa điều chỉnh multiplicity. Dấu dương tốt hơn cho PQ/ViSQOL/SSIM; dấu âm tốt hơn cho KL/FAD. Vì đường suy luận đã khóa không lấy random latent, seed floor bằng 0 không phải noise estimate; chỉ diễn giải CI theo nguồn và độ lớn hiệu ứng.

| Config / yếu tố | ΔPQ [CI95] | ΔViSQOL [CI95] | ΔFAD [CI95] |
|---|---|---|---|
| O01: steps=5 | 0.002691 [-0.003863; 0.010419] | 0.003009 [0.000524; 0.005690] | 0.001694 [-0.001307; 0.005615] |
| O02: steps=25 | -0.002808 [-0.009587; 0.002248] | 0.001406 [-0.000656; 0.003603] | -0.002145 [-0.005181; 0.000315] |
| O03: steps=50 | -0.003882 [-0.013000; 0.002943] | 0.002126 [-0.000431; 0.004843] | -0.002859 [-0.006569; -0.000203] |
| O04: steps=100 | -0.004628 [-0.014830; 0.002901] | 0.001231 [-0.001651; 0.004263] | -0.003658 [-0.007628; -0.000681] |
| O05: solver=rk4 | -0.005077 [-0.015918; 0.002753] | 0.002119 [-0.001364; 0.005868] | -0.004986 [-0.009860; -0.000949] |
| O06: guidance=2 | -0.120217 [-0.221041; -0.045267] | -0.104046 [-0.177314; -0.048480] | 0.010987 [0.001148; 0.030722] |
| O07: guidance=3 | -0.274042 [-0.423145; -0.159758] | -0.303700 [-0.413113; -0.209339] | 0.053876 [0.033477; 0.098688] |
| O08: guidance=4.5 | -0.633589 [-0.830018; -0.453620] | -0.695936 [-0.852707; -0.549127] | 0.173346 [0.139025; 0.266071] |
| O13: precision=vae_fp16 | -0.002095 [-0.009033; 0.003436] | 0.001040 [-0.005516; 0.005754] | 0.146102 [0.111804; 0.183736] |
| O14: precision=amp | 0.000045 [-0.000456; 0.000423] | 0.000062 [-0.000018; 0.000156] | -0.002011 [-0.004298; 0.000408] |
| O15: precision=both | -0.002628 [-0.009481; 0.002854] | 0.001009 [-0.005544; 0.005754] | 0.146154 [0.112045; 0.183778] |
| O16: prompt_mode=alt_prompt | -0.001461 [-0.002874; -0.000146] | -0.001422 [-0.003040; -0.000026] | -0.000932 [-0.003558; 0.001334] |
| O17: prompt_mode=empty | 0.024539 [0.006482; 0.045388] | -0.028741 [-0.054006; -0.007200] | -0.004527 [-0.014638; 0.006379] |
| O18: vae_mode=sample | -0.011906 [-0.019595; -0.005114] | -0.005326 [-0.007731; -0.003159] | 0.000037 [-0.002852; 0.003922] |
| O20: input_gain=peak_minus1 | -0.025779 [-0.044440; -0.009659] | -0.030256 [-0.060311; -0.008153] | 0.023939 [0.012062; 0.041849] |
| O21: input_gain=lufs_minus14 | -0.062502 [-0.097527; -0.034665] | -0.067238 [-0.114307; -0.029398] | 0.037197 [0.024418; 0.062679] |

| Config | ΔSSIM [CI95] | ΔKL×1000 [CI95] | CI theo nguồn (nhãn raw giữ trong JSON) |
|---|---|---|---|
| O01 | -0.000135 [-0.000498; 0.000184] | 0.005112 [-0.003940; 0.013151] | ssim: CI chứa 0; kl_x1000: CI chứa 0; pq: CI chứa 0; visqol: CI không chứa 0; không suy seed noise; fad: CI chứa 0 |
| O02 | 0.000220 [-0.000082; 0.000556] | -0.003296 [-0.009861; 0.003583] | ssim: CI chứa 0; kl_x1000: CI chứa 0; pq: CI chứa 0; visqol: CI chứa 0; fad: CI chứa 0 |
| O03 | 0.000214 [-0.000176; 0.000640] | -0.004152 [-0.013000; 0.005354] | ssim: CI chứa 0; kl_x1000: CI chứa 0; pq: CI chứa 0; visqol: CI chứa 0; fad: CI không chứa 0; không suy seed noise |
| O04 | 0.000118 [-0.000329; 0.000597] | -0.002878 [-0.013280; 0.008840] | ssim: CI chứa 0; kl_x1000: CI chứa 0; pq: CI chứa 0; visqol: CI chứa 0; fad: CI không chứa 0; không suy seed noise |
| O05 | 0.000189 [-0.000322; 0.000747] | -0.003799 [-0.015194; 0.009006] |  |
| O06 | -0.016557 [-0.027133; -0.008902] | 0.312883 [0.158779; 0.544228] | ssim: CI không chứa 0; không suy seed noise; kl_x1000: CI không chứa 0; không suy seed noise; pq: CI không chứa 0; không suy seed noise; visqol: CI không chứa 0; không suy seed noise; fad: CI không chứa 0; không suy seed noise |
| O07 | -0.046955 [-0.064335; -0.032706] | 1.449232 [0.892531; 2.145408] | ssim: CI không chứa 0; không suy seed noise; kl_x1000: CI không chứa 0; không suy seed noise; pq: CI không chứa 0; không suy seed noise; visqol: CI không chứa 0; không suy seed noise; fad: CI không chứa 0; không suy seed noise |
| O08 | -0.113599 [-0.138551; -0.090584] | 5.637383 [3.842997; 7.946675] | ssim: CI không chứa 0; không suy seed noise; kl_x1000: CI không chứa 0; không suy seed noise; pq: CI không chứa 0; không suy seed noise; visqol: CI không chứa 0; không suy seed noise; fad: CI không chứa 0; không suy seed noise |
| O13 | -0.000202 [-0.000906; 0.000368] | 0.004586 [-0.001220; 0.012369] | ssim: CI chứa 0; kl_x1000: CI chứa 0; pq: CI chứa 0; visqol: CI chứa 0; fad: CI không chứa 0; không suy seed noise |
| O14 | 0.000005 [-0.000001; 0.000012] | -0.000079 [-0.000202; 0.000048] | ssim: CI chứa 0; kl_x1000: CI chứa 0; pq: CI chứa 0; visqol: CI chứa 0; fad: CI chứa 0 |
| O15 | -0.000194 [-0.000900; 0.000377] | 0.004546 [-0.001294; 0.012389] | ssim: CI chứa 0; kl_x1000: CI chứa 0; pq: CI chứa 0; visqol: CI chứa 0; fad: CI không chứa 0; không suy seed noise |
| O16 | -0.000162 [-0.000301; -0.000039] | 0.001486 [-0.001022; 0.004128] | ssim: CI không chứa 0; không suy seed noise; kl_x1000: CI chứa 0; pq: CI không chứa 0; không suy seed noise; visqol: CI không chứa 0; không suy seed noise; fad: CI chứa 0 |
| O17 | -0.000310 [-0.002842; 0.002200] | 0.143357 [0.089155; 0.205912] | ssim: CI chứa 0; kl_x1000: CI không chứa 0; không suy seed noise; pq: CI không chứa 0; không suy seed noise; visqol: CI không chứa 0; không suy seed noise; fad: CI chứa 0 |
| O18 | -0.001172 [-0.001588; -0.000798] | -0.000402 [-0.006765; 0.006091] | ssim: CI không chứa 0; không suy seed noise; kl_x1000: CI chứa 0; pq: CI không chứa 0; không suy seed noise; visqol: CI không chứa 0; không suy seed noise; fad: CI chứa 0 |
| O20 | -0.002824 [-0.006246; -0.000332] | 0.030086 [-0.006769; 0.077376] | ssim: CI không chứa 0; không suy seed noise; kl_x1000: CI chứa 0; pq: CI không chứa 0; không suy seed noise; visqol: CI không chứa 0; không suy seed noise; fad: CI không chứa 0; không suy seed noise |
| O21 | -0.008719 [-0.015334; -0.003617] | 0.143687 [0.056740; 0.249356] | ssim: CI không chứa 0; không suy seed noise; kl_x1000: CI không chứa 0; không suy seed noise; pq: CI không chứa 0; không suy seed noise; visqol: CI không chứa 0; không suy seed noise; fad: CI không chứa 0; không suy seed noise |

## Runtime inference — mô tả từ metadata đã khóa
Primary là raw `record.wall_s`, gồm lazy VAE load nếu có; preload ngoài loop, đọc input, export và queue không nằm trong primary. Mean/median và CI source-bootstrap có điều kiện trên các phiên đã chạy, không đo biến thiên giữa nhiều phiên hoặc chứng minh speedup nhân quả. Không bỏ cold rows, không gọi latency là session throughput. Learn: `docs/v25/learn/A_RUNTIME.md`.

Đã kiểm 62/62 cấu hình đủ 64 nguồn TRAIN, 3968 dòng thời gian. Bằng chứng `outputs/v25/jobs/a-analysis-runtime-snapshot2-r1/collected/a-runtime/result.json`; baseline runtime COMPLETE. Config thiếu nguồn chỉ ghi coverage; không điền CI hoặc extrapolate. Session wall và cumulative model-load riêng trong JSON; overhead chưa đo là NA.

| Config | n/64 | Raw wall s: mean [CI95] | Median s | Load mean s | Export mean s |
|---|---|---|---|---|---|
| J00 | 64 | 20.091536 [19.819743; 20.345360] | 20.105585 | 0.013044 | 0.082752 |
| J01 | 64 | 6.935510 [6.750671; 7.155614] | 6.987766 | 0.012246 | 0.081242 |
| J02 | 64 | 50.621232 [50.236204; 51.015526] | 50.635220 | 0.000000 | 0.079592 |
| J03 | 64 | 11.364289 [11.151292; 11.608999] | 11.141986 | 0.000000 | 0.080659 |
| J04 | 64 | 3.457844 [3.272462; 3.726872] | 3.283519 | 0.012262 | 0.179753 |
| J05 | 64 | 87.205410 [85.821993; 88.609933] | 83.230026 | 0.000000 | 0.083450 |
| J06 | 64 | 5.960602 [5.718702; 6.275527] | 5.661493 | 0.013062 | 0.091373 |
| J07 | 64 | 17.618338 [17.400031; 17.841212] | 17.873237 | 0.014776 | 0.082300 |
| J08 | 64 | 76.958681 [76.340746; 77.431656] | 77.562189 | 0.000000 | 0.081608 |
| J09 | 64 | 133.830355 [133.351991; 134.310536] | 133.473978 | 0.012401 | 0.082875 |
| J10 | 64 | 6.999934 [6.986822; 7.013482] | 6.992329 | 0.000000 | 0.107249 |
| J11 | 64 | 6.968469 [6.886066; 7.056316] | 7.095150 | 0.000000 | 0.080206 |
| J12 | 64 | 1.824078 [1.658430; 2.070013] | 1.661345 | 0.012217 | 0.094730 |
| J13 | 64 | 6.363741 [6.283819; 6.441941] | 6.397340 | 0.000000 | 0.088896 |
| J14 | 64 | 40.989718 [40.923638; 41.055754] | 41.070508 | 0.000000 | 0.082368 |
| J15 | 64 | 11.827088 [11.795774; 11.859215] | 11.829190 | 0.000000 | 0.109269 |
| J16 | 64 | 75.893079 [75.044502; 76.738454] | 73.378892 | 0.000000 | 0.082154 |
| J17 | 64 | 7.003457 [6.996913; 7.010138] | 7.004506 | 0.000000 | 0.112068 |
| J18 | 64 | 17.019294 [17.007523; 17.032423] | 17.013213 | 0.000000 | 0.082191 |
| J19 | 64 | 5.050878 [5.025050; 5.076290] | 5.132306 | 0.000000 | 0.087883 |
| J20 | 64 | 58.325042 [58.200089; 58.436976] | 58.408345 | 0.000000 | 0.080518 |
| J21 | 64 | 10.299678 [10.293761; 10.305725] | 10.297274 | 0.000000 | 0.082305 |
| J22 | 64 | 7.169710 [7.095999; 7.244601] | 7.166397 | 0.000000 | 0.081431 |
| J23 | 64 | 17.222882 [17.182689; 17.264483] | 17.289971 | 0.000000 | 0.081834 |
| J24 | 64 | 15.049982 [15.038266; 15.062127] | 15.047577 | 0.000000 | 0.080783 |
| J25 | 64 | 8.431358 [8.423145; 8.439859] | 8.427405 | 0.000000 | 0.081951 |
| J26 | 64 | 17.117252 [16.929907; 17.307702] | 17.102171 | 0.000000 | 0.080918 |
| J27 | 64 | 11.018636 [10.885763; 11.152540] | 10.994769 | 0.000000 | 0.079911 |
| J28 | 64 | 18.464920 [18.416078; 18.515141] | 18.454727 | 0.000000 | 0.109468 |
| J29 | 64 | 14.174575 [14.008432; 14.342540] | 14.187771 | 0.000000 | 0.079660 |
| J30 | 64 | 5.019056 [4.941991; 5.095605] | 5.022566 | 0.000000 | 0.090533 |
| J31 | 64 | 20.161912 [19.930847; 20.398071] | 20.113468 | 0.000000 | 0.080084 |
| J32 | 64 | 4.044993 [4.017751; 4.071768] | 4.057694 | 0.000000 | 0.089828 |
| J33 | 64 | 76.269074 [75.066125; 77.484043] | 76.508889 | 0.014750 | 0.085211 |
| J34 | 64 | 156.808545 [156.490673; 157.128359] | 156.781012 | 0.000000 | 0.083917 |
| J35 | 64 | 11.045496 [10.930127; 11.163769] | 11.023888 | 0.000000 | 0.081909 |
| J36 | 64 | 19.892173 [19.846355; 19.938970] | 19.949859 | 0.000000 | 0.114533 |
| J37 | 64 | 11.831701 [11.741402; 11.920517] | 11.814929 | 0.000000 | 0.087297 |
| J38 | 64 | 3.613498 [3.587944; 3.638867] | 3.607411 | 0.000000 | 0.088277 |
| J39 | 64 | 23.496760 [23.369664; 23.620935] | 23.719541 | 0.014583 | 0.080379 |
| O00 | 64 | 5.774580 [5.723342; 5.826540] | 5.830562 | 0.000000 | 0.088732 |
| O01 | 64 | 4.681852 [4.509574; 4.934061] | 4.523963 | 0.000000 | 0.081869 |
| O02 | 64 | 8.603613 [8.510580; 8.696987] | 8.683066 | 0.000000 | 0.091366 |
| O03 | 64 | 13.359077 [13.193604; 13.522013] | 13.692746 | 0.000000 | 0.095916 |
| O04 | 64 | 22.107185 [22.015703; 22.220490] | 22.051417 | 0.000000 | 0.110687 |
| O05 | 64 | 12.446252 [12.307473; 12.587400] | 12.070136 | 0.000000 | 0.083676 |
| O06 | 64 | 7.504306 [7.426511; 7.581507] | 7.674077 | 0.000000 | 0.096955 |
| O07 | 64 | 7.486310 [7.412175; 7.560502] | 7.515763 | 0.000000 | 0.099505 |
| O08 | 64 | 7.470269 [7.396524; 7.544521] | 7.420404 | 0.000000 | 0.095438 |
| O09 | 64 | 5.751598 [5.701647; 5.800797] | 5.742389 | 0.000000 | 0.090937 |
| O10 | 64 | 5.754039 [5.702778; 5.804721] | 5.745985 | 0.000000 | 0.091830 |
| O11 | 64 | 5.751407 [5.701093; 5.800792] | 5.759603 | 0.000000 | 0.088649 |
| O12 | 64 | 5.750768 [5.702291; 5.798715] | 5.763384 | 0.000000 | 0.088041 |
| O13 | 64 | 2.993349 [2.964796; 3.022097] | 2.992825 | 0.000000 | 0.082259 |
| O14 | 64 | 4.431389 [4.423706; 4.439222] | 4.430979 | 0.000000 | 0.081806 |
| O15 | 64 | 1.855573 [1.848452; 1.862982] | 1.857288 | 0.000000 | 0.080292 |
| O16 | 64 | 5.606476 [5.581960; 5.631364] | 5.595758 | 0.000000 | 0.081376 |
| O17 | 64 | 5.585948 [5.560507; 5.611972] | 5.588361 | 0.000000 | 0.081260 |
| O18 | 64 | 5.606873 [5.581836; 5.632115] | 5.606352 | 0.000000 | 0.082013 |
| O19 | 64 | 12.875599 [12.737837; 13.015302] | 12.893193 | 0.000000 | 0.086696 |
| O20 | 64 | 5.613262 [5.588219; 5.638451] | 5.609273 | 0.000000 | 0.081998 |
| O21 | 64 | 5.700118 [5.672297; 5.729424] | 5.756573 | 0.000000 | 0.086194 |
