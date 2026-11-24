# E2: tín hiệu fidelity bước đầu, chưa có kết luận quality

IAD đã có tín hiệu cải thiện Mel-SSIM so với DFT0 trong thí nghiệm latent sạch, nhưng kết quả chỉ dựa trên bốn nguồn DEV_FIT và chưa có đủ endpoint chất lượng. E2 không thay thế E3 dùng latent dự đoán của SonicMaster; không dùng bảng này để chọn w, kết luận Pareto hoặc áp G1.

C1 đã kiểm metadata của kết quả C3 tại pin `48f1445cd322bae7a1184728ad45b72eafeb5be6`, result SHA `453e7f5d2cb1106443322e6d2de500c3a1e953767090099f439640db26a374ad`. Có 1.600 bảng, 3.020 dòng tổng hợp theo nguồn, sáu arm và mười contrast. Toàn bộ 168 score bindings gốc, cohort baseline 336 dòng và 56 C/X file/PCM bindings được giữ. C4 đã sao lại các bảng đúng bytes; C1 tích hợp phần đó tại `2b52e14e4964643f4d97272a76d21d551889c117`.

IAD và DFT0 đều hoàn tất 400 bước trên 64 nguồn TRAIN với cùng sampled coordinates và recipe đã khóa. IAD có 229.856 tham số học, DFT0 có 78.122.626; vì vậy đây là so sánh cùng recipe/ngân sách, chưa phải phép cô lập chỉ riêng việc nhìn X dưới cùng kiến trúc. Loss hoặc fixed probe TRAIN chỉ dùng chẩn đoán. Các checkpoint, waveform và phép tính metric/bootstrap vẫn ở Kaggle.

## Toàn bộ lưới w đã định trước

Mỗi ô là delta IAD − DFT0 với CI95 ghép cặp theo nguồn; mọi hàng có n = 4 nguồn / 28 cặp. Mel-SSIM và Multi-Mel-SNR cao hơn tốt hơn; LSD và raw KL thấp hơn tốt hơn. Không đổi raw KL sang KL × 1.000 khi so với biên NI.

| w | Mel-SSIM delta [CI95] | Multi-Mel-SNR delta, dB [CI95] | LSD delta, dB [CI95] | Raw KL delta [CI95] |
|---:|---|---|---|---|
| 0,25 | +0,000145 [−0,004993; +0,004799] | −0,0682 [−0,3727; +0,2437] | +2,201767 [+2,033730; +2,428337] | −0,000125760 [−0,000210436; −0,000046397] |
| 0,50 | +0,026306 [+0,017031; +0,036538] | +0,3932 [−0,0568; +0,8165] | +0,890289 [+0,337097; +1,196234] | −0,000092790 [−0,000203443; +0,000023076] |
| 0,75 | +0,049501 [+0,035788; +0,063635] | +0,6255 [+0,0422; +1,2089] | +0,277753 [−0,614888; +0,783829] | +0,000014833 [−0,000140215; +0,000166623] |
| 1,00 | +0,067781 [+0,051202; +0,084360] | +0,6663 [−0,0463; +1,3185] | −0,059499 [−1,130828; +0,525832] | +0,000232740 [−0,000020144; +0,000451058] |

CI được C3 tính trên Kaggle bằng 10.000 bootstrap theo nguồn, seed 20261120: trung bình các variant hợp lệ trong nguồn, sau đó trung bình đều các nguồn. Cùng membership dùng cùng draw. Đây là interval pointwise thăm dò, chưa điều chỉnh thành dải đồng thời cho toàn lưới. Không cộng 28 cặp thành 28 nguồn hoặc cộng n giữa các báo cáo cùng cohort. Nhóm/loại có dưới hai nguồn giữ CI thiếu.

So với clean oracle D(E(C)), tại w = 1 raw KL tăng +0,000357908 [CI95 +0,000172205; +0,000518498], một hướng bất lợi. LSD cũng xấu hơn DFT0 ở w = 0,25 và 0,50 trong bảng trên. Vì thế không mô tả lưới w như một cải thiện đồng đều trên mọi metric. Cv_FLOAT = D(E(X)) là arm khác clean oracle và không được thay tên cho nhau.

## Việc tiếp theo và giới hạn suy luận

Tiếp tục PQ/ViSQOL/vocal/full theo reservation đã có, rồi nhận E3 ghép cặp. Chưa có PQ của IAD để so tại quality khớp, chưa có whole-functional FAD hoặc bằng chứng người nghe. C2-086 đã cấp quyền một lần save lúc 13:47 UTC tại pin `70db88189750e2a37fd36254fb9500af7bdda757`, cho package `bdcb0b4f07a2685a271ec6e655672b72bb222414`. C3-079 giao admission tại `e96b0b6a0f72cfdd6514adb8ec53fe8809c29d57`: ref `vanthinhh/sc203-c3-v33-e2-full-vocal-r1`, private v1, trạng thái RUNNING tại lần kiểm của C3, source SHA `9e0349cd50629d508e3acf3aaece07dd9664bce7cb211dda393193b06bc224b9`. C1 đã đối chiếu metadata của admission, package và approval; chưa quan sát hardware hoặc outcome thực. Reservation 4 GPU-giờ đã nằm trong ledger C2 53/100 và render/eval 5/10; không cộng hoặc refund lần hai. Báo cáo này không cấp quyền chạy thêm hoặc tăng ngân sách.

C1 giữ G1 ở `DRAFT_E0_REQUIRED`, gate count 0; không đổi ngưỡng hay mở DEV_GATE từ kết quả này. Các ô C1a/H0 trong CLAIMS_MAP có bằng chứng thăm dò; C1b/H-B/Pareto vẫn chưa được chứng minh. E2 full completion và E3 submission là hai trạng thái riêng. Paired E2 gốc C3 đã tích hợp tại `a85f45b39522bed302c8c6465599e511b068c558`; bản C2 tại `96fd5104740585a14367a7b8fefb4c5b214e7faa` chứa reservation lịch sử còn pending, không hủy authorization C2-086 được phát hành sau pin đó.

Nguồn có thể đối chiếu: [bảng đầy đủ C4](../../outputs/lanes/c4/scores/v33_paired_e2_summary_fast/tables.csv), [bảng overall nguyên số](../../outputs/lanes/c4/scores/v33_paired_e2_summary_fast/overall.json), [C1 review](../../outputs/v33/provenance/e2_paired_fast_info_review_v33.json), [receipt tích hợp C4](../../outputs/v33/provenance/c4_e3_paired_e2_merge_intake_v33.json). Bảng ở đây chỉ làm tròn số đã được tính từ xa.

## Chẩn đoán waveform raw sau E2

C1 đã kiểm result `3bcc7bad1a599e42d28cfb403240d34e51149f3fecf2cfbf04458499f48dca97` tại C3 `e807c64bdd68f6425c11372b987648d63a21648a`, tích hợp tại `e13cc9c9736822fb255baa57b610f8dde89d2e31`: 350 bảng, 840 dòng theo nguồn và 140 raw bindings. Đây vẫn là cùng bốn nguồn/28 cặp, gồm clean oracle và bốn w IAD; **không có DFT0 trong diagnostic này**.

Mean và CI95 của signed/absolute lag bằng 0 cho cả năm arm ở độ phân giải tám sample, cửa sổ ±0,25 giây. Không áp alignment, fit gain hoặc loại quan sát. Bảng dưới giữ số C3 đã tính trên Kaggle; mỗi hàng n = 4 nguồn/28 cặp, CI pointwise theo nguồn, 10.000 draw/seed 20261120.

| Arm | RMS ratio tới C [CI95] | Tỷ lệ mẫu có biên độ tuyệt đối ≥ 1 [CI95] |
|---|---|---|
| C_ORACLE_ROUNDTRIP | 1.035081 [1.024527; 1.042904] | 0.000755606 [9.65207e-06; 0.0015131] |
| IAD_ORACLE_w0250 | 1.015028 [1.000841; 1.029215] | 0.000417945 [5.4614e-06; 0.00083043] |
| IAD_ORACLE_w0500 | 0.998677 [0.982015; 1.019794] | 0.000274273 [3.27143e-06; 0.000545274] |
| IAD_ORACLE_w0750 | 0.985363 [0.965653; 1.013342] | 0.000201342 [1.6222e-06; 0.000401061] |
| IAD_ORACLE_w1000 | 0.972385 [0.947132; 1.003421] | 0.0001613 [5.67769e-07; 0.000322033] |

Tỷ lệ full scale khác 0 không mâu thuẫn với zero diagnostic flags: cờ hiện có xét mẫu **vượt** 1 cùng các bất thường peak/lag, không coi mọi mẫu bằng 1 là một cờ. RMS ratio là tỷ lệ raw, không phải gain đã fit. Không suy không có artifact nghe, không suy attribution IAD−DFT0 hoặc ưu thế quality từ bảng này. Đơn vị source, missingness và các nhóm lỗi giữ trong [bảng gốc C3](../../outputs/lanes/c3/summaries/c3-v33-iad-e2-diag-summary-r1.csv).

Receipt tích hợp: `outputs/v33/provenance/c3_post_diagnostics_transport_merge_intake_v33.json`; source/result/input binding và metadata verifiers đã PASS, không tính lại metric/bootstrap trên Mac.
