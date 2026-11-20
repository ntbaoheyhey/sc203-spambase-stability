# So sánh E2 ghép cặp trên DEV_FIT

Đã chấm độc lập sáu arm E2 trên cùng bốn nguồn và 28 cặp; bảng nhanh chỉ mô tả fidelity, chưa đủ PQ để kết luận Pareto hay chọn w.

Kết quả private `vanthinhh/sc203-c3-v33-paired-e2-summary-fast-r1`, version 1; JSON `outputs/lanes/c3/jobs/c3-v33-paired-e2-summary-fast-r1/collected/c3-v33-paired-summary/result.json`, SHA256 `453e7f5d2cb1106443322e6d2de500c3a1e953767090099f439640db26a374ad`; receipt `outputs/lanes/c3/provenance/c3-v33-paired-e2-summary-fast-r1_verified.json`; bảng nhóm/19 loại/nhãn vocal `outputs/lanes/c3/summaries/c3-v33-paired-e2-summary-fast-r1.csv`.

C_ORACLE_ROUNDTRIP là D(E(C)), khác Cv_FLOAT = D(E(X)). IAD_ORACLE dùng bốn mức w đã khóa; DFT0_ORACLE là decoder không nhìn X. Các arm được chấm bằng cùng source scorer aa1b21ce31, support raw [0,1320960), không align hoặc fit gain. Giữ riêng request/source/result/scorer binding từng arm; C/X/reference và cohort 336 dòng BLEND/M1 đã đối chiếu.

Ước lượng trung bình variant hợp lệ trong mỗi nguồn rồi trung bình đều nguồn; delta là candidate trừ reference được ghi trong từng dòng. Cả hai mean dùng cùng tập cặp hữu hạn. CI95 dùng 10.000 bootstrap theo nguồn, seed20261120, cùng draw cho membership nguồn giống nhau. Với n=4, CI chỉ thăm dò và pointwise; thiếu dữ liệu được giữ rõ, không nội suy hay cộng n giữa các nhóm chồng lấn.

| Candidate | Reference | Metric | n nguồn / cặp | Mean [CI95] | Delta [CI95] |
|---|---|---|---:|---|---|
| C_ORACLE_ROUNDTRIP | C_ORACLE_ROUNDTRIP | mel_ssim | 4 / 28 | 0.660249 [0.619755; 0.696924] | 0 [0; 0] |
| C_ORACLE_ROUNDTRIP | C_ORACLE_ROUNDTRIP | mmsnr | 4 / 28 | 9.70915 [6.57003; 12.6608] | 0 [0; 0] |
| C_ORACLE_ROUNDTRIP | C_ORACLE_ROUNDTRIP | lsd | 4 / 28 | 14.9523 [13.0745; 16.83] | 0 [0; 0] |
| C_ORACLE_ROUNDTRIP | C_ORACLE_ROUNDTRIP | kl | 4 / 28 | 0.00026625 [0.000162395; 0.000367408] | 0 [0; 0] |
| IAD_ORACLE_w0250 | C_ORACLE_ROUNDTRIP | mel_ssim | 4 / 28 | 0.680545 [0.642931; 0.71577] | 0.0202961 [0.0155657; 0.0250266] |
| IAD_ORACLE_w0250 | C_ORACLE_ROUNDTRIP | mmsnr | 4 / 28 | 10.3634 [7.74051; 12.935] | 0.654239 [0.291893; 1.07507] |
| IAD_ORACLE_w0250 | C_ORACLE_ROUNDTRIP | lsd | 4 / 28 | 12.9238 [11.7839; 14.0638] | -2.02842 [-2.7662; -1.29064] |
| IAD_ORACLE_w0250 | C_ORACLE_ROUNDTRIP | kl | 4 / 28 | 0.000265658 [0.000146993; 0.000359992] | -5.92081e-07 [-2.26529e-05; 3.42884e-05] |
| IAD_ORACLE_w0500 | C_ORACLE_ROUNDTRIP | mel_ssim | 4 / 28 | 0.706706 [0.673445; 0.74182] | 0.0464574 [0.035131; 0.0577837] |
| IAD_ORACLE_w0500 | C_ORACLE_ROUNDTRIP | mmsnr | 4 / 28 | 10.8249 [8.57053; 13.1355] | 1.11571 [0.491331; 1.82681] |
| IAD_ORACLE_w0500 | C_ORACLE_ROUNDTRIP | lsd | 4 / 28 | 11.6124 [10.8516; 12.3731] | -3.3399 [-4.45689; -2.22291] |
| IAD_ORACLE_w0500 | C_ORACLE_ROUNDTRIP | kl | 4 / 28 | 0.000298628 [0.000170741; 0.000384266] | 3.23785e-05 [-2.05465e-05; 0.000104134] |
| IAD_ORACLE_w0750 | C_ORACLE_ROUNDTRIP | mel_ssim | 4 / 28 | 0.7299 [0.698607; 0.765921] | 0.0696518 [0.0535158; 0.0857878] |
| IAD_ORACLE_w0750 | C_ORACLE_ROUNDTRIP | mmsnr | 4 / 28 | 11.0572 [8.99784; 13.2451] | 1.34803 [0.5636; 2.19366] |
| IAD_ORACLE_w0750 | C_ORACLE_ROUNDTRIP | lsd | 4 / 28 | 10.9998 [10.3784; 11.5607] | -3.95243 [-5.26928; -2.63559] |
| IAD_ORACLE_w0750 | C_ORACLE_ROUNDTRIP | kl | 4 / 28 | 0.000406251 [0.000218769; 0.000512154] | 0.000140001 [4.59402e-05; 0.000234062] |
| IAD_ORACLE_w1000 | C_ORACLE_ROUNDTRIP | mel_ssim | 4 / 28 | 0.748181 [0.718216; 0.785208] | 0.0879321 [0.068929; 0.106935] |
| IAD_ORACLE_w1000 | C_ORACLE_ROUNDTRIP | mmsnr | 4 / 28 | 11.0979 [9.00958; 13.2863] | 1.38878 [0.53546; 2.28717] |
| IAD_ORACLE_w1000 | C_ORACLE_ROUNDTRIP | lsd | 4 / 28 | 10.6626 [10.0744; 11.1731] | -4.28969 [-5.7096; -2.86978] |
| IAD_ORACLE_w1000 | C_ORACLE_ROUNDTRIP | kl | 4 / 28 | 0.000624157 [0.000320208; 0.00081196] | 0.000357908 [0.000172205; 0.000518498] |
| DFT0_ORACLE | C_ORACLE_ROUNDTRIP | mel_ssim | 4 / 28 | 0.6804 [0.637483; 0.716843] | 0.0201511 [0.01405; 0.0250147] |
| DFT0_ORACLE | C_ORACLE_ROUNDTRIP | mmsnr | 4 / 28 | 10.4316 [7.79812; 13.0214] | 0.722481 [0.257129; 1.2281] |
| DFT0_ORACLE | C_ORACLE_ROUNDTRIP | lsd | 4 / 28 | 10.7221 [9.67893; 11.9219] | -4.23019 [-5.06477; -3.39561] |
| DFT0_ORACLE | C_ORACLE_ROUNDTRIP | kl | 4 / 28 | 0.000391418 [0.000318362; 0.000493461] | 0.000125168 [6.74394e-05; 0.000195034] |
| IAD_ORACLE_w0250 | DFT0_ORACLE | mel_ssim | 4 / 28 | 0.680545 [0.642931; 0.71577] | 0.000145021 [-0.00499281; 0.00479909] |
| IAD_ORACLE_w0250 | DFT0_ORACLE | mmsnr | 4 / 28 | 10.3634 [7.74051; 12.935] | -0.0682421 [-0.37271; 0.243672] |
| IAD_ORACLE_w0250 | DFT0_ORACLE | lsd | 4 / 28 | 12.9238 [11.7839; 14.0638] | 2.20177 [2.03373; 2.42834] |
| IAD_ORACLE_w0250 | DFT0_ORACLE | kl | 4 / 28 | 0.000265658 [0.000146993; 0.000359992] | -0.00012576 [-0.000210436; -4.63973e-05] |
| IAD_ORACLE_w0500 | DFT0_ORACLE | mel_ssim | 4 / 28 | 0.706706 [0.673445; 0.74182] | 0.0263062 [0.0170313; 0.0365381] |
| IAD_ORACLE_w0500 | DFT0_ORACLE | mmsnr | 4 / 28 | 10.8249 [8.57053; 13.1355] | 0.39323 [-0.0568037; 0.816537] |
| IAD_ORACLE_w0500 | DFT0_ORACLE | lsd | 4 / 28 | 11.6124 [10.8516; 12.3731] | 0.890289 [0.337097; 1.19623] |
| IAD_ORACLE_w0500 | DFT0_ORACLE | kl | 4 / 28 | 0.000298628 [0.000170741; 0.000384266] | -9.27897e-05 [-0.000203443; 2.3076e-05] |
| IAD_ORACLE_w0750 | DFT0_ORACLE | mel_ssim | 4 / 28 | 0.7299 [0.698607; 0.765921] | 0.0495007 [0.0357883; 0.0636354] |
| IAD_ORACLE_w0750 | DFT0_ORACLE | mmsnr | 4 / 28 | 11.0572 [8.99784; 13.2451] | 0.625547 [0.0421927; 1.2089] |
| IAD_ORACLE_w0750 | DFT0_ORACLE | lsd | 4 / 28 | 10.9998 [10.3784; 11.5607] | 0.277753 [-0.614888; 0.783829] |
| IAD_ORACLE_w0750 | DFT0_ORACLE | kl | 4 / 28 | 0.000406251 [0.000218769; 0.000512154] | 1.48331e-05 [-0.000140215; 0.000166623] |
| IAD_ORACLE_w1000 | DFT0_ORACLE | mel_ssim | 4 / 28 | 0.748181 [0.718216; 0.785208] | 0.067781 [0.0512015; 0.0843604] |
| IAD_ORACLE_w1000 | DFT0_ORACLE | mmsnr | 4 / 28 | 11.0979 [9.00958; 13.2863] | 0.666298 [-0.0462551; 1.31854] |
| IAD_ORACLE_w1000 | DFT0_ORACLE | lsd | 4 / 28 | 10.6626 [10.0744; 11.1731] | -0.0594987 [-1.13083; 0.525832] |
| IAD_ORACLE_w1000 | DFT0_ORACLE | kl | 4 / 28 | 0.000624157 [0.000320208; 0.00081196] | 0.00023274 [-2.01439e-05; 0.000451058] |

Delta dương tốt hơn cho Mel-SSIM và Multi-Mel-SNR; delta âm tốt hơn cho LSD, raw KL và attribute absolute-error. Vocal strata là phân tầng theo nhãn metadata; chưa phải metric stem vocal. PQ/CE/CU/PC, ViSQOL, vocal supplement và whole-functional FAD còn thiếu. Không dùng DEV_GATE, CONFIRM, OFFICIAL hay reserve. Mac chỉ kiểm binding và định dạng số đã tính trên Kaggle.
