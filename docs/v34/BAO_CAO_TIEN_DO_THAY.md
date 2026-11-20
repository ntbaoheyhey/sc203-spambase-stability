Trên tập khoanh vùng lịch sử, cả đường qua VAE lẫn bước phục hồi latent đều làm thay đổi giọng hát vượt sàn đo của ba bộ tách. Kết quả này dẫn nhóm tới một thử nghiệm ở decoder. Lợi ích của phương pháp mới trên nhạc được phục hồi thực tế vẫn là câu hỏi mở.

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

**Tách giọng rồi phục hồi có giúp không?** Method B đi theo nhánh N của luật đã đăng ký vì không xác định được tầng trội. Nhóm đóng nhánh đó trước khi fit ứng viên, nên không có hiệu số Method B so với baseline. D3 là phép thử trực tiếp khác, đã tạo hai hệ thống tách–phục hồi trên 14 cặp thuộc hai nguồn vocal, ở mức thăm dò. Với D3, kết luận cần cả fidelity của giọng và PQ của bản phối. Lúc lập bảng, nhóm chưa có đủ hiệu ghép và CI95 cho hai điều kiện đó. [Kết quả Method B](../lanes/c2/NEGATIVE_REPORT.md) · [Thử nghiệm D3](../lanes/c4/D3_PROBE_NOTE.md)

**Tập trung vào vài loại lỗi.** Nhóm khóa bốn loại trước khi đọc kết quả IAD theo loại. Dark và xband kiểm phần âm sắc giọng còn trong hỗn hợp; compression kiểm diễn biến cường độ giọng và nền; volume kiểm khả năng giữ chi tiết khi mức âm tuyệt đối mơ hồ. Nhóm giữ thêm panel giọng hát theo nhãn nguồn. Trong DEV_FIT32 có 26 nguồn mang lỗi FOCUS và 17 nguồn có giọng; hợp có 28 nguồn. Trong DEV_GATE và CONFIRM, hợp tương ứng có 256 và 522 nguồn đủ điều kiện theo manifest. Đây là số nguồn có sẵn, chưa phải cỡ mẫu đã chấm. [FOCUS và lý do loại các lỗi khác](FOCUS_v34.md)

## Phần II · Mở rộng của nhóm

**Từ VAE đến IAD.** Trong Phase R đã khóa (thăm dò cho D1, n=100 nguồn TRAIN), codec chiếm 97,87% [CI95 97,20%, 98,46%] của phép phân rã độ hụt Mel-SSIM trên toàn bản phối. Tỷ lệ này khác đại lượng khoảng cách giọng của test60. [Bảng Phase R trên TRAIN](../v22/PHASE_R_FINAL.md)

Vì sai khác đã xuất hiện ở đầu ra VAE, nhóm thử đưa thông tin còn trong X vào một adapter nhỏ ở decoder trong khi đóng băng hệ thống nền. E2 dùng latent từ bản sạch để hỏi decoder có khả năng tận dụng thông tin này hay không. E3 dùng latent SonicMaster dự đoán để kiểm phép phục hồi có thể triển khai. C2 đã tạo đủ 1.120 waveform trên 224 cặp thuộc 32 nguồn (năm mức w) và chuyển yêu cầu chấm cho C3. C3 đã chấm đủ Audiobox PQ, Mel-SSIM và Multi-Mel-SNR của E3 trên cả 32 nguồn. [Bản giao E3](../../outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json)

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

Trên đúng bốn nguồn E2, ba mức w nằm trong miền PQ đã đo của blend. Khi nội suy các trung bình ở cùng PQ, IAD cao hơn blend khoảng 0,062–0,065 Mel-SSIM và 4,58–4,83 dB Multi-Mel-SNR. C3 đã tính lại từ output gốc. Ở w=1, toàn bộ 10.000 draw đều có điểm giao: hiệu Mel-SSIM +0,0622 [CI95 +0,0144, +0,1007] và Multi-Mel-SNR +4,834 dB [+2,774, +7,338], n=4 nguồn. Ở w=0,50 và 0,75 lần lượt có 1.239 và 34 draw mất giao, nên chưa có CI95 đầy đủ. Đây là khoảng pointwise, thăm dò. Ở PQ trung bình của M1, IAD oracle nhỉnh hơn về Multi-Mel-SNR nhưng thấp hơn nhẹ về Mel-SSIM (n=4, nội suy, chưa có CI95 của hiệu). DFT0 oracle đạt PQ cao hơn miền PQ của đường IAD oracle. Lợi ích trên hệ thực dụng còn cần phép so E3 với blend ở cùng PQ, với DFT0 theo biên chất lượng và với IAD-S cùng kiến trúc. [Bảng P1 và CI95 từng tọa độ](P1_PARETO.md) · [FAD-CLAP baseline, thiết kế paired_variants](../../outputs/lanes/c3/devfit32_v34/fad_e2_reference.csv) · [So ghép E2 với DFT0](../v33/E2_REVIEW.md)

**E3 với latent dự đoán.** Khi so E3 ở w=1 với SonicMaster trên 32 nguồn DEV_FIT (224 cặp), cả hai thước đo fidelity tăng, còn Audiobox PQ giảm. Bảng dưới ghi hiệu E3 trừ hệ so sánh, với CI95 theo nguồn. Tất cả đều là kết quả thăm dò.

| Hệ so sánh và quần thể tại w=1 | Nguồn / cặp | Δ Mel-SSIM [CI95] | Δ Multi-Mel-SNR, dB [CI95] | Δ Audiobox PQ [CI95] |
|---|---:|---:|---:|---:|
| S, toàn DEV_FIT32 | 32 / 224 | +0,14525 [+0,12772 đến +0,16138] | +0,634 [+0,302 đến +0,978] | −0,16773 [−0,26043 đến −0,06742] |
| S, hợp FOCUS/vocal | 28 / 140 | +0,14053 [+0,11689 đến +0,16403] | +0,828 [+0,386 đến +1,320] | −0,14025 [−0,25013 đến −0,02722] |
| Blend ở PQ khớp, nguồn đủ lưới | 4 / 28 | +0,08678 [+0,02799 đến +0,13583] | +0,977 [+0,282 đến +1,886] | Khớp tại PQ 7,072 |
| Blend ở PQ khớp, các biến thể FOCUS/vocal của bốn nguồn đó | 4 / 18 | +0,08083 [+0,02438 đến +0,14594] | +1,073 [+0,638 đến +2,647] | Khớp theo panel |

Chỉ bốn nguồn có đủ 11 mức blend để ghép cả hai endpoint. Ở w=1, cả 10.000 lượt bootstrap của hai phép ghép bốn nguồn đều có giao. Ở các mức khác, có lượt thiếu giao. Các hiệu trong bảng dùng E3 thực dụng. Pilot E2 ở đoạn trên dùng latent sạch. [Hiệu ghép theo nguồn của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_paired.csv) · [Tọa độ và CI95 của năm mức w](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/arm_summary.csv)

**Đánh đổi trên các lỗi FOCUS.** Với 28 nguồn, KL thô của E3 trừ S ở w=0,75 là +0,000595 [CI95 +0,000433 đến +0,000775] và ở w=1 là +0,000825 [+0,000610 đến +0,001058]. Cả hai khoảng đều nằm trên biên lập kế hoạch +0,0002743315. C3 đã tính lại 21 ước lượng từ dữ liệu scalar gốc, gồm đường E3, các hiệu ở w=1 so với S, hai hiệu KL này và sai số xband ở w=1. Ở w=0,25, hiệu KL là +0,000078 [+0,000038 đến +0,000120]. Riêng với xband đơn lỗi (8 nguồn, 9 cặp), sai số cosin tăng +0,01442 [+0,00451 đến +0,02921] ở w=1. Biên xband +0,005076 nằm trong khoảng này. Kết quả đặt giới hạn cho cách diễn giải phần tăng fidelity. [Sai số theo loại đã khóa](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_type_errors.csv) · [Kết quả E3 đã tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar-k4-r1/scalar_k4.csv) · [Bốn loại và năm mức w trong P1](P1_PARETO.md)

**Decoder có dùng chi tiết của bản nhạc đầu vào?** Nhóm giữ nguyên latent đích, checkpoint và mức w của E3, rồi thay riêng X bằng một bản nhạc khác. C3 so hai đầu ra trên 224 cặp thuộc 32 nguồn đã thấy trong TRAIN của SonicMaster. Ở w=0, cả ba hiệu đo bằng 0. Ở cả bốn mức w dương, đầu ra dùng X sai tiến gần bản lỗi của bài cho hơn và xa bản sạch của bài đích hơn.

C3 đã tính lại từ đầu ra gốc cả 15 ước lượng trên toàn bộ 32 nguồn, gồm trung bình và hai cận CI95 tại từng mức w. Tại w=1 (thăm dò, n=32), so với E3 dùng đúng X, MSE của IAD-shuffle tới X nguồn cho giảm 0,03585 (hiệu −0,03585, CI95 từ −0,04325 đến −0,02880). MSE tới bản sạch đích tăng 0,00600 [CI95 +0,00395, +0,00846]. Hệ số chiếu của thay đổi đầu ra lên hướng chênh lệch giữa hai X bằng 0,671 [0,342, 1,132]. Hệ số này đo độ dịch theo một hướng trong tín hiệu và có thể vượt 1. CI95 được tính riêng cho từng w bằng cách lấy mẫu theo nguồn đích, giữ cố định hoán vị nguồn cho. Kết quả cho thấy đầu ra bám thông tin riêng của X được đưa vào. Phép so E3 đúng X với IAD-S ở cùng Audiobox PQ sẽ kiểm tra liệu phần thông tin ấy có cải thiện phục hồi. [Bảng K4 cho cả năm mức w](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-donor-k4-r1/donor_k4.csv) · [Bảng 3 trong bản thảo nội bộ](../../paper/v33/main.pdf#page=5)

C2 đã giao đủ đầu ra của IAD-S cho C3. E3 đúng X, IAD-shuffle và IAD-S đều có 1.120 waveform trên cùng 32 nguồn, 224 cặp và năm mức w. Khi tắt adapter (w=0), cả hai đối chứng đều khớp E3 đúng X ở 224/224 cặp PCM. IAD-S dùng cùng kiến trúc, được huấn luyện 2.000 bước trên 147 nguồn với đặc trưng mã hóa lại từ S. C3 sẽ so hai endpoint fidelity của E3 và IAD-S ở cùng Audiobox PQ. [Gói chấm IAD-S của C2](../../outputs/lanes/c2/requests/v34_iads_devfit32_full.json)

**Chất lượng của E3 theo FAD-CLAP.** Chỉ số này đo khoảng cách giữa phân phối đặc trưng của các bản phối phục hồi và bản sạch. Trên hợp FOCUS/vocal (thăm dò, 28 nguồn, 140 cặp), FAD của E3 trừ S ở w=0,25 là −0,05600 [CI95 −0,10373 đến −0,01555]. Ở w=1, hiệu là +0,00227 [−0,03004 đến +0,03590]. Khoảng này còn tương thích với mức xấu đi vượt biên lập kế hoạch +0,02. Ngay khi adapter tắt, hiệu ở w=0 đã là −0,05193 [−0,07717 đến −0,02179]. C2 đã so waveform trên 32 nguồn, 224 cặp. Khi tắt adapter, RMS trung bình so với S FLOAT là 9,23×10⁻⁸ [CI95 7,49×10⁻⁸ đến 1,11×10⁻⁷]. So với S PCM16, RMS là 1,760×10⁻⁵ [1,756×10⁻⁵ đến 1,761×10⁻⁵]. C3 đã tái lập 15 hiệu so với S từ embedding gốc và ước lượng thêm 12 hiệu so với E3 tắt adapter trong cùng lượt lấy mẫu. Trên FOCUS/vocal, FAD ở w=0,25 trừ w=0 là −0,00407 [CI95 −0,03970 đến +0,01790], còn w=1 trừ w=0 là +0,05421 [+0,00785 đến +0,09867]. Việc đổi bản xuất đã tái hiện chênh lệch CLAP trên clip có chênh vector lớn nhất trong 224 cặp. Hai clip chẩn đoán được chọn có chủ đích, nên chưa cho biết riêng đóng góp của cách xuất vào FAD của toàn tập. [Phép đo waveform của C2](../v33/PRECISION_AND_EXPORT.md) [Năm mức w trên ba quần thể](P1_PARETO.md) · [Hai hệ tham chiếu FAD và CI95](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-fad-k4-r1/fad_k4.csv)

Các số xband ở trên thuộc E3 dùng latent dự đoán. Ở pilot E2 dùng latent sạch, biến thể đơn đúng mask chỉ có một nguồn cho dark, một cho comp, hai cho xband và hai cho volume. Kiểm định tương tác theo loại vẫn cần panel đã khóa. [Bảng với mask đã khóa](../../outputs/lanes/c3/devfit32_v34/focus_scores.csv)

**Đo lại giọng và xác nhận.** C3 đã định nghĩa đầu ra IAD như phiên bản thứ năm. Với từng separator, lấy mức giảm khoảng cách giọng từ S đến đầu ra mới, chia cho khoảng cách S còn vượt sàn F. Báo tử, mẫu, khoảng cách Cv sạch và CI theo nguồn; mẫu gần 0 thì giữ hiệu tuyệt đối và đánh dấu tỷ lệ không xác định theo quy tắc đã viết. Chỉ số này theo dõi phần sai khác của bản phục hồi có thể lấy lại. Để hỏi riêng tầng VAE, phép so bổ trợ giữ cùng latent sạch và đối chiếu giọng từ decoder gốc với giọng từ IAD oracle. Lượt vocal thứ hai đã tạo 333/1.323 khoảng cách dự kiến. Với cả ba separator, mới một nguồn đủ bảy biến thể cho contrast với Cv sạch. Nhóm chưa có CI95 theo nguồn cho tỷ lệ lấy lại. [Contrast vocal cùng latent sạch](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-panel-r2/oracle_vocal_summary.csv) [Định nghĩa endpoint vocal của C3](../lanes/c3/VOCAL_ENDPOINT_v34.md)

E0 trên hợp FOCUS/vocal hiện có cả fidelity và PQ tham chiếu cho 28 nguồn. Với S trừ C, hiệu PQ là −0,239 [CI95 −0,446, −0,098]. Các contrast PQ giữa IAD oracle, DFT0 oracle và nội điểm blend mới có bốn nguồn. [Bảng đúng quần thể FOCUS](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-refpq-summary-r1/focus_scores.csv)

Với biên PQ thăm dò −0,05 và phương sai lấy từ blend, C3 ước tính riêng phép kiểm PQ cần 90 nguồn nếu hai hệ ngang PQ, hoặc 350 nếu IAD thấp hơn 0,025; chỉ có 256 nguồn đủ điều kiện trong DEV_GATE. Đây là kịch bản lập kế hoạch, chưa phải cỡ mẫu chốt. Bốn biên riêng cho lỗi FOCUS đã được tính từ baseline theo quy tắc giữ 90% mức hiệu chỉnh có căn cứ của SonicMaster. [E0 trên đúng quần thể](../lanes/c3/E0_DEV_FIT32_v34.md)

Khi tính chung bốn phép so fidelity và thêm PQ không kém hơn DFT0, mô phỏng trên pilot oracle cho xác suất qua khoảng 18–29% ở cả 256 nguồn, tùy mức w trong miền PQ. Bốn nguồn dùng để ước lượng phương sai, còn 256 là cỡ mẫu giả lập. Các biên theo loại, FAD, KL và ViSQOL chưa được đưa vào xác suất này. Vì vậy nhóm chưa dùng mốc 90 nguồn để mở G1. [Mô phỏng E0](../../outputs/lanes/c3/devfit32_v34/matched_power.csv)

C3 đã chuẩn bị được 94/100 bài EXT theo tiêu chí đoạn dài 30 giây. Trong 40 bài MedleyDB có điều khoản nghiên cứu phi thương mại đã ghi theo bài, bốn bài trùng tên đều khác nghệ sĩ ở mọi ứng viên TRAIN đã đối chiếu. Trên toàn bộ EXT, 10/11 cặp trùng tên đã xác định được nghệ sĩ và đều khác. James May – On The Line còn một ứng viên chưa rõ nghệ sĩ. Với 54 bài DSD, nhóm còn cần xác nhận quyền dùng cho nghiên cứu. Việc đối chiếu tên của 23.500 nguồn TRAIN còn để ngỏ danh tính bản thu và độ phơi nhiễm của mô hình tiền huấn luyện. EXT chưa có điểm. [Đối chiếu theo từng bài và phạm vi sử dụng](../v33/EXT_SCOPE.md)

C1 đã ghi các biên không kém hơn và phép so blend ở PQ khớp. Cỡ mẫu và khả năng qua đồng thời các điều kiện cần số E3 và DFT0 trên DEV_FIT32 trước khi khóa và mở G1. Huấn luyện và DEV lấy từ những nguồn SonicMaster đã thấy. EXT chỉ dùng để đánh giá sau kiểm license; OFFICIAL chạy một lần khi có chữ ký F8. MUSHRA nhỏ với người ngoài nhóm dành cho hệ thống đã đóng băng ở cuối nghiên cứu. [Luật G1](../v33/G1_RULE.md) · [Kế hoạch nghe](../v33/MUSHRA_ANALYSIS_PLAN.md)
