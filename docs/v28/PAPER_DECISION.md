# Quyết định paper hiện hành — sau H1 full64, v29b/v30 tiếp tục

Ngày20/11/2026 giờViệt Nam: NOT_READY_FOR_TARGET_SUBMISSION. Localisation residual test60 đã mở theo v29b và là ưu tiên1; ba inference/supplement đãverified, core còn chạy, chưa verdict đủcohort. H1 full64 xác nhận PR5−baseline WIN và PR5+K1+−PR5 NULL_STRUCTURAL_IDENTICAL_PLAN. Giữ credit upstream và common1320960/final2040 exclusion; không claim incremental gain sauPR5 ở30s. H3/H4 aggregates tiếp tục theo prereg mới, AudioSR study cũ vẫnpark. H5 hoàn tất; H7 COMPLETE_SECONDARY64,12 đối chiếu dấu cùng PQ/ViSQOL nhưng không đổi primary/perceptual claim; MethodB sau verdict test60, F8trống. [H1](../v30/H1_REPORT.md), [H7](../v30/H7_REPORT.md), [kế hoạch hiện hành](../v30/PAPER_PLAN_v30.md), [readiness](../v29/PAPER_READINESS.md).

Phần dưới là snapshot18/11 trước ruling v29b/v30, giữ để bảo toàn chronology; các dòng test60đóng/không mởH là lịch sử, không gate hiện hành.

# Snapshot18/11 — K có gain nhỏ, native localisation chưa qua gate

Ưu tiên mentor về định vị lỗi đã được thực hiện tới selection TRAIN và verdict v29. **Không đủ separator để định vị VAE/transformer**; test60 giữ đóng, không nới gate. K-track có K1+ WIN, K5 WIN nhỏ, K2 WIN nhỏ trên confirmation56 và K3 Z646 NULL trên confirmation 56; K7b latent scale cũng NULL, cả hai primary CIs âm. K7a waveform WIN nhỏ qua PQ trên confirmation 56; ViSQOL/runtime CI cắt 0. Mục tiêu A*/A hoặc Q1/Q2 không đổi; chưa cam kết venue hoặc gọi hồ sơ đã đủ. [Venue facts theo năm/ngành](VENUE_EVIDENCE.md).

## Bằng chứng hiện có

K7a **WIN trên confirmation 56**, N10−L10 (carry OFF−ON), primary raw blend_mean: ΔPQ +0.010451608 [+0.001462799; +0.021424768], ΔViSQOL +0.001846464 [-0.002020856; +0.006082729]. Chỉ PQ đạt superiority; CI ViSQOL cắt 0. Cả năm whole NI gates PASS; aligned sensitivity cũng WIN, không required missingness. Whole raw FAD +0.000547174 [-0.002094088; +0.002226215] chỉ NI. Runtime -0.046233640 [-0.132388239; +0.051280342] s/source, CI cắt 0, chưa xác nhận speedup. Gain PQ nhỏ trên proxy ghép variants, không là cải thiện cảm nhận/robotic hoặc natural-song generality. [Verdict và evidence](../v29/K7A_SCALE_VERDICT.md).

L10 ghi decoded chunks trong wall_s, N10 không ghi; cả hai giữ carry encoding. Runtime gồm chênh I/O, không tách riêng chi phí conditioning; không trừ I/O, tính CI điều chỉnh hoặc chạy lại inference.

K5 R10−U10, xác nhận 56 nguồn ngoài selection8: raw whole ΔViSQOL +0,003278766 [+0,001168030; +0,005522116], ΔPQ +0,000511323 [−0,001978128; +0,003138721]. **WIN theo prereg**, cả năm CI-bound NI gates PASS. FAD tăng +0,003457225 [+0,000042735; +0,006936562], xấu đi nhưng vẫn trong margin +0,02; gain ViSQOL rất nhỏ, không có claim cảm nhận/robotic. Runtime tăng +0,039770706 s/source [+0,028565042; +0,050153054], cùng 10 NFE; aligned cũng WIN. [Verdict và evidence](K5_SCALE_VERDICT.md).

K2 **WIN trên confirmation56**, peak−hard: raw whole ΔPQ +0.008421821 [+0.004246652; +0.012658242], ΔViSQOL +0.003301656 [+0.001601818; +0.005266608]. Cả năm whole CI-bound NI gates PASS; aligned sensitivity cũng WIN. FAD +0.000005069 [-0.004776638; +0.005459695] chỉ NI, không superiority. Runtime tăng +0.025690855 [+0.012568213; +0.039273866] s/source. Selection8 đã loại khỏi xác nhận; gain nhỏ, không claim cảm nhận/robotic hoặc generality. [Verdict và hashes](../v29/K2_SCALE_VERDICT.md).

K1+ **WIN** trên đủ 64 nguồn TRAIN đã khóa: raw tail S_on−S_off ΔPQ +0,307054 [+0,229557; +0,395787], ΔViSQOL +0,220620 [+0,184964; +0,257675]. Cả năm whole NI gates PASS; aligned sensitivity cũng WIN. FAD -0,005218 [-0,013908; +0,002060]: NI theo margin +0,02; CI cắt 0 nên chưa có superiority. Runtime giảm -5,233744 [-5,668052; -4,732741] s/source theo chiều fix−baseline. [Verdict và bảng đầy đủ](K1PLUS_SCALE_VERDICT.md).

K3 **NULL trên confirmation 56**, Z646−B645, primary raw full/last3: ΔPQ +0.015462543 [-0.013532146; +0.045534429], ΔViSQOL -0.003309075 [-0.006048500; -0.000541434]. PQ chưa có superiority, ViSQOL giảm nhẹ; cả năm whole NI gates PASS. Aligned sensitivity INCONCLUSIVE vì last3 ViSQOL chỉ có 37/56 nguồn; 19 cửa sổ dưới 3 s giữ NA. NULL nghĩa là không đạt WIN theo gate, không chứng minh effect bằng 0. Pooled common vẫn INCOMPLETE_COMMON_AGGREGATION; p0 bất biến, không recompute hoặc transport. [Verdict, runtime và hashes](../v29/K3_SCALE_VERDICT.md).

K7b **NULL trên confirmation 56**, L_grid−W_grid, primary raw blend_mean: ΔPQ -0.019908603 [-0.038256978; -0.001890174], ΔViSQOL -0.021316428 [-0.039906314; -0.005152602]. Cả hai primary CIs dưới 0, không có superiority; cả năm whole NI gates PASS. Aligned sensitivity cũng NULL, required missingness rỗng. Whole raw FAD -0.002543418 [-0.005481187; +0.000668698] chỉ NI, chưa superiority. Runtime tăng +0.120248493 [+0.041072072; +0.200472280] s/source. NULL không là equivalence hoặc effect bằng 0. [Verdict và evidence](../v29/K7B_SCALE_VERDICT.md).

K6 oracle KILL đóng input/self-ref, V0 KILL đóng tuyến split-before-codec đã thử; K4 exploratory INCONCLUSIVE, long proxy INCONCLUSIVE_FULLSONG_GENERALITY. Phase A và M1/M2 đóng với zero adopted detector pairs. Giữ kết quả âm, missingness và giới hạn nhãn; không human listening.

Selection r2 đã COMPLETE, kiểm một output selection và 93 screen metadata hashes/settings/cohort. Chỉ Mel-Band RoFormer PASS; HTDemucs và SCNet-small chỉ FAIL native-resum max > 0,30. Verdict **SEPARATOR_FLOOR_TOO_HIGH / TRAIN_SELECTION_INSUFFICIENT** theo ngưỡng tối thiểu hai. Test60 giữ đóng: chưa có contrasts/CI, không quy lỗi VAE hay transformer và không search thêm separator/ngưỡng. Mel platform vẫn CANCEL_ACKNOWLEDGED, worker COMPLETE đủ 24 nguồn; không rerun. [Báo cáo localisation và hashes](../v29/LOCALISATION_REPORT.md).

## Lựa chọn framing và giới hạn

| Framing | Đánh giá hiện tại | Bằng chứng còn thiếu |
|---|---|---|
| K: audit pipeline và can thiệp không retrain | K1+ có quality/runtime gain; K2/K5 có gain nhỏ với FAD trade-off và runtime tăng | Same-defect quality generality trên model mở khác, cơ chế và ý nghĩa cảm nhận; K7a đã hoàn tất với gain PQ nhỏ trên proxy |
| v29 localisation | Vòng này không định vị được; kết quả phương pháp âm do TRAIN_SELECTION_INSUFFICIENT | Không thể lấp bằng model duy nhất hoặc threshold search; muốn tiếp cần thiết kế độc lập trên TRAIN/fresh |
| K+V như phương pháp có lợi | Chưa được hỗ trợ | Không ghép V0/v29 âm thành gain; có thể dùng như giới hạn thiết kế nếu câu hỏi paper mạch lạc |

Ưu tiên bản thảo về bằng chứng pipeline K, giữ localisation như giới hạn có prereg. Đây là cách báo cáo dữ liệu hiện có, không tự đổi gate hoặc bỏ ưu tiên mentor. **Chưa đủ bằng chứng để khẳng định đạt mức A*/A hay Q1/Q2.** Một cải thiện ViSQOL nhỏ trên một implementation chưa tự là đóng góp rộng; WIN không thay đánh giá giá trị khoa học/cảm nhận.

[Bản mở đầu](../v29/PAPER_INTRO_DRAFT.md) và [phương pháp](../v29/PAPER_METHODS_DRAFT.md) cụ thể hóa framing này: phân biệt input coverage, decoder support và hệ quả đầy đủ của chính sách dừng; giữ chronology ở phạm vi Git/manifest. [Learning L11](../v29/LEARNING_v29.md) đối chiếu hai audit metric audio để đánh giá loại evidence, không biến tiền lệ thành checklist nhận bài hoặc đổi thực nghiệm.

Clock fix/shortfall đã có trước ở [SonicMaster PR5](../v27/UPSTREAM_PRIOR_ART.md); SC203 chỉ có thể nhận đóng góp cô lập chunk dư cùng paired quality/runtime đã kiểm, không hình học clock. A²SB đã có stepwise audio consensus; không gọi ý tưởng K7b là mới. [Prior art](../v26/learn/K7_PRIOR_ART_UPDATE.md).

## Công việc được phép tiếp tục

- K1+/K2/K3/K5/K7a/K7b primary scale đã xác minh. K3 NULL/common INCOMPLETE giữ riêng; K7a WIN qua PQ và K7b NULL trên proxy. Không còn compute K được phép cần chạy; chỉ đồng bộ hồ sơ và kiểm claim. [K7a](../v29/K7A_SCALE_VERDICT.md), [K3](../v29/K3_SCALE_VERDICT.md).
- AudioSR là model bổ sung duy nhất đã chọn trước outcome. Cost-r2 chạy thành công nhưng reserved memory vượt gate 14 GiB, nên quality park; không thay bằng allocated memory, đổi settings hoặc chọn model khác sau kết quả. K7a đã WIN nhỏ trên proxy, K7b NULL; cả hai không chứng minh generality nhạc thật.
- AGR33–38 đã đóng sau một vòng sửa; AGR39/40 đã đóng correction1/1; AGR41 correction1/1 đã đóng, resource UNKNOWN và dependency claim sai bị loại. Các claim chưa kiểm hoặc không có nguồn không đi vào paper. [Review](AG34_AG35_REVIEW.md), [AGR36–39](../v29/AG36_39_FINAL_REVIEW.md).
- Giữ test60 bất biến/không chạy do selection fail. F8 trống; test ngoài subset không chạm. Không tìm thêm separator/ngưỡng, không mở V0/V1 hoặc taxonomy.

[Ghi chú reproducibility](NUMERICAL_REPRODUCIBILITY.md) giữ numerical 1-ULP đã quan sát ở fixture, atol/scorer profiles theo từng nguồn và giới hạn FAD phi tuyến. [Bản nháp kết quả](PAPER_RESULTS_DRAFT.md) ghi riêng K5 superiority/NI/trade-off, K2 gain xác nhận nhỏ và v29 chưa có contrasts. Không dùng lịch venue edition cũ như cửa nộp hiện tại.

K7b đã hoàn tất scale qua route cùng owner; không chạy lại preparer/verifier/reporter đã có receipt. Pilot INCONCLUSIVE_PILOT / SCALE_TO_64 là lịch sử, không kết luận gain. [Pilot](../v29/K7B_PILOT_VERDICT.md), [scale](../v29/K7B_SCALE_VERDICT.md). AudioSR cost-r2 giữ NOT_CHEAP_AT_LOCKED_SETTINGS; quality chưa đo và park. [Bằng chứng](../v29/AUDIOSR_COST_VERDICT.md).


Lịch sử trước scale: K7a waveform pilot đủ 16 nguồn: **INCONCLUSIVE_PILOT / SCALE_TO_64**, selection 8 chọn N10 (carry OFF) so L10. Confirmation 8 ΔPQ +0.005624188 [-0.008067034; +0.019423789], ΔViSQOL -0.002735404 [-0.006069583; +0.000471003]; cả hai CI cắt 0. Khi đó chỉ point gate cho phép scale, chưa có gain xác nhận. Ba shared stages dùng lại, N10/L10 giữ nguyên. [Verdict và evidence](../v29/K7A_PILOT_VERDICT.md).


## Đánh giá mức sẵn sàng cho venue — 2026-11-18T11:59:46.755705+00:00

**Chưa đủ cơ sở cam kết A*/A hoặc Q1/Q2.** Đây là đánh giá khoa học của Codex trên bằng chứng hiện có, không phải quyết định của venue. [TISMIR](https://transactions.ismir.net/about) có scope phù hợp xử lý và đánh giá âm nhạc; [research-article guidelines](https://transactions.ismir.net/about/submissions) yêu cầu đóng góp đáng kể và kết quả thực nghiệm mạnh. Phần hướng dẫn đã đọc không bắt buộc một số lượng model cụ thể. Category/year ranking vẫn theo [receipt đã kiểm](VENUE_EVIDENCE.md), không thay bằng nhãn chung Q1 cho mọi ngành.

| Câu hỏi cần trả lời | Bằng chứng hiện hành | Hệ quả đối với cách viết |
|---|---|---|
| Có defect và can thiệp ghép cặp xác nhận? | K1+ có WIN trên cohort đã khóa; K2/K5 có gain nhỏ/trade-off | Có thể viết audit một pipeline; chưa suy perceptual benefit |
| Có cơ chế/ý tưởng mới độc lập prior art? | Clock geometry có upstream PR5; mỗi-step audio consensus có A²SB | Novelty chỉ ở cô lập chunk dư và bằng chứng cụ thể; không nhận ý tưởng cũ là mới |
| Có tổng quát ngoài setup chính? | AudioSR code pattern đã đọc, cost gate không qua; quality NOT_MEASURED | Chưa có experimental generality; giữ park, không đổi settings/model |
| Có định vị lỗi vocal? | TRAIN_SELECTION_INSUFFICIENT, test 60 chưa chạy | Báo giới hạn phương pháp; không quy lỗi VAE/transformer |
| Có kết luận đầy đủ của các K được phép? | K7a WIN qua PQ; K3/K7b primary NULL; các scale đã kiểm đủ | Giữ cả WIN/NULL/KILL/INCONCLUSIVE; không suy hoàn tất compute là đủ đóng góp |
| CI có bao trùm mọi bước chọn/tiếp tục? | Pointwise source bootstrap; chưa hiệu chuẩn conditional/family-wise coverage | Hạn chế diễn giải, không tự gọi toàn bộ confirmation 56 độc lập với pilot gate |

[Đọc so sánh Clean-FID và Implementation Matters](../v29/LEARNING_v29.md) giúp đánh giá mức hiểu biết mà audit đem lại. Đây không là yêu cầu chạy thêm hoặc thay scientific gate; chưa chọn venue, gửi bài hoặc công bố artifact.


## Lịch sử trước K7a: cập nhật sau K7b scale — 2026-11-18T15:55:54.284069+00:00

K7b đóng thêm một hướng can thiệp đã thử: latent consensus không xác nhận gain trên proxy khóa, cả PQ và ViSQOL primary giảm. Không chọn lại arm, endpoint hoặc cửa sổ từ các bảng mô tả. Kết quả này không giải quyết khoảng trống generality, ý nghĩa cảm nhận hoặc attribution vocal; đánh giá mức sẵn sàng A*/A hay Q1/Q2 vẫn chưa đủ cơ sở cam kết. K7a còn 28/48 scorer scale đã kiểm tại snapshot; tiếp đúng protocol trước kết luận cuối. [Evidence K7b](../v29/K7B_SCALE_VERDICT.md), [snapshot](../../outputs/v29/provenance/track_progress_20261118T155432Z.json).


## Đánh giá sau toàn bộ primary scale — 2026-11-18T18:31:21.328276+00:00

**NOT_READY_FOR_TARGET_SUBMISSION**. K7a bổ sung một hiệu ứng PQ nhỏ khi bỏ carry conditioning trong proxy đã khóa, không giải quyết generality, attribution vocal hoặc validation cảm nhận. K1+ vẫn là kết quả chính; K2/K5/K7a là các can thiệp bổ sung có phạm vi/trade-off riêng. Giữ framing audit pipeline, chưa nhận đây là phương pháp tổng quát K+V. [Đánh giá cuối cho evidence vòng này](../v29/PAPER_READINESS.md), [chỉ mục](../v29/PAPER_EVIDENCE_INDEX.md). Không mở thêm compute, model, separator, cohort, metric hoặc gate để cải thiện nhãn venue.
