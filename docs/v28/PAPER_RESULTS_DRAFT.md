# Bản nháp kết quả và giới hạn — ưu tiên K

Kiểm chứng FAD C3 còn point K1 raw MISMATCH; K1 aligned point khớp, hai CI MATCH_WITHIN_MC/NI upper PASS. Tolerance/verdict gốc giữ nguyên; không xem CI match là giải quyết point discrepancy hoặc chứng nhận full WIN độc lập. [FAD intake](../v32/C3_FAD_INTAKE.md).

Cập nhật v30 ngày20/11: [Results bài A](../v30/PAPER_RESULTS_v30.md) nối các nghiên cứu bổ sung đã đủ cohort. H1 full64 có PR5−baseline WIN và incremental PR5+K1+−PR5 structural NULL; H3 AudioSR/Resemble đều quality NULL; H4 NO_RESOLVED_MECHANISM. H5/H7 hoàn tất, giữ scope multiplicity/secondary. H2-G chỉ là census hình học; H2-Q aggregate đã WIN_SHORT_GRID. Full localisation test60 đã NO_DOMINANT_STAGE; primary C3 khớp66comparisons/floor/loss/gates/verdict, waveform/secondary chưa verified độc lập. Mọi verdict K/readiness/F8 giữ nguyên; PDF là snapshot lịch sử chưa cập nhật các tiến độ này.

Bản nội bộ ngày 19/11/2026 giờ Việt Nam, sau scale K1+/K2/K3/K5/K7a/K7b và selection v29; mọi primary scale được phép đã có verdict độc lập. Các số dưới lấy từ aggregate Kaggle đã có; chưa dùng partial scale để đưa ra kết luận xác nhận. Bootstrap percentile ghép cặp theo nguồn, 10.000 draws, seed 20261117. Raw là phép quyết định; aligned là kiểm nhạy. K-track không mở official test vì F8 trống. v29 có ngoại lệ localisation trên test 60 đã khóa, mọi lựa chọn trên TRAIN; native selection v29 ban đầu không đủ hai separator; ruling v29b trước test đã mở residual mode cho cả ba. Test60 đã COMPLETE/verified với NO_DOMINANT_STAGE; không là xác nhận phương pháp hoặc causal attribution.

[Bản nháp phương pháp](../v29/PAPER_METHODS_DRAFT.md) mô tả đối chứng, selection/confirmation, supports và phạm vi CI từ các protocol đã khóa.

## Đơn vị bằng chứng và miền áp dụng

Nguồn được gọi là fresh khi chưa thuộc các lượt SC203 đã loại trừ trước lúc khóa cohort; đó vẫn là official TRAIN. Không diễn giải fresh là dữ liệu SonicMaster chắc chắn chưa gặp khi huấn luyện. K4 dùng archived TRAIN và được ghi riêng là khám phá. K7 dùng proxy ghép degraded variants của cùng excerpt; nhiều cửa sổ của một nguồn không phải các nguồn độc lập. Các phép xác nhận báo theo nguồn và can thiệp đã pin, không là đánh giá official test hoặc bài nhạc liên tục tự nhiên.

[Hình mean/CI và bảng provenance](../v29/K_SCALE_FIGURE.md) trình bày các aggregate scale đã kiểm, giữ riêng vùng primary, cohort và chiều delta; không gộp các K thành một effect.

## Bỏ chunk dư: replication đã xác nhận tại64

Trên16 nguồn TRAIN mới của K1+, single-pass S_on so với official-loop S_off tăng PQ ở tail20s–hết common support: Δ+0.2662, CI95[+0.1816;+0.3529]; ViSQOL Δ+0.2252,[+0.1628;+0.2918]. Whole-clip tương ứng là PQ+0.0885,[+0.0604;+0.1173] và ViSQOL+0.0750,[+0.0552;+0.0957]. Các khoảng này là pilot theo nguồn, chưa là xác nhận ở scale. [PQ](../../outputs/v25/jobs/v26-k1plus-aggregate-pilot-r1/collected/pilot-aggregate/contrasts-pq.jsonl), [ViSQOL](../../outputs/v25/jobs/v26-k1plus-aggregate-pilot-r1/collected/pilot-aggregate/contrasts-visqol.jsonl).

Runtime pipeline trung bình S_on6.1485s/source so S_off11.3953s/source; paired delta−5.2469s, CI95[−6.0185;−4.1707], relative delta−45.58%,[−51.95%;−36.26%]. Trace gồm policy/export và first-call warmup, tách model setup. Đây là runtime inference, không phải thời gian scorer. [Runtime](../../outputs/v25/jobs/v26-k1plus-aggregate-pilot-r1/collected/pilot-aggregate/inference-runtime.json).

K1+ **WIN** trên đủ 64 nguồn TRAIN đã khóa: raw tail S_on−S_off ΔPQ +0,307054 [+0,229557; +0,395787], ΔViSQOL +0,220620 [+0,184964; +0,257675]. Cả năm whole NI gates PASS; aligned sensitivity cũng WIN. FAD -0,005218 [-0,013908; +0,002060]: NI theo margin +0,02; CI cắt 0 nên chưa có superiority. Runtime giảm -5,233744 [-5,668052; -4,732741] s/source theo chiều fix−baseline. [Verdict và bảng đầy đủ](K1PLUS_SCALE_VERDICT.md).

Scale giữ toàn bộ64 theo prereg fixed S_on; không có arm selection như K2/K5. Pilot16 phía trên là lịch sử nhất quán, không thêm nguồn hoặc phép kiểm độc lập. Scorer trộn position/decision nhưng estimator/source weighting và vùng quyết định chung giữ nguyên. Không missing source ở primary/whole; không inference/embedding transport mới ở aggregate. Long proxy vẫn chỉ chẩn đoán hình học, không natural-song quality.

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

K1+ WIN đã xác nhận; K3 Z646 NULL confirmation 56, K5 WIN nhỏ, K2 WIN nhỏ với peak. Hồ sơ chưa đủ cho A*/A hoặc Q1/Q2: còn thiếu contribution vượt một implementation, generality và diễn giải effect có ý nghĩa. V0 được giữ như diagnostic âm; không ghép thành phương pháp có lợi hoặc suy robotic quality.

## K5: gain xác nhận nhỏ với đánh đổi FAD

K5 R10−U10, xác nhận 56 nguồn ngoài selection8: raw whole ΔViSQOL +0,003278766 [+0,001168030; +0,005522116], ΔPQ +0,000511323 [−0,001978128; +0,003138721]. **WIN theo prereg**, cả năm CI-bound NI gates PASS. FAD tăng +0,003457225 [+0,000042735; +0,006936562], xấu đi nhưng vẫn trong margin +0,02; gain ViSQOL rất nhỏ, không có claim cảm nhận/robotic. Runtime tăng +0,039770706 s/source [+0,028565042; +0,050153054], cùng 10 NFE; aligned cũng WIN. [Verdict và evidence](K5_SCALE_VERDICT.md).

R10 đã chọn trước scale; không chọn lại từ confirmation56. Source-bootstrap 10.000 draws, seed 20261117; raw quyết định và aligned sensitivity dùng cùng nguyên tắc cohort. FAD là cohort distance, không trung bình từng clip. OR giữa hai endpoint superiority và CI pointwise giữ nguyên prereg; không tự nhận multiplicity control. WIN không có nghĩa mọi metric đều tốt lên.

## K2: gain nhỏ xác nhận với peak scaling

K2 **WIN trên confirmation56**, peak−hard: raw whole ΔPQ +0.008421821 [+0.004246652; +0.012658242], ΔViSQOL +0.003301656 [+0.001601818; +0.005266608]. Cả năm whole CI-bound NI gates PASS; aligned sensitivity cũng WIN. FAD +0.000005069 [-0.004776638; +0.005459695] chỉ NI, không superiority. Runtime tăng +0.025690855 [+0.012568213; +0.039273866] s/source. Selection8 đã loại khỏi xác nhận; gain nhỏ, không claim cảm nhận/robotic hoặc generality. [Verdict và hashes](../v29/K2_SCALE_VERDICT.md).

Không dùng confirmation8 để thay peak bằng limiter có số đẹp hơn. Carry factorial vẫn diagnostic; E3/E5 chưa là validated crackle labels. Tập xác nhận scale cố định, không dùng partial scores làm verdict.

## Localisation v29: native screen lịch sử và full residual verdict

**Lịch sử native, không phải gate hiện hành sau v29b:** Selection r2 đã COMPLETE, kiểm một output selection và 93 screen metadata hashes/settings/cohort. Chỉ Mel-Band RoFormer PASS; HTDemucs và SCNet-small chỉ FAIL native-resum max > 0,30. Verdict **SEPARATOR_FLOOR_TOO_HIGH / TRAIN_SELECTION_INSUFFICIENT** theo ngưỡng tối thiểu hai. Ở thời điểm native selection, test60 còn đóng; sau đó deviation v29b trước test đã mở residual mode, không search thêm separator/ngưỡng. Mel platform vẫn CANCEL_ACKNOWLEDGED, worker COMPLETE đủ 24 nguồn; không rerun. [Báo cáo localisation và hashes](../v29/LOCALISATION_REPORT.md).

Những native-resum maxima vượt gate là kết quả TRAIN dưới screen đã khóa, không chứng minh separator sai hơn VAE hoặc transformer trên test. Resum residual không bound true-stem error, empirical calibration không loại shared model bias. Full test60 theo ruling v29b cho SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE: A/B vượt envelope nhưng mọi paired A−B CI chứa0; primary48 đầy đủ. C3 đã khớp66primary comparisons cùng floor/loss/gates; waveform và secondary chưa kiểm độc lập. [Intake](../v32/C3_TEST60_INTAKE.md). Đề xuất xử lý vocal riêng qua codec hay stem-aware restoration chỉ là phương án cho nghiên cứu TRAIN/fresh sau này, chưa được chọn từ bằng chứng hiện tại. V0 vẫn KILL.

## K3: primary NULL, common diagnostics chưa đủ

K3 **NULL trên confirmation 56**, Z646−B645, primary raw full/last3: ΔPQ +0.015462543 [-0.013532146; +0.045534429], ΔViSQOL -0.003309075 [-0.006048500; -0.000541434]. PQ chưa có superiority, ViSQOL giảm nhẹ; cả năm whole NI gates PASS. Aligned sensitivity INCONCLUSIVE vì last3 ViSQOL chỉ có 37/56 nguồn; 19 cửa sổ dưới 3 s giữ NA. NULL nghĩa là không đạt WIN theo gate, không chứng minh effect bằng 0. Pooled common vẫn INCOMPLETE_COMMON_AGGREGATION; p0 bất biến, không recompute hoặc transport. [Verdict, runtime và hashes](../v29/K3_SCALE_VERDICT.md).

Whole raw FAD Δ-0.011747278 [-0.017495391; -0.005008712]; đây là endpoint phụ, không thay hai primary endpoints để mở WIN. Runtime Z646−B645 +0.002047516 [-0.014488471; +0.016800656] s/source, CI cắt 0. Selection 8 đã chọn Z646 trước scale và loại khỏi confirmation 56; không chọn lại reflect. Confirmation 8 pilot từng mở scale bằng ViSQOL point dương; kết quả scale không xác nhận hướng đó. Giữ pilot như lịch sử, không gộp thành phép kiểm độc lập.

Primary dùng full 1323000/last3; common 1320960 chỉ diagnostic chưa aggregate được. Aligned last3 ViSQOL dưới 3 s giữ NA, không pad/chấm lại; raw đủ 56 nguồn. NULL không là equivalence và không xác nhận padding khôi phục true tail hoặc cải thiện cảm nhận.

## K7a: carry OFF có gain PQ nhỏ theo prereg

K7a **WIN trên confirmation 56**, N10−L10 (carry OFF−ON), primary raw blend_mean: ΔPQ +0.010451608 [+0.001462799; +0.021424768], ΔViSQOL +0.001846464 [-0.002020856; +0.006082729]. Chỉ PQ đạt superiority; CI ViSQOL cắt 0. Cả năm whole NI gates PASS; aligned sensitivity cũng WIN, không required missingness. Whole raw FAD +0.000547174 [-0.002094088; +0.002226215] chỉ NI. Runtime -0.046233640 [-0.132388239; +0.051280342] s/source, CI cắt 0, chưa xác nhận speedup. Gain PQ nhỏ trên proxy ghép variants, không là cải thiện cảm nhận/robotic hoặc natural-song generality. [Verdict và evidence](../v29/K7A_SCALE_VERDICT.md).

L10 ghi decoded chunks trong wall_s, N10 không ghi; cả hai giữ carry encoding. Runtime gồm chênh I/O, không tách riêng chi phí conditioning; không trừ I/O, tính CI điều chỉnh hoặc chạy lại inference. [Source và flags](../../outputs/v29/provenance/k7a_runtime_scope_reading.json). Confirmation 56 loại selection 8, giữ confirmation 8 của pilot; chín cửa sổ được giảm trong từng nguồn trước bootstrap. Pilot từng mở scale bằng point gate, không là phép xác nhận độc lập. [Lịch sử pilot](../v29/K7A_PILOT_VERDICT.md).

## K7b: latent consensus không đạt WIN trên proxy

K7b **NULL trên confirmation 56**, L_grid−W_grid, primary raw blend_mean: ΔPQ -0.019908603 [-0.038256978; -0.001890174], ΔViSQOL -0.021316428 [-0.039906314; -0.005152602]. Cả hai primary CIs dưới 0, không có superiority; cả năm whole NI gates PASS. Aligned sensitivity cũng NULL, required missingness rỗng. Whole raw FAD -0.002543418 [-0.005481187; +0.000668698] chỉ NI, chưa superiority. Runtime tăng +0.120248493 [+0.041072072; +0.200472280] s/source. NULL không là equivalence hoặc effect bằng 0. [Verdict và evidence](../v29/K7B_SCALE_VERDICT.md).

Chín cửa sổ blend được giảm thành mean trong từng nguồn trước source-bootstrap 10.000 draws, seed 20261117; chúng không là chín nguồn độc lập. Confirmation 56 loại selection 8, giữ confirmation 8 của pilot. Whole FAD là khoảng cách cohort với các source draws ghép cặp, không mean FAD từng nguồn; estimator không loại finite-sample bias. Target 3 s chỉ đạt điều kiện thực thi, chưa có validation cảm nhận riêng. Proxy ghép degraded variants của cùng excerpt, không phải bài nhạc liên tục tự nhiên.

Pilot INCONCLUSIVE_PILOT / SCALE_TO_64 đã mở scale bằng point gate; giữ nó như lịch sử, không như gain xác nhận. [Pilot](../v29/K7B_PILOT_VERDICT.md). Aggregate-r2 COMPLETE được kiểm độc lập 27 output hashes, 25 result pins, đủ 64 score receipts và 10.000 FAD draw IDs. Không tính lại metric/bootstrap trên Mac hoặc đổi contracts. Matched canonical initialization vẫn tính một lần mỗi arm; A²SB đã có stepwise audio consensus nên không nhận ý tưởng này là mới. [Receipt](../../outputs/v29/provenance/k7b_scale_verdict_verified.json).

## Generality lịch sử: AudioSR không qua gate bộ nhớ

AudioSR cost-r2 COMPLETE, **NOT_CHEAP_AT_LOCKED_SETTINGS**: chunk đầu mất 71,010 s, qua ngưỡng 180 s; peak reserved 14,264 GiB vượt ngưỡng 14 GiB. Output đủ mẫu, checkpoint đầy đủ, không OOM; chưa gọi metric hoặc chấm chất lượng. Đã kiểm sáu output hashes và một registry row. Park quality theo prereg, không hạ precision/steps hoặc nới gate; chưa có generality outcome. [Verdict và evidence](../v29/AUDIOSR_COST_VERDICT.md). [Remedy đã khóa](../v29/AUDIOSR_DEPENDENCY_REMEDY.md).


## Phạm vi CI sau gate pilot

Tập confirmation56 loại tám nguồn chọn arm, nhưng vẫn gồm tám nguồn xác nhận pilot đã quyết định có scale hay không; vì vậy không gọi toàn bộ56 là độc lập với quyết định tiếp tục. K1+ dùng toàn64 theo prereg với pilot16 nằm trong đó. Các CI là paired source-bootstrap pointwise của cohort cuối; chưa hiệu chuẩn coverage có điều kiện trên việc qua gate pilot hoặc đồng thời trên nhiều K và OR endpoints. WIN giữ đúng nghĩa quy tắc đã khóa.

[Koopmeiners và cộng sự](https://pmc.ncbi.nlm.nih.gov/articles/PMC3641588/) phân biệt conditional estimation sau futility với tính chất trung bình qua stopping times. Đây là căn cứ để giới hạn diễn giải, không cho biết độ lớn bias của SC203. [Chang và cộng sự](https://pmc.ncbi.nlm.nih.gov/articles/PMC7954786/) cũng phân biệt futility với early efficacy; không tự suy false-positive tăng chỉ vì có pilot gate. Không chạy lại/bootstrap lại, đổi estimand hoặc loại thêm pilot sau outcome. [Learning và phần mã đã đọc](../v29/LEARNING_v29.md).


## Ý nghĩa của metric và độ lớn effect

PQ ở đây là điểm **Production Quality** do Audiobox dự đoán, không phải tỷ lệ preference hoặc Content Enjoyment; [nguồn định nghĩa](https://arxiv.org/html/2502.05139v1). ViSQOL là MOS-LQO dự đoán với support/mode đã pin, không phải MOS đo bằng người. Các delta nhỏ chỉ được báo theo đơn vị và CI; chưa có calibration đúng miền để gọi chúng là mức cải thiện cảm nhận tối thiểu. Cùng cỡ cohort và bootstrap ghép cặp không chứng minh bias FAD triệt tiêu; [nguồn FAD](https://arxiv.org/html/2311.01616v2). Vì vậy kết luận chính giới hạn ở metric và runtime của pipeline đã kiểm. [Đọc nguồn và phạm vi áp dụng](../v29/LEARNING_v29.md).


NI là non-inferiority: loại trừ mức suy giảm vượt biên đã khóa theo CI, không có nghĩa No Improvement hoặc tương đương tuyệt đối. Một CI cắt 0 chưa đủ xác lập NI; phải đối chiếu đúng cận CI với margin của metric. WIN còn cần ít nhất một primary endpoint có CI hoàn toàn dương và đủ evidence/runtime. [Contract đã khóa](../../scripts/v26/scale_contract.py), [receipt K1+](../../outputs/v28/provenance/k1plus_scale_verdict_verified.json).


## Miền độ dài của các target ngắn

K3 last3 và K7 blend windows dùng 3 s theo contract đã khóa. Ngưỡng này là điều kiện thực thi, chưa là validation cảm nhận: [ViSQOL](https://github.com/google/visqol/blob/master/README.md#guidelines) khuyến nghị khoảng 8–10 s, còn [Audiobox v1](https://arxiv.org/html/2502.05139v1) §2.3/4.3 chủ yếu mô tả clip 10–30 s. Giữ verdict theo prereg và n/NA thực tế; không suy lợi ích cảm nhận từ một CI hoặc nới gate sau outcome. [Đối chiếu code và nguồn](../v29/LEARNING_v29.md).


## Diễn giải kết quả âm và phạm vi cơ chế

K1+ cô lập một quyết định của vòng lặp trên implementation ghim: xử lý thêm chunk khi đã phủ đủ tín hiệu có thể đổi phần đuôi và chi phí. Đây là bằng chứng can thiệp trong setup đã thử; không tự chứng minh cùng chính sách dừng sẽ đem lại gain cho mọi model hoặc bài nhạc dài. Clock geometry đã có upstream PR5, nên đóng góp dự kiến là phép cô lập và đo ghép cặp, không nhận phát hiện shortfall là mới. [Đối chiếu mã upstream](../v27/UPSTREAM_PRIOR_ART.md).

K3 phân biệt hoàn thiện chiều dài decode với cải thiện endpoint đã chọn. Việc whole FAD giảm không thay được primary full/last3 chưa đạt WIN; aligned thiếu support cũng không thành bằng chứng không có effect. K7b giữ cùng lưới và initialization nhưng không xác nhận gain của fusion latent trong proxy này. Kết quả đó không kiểm trực tiếp A²SB, vốn khác representation và thuật toán; cũng không cho phép gán cơ chế gây giảm metric nếu chưa có thí nghiệm nhận dạng cơ chế. [K3](../v29/K3_SCALE_VERDICT.md), [K7b](../v29/K7B_SCALE_VERDICT.md), [prior art audio consensus](../v26/learn/K7_PRIOR_ART_UPDATE.md). K7a xác nhận gain PQ nhỏ của carry OFF dưới gate và proxy riêng, không xác nhận gain ViSQOL hoặc speedup; kết quả này không quy lỗi cho transformer nói chung.

K6 KILL loại tuyến clean-first10s reference dưới headroom gate đã khóa; đây không phải upper bound đã chứng minh cho mọi reference conditioning. V0 KILL loại split-residual trong separator/codec/scope đã thử; sự tăng metric ở mix không thay gate degraded pseudo-vocal. Localisation v29 giữ native FAIL; residual test60 đang chấm, chưa full-cohort verdict để quy lỗi VAE/restoration path. Ba kết quả trả lời ba câu hỏi khác nhau, không gộp thành kết luận rằng vocal separation nói chung không có ích. [K6](K6_PILOT_VERDICT.md), [V0](V_TRACK.md), [localisation](../v29/LOCALISATION_REPORT.md).

Trong nghiên cứu AudioSR cũ, model chạy được nhưng không qua headroom bộ nhớ; quality chưa đo ở nghiên cứu đó. Vì vậy việc đọc thấy pattern chunk dư ở code model thứ hai chỉ hỗ trợ câu hỏi về khả năng tổng quát, chưa là replication thực nghiệm. Bài hiện có thể mô tả audit có controls và các giới hạn này; claim về cải thiện cảm nhận, robotic, natural-song generality hoặc định vị nguyên nhân vẫn chưa được hỗ trợ. Không đổi model, metric hoặc gate để lấp các khoảng trống sau outcome. [Cost verdict](../v29/AUDIOSR_COST_VERDICT.md), [paper decision](PAPER_DECISION.md).


Nghiên cứu H3 mới đã hoàn tất inference16/16 cho AudioSR/Resemble/Apollo theo gate actual-device đặt trước quality. Điều này không sửa AudioSR cost verdict cũ hoặc tạo quality verdict mới. H5 target-superiority của K1+/K2/K5/K7a còn qua Holm6; composite WIN FWER chưa xác lập. [H3](../v30/H3_REPORT.md), [H5](../v30/H5_REPORT.md).

## H1: đối chứng upstream đã hoàn tất

PR5−baseline đạt WIN trên64 TRAIN tái dùng: raw tail PQ+0,250546 [0,183708;0,327760], ViSQOL+0,196547 [0,162861;0,232092]; cả năm whole NI đềuPASS, aligned cũngWIN. Whole FAD−0,001353 [−0,008967;0,005101] chỉ NI. PR5+K1+−PR5 là NULL_STRUCTURAL_IDENTICAL_PLAN, không thêm execution/gain ởinput30s. Contrast mô tả K1+ nominal−PR5 có tail PQ+0,056507 [0,014000;0,108347] và ViSQOL+0,024073 [0,007869;0,042346], nhưng không là incremental effect trênPR5 hoặc WIN mới. Common support loại2040 mẫu cuối; timing thiếu matched hardware baseline. [Report/bảng raw-aligned/coverage](../v30/H1_REPORT.md). SeedH1=20261119, verdict và CI K gốc giữ nguyên.

## H7: metric secondary đã hoàn tất

Zimtohrli COMPLETE_SECONDARY trên64 TRAIN, không missing. Improvement tail K1+ nominal−baseline +0.003772866 [0.003084526;0.004534082], PR5−baseline +0.003409334 [0.002734561;0.004144394], K1+ nominal−PR5 +0.000363531 [0.000176408;0.000588490]. Cả ba whole CI cũng dương và12 đối chiếu dấu với H1 raw PQ/ViSQOL đều concordant. Giữ internal DTW/energy matching, CI pointwise và mọi giới hạn validation; không WIN mới hoặc thay primary. [Bảng đủ whole/tail, missingness và provenance](../v30/H7_REPORT.md).
