# E2: đã tiếp nhận bảng ghép cặp, chưa có kết luận Pareto

C4 đã kiểm độc lập 1.600 bảng và 3.020 dòng theo nguồn của C3: đủ sáu arm, mười phép so sánh, bốn nguồn và 28 cặp. Toàn bộ 168 hàng điểm gốc giữ đúng request, source, scorer và waveform binding; cohort trùng 336 hàng BLEND/M1. Không tính lại thống kê trên Mac.

Bảng dưới chép delta và CI95 đã tính trên Kaggle, candidate trừ reference. Cả hai metric tăng là tốt hơn. Mỗi dòng có n = 4 nguồn / 28 cặp; bootstrap theo nguồn 10.000 lần, seed 20261120. Khoảng tin cậy là pointwise và thăm dò.

| Candidate | Reference | n nguồn / cặp | Delta Mel-SSIM [CI95] | Delta Multi-Mel-SNR [CI95] |
|---|---|---:|---|---|
| DFT0_ORACLE | C_ORACLE_ROUNDTRIP | 4 / 28 | 0.0201511 [0.01405; 0.0250147] | 0.722481 [0.257129; 1.2281] |
| IAD_ORACLE_w0250 | DFT0_ORACLE | 4 / 28 | 0.000145021 [-0.00499281; 0.00479909] | -0.0682421 [-0.37271; 0.243672] |
| IAD_ORACLE_w0500 | DFT0_ORACLE | 4 / 28 | 0.0263062 [0.0170313; 0.0365381] | 0.39323 [-0.0568037; 0.816537] |
| IAD_ORACLE_w0750 | DFT0_ORACLE | 4 / 28 | 0.0495007 [0.0357883; 0.0636354] | 0.625547 [0.0421927; 1.2089] |
| IAD_ORACLE_w1000 | DFT0_ORACLE | 4 / 28 | 0.067781 [0.0512015; 0.0843604] | 0.666298 [-0.0462551; 1.31854] |

C_ORACLE_ROUNDTRIP là D(E(C)); Cv_FLOAT của baseline là D(E(X)). Không đánh đồng hai reference. DFT0 và IAD cùng dữ liệu/bước/hyperparameters nhưng khác số tham số được train, nên đây chưa là ablation riêng đường X ở cùng capacity.

Toàn bộ LSD, raw KL, nhóm lỗi, loại lỗi và nhãn vocal nằm trong outputs/lanes/c4/scores/v33_paired_e2_summary_fast/tables.csv; dòng theo nguồn ở source_rows.csv và 40 dòng tổng thể ở overall.json. Nhãn vocal chưa là metric trên stem. PQ, ViSQOL, vocal supplement và whole-functional FAD chưa đủ; chưa chọn w, chưa matched-PQ hoặc Pareto, chưa áp luật cổng.

Pin C3: 48f1445cd322bae7a1184728ad45b72eafeb5be6. Result SHA256: 453e7f5d2cb1106443322e6d2de500c3a1e953767090099f439640db26a374ad. Private/version/source và remote result đã đọc lại; script kiểm scripts/lanes/c4/intake_v33_paired_e2_summary.py. Receipt cùng thư mục scores/intake.json.
