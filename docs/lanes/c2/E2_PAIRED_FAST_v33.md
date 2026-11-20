# E2 ghép cặp: độ trung thực tăng, các đánh đổi vẫn còn

IAD-oracle đã cho tín hiệu cải thiện Mel-SSIM trên pilot DEV_FIT, nhưng kết quả chưa chứng minh chất lượng tổng thể tốt hơn. Ở w=1, hiệu so với DFT0 là 0,067781, CI95 [0,0512015; 0,0843604], trên 4 nguồn/28 cặp. Multi-Mel-SNR và LSD so với DFT0 còn CI chứa 0; KL so với decoder gốc xấu hơn. Đây là thí nghiệm latent sạch E2, không phải kết quả thực tế E3.

C2 đã xác minh độc lập private kernel/version/source/result trực tiếp từ Kaggle, toàn bộ 168 liên kết điểm gốc và cohort baseline 336 hàng. Bản C3 bất biến: 48f1445cd322bae7a1184728ad45b72eafeb5be6. Kết quả gốc: outputs/lanes/c2/scores/paired_e2_fast_summary_v33/result.json, SHA256 453e7f5d2cb1106443322e6d2de500c3a1e953767090099f439640db26a374ad. Intake và tables.csv nằm cùng thư mục; CSV giữ đủ 1.600 ô thống kê và JSON giữ 3.020 hàng theo nguồn.

C3 tính trung bình các biến thể hợp lệ trong từng nguồn rồi trung bình đều nguồn. CI95 bootstrap 10.000 lần theo nguồn, seed 20261120; dùng chung draw khi membership nguồn giống nhau. Cỡ mẫu chỉ 2–4 nguồn theo nhóm, CI từng ô mang tính thăm dò, không phải dải tin cậy đồng thời và không là bằng chứng G1. Mac chỉ kiểm hash, metadata và định dạng số C3 đã tính; không chạy lại thống kê.

Các arm có cùng 400 bước, 64 nguồn TRAIN, loss, crop và thứ tự dữ liệu. IAD có 229.856 tham số học, DFT0 mở toàn decoder với 78.122.626; không gọi đây là ablation X ở cùng capacity. C_ORACLE_ROUNDTRIP = D(E(C)), khác Cv_FLOAT = D(E(X)).

## Các mức w đã khóa

Mỗi ô là mean [CI95]. Tất cả hàng dưới có n = 4 nguồn/28 cặp. Mel-SSIM và Multi-Mel-SNR càng cao càng tốt; LSD và KL càng thấp càng tốt.

| Arm | Mel-SSIM | Multi-Mel-SNR | LSD | KL thô |
|---|---|---|---|---|
| C_ORACLE_ROUNDTRIP | 0.660249 [0.619755; 0.696924] | 9.70915 [6.57003; 12.6608] | 14.9523 [13.0745; 16.83] | 0.00026625 [0.000162395; 0.000367408] |
| IAD_ORACLE_w0250 | 0.680545 [0.642931; 0.71577] | 10.3634 [7.74051; 12.935] | 12.9238 [11.7839; 14.0638] | 0.000265658 [0.000146993; 0.000359992] |
| IAD_ORACLE_w0500 | 0.706706 [0.673445; 0.74182] | 10.8249 [8.57053; 13.1355] | 11.6124 [10.8516; 12.3731] | 0.000298628 [0.000170741; 0.000384266] |
| IAD_ORACLE_w0750 | 0.7299 [0.698607; 0.765921] | 11.0572 [8.99784; 13.2451] | 10.9998 [10.3784; 11.5607] | 0.000406251 [0.000218769; 0.000512154] |
| IAD_ORACLE_w1000 | 0.748181 [0.718216; 0.785208] | 11.0979 [9.00958; 13.2863] | 10.6626 [10.0744; 11.1731] | 0.000624157 [0.000320208; 0.00081196] |
| DFT0_ORACLE | 0.6804 [0.637483; 0.716843] | 10.4316 [7.79812; 13.0214] | 10.7221 [9.67893; 11.9219] | 0.000391418 [0.000318362; 0.000493461] |

## IAD so với DFT0

Các ô là hiệu IAD trừ DFT0 [CI95], n = 4 nguồn/28 cặp. Hiệu dương tốt hơn ở hai cột đầu; hiệu âm tốt hơn ở hai cột cuối. Giữ cả bốn mức đã khai báo; chưa chọn w.

| w | Δ Mel-SSIM | Δ Multi-Mel-SNR | Δ LSD | Δ KL thô |
|---|---|---|---|---|
| 0,25 | 0.000145021 [-0.00499281; 0.00479909] | -0.0682421 [-0.37271; 0.243672] | 2.20177 [2.03373; 2.42834] | -0.00012576 [-0.000210436; -4.63973e-05] |
| 0,5 | 0.0263062 [0.0170313; 0.0365381] | 0.39323 [-0.0568037; 0.816537] | 0.890289 [0.337097; 1.19623] | -9.27897e-05 [-0.000203443; 2.3076e-05] |
| 0,75 | 0.0495007 [0.0357883; 0.0636354] | 0.625547 [0.0421927; 1.2089] | 0.277753 [-0.614888; 0.783829] | 1.48331e-05 [-0.000140215; 0.000166623] |
| 1 | 0.067781 [0.0512015; 0.0843604] | 0.666298 [-0.0462551; 1.31854] | -0.0594987 [-1.13083; 0.525832] | 0.00023274 [-2.01439e-05; 0.000451058] |

## Năm nhóm lỗi

Hiệu Mel-SSIM so với DFT0 [CI95]. Nhóm chồng lấp nên không cộng số cặp hoặc số nguồn giữa các hàng. Các loại lỗi đồng xuất hiện, chưa cho phép diễn giải như tác động nhân quả riêng từng lỗi.

| Nhóm | n nguồn/cặp | w=0,25 | w=0,5 | w=0,75 | w=1 |
|---|---:|---|---|---|---|
| EQ | 4/14 | -0.0028315 [-0.00924925; 0.00185941] | 0.0200913 [0.00877669; 0.0312845] | 0.042451 [0.0248413; 0.0600607] | 0.0617174 [0.0403433; 0.0830915] |
| Dynamics | 3/6 | 0.00276355 [-0.00155414; 0.0050128] | 0.0415997 [0.0352886; 0.0450465] | 0.0804287 [0.0765394; 0.084363] | 0.113799 [0.107574; 0.117535] |
| Reverb | 3/6 | -0.00565271 [-0.0167555; 0.00305525] | 0.00716091 [-0.0128485; 0.0200099] | 0.0156762 [-0.0128425; 0.0347704] | 0.0199517 [-0.0161831; 0.0463832] |
| Amplitude | 4/14 | 0.000261252 [-0.00623192; 0.00441546] | 0.0248654 [0.0133812; 0.0363495] | 0.04491 [0.0269335; 0.0628864] | 0.0588936 [0.0363449; 0.0814423] |
| Stereo | 2/4 | -0.00811679 [-0.0173686; 0.00113499] | 0.000525416 [-0.0135282; 0.014579] | 0.0067954 [-0.0131113; 0.0267021] | 0.00973343 [-0.0159731; 0.03544] |

Ở w=1, CI Mel-SSIM nhóm Reverb và Stereo còn chứa 0. Các nhóm EQ, Dynamics và Amplitude có CI dương trong pilot này, nhưng không chuyển phát hiện này thành tuyên bố thắng chất lượng hoặc đạt 3/5 nhóm ở G2.

## Proxy lỗi tại đầu mút w=1

Bảng này chẩn đoán đầu mút đã khai báo, không chọn cấu hình. Hiệu absolute-error là IAD trừ DFT0; dương nghĩa là xấu hơn. Giữ cả ô thiếu và n=1 không có CI. Đủ 19 loại và mọi mức w ở tables.csv. Bốn loại airy, boom, bright và mic không có quan sát trong pilot.

| Endpoint gốc của SonicMaster | n nguồn/cặp | Δ lỗi [CI95] |
|---|---:|---|
| attribute:airy:abs_error_after | 0/0 | Thiếu |
| attribute:big:rt60_abs_error_after | 1/1 | 0.235683 [CI thiếu] |
| attribute:big:msd_abs_error_after | 1/1 | 0.0344128 [CI thiếu] |
| attribute:boom:abs_error_after | 0/0 | Thiếu |
| attribute:bright:abs_error_after | 0/0 | Thiếu |
| attribute:clarity:abs_error_after | 1/3 | 0.0017963 [CI thiếu] |
| attribute:clip:abs_error_after | 4/9 | -9.38819e-09 [-3.28349e-08; 9.57624e-09] |
| attribute:comp:abs_error_after | 3/4 | -0.000179428 [-0.00106325; 0.00096151] |
| attribute:dark:abs_error_after | 1/1 | 0.00172834 [CI thiếu] |
| attribute:mic:cosine_abs_error_after | 0/0 | Thiếu |
| attribute:mic:euclidean_abs_error_after | 0/0 | Thiếu |
| attribute:mix:rt60_abs_error_after | 2/3 | 0.108026 [0.0906947; 0.125356] |
| attribute:mix:msd_abs_error_after | 2/3 | 0.0441498 [0.0262554; 0.0620443] |
| attribute:mud:abs_error_after | 2/3 | 0.022299 [-0.00317332; 0.0477713] |
| attribute:punch:abs_error_after | 2/2 | -0.206519 [-0.209932; -0.203106] |
| attribute:real:rt60_abs_error_after | 1/1 | -0.0632327 [CI thiếu] |
| attribute:real:msd_abs_error_after | 1/1 | 0.0250771 [CI thiếu] |
| attribute:small:rt60_abs_error_after | 1/1 | -0.0193304 [CI thiếu] |
| attribute:small:msd_abs_error_after | 1/1 | 0.0181111 [CI thiếu] |
| attribute:stereo:abs_error_after | 2/4 | -0.0132772 [-0.0200423; -0.00651217] |
| attribute:vocal:abs_error_after | 1/1 | 0.0145211 [CI thiếu] |
| attribute:volume:abs_error_after | 4/5 | -0.00272984 [-0.0109329; 0.0020012] |
| attribute:warm:abs_error_after | 1/1 | 0.0354287 [CI thiếu] |
| attribute:xband:cosine_abs_error_after | 3/5 | 0.00562536 [4.3273e-05; 0.0149609] |
| attribute:xband:euclidean_abs_error_after | 3/5 | 0.0275202 [0.00527578; 0.0468522] |

Proxy mix/reverb (n=2) và xband (n=3) có hiệu lỗi dương với CI không chứa 0 tại w=1, trong khi punch và stereo có hiệu âm ở n=2. Clipping, compression và volume chưa tách rõ khỏi 0. Những điểm này cho thấy cần tiếp tục theo dõi lỗi được chép từ X; chưa xác nhận cơ chế chỉ từ một pilot.

Bảng fast dùng các metric fidelity. Các endpoint chất lượng, ViSQOL và vocal dùng kết quả C3 giao riêng. Nhãn vocal trong phân tầng là metadata, không thay cho metric stem. Raw diagnostics 140 hàng và 9 controls đã được kiểm, nhưng phân bố lag/gain chưa được tổng hợp; không suy mọi waveform đều hoàn hảo về thời gian.

Cập nhật v34. C1-089 giao hiệu E2 oracle so với blend ở cùng PQ trên bốn nguồn. Tại w = 1, Mel-SSIM tăng 0,0622 (CI95 0,0144 đến 0,1007) và Multi-Mel-SNR tăng 4,834 dB (CI95 2,774 đến 7,338). Hai thước đo khác dấu khi so oracle với M1 tại PQ của M1. E3 dùng latent dự đoán, đã train 2.000 bước trên 147 nguồn và render bốn nguồn đầu. Phép so sánh vận hành cần đủ các arm trên DEV_FIT32. [P1 Pareto](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e8dce31f361dc2c00c3766c6585f701452f86f7d/docs/v34/P1_PARETO.md)
