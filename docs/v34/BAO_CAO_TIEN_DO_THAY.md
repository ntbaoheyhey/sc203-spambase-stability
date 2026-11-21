Trên tập khoanh vùng lịch sử, cả đường qua VAE lẫn bước phục hồi latent đều làm thay đổi giọng hát vượt sàn đo của ba bộ tách. Trên hai nguồn DEV_FIT có giọng, cả hai cách tách rồi phục hồi D3 đều giảm Multi-Mel-SNR của giọng so với SonicMaster và dừng theo luật thử nghiệm. Trên 32 nguồn DEV_FIT, E3 đạt fidelity cao hơn đối chứng dùng S khi cả hai cùng chạy ở w=1. Lợi ích riêng của X ở cùng chất lượng cảm nhận dự đoán vẫn chưa xác lập vì hai hệ chỉ ghép được PQ trong một phần lượt lấy mẫu.

# Báo cáo tiến độ gửi thầy Triết và anh Minh Quân

Cập nhật sáng 21/11/2026, giờ Việt Nam. G1 của phương pháp mới chưa mở.

## Phần I · Theo định hướng của thầy Triết và anh Minh Quân

**Giọng thay đổi ở đâu?** Theo đề nghị của anh Quân, nhóm giữ cùng đoạn nhạc và lần lượt tách giọng từ bản lỗi X, bản sạch C, bản sạch qua một vòng VAE Cv = D(E(C)) và đầu ra SonicMaster S. Ba bộ tách là HTDemucs, SCNet-small và Mel-Band RoFormer. Phép khoanh vùng đã qua cổng lịch sử trên test60 giữ riêng, gồm 60 nguồn, trong đó 48 nguồn có giọng là quần thể chính và 12 nguồn không giọng là đối chứng. Các nguồn này thuộc phần test chính thức, ngoài TRAIN của SonicMaster. Nhóm đã từng tiếp xúc với chúng trong panel lịch sử và chỉ trích kết quả đã khóa của phép khoanh vùng. [Diễn giải đã khóa](../v32/LOCALISATION_INTERPRETATION.md) · [Phép tính độc lập của C3](../v32/C3_TEST60_INTAKE.md)

| Bộ tách · đã qua cổng khoanh vùng, n = 48 nguồn có giọng | Khoảng cách A giữa Cv và C | Khoảng cách B giữa S và Cv | Sàn separator F | Hiệu ghép A − B [CI95] |
|---|---:|---:|---:|---:|
| HTDemucs | 0,705 | 0,698 | 0,262 | +0,007 [−0,058, +0,072] |
| SCNet-small | 0,703 | 0,707 | 0,250 | −0,004 [−0,074, +0,064] |
| Mel-Band RoFormer | 0,723 | 0,701 | 0,266 | +0,022 [−0,043, +0,086] |

Khoảng cách được đo giữa hai giọng do cùng một mô hình tách. Cả A và B đều vượt F ở cả ba bộ tách. CI95 của A − B đều chứa 0, nên phép đo chưa xác định được tầng trội. Thiết kế này cũng chưa cho phép nói VAE gây đúng một nửa cảm giác “robot”.

**Tách giọng rồi phục hồi có giúp không?** Method B đi theo nhánh N của luật đã đăng ký do phép khoanh vùng chưa xác định được tầng trội. Nhóm đóng nhánh trước khi fit ứng viên. Trong phép thử D3, SEP_SM phục hồi riêng giọng và nhạc đệm rồi cộng lại. SEP_SM_V thay phần giọng của S bằng giọng phục hồi riêng. C3 đã so bản phối và giọng do HTDemucs tách với SonicMaster trên 14 cặp thuộc hai nguồn vocal của DEV_FIT. Mỗi nguồn có bảy biến thể. [Kết quả Method B](../lanes/c2/NEGATIVE_REPORT.md) · [Thiết kế D3](../lanes/c4/BASELINE_PLAN_v33.md)

| D3 thăm dò, hiệu so với S | Nguồn / cặp | Δ Multi-Mel-SNR giọng, dB [CI95] | Δ Audiobox PQ bản phối [CI95] | Δ ViSQOL bản phối [CI95] | Quyết định |
|---|---:|---:|---:|---:|---|
| SEP_SM | 2 / 14 | −1,37471 [−2,21197 đến −0,53746] | +0,04298 [−0,07421 đến +0,16018] | −0,12496 [−0,20924 đến −0,04067] | KILL |
| SEP_SM_V | 2 / 14 | −1,67941 [−3,12169 đến −0,23713] | +0,13517 [+0,01860 đến +0,25174] | −0,09238 [−0,16745 đến −0,01731] | KILL |

Luật D3 yêu cầu đồng thời ΔPQ trung bình của bản phối ≥ −0,05 và cận dưới CI95 của ΔMulti-Mel-SNR giọng > 0. Cả hai cách phối đạt điều kiện PQ. Với mỗi cách phối, chỉ số của giọng giảm ở cả hai nguồn, nên cả hai nhận **KILL**. C3 lấy mẫu lại theo nguồn 10.000 lượt. Với hai nguồn độc lập, hai cận CI95 pointwise bằng hai hiệu quan sát theo nguồn. Kết luận áp dụng cho hai cấu hình D3 trên probe này. Hướng IAD tiếp tục theo G1. [Hai điều kiện D3 của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-vocal-r1/d3_joint.csv) · [Hiệu trên từng nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-vocal-r1/d3_joint_sources.csv) · [ViSQOL của bản phối](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-mix-r1/d3_mix_paired.csv)

**Tập trung vào vài loại lỗi.** Nhóm khóa bốn loại trước khi đọc kết quả IAD theo loại. Dark và xband kiểm phần âm sắc giọng còn trong hỗn hợp; compression kiểm diễn biến cường độ giọng và nền; volume kiểm khả năng giữ chi tiết khi mức âm tuyệt đối mơ hồ. Nhóm giữ thêm panel giọng hát theo nhãn nguồn. Trong DEV_FIT32 có 26 nguồn mang lỗi FOCUS và 17 nguồn có giọng; hợp có 28 nguồn. Trong DEV_GATE và CONFIRM, hợp tương ứng có 256 và 522 nguồn đủ điều kiện theo manifest. Đây là số nguồn có sẵn, chưa phải cỡ mẫu đã chấm. [FOCUS và lý do loại các lỗi khác](FOCUS_v34.md)

## Phần II · Mở rộng của nhóm

**Từ VAE đến IAD.** Trong Phase R đã khóa (thăm dò cho D1, n=100 nguồn TRAIN), codec chiếm 97,87% [CI95 97,20%, 98,46%] của phép phân rã độ hụt Mel-SSIM trên toàn bản phối. Tỷ lệ này khác đại lượng khoảng cách giọng của test60. [Bảng Phase R trên TRAIN](../v22/PHASE_R_FINAL.md)

Vì sai khác đã xuất hiện ở đầu ra VAE, nhóm thử đưa thông tin còn trong X vào một adapter nhỏ ở decoder trong khi đóng băng hệ thống nền. E2 dùng latent từ bản sạch để hỏi decoder có khả năng tận dụng thông tin này hay không. E3 dùng latent SonicMaster dự đoán để kiểm phép phục hồi có thể triển khai. DEV_FIT32 gồm bốn nguồn E2 ban đầu và 28 nguồn bổ sung, mỗi nguồn có bảy biến thể. Cả 32 đều thuộc danh mục huấn luyện của SonicMaster. C2 đã tạo 1.120 waveform E3 cho 224 cặp và năm mức w. C3 đã chấm đủ Audiobox PQ, Mel-SSIM và Multi-Mel-SNR của E3 trên cả 32 nguồn. [Bản giao E3](../../outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json)

| Kết quả thăm dò | Số nguồn | Hiệu trung bình [CI95 theo nguồn] |
|---|---:|---|
| SonicMaster S trừ đầu vào X, Audiobox PQ | 32 | +0,586 [+0,387, +0,761] |
| Cùng phép so, Mel-SSIM | 32 | −0,1540 [−0,1745, −0,1320] |
| Cùng phép so, Multi-Mel-SNR | 32 | −3,902 dB [−5,577, −2,205] |
| SonicMaster S trừ bản sạch C, Audiobox PQ | 32 | −0,228 [−0,418, −0,097] |
| Blend α=0,2 trừ S, Mel-SSIM | 32 | +0,0292 [+0,0238, +0,0352] |
| Cùng phép so, Multi-Mel-SNR | 32 | +0,512 dB [+0,350, +0,671] |
| Cùng phép so, Audiobox PQ | 4 | −0,132 [−0,254, −0,035] |
| Vòng codec của X trừ S, FAD-CLAP (thấp tốt hơn) | 4 | +0,311 [+0,074, +0,578] |
| IAD oracle w=1 trừ DFT0 oracle, Mel-SSIM | 4 | +0,0678 [+0,0512, +0,0844] |
| Cùng phép so, Multi-Mel-SNR | 4 | +0,666 dB [−0,046, +1,319] |

Trên 32 nguồn, SonicMaster cho PQ cao hơn X, trong khi X gần bản sạch hơn theo cả hai metric fidelity. Các điểm PQ trung bình của C, X, Cv_FLOAT và S lần lượt là 7,864, 7,049, 6,970 và 7,636. Đây là lý do so hai hệ tại cùng PQ. [Điểm và CI95](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-refpq-summary-r1/arm_summary.csv) · [Hiệu ghép theo nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-refpq-summary-r1/e0_baseline_spread.csv)

Trên đúng bốn nguồn E2, ba mức w nằm trong miền PQ đã đo của blend. Khi nội suy các trung bình ở cùng PQ, IAD cao hơn blend khoảng 0,062–0,065 Mel-SSIM và 4,58–4,83 dB Multi-Mel-SNR. C3 đã tính lại từ output gốc. Ở w=1, toàn bộ 10.000 draw đều có điểm giao: hiệu Mel-SSIM +0,0622 [CI95 +0,0144, +0,1007] và Multi-Mel-SNR +4,834 dB [+2,774, +7,338], n=4 nguồn. Ở w=0,50 và 0,75 lần lượt có 1.239 và 34 draw mất giao, nên chưa có CI95 đầy đủ. Đây là khoảng pointwise, thăm dò. Ở PQ trung bình của M1, IAD oracle nhỉnh hơn về Multi-Mel-SNR nhưng thấp hơn nhẹ về Mel-SSIM (n=4, nội suy, chưa có CI95 của hiệu). DFT0 oracle đạt PQ cao hơn miền PQ của đường IAD oracle. Với latent dự đoán, nhóm đánh giá E3 bằng blend tại cùng PQ, DFT0 thực dụng và IAD-S cùng kiến trúc. [Bảng P1 và CI95 từng tọa độ](P1_PARETO.md) · [FAD-CLAP baseline, thiết kế paired_variants](../../outputs/lanes/c3/devfit32_v34/fad_e2_reference.csv) · [So ghép E2 với DFT0](../v33/E2_REVIEW.md)

**E3 với latent dự đoán.** Khi so E3 ở w=1 với SonicMaster trên 32 nguồn DEV_FIT (224 cặp), cả hai thước đo fidelity tăng, còn Audiobox PQ giảm. Bảng dưới ghi hiệu E3 trừ hệ so sánh, với CI95 theo nguồn. Tất cả đều là kết quả thăm dò.

| Hệ so sánh và quần thể tại w=1 | Nguồn / cặp | Δ Mel-SSIM [CI95] | Δ Multi-Mel-SNR, dB [CI95] | Δ Audiobox PQ [CI95] |
|---|---:|---:|---:|---:|
| S, toàn DEV_FIT32 | 32 / 224 | +0,14525 [+0,12772 đến +0,16138] | +0,634 [+0,302 đến +0,978] | −0,16773 [−0,26043 đến −0,06742] |
| S, hợp FOCUS/vocal | 28 / 140 | +0,14053 [+0,11689 đến +0,16403] | +0,828 [+0,386 đến +1,320] | −0,14025 [−0,25013 đến −0,02722] |
| Blend ở PQ khớp, nguồn đủ lưới | 4 / 28 | +0,08678 [+0,02799 đến +0,13583] | +0,977 [+0,282 đến +1,886] | Khớp tại PQ 7,072 |
| Blend ở PQ khớp, các biến thể FOCUS/vocal của bốn nguồn đó | 4 / 18 | +0,08083 [+0,02438 đến +0,14594] | +1,073 [+0,638 đến +2,647] | Khớp theo panel |

Chỉ bốn nguồn có đủ 11 mức blend. Ở w=1, cả 10.000 lượt bootstrap của hai phép ghép bốn nguồn đều có giao. Trên toàn bộ 32 nguồn, PQ của E3 nằm giữa hai đầu S và X ở 9.992/10.000 lượt tại w=1. Trên hợp FOCUS/vocal, con số này là 9.915/10.000 lượt. Đếm hai đầu cho biết số lượt tối thiểu có giao. Nội điểm còn quyết định vị trí giao, fidelity tại đó và số lượt thực sự thiếu giao. [Hiệu E3 trừ blend](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_paired.csv) · [Số đếm hai đầu ở năm mức w](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e0-pq-support32-r1/e3_pq_support.csv)

So trực tiếp với M1 tại w=1, E3 tăng Mel-SSIM +0,02588 [CI95 +0,00735 đến +0,04514] và giảm Multi-Mel-SNR −3,41624 dB [−5,10691 đến −1,69293] trên 32 nguồn, 224 cặp. Phép so PQ cùng hai hệ mới có bốn nguồn, 28 cặp, với hiệu −0,09766 [−0,36967 đến +0,14324]. Hai metric fidelity xếp thứ tự E3 và M1 khác nhau. [Hiệu theo metric và độ phủ từng hệ](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_paired.csv)

**Đánh đổi trên các lỗi FOCUS.** Với 28 nguồn, KL thô của E3 trừ S ở w=0,75 là +0,000595 [CI95 +0,000433 đến +0,000775] và ở w=1 là +0,000825 [+0,000610 đến +0,001058]. Cả hai khoảng đều nằm trên biên lập kế hoạch +0,0002743315. C3 đã tính lại 21 ước lượng từ dữ liệu scalar gốc, gồm đường E3, các hiệu ở w=1 so với S, hai hiệu KL này và sai số xband ở w=1. Ở w=0,25, hiệu KL là +0,000078 [+0,000038 đến +0,000120]. Riêng với xband đơn lỗi (8 nguồn, 9 cặp), sai số cosin tăng +0,01442 [+0,00451 đến +0,02921] ở w=1. Biên xband +0,005076 nằm trong khoảng này. Kết quả đặt giới hạn cho cách diễn giải phần tăng fidelity. [Sai số theo loại đã khóa](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_type_errors.csv) · [Kết quả E3 đã tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar-k4-r1/scalar_k4.csv) · [Bốn loại và năm mức w trong P1](P1_PARETO.md)

**Decoder có dùng chi tiết của bản nhạc đầu vào?** Nhóm giữ nguyên latent đích, checkpoint và mức w của E3, rồi thay riêng X bằng một bản nhạc khác. C3 so hai đầu ra trên 224 cặp thuộc 32 nguồn đã thấy trong TRAIN của SonicMaster. Ở w=0, cả ba hiệu đo bằng 0. Ở cả bốn mức w dương, đầu ra dùng X sai tiến gần bản lỗi của bài cho hơn và xa bản sạch của bài đích hơn.

C3 đã tính lại từ đầu ra gốc cả 15 ước lượng trên toàn bộ 32 nguồn, gồm trung bình và hai cận CI95 tại từng mức w. Tại w=1 (thăm dò, n=32), so với E3 dùng đúng X, MSE của IAD-shuffle tới X nguồn cho giảm 0,03585 (hiệu −0,03585, CI95 từ −0,04325 đến −0,02880). MSE tới bản sạch đích tăng 0,00600 [CI95 +0,00395, +0,00846]. Hệ số chiếu của thay đổi đầu ra lên hướng chênh lệch giữa hai X bằng 0,671 [0,342, 1,132]. Hệ số này đo độ dịch theo một hướng trong tín hiệu và có thể vượt 1. CI95 được tính riêng cho từng w bằng cách lấy mẫu theo nguồn đích, giữ cố định hoán vị nguồn cho. Kết quả cho thấy đầu ra bám thông tin riêng của X được đưa vào. [Bảng K4 cho cả năm mức w](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-donor-k4-r1/donor_k4.csv) · [Bảng 3 trong bản thảo nội bộ](../../paper/v33/main.pdf#page=5)

C2 xét riêng bảy cặp shuffle mà bài đích và bài cho có cùng tập nhãn lỗi (bảy nguồn đích, thăm dò). Tại w=1, sai số tới X của bài cho giảm ở cả bảy cặp, ΔMSE trung bình −0,04812 [CI95 −0,08421 đến −0,01727]. Sai số tới bản sạch đích thay đổi +0,00389 [−0,00318 đến +0,01223]. Việc giữ cùng nhãn lỗi vẫn cho thấy đầu ra dịch về bài cho. Độ bất định trên bảy nguồn còn lớn khi xét fidelity tới bản sạch. Các khoảng này dùng cùng một hoán vị nguồn cho. [Phân tích theo nhãn của C2](../../outputs/lanes/c2/v34_shuffle_label_overlap.csv)

**Thông tin riêng của X có cải thiện phục hồi ở cùng PQ không?** IAD-S dùng cùng kiến trúc và cách huấn luyện với E3 (2.000 bước trên 147 nguồn), với đặc trưng mã hóa lại từ S. E3, IAD-S và shuffle mỗi hệ có 1.120 waveform trên cùng 32 nguồn, 224 cặp và năm mức w. Ở cùng w=0, cả hai đối chứng trùng PCM với E3 trên 224/224 cặp. Khi cho phép ghép khác w, đường IAD-S có thể cắt cùng mức PQ ở nhiều vị trí. C3 lấy fidelity cao nhất của đối chứng tại các giao điểm cho từng metric. [Thiết kế IAD-S của C2](../../outputs/lanes/c2/requests/v34_iads_devfit32_full.json)

| E3 đúng X trừ IAD-S, thăm dò | Nguồn / cặp | Δ Mel-SSIM [CI95] | Δ Multi-Mel-SNR, dB [CI95] | ΔPQ hoặc số lượt khớp PQ |
|---|---:|---:|---:|---|
| Cùng w=1, DEV_FIT32 | 32 / 224 | +0,13725 [+0,12024 đến +0,15271] | +0,6364 [+0,3842 đến +0,9027] | −0,10115 [−0,22810 đến +0,02962] |
| Cùng w=1, FOCUS/vocal | 28 / 140 | +0,13334 [+0,11032 đến +0,15592] | +0,8647 [+0,5222 đến +1,2592] | −0,08094 [−0,22588 đến +0,06737] |
| Tại PQ của E3 w=0,25, DEV_FIT32 | 32 / 224 | +0,03883 [+0,03228 đến +0,04746] | +0,53714 [+0,41553 đến +0,67202] | 8.701/10.000 |
| Tại PQ của E3 w=0,25, FOCUS/vocal | 28 / 140 | +0,03294 [+0,02645 đến +0,04165] | +0,56102 [+0,39634 đến +0,75309] | 7.586/10.000 |

Hai hàng cùng w dùng CI95 pointwise trên toàn bộ lượt lấy mẫu nguồn. Hai hàng ghép PQ báo hiệu tại PQ trung bình quan sát được. CI95 của chúng có điều kiện trên các lượt tìm được điểm giao. Tại w=0,75 và 1, PQ trung bình của E3 nằm ngoài đường IAD-S trên cả hai quần thể. Ở mọi w dương đều có lượt thiếu giao. Kết quả vì vậy chưa đủ để quy phần cải thiện phục hồi tại cùng PQ cho thông tin riêng trong X. C3 đã tính lại 26 ước lượng từ đầu ra gốc. [Kết quả tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-iads-k4-r1/iad_s_k4.csv) · [Độ phủ tại từng w](P1_PARETO.md)

Riêng với EQ đa dải (xband) đơn lỗi, E3 tăng fidelity và cũng làm tăng sai số phổ so với IAD-S. Trên tám nguồn, chín cặp ở cùng w=0,25, hiệu E3 trừ IAD-S là +0,04945 Mel-SSIM [CI95 +0,03125 đến +0,06824], +0,45643 dB Multi-Mel-SNR [+0,02237 đến +1,00131] và +0,00343 sai số cosin [+0,00050 đến +0,00860]. Hiệu PQ là −0,00372 [−0,02519 đến +0,01816]. Đây là các khoảng pointwise theo nguồn ở cùng mức adapter. Luật G1 dùng sai số cosin E3 trừ S để kiểm biên +0,005076. [Hiệu fidelity và PQ theo nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_paired.csv) · [Sai số cosin của hai phép so](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_type_errors.csv)

Tại PQ trung bình 8,00146 của E3 w=0,25 trên tám nguồn đó, C2 nội suy đường IAD-S được w=0,28454. Hiệu điểm là +0,04905 Mel-SSIM và +0,45516 dB. Bảng này chưa ước lượng CI95 khi ghép lại PQ theo từng lượt lấy mẫu nguồn. Ở w=0,75 và 1, PQ trung bình của E3 cao hơn điểm cao nhất trên đường IAD-S của riêng xband. Nếu đường blend đủ 32 nguồn dẫn đến vòng thiết kế thứ hai, C2 ưu tiên so adapter nhận nhãn lỗi với cùng adapter nhận vector 0, giữ cố định nhánh vocal và hàm mất mát. Điểm vận hành vẫn mở. [Nội suy theo trung bình của C2](../../outputs/lanes/c2/v34_xband_iads_matched_means.csv) · [Thiết kế phép so H-C1](../lanes/c2/IAD_DESIGN.md)

**Chất lượng của E3 theo FAD-CLAP.** Chỉ số này đo khoảng cách giữa phân phối đặc trưng của các bản phối phục hồi và bản sạch. Trên hợp FOCUS/vocal (thăm dò, 28 nguồn, 140 cặp), FAD của E3 trừ S ở w=0,25 là −0,05600 [CI95 −0,10373 đến −0,01555]. Ở w=1, hiệu là +0,00227 [−0,03004 đến +0,03590]. Khoảng này còn tương thích với mức xấu đi vượt biên lập kế hoạch +0,02. Ngay khi adapter tắt, hiệu ở w=0 đã là −0,05193 [−0,07717 đến −0,02179]. C2 đã so waveform trên 32 nguồn, 224 cặp. Khi tắt adapter, RMS trung bình so với S FLOAT là 9,23×10⁻⁸ [CI95 7,49×10⁻⁸ đến 1,11×10⁻⁷]. So với S PCM16, RMS là 1,760×10⁻⁵ [1,756×10⁻⁵ đến 1,761×10⁻⁵]. C3 đã tái lập 15 hiệu so với S từ embedding gốc và ước lượng thêm 12 hiệu so với E3 tắt adapter trong cùng lượt lấy mẫu. Trên FOCUS/vocal, FAD ở w=0,25 trừ w=0 là −0,00407 [CI95 −0,03970 đến +0,01790], còn w=1 trừ w=0 là +0,05421 [+0,00785 đến +0,09867]. Việc đổi bản xuất đã tái hiện chênh lệch CLAP trên clip có chênh vector lớn nhất trong 224 cặp. Hai clip chẩn đoán được chọn có chủ đích, nên chưa cho biết riêng đóng góp của cách xuất vào FAD của toàn tập. [Phép đo waveform của C2](../v33/PRECISION_AND_EXPORT.md) [Năm mức w trên ba quần thể](P1_PARETO.md) · [Hai hệ tham chiếu FAD và CI95](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-fad-k4-r1/fad_k4.csv)

Các số xband ở trên thuộc E3 dùng latent dự đoán. Ở pilot E2 dùng latent sạch, biến thể đơn đúng mask chỉ có một nguồn cho dark, một cho comp, hai cho xband và hai cho volume. Kiểm định tương tác theo loại vẫn cần panel đã khóa. [Bảng với mask đã khóa](../../outputs/lanes/c3/devfit32_v34/focus_scores.csv)

**Đo lại giọng và xác nhận.** C3 đã định nghĩa đầu ra IAD như phiên bản thứ năm. Với từng separator, lấy mức giảm khoảng cách giọng từ S đến đầu ra mới, chia cho khoảng cách S còn vượt sàn F. Báo tử, mẫu, khoảng cách Cv sạch và CI theo nguồn; mẫu gần 0 thì giữ hiệu tuyệt đối và đánh dấu tỷ lệ không xác định theo quy tắc đã viết. Chỉ số này theo dõi phần sai khác của bản phục hồi có thể lấy lại. Để hỏi riêng tầng VAE, phép so bổ trợ giữ cùng latent sạch và đối chiếu giọng từ decoder gốc với giọng từ IAD oracle. Lượt vocal thứ hai đã tạo 333/1.323 khoảng cách dự kiến. Với cả ba separator, mới một nguồn đủ bảy biến thể cho contrast với Cv sạch. Nhóm chưa có CI95 theo nguồn cho tỷ lệ lấy lại. [Contrast vocal cùng latent sạch](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-panel-r2/oracle_vocal_summary.csv) [Định nghĩa endpoint vocal của C3](../lanes/c3/VOCAL_ENDPOINT_v34.md)

E0 trên hợp FOCUS/vocal hiện có cả fidelity và PQ tham chiếu cho 28 nguồn. Với S trừ C, hiệu PQ là −0,239 [CI95 −0,446, −0,098]. Các contrast PQ giữa IAD oracle, DFT0 oracle và nội điểm blend mới có bốn nguồn. [Bảng đúng quần thể FOCUS](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-refpq-summary-r1/focus_scores.csv)

Với biên PQ thăm dò −0,05 và phương sai lấy từ blend, C3 ước tính riêng phép kiểm PQ cần 90 nguồn nếu hai hệ ngang PQ, hoặc 350 nếu IAD thấp hơn 0,025; chỉ có 256 nguồn đủ điều kiện trong DEV_GATE. Đây là kịch bản lập kế hoạch, chưa phải cỡ mẫu chốt. Bốn biên riêng cho lỗi FOCUS đã được tính từ baseline theo quy tắc giữ 90% mức hiệu chỉnh có căn cứ của SonicMaster. [E0 trên đúng quần thể](../lanes/c3/E0_DEV_FIT32_v34.md)

Khi tính chung bốn phép so fidelity và thêm PQ không kém hơn DFT0, mô phỏng trên pilot oracle cho xác suất qua khoảng 18–29% ở cả 256 nguồn, tùy mức w trong miền PQ. Bốn nguồn dùng để ước lượng phương sai, còn 256 là cỡ mẫu giả lập. Các biên theo loại, FAD, KL và ViSQOL chưa được đưa vào xác suất này. Vì vậy nhóm chưa dùng mốc 90 nguồn để mở G1. [Mô phỏng E0](../../outputs/lanes/c3/devfit32_v34/matched_power.csv)

Số nguồn có **lỗi EQ đa dải (xband)** có thể quyết định tính khả thi của G1. Trên tám nguồn DEV_FIT có lỗi này (chín cặp), ở w=0,25 sai số cosin E3 trừ S là +0,004317 [CI95 +0,000466 đến +0,011533]. Biên cho phép là +0,005076. Nếu hai hệ có cùng sai số trung bình thật và độ lệch chuẩn giữa nguồn lặp lại như ở DEV_FIT, riêng phép kiểm xband cần 41 trong 84 nguồn GATE đủ điều kiện để đạt power 80%. Ở cùng 84 nguồn, power mô hình là 98,9% nếu hai hệ ngang sai số, và 5,9% nếu hiệu thật bằng hiệu trung bình quan sát ở DEV_FIT. Tám nguồn cho ước lượng độ phân tán còn rộng. Nhóm vẫn cần số giả lập khả năng đạt đồng thời cả luật trước khi chọn cỡ mẫu. [Cỡ mẫu theo từng loại và các giả định](../v33/G1_RULE.md#cỡ-mẫu-cho-từng-điều-kiện-ni-theo-loại-lỗi) · [Số đo xband của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_type_errors.csv)

C3 đã chuẩn bị được 94/100 bài EXT theo tiêu chí đoạn dài 30 giây. Trong 40 bài MedleyDB có điều khoản nghiên cứu phi thương mại đã ghi theo bài, bốn bài trùng tên đều khác nghệ sĩ ở mọi ứng viên TRAIN đã đối chiếu. Trên toàn bộ EXT, 10/11 cặp trùng tên đã xác định được nghệ sĩ và đều khác. James May – On The Line còn một ứng viên chưa rõ nghệ sĩ. Với 54 bài DSD, nhóm còn cần xác nhận quyền dùng cho nghiên cứu. Việc đối chiếu tên của 23.500 nguồn TRAIN còn để ngỏ danh tính bản thu và độ phơi nhiễm của mô hình tiền huấn luyện. EXT chưa có điểm. [Đối chiếu theo từng bài và phạm vi sử dụng](../v33/EXT_SCOPE.md)

C1 đã ghi các biên không kém hơn và phép so blend ở PQ khớp. C3 đã giao hiệp phương sai của E3 trừ S trên 28 nguồn FOCUS cho Mel-SSIM, Multi-Mel-SNR, PQ và KL thô. Cỡ mẫu còn phụ thuộc vào lưới blend đủ nguồn, DFT0 thực dụng và xác suất đạt đồng thời các điều kiện trước khi khóa G1. Huấn luyện và DEV lấy từ những nguồn SonicMaster đã thấy. EXT chỉ dùng để đánh giá sau kiểm license; OFFICIAL chạy một lần khi có chữ ký F8. MUSHRA nhỏ với người ngoài nhóm dành cho hệ thống đã đóng băng ở cuối nghiên cứu. [Luật G1](../v33/G1_RULE.md) · [Kế hoạch nghe](../v33/MUSHRA_ANALYSIS_PLAN.md)
