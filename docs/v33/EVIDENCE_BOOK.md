# Sổ bằng chứng SC203 v33

Chỉ tóm tắt kết quả lịch sử đã phát hành; không chấm lại, không lấy kết quả test lịch sử để chọn D1. CI dưới đây là CI95 theo nguồn, trừ khi ghi khác. Những cohort/estimator khác nhau không gộp. Kết quả D1 mới được báo riêng trong [E2_REVIEW](E2_REVIEW.md) và [BASELINE_REVIEW](BASELINE_REVIEW.md), không trộn vào sổ lịch sử này.

## Tái lập Bảng 3
R2-alt chỉ là tái lập một phần, có DEVICE DEVIATION: Bảng 3 khớp 19/24 ô dung sai và 11/12 chiều, verdict không khớp.
n=474 nguồn; Mel-SSIM S 0,606780 [0,599836; 0,613766], Copy 0,769148 [0,752792; 0,784520]; PQ S 7,683958 [7,633263; 7,734055].
Nguồn: [report](../v15/REPRODUCTION_REPORT_v3.md), [result](../../outputs/v15_20261107T234821Z/r2-alt-analysis-adapter/r2-analysis/summary.json). Đây là evidence lịch sử, không là DEV_FIT v33.

## Phase R
Codec chiếm 97,869939% [97,195972; 98,458065] mức sụt theo phép phân rã Mel-SSIM đã đăng ký; không là tỷ lệ tổn hại cảm nhận hoặc trần toán học.
n=100 TRAIN, 4.800 records; R2 Mel-SSIM 0,657062 [0,647292; 0,667761], R7 0,613988 [0,604483; 0,623629].
Nguồn: [report](../v22/PHASE_R_FINAL.md), [analysis](../../outputs/v16_20261108T162135Z/v22/phase-r-combined-v1/analysis.json).

## So codec
Trong cohort mô tả n=40 TRAIN, EnCodec và DAC có Mel-SSIM cao hơn Oobleck; không cấp phép thay codec của SonicMaster.
Mel-SSIM: Oobleck 0,652537 [0,635839; 0,668201]; DAC 0,764138 [0,752492; 0,775227]; EnCodec 0,780886 [0,770477; 0,791396]; SAME-L 0,717813 [0,700368; 0,733678].
Nguồn: [report](../v22/PHASE_R_FINAL.md), [analysis gốc 40 nguồn](../../outputs/v16_20261108T162135Z/v21/phase-r-final-v1/analysis.json). Cấu hình/rate khác nhau, không so codec công bằng tuyệt đối.

## B1
B1-0 tăng fidelity nhưng giảm quality; fixed confirmatory protocol đã FAIL, không mở lại.
n=200 nguồn lịch sử; delta so S: Mel-SSIM +0,138513 [0,130864; 0,146017], PQ -0,554105 [-0,604087; -0,505908].
Nguồn: [report đã chốt](../v20/REPORT_PHASE_A.md), [result](../../outputs/v16_20261108T162135Z/v20c/s2-lite/result.json). “Phase A” v20 này khác sweep/fANOVA v25.

## M1 — DSP projection, không phải milestone detector M1
M1 cho đánh đổi fidelity–quality trên n=64 TRAIN/448 variants; đây là mô tả, không method WIN.
Delta so S: Mel-SSIM +0,131254 [0,113407; 0,149433]; PQ -0,073185 [-0,110173; -0,038261]; ViSQOL +0,124273 [0,081255; 0,168180].
Nguồn: [report](../../outputs/v16_20261108T162135Z/v21/baseline-final-v1/report/REPORT.md), [analysis](../../outputs/v16_20261108T162135Z/v21/baseline-final-v1/analysis.json).

## Blend Pareto v22–v23 và F0
Không có số frontier cuối đã chốt trong report; không suy WIN từ metadata/seal completeness.
Metadata audit dự kiến đủ n=64/448 variants/6.720 cells; FGD và DFT cũ đều 77 bước, 182.099 tham số, nhưng F0_RESULTS vẫn pending full-support gate. CI chất lượng: **không có số** đã phát hành ở report này.
Nguồn: [Pareto status](../v23/PARETO_REPORT_STATUS.md), [F0](../v23/F0_RESULTS.md). Không chạy lại hoặc nâng thành kết quả D1.

## Phase A v25 — sweep/fANOVA
32 cấu hình đã phân tích đủ n=64, joint 11/40; fANOVA/PED-ANOVA: **không có số** hoàn chỉnh. Runtime đủ 62×64=3.968 hàng.
O00 PQ 7,869249 [7,733935; 7,985246], ViSQOL 3,916908 [3,857624; 3,971755]; không chọn cấu hình thắng từ bảng này.
Nguồn: [report](../v25/HYPERPARAM_IMPORTANCE.md), [O00](../../outputs/v25/jobs/a-ofat-seed-full5-r1/collected/a-ofat/O00.json). Seed floor gần 0 do đường suy luận tất định, không phải noise toàn nghiên cứu bằng 0.

## K-track
K1+ WIN n=64: tail delta PQ +0,307054 [0,229557; 0,395787], ViSQOL +0,220620 [0,184964; 0,257675]. K2/K5/K7a WIN theo gate riêng, gain nhỏ; K3/K7b NULL; K6 KILL; K4/long proxy inconclusive.
Các scale K2/K3/K5/K7 có n=56 ngoài selection8; CI/PQ gain K2 +0,008422 [0,004247; 0,012658]. Không suy human preference/full-song hoặc toàn họ WIN đã kiểm FWER.
Nguồn: [K1+](../v28/K1PLUS_SCALE_VERDICT.md), [K2](../v29/K2_SCALE_VERDICT.md), [chỉ mục đầy đủ](../v29/PAPER_EVIDENCE_INDEX.md), [result K1+](../../outputs/v25/jobs/v26-k1plus-owner-aggregate-r1/collected/owner-aggregate/result.json).

## H1
PR5 hơn baseline trên n=64; thêm K1+ vào PR5 ở độ dài này là identity cấu trúc.
Tail delta PQ +0,250546 [0,183708; 0,327760], ViSQOL +0,196547 [0,162861; 0,232092]; không phải hardware-matched speedup.
Nguồn: [report](../v30/H1_REPORT.md), [result](../../outputs/v25/jobs/v30-h1-aggregate-r1/collected/h1-aggregate/result.json).

## H2
H2-Q WIN_SHORT_GRID trên n=16×6 lengths: 25/29,9 s WIN, 20,1 s NULL; 10/20 s controls đồng nhất. Không suy quality từ census hình học.
Census n=106.558 duration hợp lệ: nominal có chunk dư 49,2980%, calls dư 3,4316%; đây là toàn catalog, không CI mẫu. CI paired quality nằm trong bảng kết quả liên kết.
Nguồn: [report](../v30/H2_REPORT.md), [quality table](../v30/results/H2_AGGREGATE.md), [geometry result](../../outputs/v25/jobs/v30-h2-geometry-r1/collected/h2-geometry/result.json).

## H3
Không có quality WIN được tái lập ở AudioSR/Resemble; Apollo identity. n=16 TRAIN cho mỗi implementation, không đọc tên MIXED thành có model thắng.
Runtime delta AudioSR -20,204688 s [-29,746862; -10,557539], Resemble -16,539453 s [-17,053510; -16,181564]; Resemble whole ViSQOL NI FAIL.
Nguồn: [report](../v30/H3_REPORT.md), [summary proof](../../outputs/v30/provenance/v30-h3-summary-r1_verified.json).

## H4
Không phân giải được cơ chế pad/carry; n=16, tất cả adjusted primary intervals chứa 0, không là equivalence.
Raw carry OFF−ON tail PQ +0,010225 [-0,000019; 0,023763], adjusted [-0,001736; 0,029312].
Nguồn: [report](../v30/H4_REPORT.md), [proof](../../outputs/v30/provenance/v30-h4-aggregate-r1_verified.json).

## H5
Holm hồi cứu sáu target claims giữ K1+/K2/K5/K7a; composite WIN FWER chưa được thiết lập.
n=64 cho K1+, n=56 các scale khác; p Holm tương ứng 0,00119988/0,00119988/0,00639936/0,03479652; CI effect giữ ở K reports, H5 không tạo CI mới.
Nguồn: [report](../v30/H5_REPORT.md), [result](../../outputs/v25/jobs/v30-h5-holm-r1/collected/h5-holm/result.json).

## H6
Chỉ có audit identity/export và gói F8 nháp, **không có số** quality official mới; n quality/CI: không áp dụng.
Metadata đối chiếu 1.000 nguồn/7.000 item; cache 798 nguồn/5.586 item không tự chứng minh quyền reuse hay chấm.
Nguồn: [identity addendum](../v32/H6_IDENTITY_ADDENDUM.md), [export compatibility](../v32/H6_EXPORT_COMPATIBILITY.md), [gói cũ](../v30/F8_REQUEST_PACKAGE.md).

## H7
Zimtohrli secondary đồng dấu với H1, n=64; không thay primary hay chứng minh cảm nhận.
PR5−baseline distance-improvement whole +0,001219427 [0,000990706; 0,001473573], tail +0,003409334 [0,002734561; 0,004144394].
Nguồn: [report](../v30/H7_REPORT.md), [proof](../../outputs/v30/provenance/v30-h7-aggregate-r1_verified.json).

## Test60 — chỉ kết quả đã phát hành
Verdict NO_DOMINANT_STAGE; n=60 tổng, primary vocal n=48, mọi paired CI A−B chứa 0. Không chứng minh codec và transformer bằng nhau.
Ví dụ scnet_small: A=0,702619 [0,659980; 0,745671], B=0,706700 [0,634951; 0,780344], cùng n=48; đây là hai CI riêng, không phải CI A−B.
Nguồn: [report](../v29/LOCALISATION_REPORT.md), [diễn giải](../v32/LOCALISATION_INTERPRETATION.md), [C3 primary intake](../v32/C3_TEST60_INTAKE.md). Không dùng để chỉnh D1.

## Nhánh N
Method B đóng theo mapping đã prereg trước verdict; không có phương pháp được fit/chấm nên **không có số** treatment effect, n và CI phương pháp không áp dụng.
Cohort dev144/confirm240 được giữ, không mở V/T và không biến N thành thực nghiệm chứng minh phương pháp thất bại.
Nguồn: [disposition](../v32/C2_N_DISPOSITION.md), [cohort intake](../v32/C2_COHORT_INTAKE.md).
