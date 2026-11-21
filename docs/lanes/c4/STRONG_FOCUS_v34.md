Trên 16 nguồn và 17 cặp dark/xband đơn, DeepAFx-ST tăng Mel-SSIM so với S, đồng thời giảm Multi-Mel-SNR và Audiobox PQ. M1 đạt Mel-SSIM, Multi-Mel-SNR, Audiobox PQ và ViSQOL cao hơn DeepAFx-ST trên cùng 17 cặp.

C4 chọn **DeepAFx-ST với checkpoint Jamendo autodiff** cho hai lỗi EQ đơn trong FOCUS. Mô hình ước lượng tham số bộ lọc từ một bản phối và một tín hiệu tham chiếu. C4 đưa X vào xử lý và dùng S của cùng clip làm tham chiếu phong cách. So sánh này tính cả lợi thế có S, giống thông tin sẵn có cho M1 và BLEND.

## Cấu hình khóa trước khi chạy

- Mask FOCUS theo 0096927e26 trên DEV_FIT32. Dùng dark hoặc xband đơn, hidden_clipping bằng false. Có 8 nguồn/8 cặp dark và 8 nguồn/9 cặp xband, tổng 16 nguồn/17 cặp. Cả hai lỗi làm thay đổi đáp ứng EQ. Compressor attack/release và mất mức tuyệt đối của volume cần đối chứng khác. Ngân sách cho panel vocal riêng bằng 0.
- Mã Adobe ở 49bd0c88f3a0ad8b9c45f88200b4caa74952c43d. Dùng đúng checkpoint Jamendo autodiff từ release v0.1.0, epoch 362, step 1210241. Code và model dùng Adobe Research License cho nghiên cứu phi thương mại. [Kho phát hành](https://github.com/adobe-research/DeepAFx-ST/releases/tag/v0.1.0) · [Giấy phép](https://github.com/adobe-research/DeepAFx-ST/blob/49bd0c88f3a0ad8b9c45f88200b4caa74952c43d/LICENSE)
- Encoder nhận mid của năm giây đầu mỗi clip, resample về 24 kHz và chuẩn hóa peak riêng đến −12 dBFS cho đường điều khiển. Encoder, controller và toàn chuỗi EQ/compressor dùng trọng số cố định. Cùng một vector tham số xử lý hai kênh X suốt 30 giây ở 44,1 kHz. Ghi FLOAT stereo và chấm support [0, 1320960). Không đưa C hoặc score vào render. [Mã inference của tác giả](https://github.com/adobe-research/DeepAFx-ST/blob/49bd0c88f3a0ad8b9c45f88200b4caa74952c43d/scripts/process.py)
- Lưới có một cấu hình, seed 0, không fit hay huấn luyện. Dự toán một phiên tối đa 30 phút trên T4 đôi, tối đa 1 GPU-giờ được cấp. Nếu gặp lỗi hạ tầng có thể nối tiếp phần thiếu, giữ nguyên mã số học và ghi từng attempt. Không chọn checkpoint, gain hay đoạn theo kết quả.
- C3 chấm song song fidelity và quality theo nguồn với X, S, M1 và BLEND trên chính 17 cặp. Ghi đủ kết quả bất lợi. DEV_FIT nằm trong nguồn SonicMaster đã thấy khi huấn luyện.

DeepAFx-ST đã render đủ 17/17 cặp. Worker mất 66,85 giây trên phiên 2 T4 (0,03714 GPU-giờ được cấp). Checkpoint lấy từ release có SHA256 ac495c725982098046440aef7eb8b2d8401bd4519959a9fd33713c0bed19f143. C4-v34-004 đã giao yêu cầu cho C3. Các số ở đây đo phạm vi và chi phí render. [Kết quả job](../../../outputs/lanes/c4/jobs/c4-v34-deepafx-eq16-r1/collected/c4-v34/result.json)

## Điểm trên 16 nguồn EQ

C3 cân đều nguồn sau khi chọn 17 biến thể đơn lỗi. Mỗi cột là hiệu DeepAFx-ST trừ từng đối chứng tại điểm vận hành đã đo trên đủ 16 nguồn/17 cặp. Các ngoặc vuông là CI95 pointwise, bootstrap theo nguồn 10.000 lượt với seed 20261120.

| Metric | EQ trừ S | EQ trừ X | EQ trừ M1 |
|---|---:|---:|---:|
| Mel-SSIM | +0,24610 [+0,19557 đến +0,29251] | −0,01025 [−0,02130 đến +0,00109] | −0,03096 [−0,04153 đến −0,02109] |
| Multi-Mel-SNR (dB) | −4,299 [−6,986 đến −1,677] | −7,125 [−12,381 đến −2,455] | −9,327 [−14,981 đến −4,360] |
| LSD (dB) | −5,493 [−7,403 đến −3,587] | +0,158 [−0,846 đến +1,159] | +0,964 [−0,254 đến +2,160] |
| KL thô | +0,00306 [+0,00173 đến +0,00443] | −0,00038 [−0,00144 đến +0,00065] | +0,00057 [−0,00039 đến +0,00153] |
| Audiobox PQ | −0,16949 [−0,29531 đến −0,04320] | −0,18623 [−0,25347 đến −0,12331] | −0,16790 [−0,23485 đến −0,10938] |
| ViSQOL | +0,07283 [−0,11593 đến +0,25642] | −0,01860 [−0,10047 đến +0,08041] | −0,23023 [−0,30524 đến −0,15889] |
| FAD-CLAP | −0,30741 [−0,39432 đến −0,22924] | +0,02160 [−0,00515 đến +0,05235] | +0,06100 [+0,03515 đến +0,09578] |

EQ hạ FAD-CLAP so với S, trong khi Audiobox PQ cũng giảm. Riêng trên xband, sai số cosin của EQ tăng 0,11611 [CI95 +0,05460 đến +0,17873] so với S ở 8 nguồn/9 cặp. [Hiệu ghép và sai số theo loại](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fcf9785f6768863e2c510d4fad1aee32c4f1309f/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-blend16-r1/focus_eq_summary.csv) · [FAD-CLAP](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fcf9785f6768863e2c510d4fad1aee32c4f1309f/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-blend16-r1/focus_eq_fad.csv)

## BLEND ở PQ của DeepAFx-ST

Trên cả ba panel, PQ trung bình của EQ nằm ngoài miền của đường BLEND 16 mức. Vì vậy C3 để trống ước lượng điểm cho hiệu Mel-SSIM và Multi-Mel-SNR ở PQ khớp. Số lượt giao cho biết mức độ hỗ trợ của phép so sánh.

| Panel | Nguồn/cặp | PQ đích | Lượt có giao / 10.000 | Lượt thiếu giao |
|---|---:|---:|---:|---:|
| dark và xband | 16 / 17 | 7,72863 | 39 | 9.961 |
| dark | 8 / 8 | 7,63677 | 656 | 9.344 |
| xband | 8 / 9 | 7,82049 | 93 | 9.907 |

C3-v34-099 đã ghép đủ 16 nguồn với lưới khóa ở 314f0566aa. [Bảng PQ khớp](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fcf9785f6768863e2c510d4fad1aee32c4f1309f/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-blend16-r1/focus_eq_summary.csv)

## Stem vocal trên chín biến thể EQ

Cùng chín nguồn/chín cặp, stem EQ gần stem tham chiếu C hơn S và xa C hơn M1 theo cả ba separator. Khoảng cách dùng stem do từng separator tách từ C. CI95 của các hiệu được lấy mẫu lại theo nguồn.

| Separator | d(EQ) − d(S) [CI95] | d(EQ) − d(M1) [CI95] |
|---|---:|---:|
| HTDemucs | −0,20050 [−0,37855 đến −0,01675] | +0,25061 [+0,08615 đến +0,40031] |
| SCNet-small | −0,19894 [−0,36627 đến −0,01835] | +0,26081 [+0,08173 đến +0,42466] |
| Mel-Band RoFormer | −0,20613 [−0,37886 đến −0,02815] | +0,25051 [+0,08601 đến +0,39375] |

C3-v34-096 đã giao đủ ba phép tách trên panel EQ có giọng. [Khoảng cách ghép theo separator](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/799188d584da6fb06953b217f37f1061cfe92f20/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-joint17-r1/vocal_focus_eq.csv)
