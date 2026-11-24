# Kết quả bài A — đối chứng upstream, miền áp dụng và kết quả âm

Bản thảo20/11/2026, chỉ tổng hợp các aggregate đủ cohort đã verified. Các số dưới đây được chép và làm tròn từ báo cáo Kaggle; không chạy lại metric hoặc bootstrap. [Kết quả K](../v28/PAPER_RESULTS_DRAFT.md) giữ verdict gốc; [methods v30](PAPER_METHODS_v30.md) mô tả các nghiên cứu bổ sung. H2-Q đã có aggregate WIN_SHORT_GRID; localisation test60 đã cho NO_DOMINANT_STAGE và H6/F8 chưa cho phép official evaluation. Vì vậy đây chưa là kết quả xác nhận cuối của phương pháp.

C3 đã kiểm các aggregate H2-Q/H3/H4/H7 tại `c7679aaab5a`: 144/48/72/12 đối chiếu, tổng276 MATCH_INDEPENDENT. C1 kiểm669 input pins, AST/payload nguyên bytes, bốn exact refs COMPLETE/private-v1/source và output hashes. H3 giữ hai NULL và Resemble whole ViSQOL NI FAIL; H4 giữ NO_RESOLVED_MECHANISM; H7 có384channel-RMS/12sign labels khớp. Phạm vi là saved scalar aggregation/decision logic; không chứng nhận FAD/runtime/structural aliases/waveform scoring hoặc secondary test60. [Intake](../v32/C3_SECONDARY_INTAKE.md), [receipt](../../outputs/v32/provenance/c3_secondary_intake.json).

## 1. Đối chứng upstream thu hẹp claim incremental

Kiểm chứng C3 tạica4be529ae: scalar/runtime/structural H1 đã khớp trong phạm vi đã khóa, nhưng FAD point raw/aligned có sai khác ngoài tolerance được hai phép tính thứ ba xác nhận. Diagnostic cutoff gốc đã tái lập cả H1 raw/aligned; đây là kiểm implementation sau quan sát. FAD CIs vẫn MATCH_WITHIN_MC và NI upper PASS. Các số FAD dưới đây là pinned estimator C1, giữ nguyên cùng verdict; point độc lập được báo riêng. Chưa gọi full five-gate WIN đã được tái lập độc lập. [Phạm vi và hashes](../v32/C3_FAD_INTAKE.md), [deviation](../v32/DEVIATIONS.md).

Trên64 nguồn TRAIN tái dùng, PR5 cải thiện so với baseline theo cả primary raw và aligned sensitivity. Raw tail PQ tăng0,250546 [CI95:0,183708;0,327760] và tail ViSQOL tăng0,196547 [0,162861;0,232092]. Cả năm whole non-inferiority gates đều đạt. Whole FAD có delta−0,001353 [−0,008967;0,005101]: đạt NI theo margin đã khóa, chưa có superiority. Các endpoint/runtime đủ64, không missing. [H1: bảng đầy đủ và proof](H1_REPORT.md).

Tuy nhiên, strict stopping thêm vào PR5 không đổi execution plan ở input30s đã khóa. Native clock của PR5 dùng chunk1320960 và stride880640; input1323000 vẫn cần hai starts0/880640. PR5+K1+ alias chính waveform và timing record của PR5 trên64 nguồn, cho `NULL_STRUCTURAL_IDENTICAL_PLAN`. Delta0 và CI[0;0] biểu diễn identity cấu trúc, không phải hai execution độc lập hoặc kiểm định equivalence.

Contrast K1+ nominal−PR5 đã prereg cho mục đích mô tả: raw tail PQ+0,056507 [0,014000;0,108347], ViSQOL+0,024073 [0,007869;0,042346]. Các khoảng này không đo lợi ích incremental của PR5+K1+−PR5. Common support1320960 loại2040 mẫu cuối mà K1+ nominal không có valid output; kết quả không chứng minh fidelity toàn input. Runtime PR5−baseline là+0,548976 [0,036904;1,167875] s/source, nhưng baseline lịch sử thiếu hardware pins và PR5 giữ final unused carry/export. Không nhận hardware-matched speedup hoặc tác dụng riêng của clock từ timing này.

## 2. Prevalence hình học có mẫu số riêng

H2-G đọc duration metadata của catalog FMA:106558/106574 ID hợp lệ;16 duration bằng0 được giữ trong danh sách invalid. Với nominal clock,52531 tracks (49,2980%) có một chunk dư theo quy tắc input coverage. Với native PR5 clock, con số là53484 (50,1924%). Tỷ lệ calls dư tương ứng chỉ3,4316% và3,4779% trên tổng calls gốc. [H2-G: census, bins, sensitivity±1s và hashes](H2_REPORT.md).

Hai mẫu số trả lời hai câu hỏi khác nhau. Tỷ lệ tracks có extra start không phải tỷ lệ audio bị suy giảm, tỷ lệ người dùng được lợi hoặc phần trăm GPU runtime tiết kiệm. Duration catalog có độ phân giải hữu hạn; sensitivity±1s đã khóa không là confidence bound cho độ dài thật. H2-Q full16 TRAIN×sáu prefixes10/20/20.1/25/29.9/30s đã cho `WIN_SHORT_GRID`:25/29.9s WIN cả raw/aligned,20.1s NULL, controls10/20s alias identity. 30s reuse output cũng WIN theo target H2. Đủ primary/runtime16 và FAD10000 draws mỗi mode/length, missing=[]. Gate25s có raw tail PQ+0,105730 [0,053325;0,159933], ViSQOL+0,114277 [0,086154;0,149086]; năm whole NI đạt. Đây là effect trong grid TRAIN tái dùng, không fresh/full-song confirmation. Các CI pointwise, FAD16 còn bias, timing gồm export và hardware của30s reuse chưa recorded. [H2-Q đầy đủ](H2_REPORT.md), [bảng copy từ aggregate](results/H2_AGGREGATE.md).

## 3. Generality của pattern không đồng nghĩa replication chất lượng

H3 chọn trước outcome hai configured implementations có cùng pattern input coverage (AudioSR và Resemble Enhance), cùng Apollo làm đối chứng cấu trúc. Input28s, chunk15s và overlap2s cho hai candidates giảm starts0/13/26s xuống0/13s. Apollo có cùng plan0/13s cho cả hai policy và dùng alias. Mỗi model có đủ16 TRAIN nguồn tái dùng, full aggregate không missing; bootstrap10000/seed20261119, CI pointwise. [H3: prereg, pins, tất cả NI và raw/aligned](H3_REPORT.md).

| Model | Raw tail PQ Δ [CI95] | Raw tail ViSQOL Δ [CI95] | Quality verdict raw/aligned | Paired runtime Δ s/source [CI95] |
|---|---|---|---|---|
| AudioSR | −0,024562 [−0,073109;0,004172] | −0,033970 [−0,050477;−0,018130] | NULL / NULL; whole NI5/5 PASS | −20,204688 [−29,746862;−10,557539] |
| Resemble Enhance | 0,064807 [−0,006067;0,146604] | −0,085185 [−0,255901;0,004826] | NULL / NULL; whole ViSQOL NI FAIL | −16,539453 [−17,053510;−16,181564] |
| Apollo | 0 [0;0], alias | 0 [0;0], alias | Structural identity | 0 [0;0], cùng timing record |

AudioSR giảm thời gian nhưng tail ViSQOL giảm với CI loại0. Năm whole NI đạt không chứng nhận tail được bảo toàn. Resemble có tail PQ point estimate dương nhưng CI cắt0, còn whole ViSQOL lowerCI−0,090095 thấp hơn margin−0,02. Runtime giảm không đáp ứng quality gate của hai model.

Summary H3 là `POLICY_CLASS_OBSERVED_QUALITY_MIXED`, tên nhánh prereg bao gồm trường hợp ít nhất một candidate NULL. Ở đây cả hai đều NULL; nhãn MIXED không hàm ý có một quality WIN. Pattern input coverage xuất hiện ở các implementations đã kiểm, nhưng cải thiện quality không được replication trong hai cấu hình này. Apollo chỉ xác nhận adapter có cùng plan; alias không hiệu chuẩn false-positive rate, equivalence hoặc independent replication.

Phạm vi gồm context low-level không mặc định và speech→music của Resemble, native preprocessing/stitch riêng từng model, TRAIN reuse, FAD16 bias và timing có export. Arm order gắn với worker; không nhận dạng riêng order effect. Các kết quả không xếp hạng absolute quality giữa models hoặc cho phép thay model/length/endpoint để tìm kết quả dương.

## 4. Padding và carry chưa giải quyết cơ chế

H4 giữ saved first decoded chunk và baseline Z1, chỉ chạy48 final-chunk calls mới cho factorial zero/reflect×carryON/OFF trên16 TRAIN nguồn. P là reflect−zero, C là carryOFF−ON và I là tương tác. Rule đã khóa yêu cầu hai tail metrics PQ/ViSQOL và raw/aligned cùng dấu, với adjusted intervals loại0. Full aggregate cho `NO_RESOLVED_MECHANISM`; cả P/C/I đều `UNRESOLVED`. [H4: toàn bộ12 hàng primary và các whole trade-offs](H4_REPORT.md).

| Contrast raw | PQ mean / adjusted interval | ViSQOL mean / adjusted interval |
|---|---|---|
| P | 0,005809 / [−0,055043;0,057090] | 0,004317 / [−0,013117;0,020252] |
| C | 0,010225 / [−0,001736;0,029312] | −0,000531 / [−0,003788;0,002574] |
| I | 0,003710 / [−0,006752;0,015547] | −0,003044 / [−0,010309;0,003103] |

Adjusted intervals dùng quantiles0.05/12 và1−0.05/12; mọi interval raw/aligned đều chứa0. Aligned carry PQ CI95 riêng lẻ là[0,000202;0,023892], nhưng adjusted interval[−0,001559;0,029372] và ViSQOL không resolve. Chọn endpoint này sẽ bỏ rule prereg. Kết quả không chứng minh pad/carry vô tác động hoặc tương đương, cũng không phân rã toàn bộ nguyên nhân của K1+. Nominal clock, first chunk cố định và TRAIN reuse giới hạn diễn giải. Runtime chỉ phản ánh phần execution mới; không so với full baseline để nhận speedup.

## 5. Multiplicity và metric bổ sung giữ vai trò giới hạn

H5 kiểm sáu target-superiority claims hồi cứu, Bonferroni2 trong mỗi OR claim rồi Holm6. K1+/K2/K5/K7a còn qua điều chỉnh, p Holm lần lượt0,00119988/0,00119988/0,00639936/0,03479652; K3 và K7b không reject. Đây không là verdict WIN mới. Whole NI/FAD và lịch sử pilot/selection chưa có family-wise guarantee chung: `COMPOSITE_WIN_FWER_NOT_ESTABLISHED`. P nhỏ không thay effect size hoặc xác nhận ý nghĩa cảm nhận. [H5](H5_REPORT.md).

H7 Zimtohrli đủ64 nguồn cho ba contrasts K1+ nominal−baseline, PR5−baseline và K1+ nominal−PR5, ở whole/tail. Cả sáu endpoint có CI theo chiều distance giảm;12 đối chiếu dấu với H1 raw PQ/ViSQOL là `CONCORDANT_SIGN`. Đây là đồng thuận mô tả trên cùng outputs, không12 replication độc lập hoặc human validation. Zimtohrli có internal DTW/energy matching; contrast nominal−PR5 vẫn chỉ mô tả trên common support. [H7: toàn bộ CI và settings](H7_REPORT.md).

Các nghiên cứu hoàn tất hỗ trợ câu chuyện hẹp về tác động phụ thuộc implementation của stopping policy. H1 thu hẹp claim incremental sau upstream fix; H3 không cho replicated quality benefit; H4 giữ cơ chế chưa giải quyết. Localisation đã đủ60 nguồn/90 score proofs/sáu bundles và cho SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE. A/B đều vượt envelope nhưng CI paired A−B chứa0 ở cả ba separator/raw-aligned, primary48 đầy đủ. Không nhận dạng được tầng trội hoặc equivalence; test60 không là final official evaluation. [Bảng và giới hạn](../v32/LOCALISATION_INTERPRETATION.md). H6/F8 còn DRAFT và đánh giá `NOT_READY_FOR_TARGET_SUBMISSION` giữ nguyên. [Claim-to-evidence và các phần còn thiếu](PAPER_PLAN_v30.md).

## Bổ sung kiểm chứng ngày20/11

C3 tại `b4586170bac3`: tám tail vectors K1/H1 giữ cận dưới dương sau LOO và loại1/2/4/8 effect lớn nhất; chỉ độ nhạy sau outcome, chưa full NI/compound WIN hoặc perceptual validation. Raw C4 có30Mel-SSIM/30KL MATCH_INDEPENDENT ở tolerance đãkhóa; loại PQ/ViSQOL/aligned/FAD/vocal/full harness. [Intake](../v32/C3_ROBUSTNESS_INTAKE.md).

C4 tại `7218953a381a`: hai fixed TRAIN sources mỗi nguồn48VALID records/sáu raw C/X scalar parity rows,0restoration/separation calls mới; SM0 CLI khả thi nhưng output PCM_16 dài2200920frames và chưa author-score/environment/adapter-parity reproduction. Quyền đọc17H1kernels+metricwheels đãkiểm, không C1 IAM mutation. [Phạm vi](../v32/C4_FOLLOWUP_INTAKE.md).

## Bổ sung kiểm chứng ngày20/11/2026

[H5 source-snapshot replay](../v32/C3_REPRODUCTION_INTAKE.md) của C3 tại `bb7cd2b05afc` đã được C1 kiểm 5 input pins, 3 output hashes và 20 trường khoa học. Table/source-deltas khớp nguyên bytes. [Hướng dẫn tái lập Paper A](../v32/PAPER_A_REPRODUCTION.md) được liên kết từ README, khóa source/reference/input/runtime; lệnh mới chỉ được kiểm metadata/cú pháp, chưa chứng nhận private GitHub/README route. Đây không là estimator độc lập mới hoặc full-paper reproduction.

[C4 FAD/CLI/SEP](../v32/C4_FAD_CLI_INTAKE.md) tại `b6799dd33cad`: saved-vector TRAIN64 FAD khớp 12 points/contrasts và 7 controls theo pinned implementation C1; C1 kiểm bundle 19 source hashes và hai function ASTs. SM5 nguyên CLI PR5 xuất PCM_16 đúng 1323000 frames trên hai nguồn cố định; SEP r3 đủ support 1320960, không metric/training. Giữ r1/r2 failures, SM0 length khác và các gap author-score/environment/adapter parity. Không full harness/FREEZE hoặc quyền C2 dev/confirm.

[Ledger C3](../v32/C3_MANUSCRIPT_INTAKE.md) tại `55ba3bf0fd6c`: 5268 numeric occurrences/32 docs; C1 kiểm vị trí token, 13 evidence hashes và 814 saved-value bindings, gồm 128 manuscript bindings chọn trước khi intake. Labels là 771 MATCH_INDEPENDENT, 12 MATCH_WITHIN_MC, 5 lần lặp FAD MISMATCH, 26 PROVENANCE_OK và 4454 NOT_TRACEABLE. NOT_TRACEABLE gồm ngày/cấu hình, không là kết luận số sai. Snapshot không chứng nhận prose mới, toàn manuscript hoặc peer review chính thức; ba FAD discrepancies vẫn giữ.
