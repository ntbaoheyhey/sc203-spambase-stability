# Metric trên panel 192 — kết quả đã kiểm

Đã thu aggregate r2 ngày 16/11/2026 17:06 VN. 192 nguồn TEST dùng mô tả; không fit ngưỡng, chọn cấu hình hoặc phương pháp. 16 repeats bị loại khỏi thống kê; 80 arm repeats và 2.960 giá trị so sánh đều giống hệt.

| Metric | Đầu vào | VAE-only | Clean qua VAE | SonicMaster |
|---|---|---|---|---|
| FAD ↓ | 0,171 [0,163; 0,231] | 0,393 [0,395; 0,451] | 0,295 [0,293; 0,332] | 0,305 [0,304; 0,344] |
| KL × 1.000 ↓ | 3,233 [2,529; 3,994] | 3,382 [2,728; 4,084] | 0,327 [0,303; 0,354] | 0,716 [0,628; 0,813] |
| Mel-SSIM ↑ | 0,838 [0,814; 0,861] | 0,586 [0,571; 0,600] | 0,660 [0,651; 0,669] | 0,630 [0,621; 0,640] |
| PQ ↑ | 7,252 [7,096; 7,400] | 7,150 [6,991; 7,305] | 7,858 [7,798; 7,915] | 7,807 [7,738; 7,874] |
| ViSQOL ↑ | 4,079 [3,984; 4,170] | 3,623 [3,542; 3,700] | 4,042 [4,013; 4,069] | 3,909 [3,870; 3,947] |

| SonicMaster trừ VAE-only | Chênh lệch [CI95] |
|---|---|
| FAD ↓ | -0,088 [-0,122; -0,078] |
| KL × 1.000 ↓ | -2,667 [-3,335; -2,040] |
| Mel-SSIM ↑ | 0,045 [0,035; 0,055] |
| PQ ↑ | 0,657 [0,538; 0,783] |
| ViSQOL ↑ | 0,286 [0,229; 0,348] |

## Mô tả theo miền có/không có giọng hát

Các miền là strata đã khóa bằng metadata; mỗi miền gồm 96 nguồn. Bảng chép trực tiếp kết quả Kaggle, không tính lại metric hoặc CI. Không coi các miền này là nhóm lỗi đã được detector xác nhận.

### Có giọng hát — 96 nguồn

| Metric | SonicMaster [CI95] | VAE-only [CI95] | SonicMaster trừ VAE-only [CI95] |
|---|---|---|---|
| FAD ↓ | 0,362 [0,353; 0,418] | 0,476 [0,466; 0,563] | -0,114 [-0,167; -0,096] |
| KL × 1.000 ↓ | 0,673 [0,563; 0,799] | 3,848 [2,925; 4,861] | -3,174 [-4,156; -2,289] |
| Mel-SSIM ↑ | 0,609 [0,598; 0,621] | 0,569 [0,551; 0,587] | 0,040 [0,030; 0,051] |
| PQ ↑ | 7,610 [7,501; 7,712] | 6,777 [6,531; 7,014] | 0,833 [0,648; 1,038] |
| ViSQOL ↑ | 3,941 [3,904; 3,977] | 3,689 [3,588; 3,785] | 0,252 [0,175; 0,338] |

### Không có giọng hát — 96 nguồn

| Metric | SonicMaster [CI95] | VAE-only [CI95] | SonicMaster trừ VAE-only [CI95] |
|---|---|---|---|
| FAD ↓ | 0,302 [0,298; 0,347] | 0,394 [0,393; 0,469] | -0,092 [-0,140; -0,076] |
| KL × 1.000 ↓ | 0,758 [0,621; 0,912] | 2,917 [2,041; 3,941] | -2,159 [-3,114; -1,348] |
| Mel-SSIM ↑ | 0,651 [0,638; 0,665] | 0,602 [0,578; 0,624] | 0,049 [0,034; 0,065] |
| PQ ↑ | 8,004 [7,934; 8,068] | 7,522 [7,347; 7,684] | 0,482 [0,343; 0,634] |
| ViSQOL ↑ | 3,877 [3,807; 3,944] | 3,557 [3,433; 3,675] | 0,321 [0,237; 0,407] |

## Mô tả theo nhóm suy giảm đầu vào

Mỗi nhóm gồm 32 nguồn (16 có giọng hát, 16 không có giọng hát). Mọi ô dưới đây là SonicMaster trừ VAE-only [CI95]. Chiều tốt hơn: FAD và KL giảm; Mel-SSIM, PQ và ViSQOL tăng.

| Nhóm đầu vào | FAD ↓ | KL × 1.000 ↓ | Mel-SSIM ↑ | PQ ↑ | ViSQOL ↑ |
|---|---|---|---|---|---|
| Biên độ | -0,256 [-0,369; -0,181] | -1,104 [-1,767; -0,529] | 0,075 [0,051; 0,104] | 1,005 [0,685; 1,379] | 0,578 [0,413; 0,766] |
| Dải động | -0,129 [-0,190; -0,092] | -2,073 [-3,384; -0,948] | 0,041 [0,029; 0,055] | 0,268 [0,158; 0,393] | 0,083 [0,034; 0,141] |
| Cân bằng tần số | -0,080 [-0,138; -0,050] | -5,209 [-7,357; -3,342] | 0,043 [0,031; 0,056] | 0,262 [0,117; 0,427] | 0,404 [0,264; 0,560] |
| Nhiều suy giảm kết hợp | -0,218 [-0,313; -0,179] | -5,723 [-8,150; -3,587] | 0,072 [0,050; 0,097] | 1,154 [0,778; 1,564] | 0,418 [0,304; 0,545] |
| Âm vang | -0,248 [-0,323; -0,215] | -2,038 [-3,045; -1,185] | 0,084 [0,067; 0,102] | 1,229 [0,956; 1,497] | 0,382 [0,264; 0,506] |
| Không gian stereo | -0,006 [-0,036; 0,030] | 0,145 [0,117; 0,175] | -0,047 [-0,051; -0,043] | 0,026 [-0,010; 0,056] | -0,149 [-0,172; -0,129] |

Lợi thế trung bình toàn panel không đồng đều theo nhóm đầu vào. Trong nhóm stereo, các chênh lệch KL, Mel-SSIM và ViSQOL đi theo chiều xấu hơn, còn CI95 của PQ và FAD chứa 0. Đây là mô tả của nhóm đã khóa; không xác nhận một artifact, không chọn hoặc chỉnh phương pháp từ TEST. Không so trực tiếp các trị FAD của những tập khác nhau hoặc lấy trung bình FAD nhóm để suy FAD toàn panel.

Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners.

Các CI đã được tính trên Kaggle: bootstrap theo cặp nguồn, 10.000 lần scalar và 2.000 lần FAD; CI95 mô tả chưa hiệu chỉnh đa so sánh. Không gọi đây là method WIN.
FAD dùng trực tiếp pinned reference; bản tăng tốc vẫn lệch vượt 1e-6 và không được dùng. Không nới parity. FAD có sai lệch ở cỡ mẫu hữu hạn; bootstrap không khử bias, nên khoảng percentile có thể không chứa point estimate.
Các bảng theo nhóm suy giảm đầu vào và vocal/no-vocal ở trên lấy từ whole_summary.json; chưa có prevalence/attribution khi chưa có cặp detector đủ chuẩn.

Bằng chứng: [outputs/v25/jobs/w3-aggregate-full-r2/collected/w3-aggregate/result.json](../../outputs/v25/jobs/w3-aggregate-full-r2/collected/w3-aggregate/result.json), [outputs/v25/jobs/w3-aggregate-full-r2/collected/w3-aggregate/whole_summary.json](../../outputs/v25/jobs/w3-aggregate-full-r2/collected/w3-aggregate/whole_summary.json). SHA trong manifest và RUN_REGISTRY.

## Giải thích nhóm stereo — endpoint mô tả chính

Theo yêu cầu v25l, dùng sai số thuộc tính stereo chính thức làm endpoint mô tả chính trong nhóm Stereo-single. `stereo_energy_ratio` tại `vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py` lấy RMS Side/RMS Mid; error là trị tuyệt đối của chênh lệch so với C. Không fit, chọn phương pháp hoặc sửa nhãn từ TEST.

| Phiên bản | Sai số stereo [CI95] |
|---|---|
| Đầu vào | 0,492 [0,432; 0,559] |
| VAE-only | 0,492 [0,431; 0,559] |
| Clean qua VAE | 0,010 [0,008; 0,012] |
| SonicMaster | 0,143 [0,106; 0,184] |

S − V trên sai số stereo: −0,348 [−0,402; −0,299]. S − Cv trên ViSQOL: 0,045 [0,023; 0,068]. Toàn bộ số/CI chép từ aggregate W3 đã kiểm hash, không tính lại trên Mac.

Mel-SSIM/KL dùng `wave.mean(1)` trong `scripts/v16/upstream_runtime.py`; CLAP cũng downmix mono trong `scripts/v20/metric_runtime.py`. X stereo đạt Mel-SSIM 1,000, KL 0,000, ViSQOL 4,732 và FAD 0,025 dù sai số stereo 0,492. Không dùng những metric mono này để phủ định việc sửa stereo. Chi phí codec là cách diễn giải đối chứng mô tả; chưa khẳng định cơ chế nhân quả hoặc một cận trên toán học.

Giả thuyết chưa kiểm: ảnh stereo hẹp khiến VAE dành nhiều năng lực cho Mid, giải thích V ViSQOL 4,165 cao hơn Cv 3,971. Chỉ kiểm signed Side/Mid trên TRAIN sau R1, không mở phép thử mới lúc này.

## Khoảng cách ngoài codec — mô tả theo nhóm đầu vào

| Nhóm đầu vào (32 nguồn/nhóm) | SonicMaster trừ bản sạch qua codec: ViSQOL [CI95] |
|---|---|
| Biên độ | −0,144 [−0,231; −0,077] |
| Dải động | −0,060 [−0,098; −0,027] |
| Cân bằng tần số | −0,087 [−0,143; −0,039] |
| Nhiều suy giảm kết hợp | −0,290 [−0,407; −0,187] |
| Âm vang | −0,261 [−0,307; −0,216] |
| Không gian stereo | 0,045 [0,023; 0,068] |

Năm nhóm có S − Cv âm; stereo dương nhỏ. Đây là đối chứng mô tả cho nguồn gây lỗi, không phải prevalence hoặc kết luận riêng về một lỗi do generator.

Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners.

## 17/11/2026 09:23 VN — kiểm đếm stereo từ các bảng đã chấm
Đã kiểm hash audit Kaggle: 32/32 nguồn stereo có sai số stereo SonicMaster thấp hơn VAE-only, đồng thời Mel-SSIM/ViSQOL thấp hơn và KL cao hơn; đúng ở từng miền 16/16. Chỉ đếm metadata W3 hiện có; không chấm lại, fit ngưỡng hoặc chọn phương pháp. Evidence: `outputs/v25/jobs/w3-aggregate-description-r1/collected/w3-description/result.json`, SHA `096250cbe28f8d5e498c802649a7b7545dcdc33d584ea3706485b448d3286dfd`.
