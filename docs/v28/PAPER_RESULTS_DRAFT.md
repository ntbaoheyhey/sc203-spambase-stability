# Bản nháp kết quả và giới hạn — ưu tiên K

Bản nội bộ ngày18/11/2026, trước verdict scale. Các số dưới lấy từ aggregate Kaggle đã có; chưa dùng partial scale để đưa ra kết luận xác nhận. Bootstrap percentile ghép cặp theo nguồn, 10.000 draws, seed20261117. Raw là phép quyết định; aligned là kiểm nhạy. K-track không mở official test vì F8 trống. v29 có ngoại lệ localisation trên test60 đã khóa, mọi lựa chọn trên TRAIN; chưa có localisation outcome.

## Bỏ chunk dư: bằng chứng pilot và câu hỏi xác nhận

Trên16 nguồn TRAIN mới của K1+, single-pass S_on so với official-loop S_off tăng PQ ở tail20s–hết common support: Δ+0.2662, CI95[+0.1816;+0.3529]; ViSQOL Δ+0.2252,[+0.1628;+0.2918]. Whole-clip tương ứng là PQ+0.0885,[+0.0604;+0.1173] và ViSQOL+0.0750,[+0.0552;+0.0957]. Các khoảng này là pilot theo nguồn, chưa là xác nhận ở scale. [PQ](../../outputs/v25/jobs/v26-k1plus-aggregate-pilot-r1/collected/pilot-aggregate/contrasts-pq.jsonl), [ViSQOL](../../outputs/v25/jobs/v26-k1plus-aggregate-pilot-r1/collected/pilot-aggregate/contrasts-visqol.jsonl).

Runtime pipeline trung bình S_on6.1485s/source so S_off11.3953s/source; paired delta−5.2469s, CI95[−6.0185;−4.1707], relative delta−45.58%,[−51.95%;−36.26%]. Trace gồm policy/export và first-call warmup, tách model setup. Đây là runtime inference, không phải thời gian scorer. [Runtime](../../outputs/v25/jobs/v26-k1plus-aggregate-pilot-r1/collected/pilot-aggregate/inference-runtime.json).

Pilot cho SCALE_TO_64, chưa WIN. Inference và scoring đã kiểm đủ 64/64 nguồn; owner aggregate đang chạy. Verdict cần đủ cohort và whole-clip non-inferiority, gồm FAD CI trên cùng owner. Không thay arm chính bằng contrast cơ chế có điểm thuận lợi hơn. Kết quả clip30s và proxy đoạn lặp không chứng minh chất lượng full-song tự nhiên. [Gate pilot](../../outputs/v25/jobs/v26-k1plus-aggregate-pilot-r1/collected/pilot-aggregate/pilot-decision.json), [long proxy](K1PLUS_LONG_PROXY_REPORT.md).

## K6: cấu hình oracle được thử không đủ headroom

First8 chọn oracle_g1; trên confirmation8, oracle_g1−zero_g1 whole raw có ΔViSQOL+0.004671, CI95[−0.001977;+0.012879] và ΔPQ−0.003978,[−0.012743;+0.002190]. Cả hai oracle-guidance arms không đạt headroom point gate đã khóa, nên KILL và không chạy input/self-reference. [Decision](../../outputs/v25/jobs/v26-k6-aggregate-oracle-pilot-r1/collected/pilot-aggregate/pilot-decision.json).

Oracle là clean-first10s encode riêng trong cấu hình cụ thể; không phải upper bound được chứng minh cho mọi cách conditioning. Kết quả âm loại tuyến đã thử, không chứng minh mọi clean-reference strategy vô ích hoặc implementation sai. Selection/confirmation giữ riêng; không đổi guidance sau KILL.

## V0: gain ở mix không đủ vượt gate vocal

Diagnostic8 nguồn TRAIN vocal thuộc scope nominal EQ/Reverb so split_residual với codec_only, giữ separation-only và các native/resum controls. Ở mix raw whole, ΔPQ dương trên C:+0.134354, CI95[+0.048964;+0.255641], và X:+0.122399,[−0.041765;+0.303759]. Đây là mô tả, không mở lại route hay là claim giảm robotic. [Decision](../../outputs/v25/jobs/v28-v0-aggregate-diagnostic-r1/collected/v0-aggregate/decision.json), [source contrasts](../../outputs/v25/jobs/v28-v0-aggregate-diagnostic-r1/collected/v0-aggregate/source-contrasts.jsonl).

Trên degraded pseudo-vocal, ΔPQ−0.231125, CI95[−0.514142;+0.055907], trong khi ΔViSQOL+0.170118,[+0.082056;+0.301883]. PQ point vượt loss margin−0.05 nên KILL_V0_TESTED_ROUTE theo prereg; CI PQ cắt0, không diễn giải thành CI xác nhận harm. Không thay candidate sau outcome và không mở V1. Pseudo-reference Sep(C).vocals chứa lỗi separator; bootstrap nguồn không loại bias này. Không có human listening hoặc detector robotic đã validated. [Prereg](prereg/V0_DIAGNOSTIC.md), [controls raw/aligned](V_TRACK.md).

## K4: microscope khám phá không xác nhận cơ chế biên

K4 trên archived TRAIN16 giữ verdict INCONCLUSIVE. Whole S−Cv ViSQOL raw−0.14258, CI95[−0.23660;−0.05948]; đây là khác biệt của cấu hình archived, không là effect của fix K1+. Contrast MSE boundary64−middle64 modulo2048 có CI cắt0. Các cửa sổ và candidate rows phụ thuộc nhau; không gọi chúng là phát hiện độc lập hoặc chứng minh không có mọi lỗi biên. [Báo cáo và nguồn K4](../v27/K4_POSITION_REPORT.md).

## Related work: credit clock fix upstream

[SonicMaster PR5](https://github.com/AMAAI-Lab/SonicMaster/pull/5), mở24/08/2026, đã nêu shortfall2040 samples và cách căn clock theo VAE. Đối chiếu head`cdf43061f2474e54ec91bd0b4903eb3e5d15a229` cho thấy helper còn lặp theo start<total; clock geometry và bỏ chunk dư là hai can thiệp khác nhau. Phần đóng góp dự kiến SC203 là cô lập chunk dư và bằng chứng ghép cặp quality/runtime, không nhận clock fix là phát hiện đầu tiên. Không coi validation do tác giả PR báo cáo là phép đo SC203. [Đối chiếu đã lưu](../v27/UPSTREAM_PRIOR_ART.md).

## Numerical reproducibility và giới hạn hồ sơ

Trên fixture một nguồn pilot, decision profile tái lập profile cũ tới1 ULP float32 đối với các PQ sai khác quan sát được; max tuyệt đối4.76837158203125e−07. CLAP có max component difference4.044255435750599e−08, báo theo atol riêng. Reviewer đặt scalar atol1e−5, CLAP atol1e−6, rtol0 sau r4 và trước decision-scale outcomes; IDs/counts/support/flags/order vẫn exact. Giữ nguyên exact FAIL lịch sử và ruling PASS_NUMERICAL, không chạy parity/comparator thêm. [Receipt](../../outputs/v28/provenance/decision_parity_v28b_ruling.json).

Các scorer đã gửi giữ nguyên. Aggregate chỉ dùng vùng chung, source weights và paired source bootstrap không đổi; registry ghi profile từng source/run. Một nguồn parity không chứng minh bound toàn cohort hoặc bound cho FAD phi tuyến; CI không bao gồm systematic scorer-version error. [Ghi chú phương pháp](NUMERICAL_REPRODUCIBILITY.md).

K1+/K5 chưa có scale verdict, K2/K3 chưa đủ pilot; K7 và generality còn theo gate. Bản nháp chưa đủ hồ sơ cho A*/A hoặc Q1/Q2: cần effect xác nhận, non-inferiority, runtime, contribution vượt một implementation và generality được phép sau K WIN. V0 được giữ như diagnostic âm có giới hạn, không ghép thành một phương pháp đã có lợi.

## Hướng localisation v29 — chưa kết quả

Mentor ưu tiên định vị separator/Oobleck VAE/restoration path. Cohort test60 bất biến lấy từ panel192 đã chạm, chỉ localisation và không WIN/tune; TRAIN24 chọn tất cả separator qua screen đã prereg, cần ít nhất hai. Stage TRAIN đã kiểm metadata/asset hashes; HTDemucs/SCNet đã đủ24 nguồn nhưng đều FAIL native-resum max≤0,30. Mel còn chạy; chưa selection receipt. V0 KILL giữ nguyên. Cross-separator agreement và empirical envelope không là bound true-stem error hoặc chứng minh transformer-only causality. [Prereg](../v29/PREREG_LOCALISATION.md), [ruling](../v29/TEST_SUBSET_RULING.md).
