# Quyết định paper hiện hành — K có gain nhỏ, localisation chưa qua gate

Ưu tiên mentor về định vị lỗi đã được thực hiện tới selection TRAIN và verdict v29. **Không đủ separator để định vị VAE/transformer**; test60 giữ đóng, không nới gate. K-track có K1+ WIN, K5 WIN nhỏ, K2 score64 đã đủ, aggregate đang RUNNING và K3 pilot mở scale với Z646. Mục tiêu A*/A hoặc Q1/Q2 không đổi; chưa cam kết venue hoặc gọi hồ sơ đã đủ. [Venue facts theo năm/ngành](VENUE_EVIDENCE.md).

## Bằng chứng hiện có

K5 R10−U10, xác nhận 56 nguồn ngoài selection8: raw whole ΔViSQOL +0,003278766 [+0,001168030; +0,005522116], ΔPQ +0,000511323 [−0,001978128; +0,003138721]. **WIN theo prereg**, cả năm CI-bound NI gates PASS. FAD tăng +0,003457225 [+0,000042735; +0,006936562], xấu đi nhưng vẫn trong margin +0,02; gain ViSQOL rất nhỏ, không có claim cảm nhận/robotic. Runtime tăng +0,039770706 s/source [+0,028565042; +0,050153054], cùng 10 NFE; aligned cũng WIN. [Verdict và evidence](K5_SCALE_VERDICT.md).

K2 đủ pilot16; selection8 chọn peak, confirm8 peak−hard raw whole ΔViSQOL +0,002419400 [0; +0,005462836], ΔPQ +0,009071231 [+0,001323223; +0,018106103]. **INCONCLUSIVE_PILOT / SCALE_TO_64**, chưa WIN. Giữ hard/peak cho 48 nguồn mới, xác nhận 56 ngoài selection8. Ba phần inference scale đã COMPLETE và kiểm đủ 48 nguồn mới; cùng pilot có inference64. 171 inference metadata output hashes và sáu identity checks PASS; 12/12 scorer scale đã thu và kiểm, đủ score64. Aggregate confirmation56 RUNNING cùng owner aajayagh, không transport hoặc chấm lại pilot. [Package audit](../../outputs/v29/provenance/k2_scale_aggregate_package_verified.json). [Verdict K2](K2_PILOT_VERDICT.md).

K1+ **WIN** trên đủ 64 nguồn TRAIN đã khóa: raw tail S_on−S_off ΔPQ +0,307054 [+0,229557; +0,395787], ΔViSQOL +0,220620 [+0,184964; +0,257675]. Cả năm whole NI gates PASS; aligned sensitivity cũng WIN. FAD -0,005218 [-0,013908; +0,002060]: CI cắt 0, chỉ kết luận NI. Runtime giảm -5,233744 [-5,668052; -4,732741] s/source theo chiều fix−baseline. [Verdict và bảng đầy đủ](K1PLUS_SCALE_VERDICT.md).

K3 aggregate full16 COMPLETE,30 output hashes PASS. Selection8 chọn Z646; confirm8 raw last3 ΔViSQOL +0,009372751 [+0,001716758; +0,018520259], ΔPQ -0,037626684 [-0,095030785; +0,017978919]. **INCONCLUSIVE_PILOT / SCALE_TO_64**: chỉ B645/Z646 cho48 nguồn còn lại, xác nhận56 loại selection8. Common p0 bất biến, pooled common INCOMPLETE; không recompute/transport. [Verdict và receipt](../v29/K3_PILOT_VERDICT.md).

K6 oracle KILL đóng input/self-ref, V0 KILL đóng tuyến split-before-codec đã thử; K4 exploratory INCONCLUSIVE, long proxy INCONCLUSIVE_FULLSONG_GENERALITY. Phase A và M1/M2 đóng với zero adopted detector pairs. Giữ kết quả âm, missingness và giới hạn nhãn; không human listening.

Selection r2 đã COMPLETE, kiểm một output selection và 93 screen metadata hashes/settings/cohort. Chỉ Mel-Band RoFormer PASS; HTDemucs và SCNet-small chỉ FAIL native-resum max > 0,30. Verdict **SEPARATOR_FLOOR_TOO_HIGH / TRAIN_SELECTION_INSUFFICIENT** theo ngưỡng tối thiểu hai. Test60 giữ đóng: chưa có contrasts/CI, không quy lỗi VAE hay transformer và không search thêm separator/ngưỡng. Mel platform vẫn CANCEL_ACKNOWLEDGED, worker COMPLETE đủ 24 nguồn; không rerun. [Báo cáo localisation và hashes](../v29/LOCALISATION_REPORT.md).

## Lựa chọn framing và giới hạn

| Framing | Đánh giá hiện tại | Bằng chứng còn thiếu |
|---|---|---|
| K: audit pipeline và can thiệp không retrain | K1+ có quality/runtime gain; K5 có gain nhỏ với FAD trade-off và runtime tăng | K2/K3 verdict đầy đủ, same-defect generality trên model mở khác, cơ chế và phạm vi có ý nghĩa |
| v29 localisation | Vòng này không định vị được; kết quả phương pháp âm do TRAIN_SELECTION_INSUFFICIENT | Không thể lấp bằng model duy nhất hoặc threshold search; muốn tiếp cần thiết kế độc lập trên TRAIN/fresh |
| K+V như phương pháp có lợi | Chưa được hỗ trợ | Không ghép V0/v29 âm thành gain; có thể dùng như giới hạn thiết kế nếu câu hỏi paper mạch lạc |

Ưu tiên bản thảo về bằng chứng pipeline K, giữ localisation như giới hạn có prereg. Đây là cách báo cáo dữ liệu hiện có, không tự đổi gate hoặc bỏ ưu tiên mentor. **Chưa đủ bằng chứng để khẳng định đạt mức A*/A hay Q1/Q2.** Một cải thiện ViSQOL nhỏ trên một implementation chưa tự là đóng góp rộng; WIN không thay đánh giá giá trị khoa học/cảm nhận.

Clock fix/shortfall đã có trước ở [SonicMaster PR5](../v27/UPSTREAM_PRIOR_ART.md); SC203 chỉ có thể nhận đóng góp cô lập chunk dư cùng paired quality/runtime đã kiểm, không hình học clock. A²SB đã có stepwise audio consensus; không gọi ý tưởng K7b là mới. [Prior art](../v26/learn/K7_PRIOR_ART_UPDATE.md).

## Công việc được phép tiếp tục

- K1+ aggregate đã xác minh; K3 pilot SCALE_TO_64/Z646, stage/inference48 mới verified, đủ cohort64 và12 scorer scale đã commit; K2 đủ inference64 và 12 scorers đã commit, giữ hard/peak, cùng cohort/gates/estimator/bootstrap. [Snapshot](../../outputs/v29/provenance/track_progress_20261118T0732Z.json).
- K5 WIN cho phép xét một model mở khác có cùng defect pattern. Phải kiểm mã và chi phí rẻ trên cùng Kaggle setup trước prereg/compute; không chọn model theo metric đẹp. K7 đã đủ prerequisite scale verdict/long-proxy; tiếp prereg hiện có, chưa generality nhạc thật.
- AGR33–38 đã đóng sau một vòng sửa; AGR39/40 đã đóng correction1/1; AGR41 correction1/1 đã đóng, resource UNKNOWN và dependency claim sai bị loại. Các claim chưa kiểm hoặc không có nguồn không đi vào paper. [Review](AG34_AG35_REVIEW.md), [AGR36–39](../v29/AG36_39_FINAL_REVIEW.md).
- Giữ test60 bất biến/không chạy do selection fail. F8 trống; test ngoài subset không chạm. Không tìm thêm separator/ngưỡng, không mở V0/V1 hoặc taxonomy.

[Ghi chú reproducibility](NUMERICAL_REPRODUCIBILITY.md) giữ numerical 1-ULP đã quan sát ở fixture, atol/scorer profiles theo từng nguồn và giới hạn FAD phi tuyến. [Bản nháp kết quả](PAPER_RESULTS_DRAFT.md) ghi riêng K5 superiority/NI/trade-off, K2 point gate và v29 chưa có contrasts. Không dùng lịch venue edition cũ như cửa nộp hiện tại.

K7b latent pilot đủ16 đã kiểm: INCONCLUSIVE_PILOT / SCALE_TO_64 theo point gate; confirmation8 PQ −0,034053485 với CI dưới0, ViSQOL +0,002725177 với CI cắt0. Không gain/WIN claim. Ba shared stage scale16 đã chuẩn bị trên tietietie; waveform chưa có pilot gate. [Verdict và evidence](../v29/K7B_PILOT_VERDICT.md). AudioSR cost r1 ERROR đã thu và kiểm: thiếu matplotlib khi dựng model trên CUDA, chưa generate_batch hoặc metric. Đây là lỗi hạ tầng, chưa có first-chunk cost/quality verdict. CPU remedy1 cùng owner đang RUNNING, thêm sáu dependency có hash và kiểm bốn config-target imports; source, weights, settings và cost gate giữ nguyên. [Snapshot và receipts](../../outputs/v29/provenance/track_progress_20261118T095212Z.json).


2026-11-18T09:25:53.417779+00:00: K2 score64 đã kiểm, aggregate confirmation56 RUNNING trên aajayagh. K3 1/12 scorer scale đã kiểm; full/last3 tiếp tục, common pooled INCOMPLETE và không recompute. K7 17/32 scorer pilot đã kiểm (waveform p00–p04, latent p00–p11); không verdict subset. AudioSR cost probe RUNNING theo exact ref lúc09:23 UTC; chưa có output GPU/quality. AGR42 đã nhập và kiểm claims1/3/5, correction1/1 đã giao. [Snapshot và receipts](../../outputs/v29/provenance/track_progress_20261118T092553Z.json).
