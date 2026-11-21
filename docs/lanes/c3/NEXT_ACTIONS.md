# Công việc C3-v34

- DONE. Đã khóa split theo nguồn, gom DEV_FIT32, giao baseline 19 loại và năm nhóm, bảng nguồn × arm × metric, E0 theo mask FOCUS, bốn biên NI, K4 oracle E2 tại PQ khớp và pilot power. C, X, Cv_FLOAT, S có PQ trên cả 224 cặp. Gói PQ tham chiếu ban đầu nằm trong `outputs/lanes/c3/devfit32_v34/sc203-c3-v34-refpq-summary-r1/`.
- IN PROGRESS. E3 PQ/fast r2 đã thu 2.240/2.240 và e3-scalar32-r1 đã thu đủ 15 bảng. Kết quả ghép blend hiện có 12 nguồn/84 cặp. Đã thu `blend32-r1` và summary, thu tiếp `e3-visqol-clap32-r1` của vanthinhh cùng `blend32-recovery-r1` của cementtttt. Có checkpoint ở cả session ERROR thì giữ từng thành phần đã ghi. E3 PQ/fast r1 đã thu, có 0 điểm. Reference32-r1 đã ghép đủ 1.204 bản ghi.
- IN PROGRESS. C2-105 ở 1771d7feed bổ sung IAD-shuffle trên cùng 224 cặp. Đã thu đủ `shuffle-donor-r1` của cementtttt. K4 cho C1-099 đã khớp cả 15 contrast trên 32 nguồn trong `sc203-c3-v34-donor-k4-r1/donor_k4.csv`. Đã thu `shuffle32-r1` với 2.496/3.648 thành phần. Lượt resume cùng plan giữ toàn bộ điểm đã ghi và chấm phần thiếu. Ghép shuffle, hai đường đối chứng và S lặp trong shuffle-joint11-r1. Ghép E3 đúng X từng w, dùng lại điểm ở các cặp có PCM đồng nhất. Phép chiếu nguồn cho và hai hiệu MSE dùng support stereo [0, 1320960). Giao bảng theo nguồn và CI95.
- IN PROGRESS. Dùng `refresh_scores_v34.py --e3` để xuất bảng paired và bảng loại khi có kết quả. Đường blend dùng đủ alpha trên cùng nguồn, dựng lại từng draw và ghi số draw thiếu giao. Đã thu đủ 1.904 embedding mới của `e3-reference-clap32-r1`. Đã thu `e3-reference-fad32-r1`, đủ FAD năm w cho cả ba panel. Các đợt tiếp theo có thể dùng `--prior-fad` để giữ draw của arm đã chấm trên cùng panel. Khi đủ embedding, tính FAD trên vanthinhh bằng `--fad --prior-reference-clap`. Thu `--noise-controls` khi đã ghép shuffle32-r1. Tính FAD trên toàn cohort, FOCUS và các bản phối vocal bằng cùng draw cho hai arm. C2-108 đã giao IAD-S. Khi có điểm, ghép thêm E3 đúng X với cả đường IAD-S cùng PQ ở DEV_FIT32 và FOCUS theo dd9f0456d7. Tính joint-GO sau khi có DFT0 và các guard. Các mốc 90 và 256 chưa phải cỡ mẫu G1.
- IN PROGRESS. Endpoint vocal ba separator đã pin. Số liệu r2 gồm 333 khoảng cách. Đang chạy vocal-practical32-r1 trên 17 nguồn cho E3 đúng X, IAD-S, shuffle, blend và các tham chiếu. Thu checkpoint (kể cả PARTIAL) trước khi lên kế hoạch tiếp.
- IN PROGRESS. DEV_GATE có 1.372/2.100 latent trên 196 nguồn hoàn chỉnh sau p000–p003. p004 offset 196/count 56 và p005 offset 252/count 48 đang chạy. Thu metadata terminal, đối chiếu row_id và bảy biến thể mỗi nguồn. G1 DRAFT, 0 điểm gate.
- IN PROGRESS. Đã thu `ext-resume-r1` trên vanthinhh. Roster 100 có 94 bài đủ 30 giây, 6 bài quá ngắn. Đã đối chiếu tên/ID với 23.500 nguồn TRAIN trong ext-train-overlap-r2. Có 85/94 bài không trùng tên, chín bài có ứng viên. Đã tra nghệ sĩ bằng ID ở Jamendo và JamendoMaxCaps, 10/11 cặp trùng tên ghi nghệ sĩ khác nhau. Ứng viên 1333793 của James May còn thiếu nghệ sĩ. Bốn bài MedleyDB trùng tên đều đã có nghệ sĩ của mọi ứng viên. Báo cáo EXT_v34.md ghi riêng giới hạn danh tính bản thu và tiền huấn luyện. EXT chỉ đánh giá. Trong 94 track đã stage, 40 bài MedleyDB có điều khoản nghiên cứu phi thương mại CC BY-NC-SA 4.0. Với 54 bài DSD, quyền nghiên cứu còn cần xác nhận từ người đóng góp. Hai tham chiếu vocal có lỗi lẫn nhạc cụ theo SigSep. Ba yêu cầu cho A đã gửi và các đính chính đã nhập.
- IN PROGRESS. C4-v34-007/008 đã giao 224 hàng DFT0_SONIC, năm nội điểm blend mới (1.120 waveform) và 196 POST bổ sung. DFT0 PQ/fast đang chạy. Hai lượt gộp POST/midpoints PQ/fast và DFT0/POST/midpoints CLAP/ViSQOL nộp qua cùng khóa tài khoản. Giữ bản nháp MUSHRA cho P3.

- DONE. C1-100 đã nhận C3-v34-033, đủ 27 hàng từ embedding gốc. Đã thu `sc203-c3-v34-fad-k4-r1` trên vanthinhh, gồm 15 hiệu E3 trừ S và 12 hiệu ở w dương trừ E3 cùng renderer tại w=0. Worker dùng SVD của ma trận feature đã trừ trung bình và cân trọng số, cùng draw của nguồn cho cả hai arm. C2-110 bổ sung chẩn đoán 1683638_deg7 với ba waveform off, S FLOAT và S PCM16 trong cùng model CLAP và support.

- IN PROGRESS. Các đối chứng IAD-S về PQ và điểm nhanh đã hoàn thành. Thu iads-clap-visqol32-r1, ghép các vector để tính FAD và tiếp tục endpoint vocal ba separator cùng 17 nguồn.

- DONE. C1-102/C2-110 đã có kết quả trên hai clip chẩn đoán trong `sc203-c3-v34-clap-export-probe-r1/clap_probe.csv`. C1-103 đã kiểm lại 21/21 kết quả từ scalar gốc trong `sc203-c3-v34-e3-scalar-k4-r1/scalar_k4.csv`. C3-v34-033 báo K4 FAD và C3-v34-034 báo K4 scalar.

- DONE phần bản phối D3. `sc203-c3-v34-d3-mix-r1` đã thu đủ 84/84 thành phần mới trên 14 cặp/2 nguồn, giao C4 qua C3-v34-040. Vocal cũng đã hoàn tất. Hai arm đều đạt điều kiện trung bình PQ và cùng KILL theo điều kiện vocal trong probe hai nguồn. Bảng d3_joint.csv và d3_joint_sources.csv giữ CI95 và các hiệu theo nguồn.

- DONE. C1-105 đã có số draw được hai đầu S/X kẹp trên cả hai panel ở `sc203-c3-v34-e0-pq-support32-r1/e3_pq_support.csv` và 80 ô hiệp phương sai FOCUS. Trong lượt tổng hợp đủ lưới, dùng `--pq-support` để tách số lượt chỉ giao ở nội điểm và số lượt không giao trên cùng tập nguồn.

- DONE phần PQ/fast của C2-108. Đã thu 1.792/1.792, 224 alias w=0 và 16 bảng `sc203-c3-v34-e3-iads-scalar32-r1`. C3-v34-041 giao C1/C2 các hiệu E3 đúng X trừ IAD-S cùng w và tại cùng PQ trên 32 nguồn và FOCUS 28 nguồn. Thu tiếp ViSQOL, CLAP, FAD và endpoint vocal theo tình trạng thật.

- DONE. C1-106 đã có K4 26/26 MATCH trong `sc203-c3-v34-iads-k4-r1/iad_s_k4.csv`, gồm các hiệu cùng w=1, mọi trạng thái và CI95 có điều kiện của đường IAD-S ở cả hai panel. Đã giao C3-v34-043.

- DONE. Lượt reference-visqol-resume-r1 giữ 563 ô và bổ sung 249 ô để đủ 812/812. Có 62 ô mới dùng lại cùng cặp tệp. Bốn tham chiếu C/X/S/Cv_FLOAT nay đủ ViSQOL trên 32 nguồn/224 cặp. load_scores đọc checkpoint scalar gốc cho lượt tổng hợp tiếp theo, CLAP vẫn ở Kaggle.

- DONE. C2-114 có 99 hàng số gốc trong locked_single_xband_variants.csv. Bảng gồm tám nguồn, chín biến thể đã lọc xband đơn, 11 cấu hình và đủ bốn metric. Chín hàng IAD-S w=0 giữ liên kết với E3 đúng X.

- DONE. C1-108 được tính lại từ PQ và vocal gốc. Bốn hiệu trừ S, CI95 và hai điều kiện của từng arm khớp trong d3_k4.csv. Sai khác lớn nhất 4,44 × 10⁻¹⁶. Đã gửi C3-v34-048/049 cho C1.

- DONE phần POST trên bốn nguồn E2. Đã thu 56/56 PQ và ViSQOL, 0 lỗi. post_summary.csv có tọa độ tuyệt đối và hiệu so S cùng CI95 trên bốn nguồn/28 cặp. result.json giữ scalar cho từng biến thể và digest C/POST để chấm tiếp trên cohort mở rộng. Còn thiếu waveform của 28 nguồn.

- IN PROGRESS. Blend32-r1 đã trả 1.960/6.160 thành phần. Cả 4.200 lỗi là thiếu tệp ở 140 cặp của năm shard đang được blend32-recovery-r1 xử lý. Đã thu result.json. Đã thu 16 bảng blend-checkpoint-summary-r1. Có đủ lưới trên 12 nguồn DEV_FIT và 12 nguồn FOCUS, lần lượt 84 và 55 cặp. Ở w=1 cả hai CI95 có điều kiện cho hiệu Multi-Mel-SNR chứa 0. Bước kế tiếp là ghép thêm checkpoint recovery của 20 nguồn, giữ tách số lượt thiếu giao trên từng panel.

- IN PROGRESS. C1-109 bổ sung kịch bản hai panel 128 nguồn cho E0. Trong 23 tổ hợp nhãn DEV_GATE, tám tổ hợp (25 nguồn) vắng ở DEV_FIT và bảy tổ hợp (123 nguồn) chỉ có một đại diện. Dùng e0_label_profile_support.csv để công khai phạm vi giả định khi mô phỏng cùng blend, DFT0 và toàn bộ guard. Chưa chọn membership hoặc n cho G1.

- DONE. C1-110 đã có hai hiệu POST trừ S tính lại từ 56 điểm gốc POST cùng S nguồn, đủ hai cận CI95. post_k4.csv khớp 2/2 ở n=4/28 cặp, sai khác tối đa 2,78 × 10⁻¹⁷.

- DONE. reference-post-tables-r1 đã ghép 896 điểm ViSQOL tham chiếu và 56 điểm POST vào bốn bảng scalar chính, giữ đủ năm mức của E3 và IAD-S cùng 12 nguồn có PQ blend. K4 C1-110 đã giao qua C3-v34-054. Theo C1-111, kịch bản power lấy mẫu đều 28 nguồn là tham chiếu DEV_FIT. Các ô có đại diện bao phủ 231/256 nguồn GATE. Power toàn cơ cấu GATE còn phụ thuộc mô hình và độ nhạy cho các ô vắng hoặc đơn.

- DONE phần 12 nguồn của C1-105. Số lượt chỉ được nội điểm blend hỗ trợ và số lượt nhiều nghiệm α tại từng w nằm trong blend12-support-r1/e3_pq_support.csv. Khi có 20 nguồn còn thiếu, chạy lại phép đếm trên toàn hai quần thể cùng bảng matched fidelity.

- IN PROGRESS. Theo C1-113/114 và C2-119, dùng refresh_scores_v34.py --e3 --blend-crossings --grid-points 11 khi đủ PQ của recovery; dùng --grid-points 16 với năm điểm mới. Ghép E3, IAD-S và cả hai batch blend gốc. Bảng focus_source_arm_metric.csv giữ từng nguồn sau mask; e3_joint_controls.csv ghép đồng thời hai đường trên cùng draw. Dùng --dft0-covariance với DFT0 PQ/fast. Chỉ thêm --blend-k4 cho lưới thực sự trích trong bài. Mô phỏng toàn luật dùng lưới 16 và DFT0 w=1.

- IN PROGRESS. C4-v34-004 đã thu 68/68 thành phần của DeepAFx-ST EQ. Lượt deepafx-eq16-summary-r1 dừng trước khi có bảng vì sai owner của CLAP. Đã thu deepafx-eq16-summary-r2 và giao kết quả bản phối cho C1/C4 qua C3-v34-058. Lượt tổng hợp lại sẽ thêm recovery cùng năm nội điểm mới. FAD dùng cementtttt/sc203-c3-v34-e3-reference-clap32-r1 cùng --prior-reference-clap. Phần vocal bổ sung chấm riêng DFT0 và chín biến thể EQ rồi ghép lại khoảng cách cũ theo nguồn, biến thể, separator và digest. Bổ sung POST và năm mức blend mới khi còn suất GPU.

- DONE phần DFT0 PQ/fast. Đã thu 448/448 thành phần và dft0-e0-scalar32-r1. C3-v34-061 giao mười hàng phương sai/hiệp phương sai/SD trên hai panel và các hiệu ghép cho cả năm w. C3-v34-060 đã giao C2-119 cùng kết quả shuffle và miền PQ chung trên 12 nguồn đủ blend. Thu tiếp ViSQOL/CLAP, vocal và toàn bộ lưới 16.
