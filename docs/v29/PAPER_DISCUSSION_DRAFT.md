# Bản nháp thảo luận — điều nhận dạng được từ audit SonicMaster

Bản nội bộ ngày 19/11/2026 giờ Việt Nam, nối [tóm tắt](PAPER_ABSTRACT_DRAFT.md), [phương pháp](PAPER_METHODS_DRAFT.md) và [kết quả](../v28/PAPER_RESULTS_DRAFT.md). Phần dưới diễn giải evidence đã kiểm; không mở thí nghiệm hoặc thay quy tắc quyết định.

## Vị trí bài A sau đối chứng upstream

Quyết định v32 đặt bài B do C2 là paper chính; A là audit tích hợp hoặc bài ngắn. H1 không có incremental benefit của K1+ trên PR5 ở30s; H3 hai quality NULL và H4 cơ chế unresolved giữ nguyên. H2 WIN_SHORT_GRID ở25/29.9s là evidence trong grid TRAIN, không cứu claim phương pháp mới hoặc generality full-song. [Quyết định](../v32/DECISIONS.md), [H2](../v30/H2_REPORT.md).

## Chính sách dừng là đối tượng can thiệp

K1+ cho bằng chứng ghép cặp rằng xử lý thêm chunk sau khi input đã được phủ có thể làm xấu các endpoint đuôi và tăng chi phí trong cấu hình SonicMaster được thử. Việc một chunk không bổ sung coverage chưa đủ để kết luận output của nó không có tác dụng: model phi tuyến, carry conditioning và phép trộn vẫn có thể thay đổi vùng đã phủ. So sánh S_on−S_off cung cấp phép đo cho chính quyết định dừng đó. Kết quả hữu ích ở mức implementation vì nó nối một điều kiện vòng lặp cụ thể với metric và runtime của cùng nguồn. [K1+ scale](../v28/K1PLUS_SCALE_VERDICT.md), [coverage và support](CHUNK_COVERAGE_FIGURE.md).

Contrast này bao gồm các hệ quả đi kèm chính sách: số chunk được encode, model calls, carry, stitch và export. Nó chưa tách riêng ảnh hưởng của zero padding khỏi các thành phần ấy. Runtime cũng giữ thứ tự arm và first-call effects của protocol, không là benchmark phần cứng với nhiều lần chạy độc lập. Do đó không diễn giải gain thành một định luật rằng bỏ chunk cuối luôn cải thiện mọi pipeline. Sửa clock geometry và dừng chunk dư là hai can thiệp khác nhau; upstream PR5 đã có phần geometry trước SC203. [Phương pháp](PAPER_METHODS_DRAFT.md), [prior art](../v27/UPSTREAM_PRIOR_ART.md).

K3 bổ sung một phân biệt quan trọng: tăng support giải mã không tự bảo đảm chất lượng ở đuôi. Raw full/last3 không đạt WIN, dù whole FAD ở bảng phụ giảm. Aligned last3 ViSQOL chỉ có 37/56 nguồn vì 19 cửa sổ không còn đủ độ dài sau alignment; INCONCLUSIVE ở đây giữ nguyên thiếu evidence, không phải xác nhận không có effect. Pooled common vẫn INCOMPLETE và không được thay bằng một kết luận trên subset. [K3](K3_SCALE_VERDICT.md).

## Gain nhỏ cần giữ trade-off và miền đo

K2, K5 và K7a đạt quy tắc WIN nhưng không cho cùng một loại lợi ích. K2 tăng hai primary whole metrics với runtime tăng. K5 tăng ViSQOL rất nhỏ trong khi FAD xấu đi, dù vẫn nằm trong biên không kém hơn, và runtime tăng. K7a chỉ đạt superiority ở PQ trên các cửa sổ blend của proxy; CI ViSQOL và runtime cắt 0. Những khác biệt này cần đi cùng nhãn WIN, vì nhãn đó không có nghĩa mọi metric đều tốt lên hoặc người nghe sẽ thích đầu ra hơn. [K2](K2_SCALE_VERDICT.md), [K5](../v28/K5_SCALE_VERDICT.md), [K7a](K7A_SCALE_VERDICT.md).

Ở K7a, L10 ghi decoded chunks trong vùng wall_s còn N10 không ghi; cả hai vẫn encode carry. Delta runtime đo đường chạy đã khóa và chứa chênh I/O, không đo riêng chi phí conditioning hoặc một fast path đã bỏ encode. Không có cơ sở báo speedup, trừ I/O khỏi số đã đo hoặc dựng CI điều chỉnh sau outcome. Gain PQ cũng không định vị lỗi ở transformer nói chung. [Đối chiếu source và flags](../../outputs/v29/provenance/k7a_runtime_scope_reading.json).

PQ dự đoán production quality; ViSQOL là metric dự đoán theo recipe và support cụ thể. Các target ngắn được dùng theo contract thực thi, nhưng chưa có validation cảm nhận riêng cho miền đó. FAD đo khoảng cách ở mức cohort; ghép cặp và giữ cùng cỡ mẫu không tự loại finite-sample bias. Nghiên cứu không có human listening hoặc detector robotic đã validate, nên hiệu ứng metric được giữ đúng đơn vị và phạm vi, không đổi thành preference hay bằng chứng giảm robotic. [Phạm vi metric đã đọc](LEARNING_v29.md), [numerical reproducibility](../v28/NUMERICAL_REPRODUCIBILITY.md).

## Localisation chưa nhận dạng được tầng gây lỗi

Native TRAIN screen chỉ giữ Mel-Band; HTDemucs/SCNet fail resum max. Đây là kết quả lịch sử được bảo toàn, không là gate hiện hành sau deviation v29b. Reviewer ruling trước test giữ vocal native và dựng accompaniment residual cho cả ba separator; mọi screen khác và TRAIN calibration giữ nguyên. Ba inference test60 đã verified, core/supplement scoring đang tiến tới aggregate đầy đủ. Chưa có test verdict, nên chưa nhận operational VAE/restoration-path dominance. [Ruling](TEST_SUBSET_RULING.md), [native appendix](LOCALISATION_NATIVE_MODE_APPENDIX.md), [report](LOCALISATION_REPORT.md).

Với accompaniment residual, tổng stems đúng mixture do phép dựng ngay cả khi vocal sai. Resum identity không đo accuracy; native resum chỉ phản ánh mixture fidelity. Cross-separator agreement không loại shared bias hoặc biến pseudo-reference thành true stem. Deviation đã ghi trước test dùng floor max(TRAIN consistency,cross-separator C distances), không chọn theo Cv/S. Test60 giữ đủ48 vocal+12 no-vocal và không loại nguồn1592523 từ chẩn đoán TRAIN. [Prereg/deviation](PREREG_LOCALISATION.md), [TRAIN outlier](TRAIN_OUTLIER_1592523.md).

V0 và v29 trả lời hai câu hỏi riêng. V0 KILL tuyến split-before-codec đã thử, không được mở lại từ gain mix. V29 dùng separator như công cụ đo và đang chạy theo residual ruling; chưa có full-cohort localisation verdict. Theo v32, Method B do C2 sở hữu và prereg các nhánh mù trước verdict; C1 chỉ chuyển verdict đầy đủ đã verified/committed. Pilot chỉ trên TRAIN/fresh theo gate khóa trước, không tune từ test60 hoặc nhận separation nói chung vô ích. [V0](../v28/V_TRACK.md), [v29](LOCALISATION_REPORT.md), [authority v30](../v30/REQUEST_v30.md).

## Kết quả âm giới hạn từng giả thuyết đã thử

K6 KILL chỉ loại cấu hình oracle clean-first reference dưới headroom gate đã khóa, không là upper bound cho mọi cách conditioning. K7b NULL giữ bằng chứng primary PQ và ViSQOL giảm trên proxy; nó không phải equivalence và không bác bỏ A²SB, vốn khác representation và thuật toán. K4 exploratory INCONCLUSIVE không được dùng để kết luận mọi lỗi biên đều vắng mặt. Mỗi verdict gắn với contrast, cohort và endpoint riêng; không gộp chúng thành một kết luận chung về codec, transformer hoặc latent fusion. [K6](../v28/K6_PILOT_VERDICT.md), [K7b](K7B_SCALE_VERDICT.md), [A²SB](../v26/learn/K7_PRIOR_ART_UPDATE.md), [K4](../v27/K4_POSITION_REPORT.md).

Giữ các kết quả âm cạnh gain giúp phân biệt việc đạt quy tắc quyết định với câu hỏi cơ chế còn chưa giải đáp. NULL không thay cho phép chứng minh tương đương; INCONCLUSIVE không thay cho kết quả âm đủ evidence; KILL theo pilot không chứng minh một họ phương pháp không thể hữu ích. Các nhãn này cần đọc cùng effect, CI, missingness và lý do gate. [Chỉ mục verdict](PAPER_EVIDENCE_INDEX.md).

## Phạm vi thống kê, dữ liệu và khả năng tổng quát

Đơn vị resampling là nguồn. K1+ dùng đủ 64 nguồn gồm pilot 16; các scale có selection dùng confirmation 56 loại selection 8 nhưng giữ confirmation 8 đã quyết định mở scale. CI source-bootstrap pointwise mô tả cohort cuối theo estimator đã khóa; chưa được hiệu chuẩn conditional hoặc family-wise cho chuỗi lựa chọn, continuation và OR endpoints. Không dùng số cửa sổ hoặc số hàng registry làm tăng n, và không gọi toàn bộ confirmation 56 độc lập với quyết định pilot. [Phương pháp](PAPER_METHODS_DRAFT.md).

Các nguồn K thuộc official TRAIN; fresh chỉ mô tả lịch sử tuyển chọn SC203, không chứng minh model-unseen. Proxy K7 ghép variants của cùng excerpt. AudioSR study cũ giữ NOT_CHEAP_AT_LOCKED_SETTINGS; H3 là nghiên cứu mới với actual-device gate khóa trước quality, hai configured positives và Apollo control. AudioSR/Resemble full16 đều NULL raw/aligned, Apollo là structural alias NULL. Summary H3 COMPLETE với POLICY_CLASS_OBSERVED_QUALITY_MIXED; tên nhánh này bao gồm cả hai NULL, không khẳng định một model thắng. Code pattern và feasibility chỉ định phạm vi thực nghiệm. [AudioSR lịch sử](AUDIOSR_COST_VERDICT.md), [H3 và scope](../v30/H3_REPORT.md).

AudioSR cho thấy lợi ích thời gian có thể đi cùng suy giảm metric ở đuôi. Bỏ call thứ ba giảm paired runtime20,204688 [10,557539;29,746862] s/source, nhưng tail ViSQOL có delta−0,033970 [−0,050477;−0,018130], còn PQ−0,024562 [−0,073109;+0,004172] chưa có superiority. Năm whole NI đạt chỉ giới hạn mức kém hơn theo margin trên toàn clip, không chứng nhận tail an toàn hoặc hai waveform tương đương. Điều kiện phủ đủ input không xác định tác dụng của phần xử lý và stitch tiếp theo; bằng chứng này thu hẹp mọi khẳng định rằng strict stopping luôn cải thiện quality. Giữ đủ16 TRAIN tái dùng, cấu hình28s/15s/2s, CI pointwise và order gắn worker; không đổi model, độ dài hoặc gate để tìm kết quả dương. [Bảng raw/aligned, FAD và timing](../v30/results/H3-AUDIOSR_AGGREGATE.md).

Provenance ghi package, cohort, evaluator, source hashes và kết quả cùng exact ref; những liên kết đó giúp kiểm claim và phát hiện lệch snapshot. Chúng không khắc phục bias của pseudo-reference, xác nhận validity cảm nhận hoặc biến lịch sử Git thành đăng ký trước qua registry độc lập. Tương tự, numerical parity trên một fixture không bound sai số toàn cohort hoặc mọi backend. [Chronology](../../outputs/v29/provenance/k7_protocol_chronology_verified.json), [ruling numerical](../v28/NUMERICAL_REPRODUCIBILITY.md).

Resemble bổ sung một giới hạn khác: tail PQ point estimate dương nhưng CI cắt0, tail ViSQOL CI cũng cắt0; whole ViSQOL NI thất bại, raw lowerCI−0,090095 dưới margin−0,02. Runtime giảm16,539453 [16,181564;17,053510] s/source chỉ là lợi ích thời gian của setup này. Cùng hình học calls3→2 không tạo replicated quality benefit. Giữ speech enhancer trên music và context low-level khác defaults; không suy kết quả cho native speech hoặc mọi cấu hình. [Resemble và summary](../v30/H3_REPORT.md).

H4 cho NO_RESOLVED_MECHANISM trên full16: P/C/I đều UNRESOLVED, mọi adjusted tail PQ/ViSQOL interval ở cả raw/aligned chứa0. Carry OFF có aligned PQ CI95 dương, nhưng adjusted interval cắt0 và ViSQOL không resolved; lấy riêng endpoint này sẽ bỏ quy tắc đã khóa. Kết quả giữ mở vấn đề cơ chế, không xác nhận zero-padding/carry gây toàn bộ suy giảm K1+ hoặc chứng minh chúng vô tác động. Can thiệp chỉ trên nominal final chunk, first chunk cố định và TRAIN tái dùng; không đổi cell, cohort hoặc gate sau số. [Bảng và scope H4](../v30/H4_REPORT.md).

## Đóng góp hiện tại và khoảng trống của bài

Bằng chứng mạnh nhất hiện tại là can thiệp chính sách dừng có đối chứng trong một implementation và báo cáo các trade-off cùng kết quả âm. Clock geometry của upstream PR5, stepwise audio consensus của A²SB và thảo luận latent artifacts/segment consistency trong SonicMaster được credit như prior art. Phần thảo luận này không nhận các ý tưởng đó là mới và không suy tính mới chỉ từ việc hoàn tất các job. [Mở đầu và prior art](PAPER_INTRO_DRAFT.md).

Framing phù hợp là audit pipeline trong miền đã kiểm. Attribution vocal, generality ngoài setup và ý nghĩa cảm nhận vẫn chưa được hỗ trợ; do đó đánh giá NOT_READY_FOR_TARGET_SUBMISSION giữ nguyên. Các khoảng trống là giới hạn khoa học của evidence hiện có, không phải lý do mở arm/model/cohort mới hoặc nới gate sau outcome. Một bản thảo đầy đủ hơn về diễn giải giúp người đọc đánh giá đúng kết quả, nhưng không tự nâng mức đóng góp lên A*/A hoặc Q1/Q2. [Paper decision](../v28/PAPER_DECISION.md), [readiness](PAPER_READINESS.md).

## Đối chứng upstream, census và đa so sánh trong v30

H1 phát hiện giới hạn quan trọng cho claim incremental: PR5 dùng native chunk1320960/stride880640 nên input1323000 vẫn cần hai starts[0,880640]. Strict stop không bỏ call nào; alias P5K1=P5 đã kiểm trên64 nguồn. K1+ nominal WIN không tự chứng minh tốt hơn clock fix upstream. Full64 aggregate cho PR5−baseline WIN (raw/aligned). Contrast mô tả K1+ nominal−PR5 có tail PQ+0,0565 [0,0140;0,1083] và ViSQOL+0,0241 [0,0079;0,0423] trên common1320960; đây không phải incremental effect của P5K1−P5. Final2040 nằm ngoài support chung và baseline thiếu hardware pins, nên không nhận fidelity toàn input hoặc hardware-matched speedup. [H1](../v30/H1_REPORT.md).

H2-G đo hai mẫu số khác nhau:49,2980%/50,1924% tracks có extra starts theo nominal/native clock, nhưng tỷ lệ calls dư chỉ3,4316%/3,4779%. Không suy runtime giảm một nửa hoặc chất lượng xấu trên nửa catalog; duration metadata và corpus FMA giới hạn external validity. H2-Q giữ lưới prefix10–30s trên16 TRAIN, chưa thay natural full-song validation. [H2](../v30/H2_REPORT.md).

H5 đã kiểm sáu target-superiority claims: K1+/K2/K5/K7a còn qua Holm6, K3/K7b không reject. Whole NI/FAD và chuỗi selection/continuation chưa có FWER chung; COMPOSITE_WIN_FWER_NOT_ESTABLISHED giữ nguyên. Phân tích hồi cứu này không biến gains nhỏ thành perceptual benefit, không đổi verdict K. [H5 và p-values gốc](../v30/H5_REPORT.md).

H7 Zimtohrli đủ64 nguồn cho cả ba contrast ở whole/tail theo chiều improvement dương;12 đối chiếu dấu với H1 raw PQ/ViSQOL đều concordant. Đồng thuận này chỉ mô tả các metric trên cùng output, không là12 replication độc lập hoặc perceptual validation. Internal DTW/energy matching cũng làm H7 khác sensitivity raw clock. K1+ nominal−PR5 vẫn là contrast mô tả; structural NULL của incremental P5K1−P5 không đổi. [H7 và toàn bộ CI](../v30/H7_REPORT.md).
