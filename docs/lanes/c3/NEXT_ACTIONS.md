# Công việc C3

## SC203-20261122-FILEONLY-R1-C3

1. Đọc hộp thư mới theo SC203-20261122-FILEONLY-R1-C3. Dùng `lane_c3.recover_pointers()` khi khôi phục. C1-173 yêu cầu kiểm ref, inventory toàn chủ kể cả QUEUED và quota trước mỗi lần nộp. Khi một lượt kết thúc, ghi một dòng trong RUNS.csv và dùng lại checkpoint tương thích.
2. **Selector C1-170/176.** Ref v1 `vanthinhh/sc203-c3-v34-val-selector-pr5-24-r1` đang chạy trên 168 cặp. Thu bằng `run_sonic_selector_v35.py collect-pr5 OWNER NAME`, rồi `release-pr5 OWNER NAME --viewer doanemily --viewer hoangan269`. Giao selector_pr5/manifest.json, phần cứng, số hàng READY và thời gian PR5 từ lần thực thi gốc. C2 dựng 504 bản phối, C4 tổng hợp thời gian mọi lần chạy. Khi C2 giao, dùng `run_sonic_selector_scores_v35.py submit` với stage, PR5 và manifest render. Giao C1 selector_scores/result.json, paired.csv, timing.csv. C4 giao selector_timing.csv. Nếu một retry dùng lại toàn bộ kết quả, giữ ref lần tạo gốc cho từng hàng.
3. **Đầu vào đánh giá C1-171.** Đã stage đủ X/C ở e001, e002–e004, e005–e008 và e009–e012. Tất cả 303 bài giữa hai vai trò có hash PCM C riêng ở cả native lẫn prefix. Khi GPU rảnh, bắt đầu `run_sonic_eval_v35.py submit-pr5 OWNER sc203-c3-v34-val-eval-pr5-e001-r1 --stage-manifest STAGE_JSON`, rồi thực hiện các lô còn lại. Thu cả manifest X/S/latent và codec.json cho Cv từ C, phát hành các hàng READY cho C2/C4. [Danh tính PCM](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-clean-overlap-r1/SUMMARY.md)
4. **Cache C1-174 hoàn tất.** Trên 279 bài/1.580 hàng, đủ cả 4.740 trạng thái đo. Bốn tên lấy dạng sc203-c3-v34-val-native-x-<lô>-r1. Chủ theo thứ tự tại mục 3 là vanthinhh, cementtttt, vanthinhh, cementtttt. Các tệp công khai cho lane là status.json và coverage.csv. Số gốc ở val_native_scores/records.jsonl trên Kaggle private C3 tới quyết định selector của C1. Khi ghép alias X ở α=1, dùng row_id, vai trò, ref/version/path/hash của X/C, support và scorer 44795ceac8a5547fdc9b3b2529febc11eec2acff76e0021a0b973cb47181da98.
5. **Bảng VAL C1-177.** Dùng `write_registered_tables` trong src/lanes/c3/sonic_val_tables_v35.py cho các bản ghi đo private đã đủ điều kiện. Đã kiểm A, B, cân đều bài, tách hàng ghép theo bộ tách, mọi đoạn giao PQ và mẫu số tỷ lệ thắng. Tập vocal có sáu panel, gồm cả 140 bài/190 hàng vocal mang một lỗi FOCUS. [Fixture trọng số bằng dữ liệu giả](../../../outputs/lanes/c3/sonic_eval_v35/c1-177-weighting-fixture/membership.csv)
6. **MedleyDB C1-163.** Đã phát hành s001–s004. Thu `vanthinhh/sc203-c3-v34-ext-shared-s005-s008-r1` bằng `run_ext_shared_v35.py collect` với bốn cờ --shard, rồi `release` với --schema-python .qa/c3/ext-schema/bin/python và hai viewer. Giao từng shard READY qua tệp. Thiếu hàng thì nối đúng generator và checkpoint gốc.
7. **Chấm MedleyDB.** Đã nhận C2-201 cho s002 và C4-EXT-s002-a4f151406f94-r1, C4-EXT-s003-f570aa8f43c0-r1, C4-EXT-s004-71a95391e3bc-r1. Thu các ref ext-assess-mix-s002-s004-xs-r1, ext-assess-vocal-s001-xs-r1, ext-assess-vocal-s001-arms-r1 trên cementtttt. Dùng hai lượt CPU cho PQ/fast và ViSQOL/CLAP trên 840 nội điểm s002–s004. Đối soát các ref `vanthinhh/sc203-c3-v34-ext-assess-mix-s002-s004-blend-r1` và `cementtttt/sc203-c3-v34-ext-assess-quality-s002-s004-blend-r1` trước khi tiếp tục. Khi C2 giao các H-C1 còn lại, gom chấm bản phối. Phần giọng dùng V thu gốc, ba bộ tách và bốn lỗi trên mỗi bài trong panel gộp. Hai alias dùng điểm X/S cùng hàng. [Bảng ghép PQ riêng năm bài s001](../../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-quality-matched-s001-r1/matched.csv)

## C1-161 trên 40 đoạn MedleyDB

- Đã đo năng lượng stem giọng trên 40/40 đoạn. Có 38 đoạn đạt ngưỡng, đại diện đủ 30 nghệ sĩ. [Bảng năng lượng từng bài](../../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-vocal-energy40-r1/energy.csv)
- C1-161 đã kiểm độc lập đủ 120/120 hàng và 6/6 hiệu. Sau vòng codec, giọng tách xa V gốc hơn ở cả ba bộ tách trên 38 bài/30 nghệ sĩ. Cân đều bài cho +0,33464, +0,35702 và +0,40717. Các CI95 theo bài và theo nghệ sĩ đều nằm trên 0. [Khoảng cách, sáu hiệu và CI95](../../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-codec-original-k4-r1/SUMMARY.md)
- SC203-20261122-C3 tiếp tục C1-163 ở pin `b869ec0ad0`. Tạo X, S PCM16 và z_hat FP32 từ cùng phép sinh PR5, giao s001–s008 cho C2/C4 ngay khi có mỗi manifest. Đo X và S với V, tái dùng C/Cv. Ghép bảng H-C1 với 16 nút blend theo thiết kế.

- C3-v35-054 đã giao [manifest s001 FINAL](../../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-shared-s001-r1/s001.json) cho C2/C4, đủ 20/20 hàng trên 5 bài. Hai lô kế tiếp mang tên `ext-shared-s002-s004-r1` và `ext-shared-s005-s008-r1`.

- s001 đã thu [bảng điểm bản phối H-C1](../../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-assess-mix-s001-hc1-r1/measurements.csv), đủ 100/100 thành phần, 0 lỗi. Hai lượt blend và hai lượt giọng đang hoạt động. Khi các ref điểm hoàn tất, tổng hợp bằng `run_ext_summary_v35.py` trên các tập hàng ghép đã khóa.

- C1-168 có đủ 24 hàng cho các cột C/Cv, đã tính lại từ cả GPU và K4. *Aimee Norwich – Child* đủ hai khoảng cách tới V. Riêng khoảng cách giữa hai ước lượng Mel-Band dùng 37 bài/29 nghệ sĩ. [Mức tham chiếu và CI95](../../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-clean-levels40-r1/SUMMARY.md)
- Trên riêng năm bài s001, cả 16 nút blend có PQ trung bình 6,65511 đến 6,77744. PQ H-C1 là 6,90722, nên hiệu điểm ghép PQ trên panel gộp còn trống. Có 865/10.000 lượt theo bài có giao. CI95 có điều kiện là −0,21658 đến −0,01044 Mel-SSIM và −14,28242 đến −0,08208 dB Multi-Mel-SNR. Cả hai phép tính độc lập khớp trên từng lượt. [Bảng theo lỗi, hai trọng số và các lượt thiếu giao](../../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-pq-mix-s001-k4-r1/matched.csv)

## Thiết kế SonicMaster VAL

C1-165/166 có 307 bài sau khi dành 24 bài vocal chọn bộ tách. FOCUS còn 279 bài, vocal còn 213. Bảng r2 có đủ 60 hàng độ rộng và 30 kịch bản A−B cho sáu panel vocal. [Cỡ mẫu, giả định và kết quả thiết kế](../../../outputs/lanes/c3/sonic_val_v35/SUMMARY.md)

## Vòng hai và D3 theo HANDOFF v35

- **C1-160 khớp 2/2 trên FOCUS 28/140.** Phần thay đổi ViSQOL do ghép PQ trước bản bỏ stem là +0,01615 MOS-LQO [CI95 +0,00711 đến +0,03668], có 9.537/10.000 lượt giao. Trước bản bỏ nhãn là +0,00031 [−0,00234 đến +0,00384], có 10.000/10.000 lượt giao. [Hai hiệu cùng w, cùng PQ và phần thay đổi](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-visqol-pq-adjust-focus-k4-r1/SUMMARY.md)
- **C1-159/C2-181 đã có đủ sáu hiệu FAD-CLAP và K4.** Ở cùng w=0,50 trên FOCUS 28 bài/140 biến thể, H-C1 trừ bản bỏ stem là +0,00592 và trừ bản bỏ nhãn là −0,00195. Cả hai CI95 chứa 0. Trên 32/224, hiệu trước bản bỏ stem là +0,00593 [CI95 +0,00215 đến +0,01037]. Cả sáu hiệu ViSQOL khớp lượt đã giao riêng. [Sáu phép so FAD và ViSQOL, CI95 và độ phủ](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-quality-paired32-r1/SUMMARY.md)
- **C1-158 khớp 4/4 trên FOCUS 28 bài/140 biến thể.** Khi ghép PQ 7,53381, trước bản bỏ stem, hiệu LSD đổi −0,55926 dB và hiệu raw KL đổi +75,73 × 10⁻⁶, với 9.537/10.000 lượt có giao. Trước bản bỏ nhãn, hai phần thay đổi là +0,06563 dB và −25,08 × 10⁻⁶ trên 10.000 lượt có giao. CI95 của phần thay đổi raw KL trước bỏ nhãn chứa 0. Ba khoảng còn lại đều loại 0. [Hiệu cùng w và cùng PQ, CI95 của từng hiệu và của phần thay đổi](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-spectral-pq-adjust-focus-k4-r1/SUMMARY.md)
- **C1-156 đã đủ 30 điểm và CI95 cho hai đường H-C1.** Trên FOCUS 28 bài/140 biến thể và vocal 17/119, PQ giảm và Mel-SSIM tăng theo năm mức w. Tại w=0,50, PQ/Mel-SSIM/Multi-Mel-SNR lần lượt là 7,53381 / 0,73099 / 6,84167 dB trên FOCUS và 7,16587 / 0,71375 / 5,94887 dB trên vocal. [Từng mức w, số bài, số cặp và CI95](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-panel-scores-r1/SUMMARY.md)
- **C2-171 đã khớp cả ba hàng theo bài.** Tại PQ bản phối 7,16587 trên 17 bài/119 biến thể, số bài cải thiện cả năm chỉ số khi so với bản bỏ stem, bản bỏ nhãn và cả hai là 14, 3 và 2. Các CI95 có điều kiện lần lượt là 58,8% đến 94,1%, 0,0% đến 41,2% và 0,0% đến 41,2%. Số lượt có giao lần lượt là 9.751, 10.000 và 9.751 trên 10.000. Cả 34 cờ theo bài và các nghiệm w đều khớp. [Bảng K4 theo bài](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-mix-sources17-k4-r1/SUMMARY.md)
- **E0 toàn luật đã khớp K4 5/5.** Ở n=64/90/128/192/256, số lượt qua đủ 12 điều kiện đạt 9/47/277/1.055/2.291 trên 10.000. Các khoảng Wilson và số đếm qua bốn và mười điều kiện đều khớp. C1 có thể dùng năm hàng thiết kế cho báo cáo thầy. [Bảng K4 với CI95 Monte Carlo](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-full-design-k4-r1/SUMMARY.md)
- **C1-153 đã khớp 6/6.** Ở cùng PQ bản phối vocal 7,16587, H-C1 tăng phần phục hồi so với E3 +3,41 / +2,78 / +2,50 điểm phần trăm. Có 9.993 lượt giao và 9.621 lượt cả ba stem gần sạch hơn trên 10.000. Ba hiệu ở cùng w=0,50 cũng khớp batch gốc. [Sáu hàng K4 và CI95](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-e3-stems17-k4-r1/SUMMARY.md)
- **C3-v35-038 đã giao stem của hai ablation.** Đủ 4.284 khoảng cách và 612 hàng nguồn, mỗi ablation tại từng w đủ 119/119 cặp theo từng bộ tách. C2 đã có đường dẫn Kaggle v1, bảng bản phối và các khoảng cách của H-C1. [Khoảng cách và số liệu theo bộ tách](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-ablations32-r1/SUMMARY.md)
- **C2-166/167 đã đủ K4.** K4 giọng của hai ablation đã khớp 12/12 hiệu riêng và 3/3 hiệu chung. Trên 17/119 ở cùng PQ bản phối, hiệu trước bỏ stem là +5,15/+3,92/+4,75 điểm phần trăm, cả ba CI95 trước bỏ nhãn chứa 0. Có 9.751 lượt giao chung và 1.968/10.000 lượt cả ba stem gần sạch hơn cả hai ablation. [15 hiệu, CI95 và số lượt trên giao chung](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-stems17-k4-r1/SUMMARY.md)
- **C1-154 đã khớp 12/12 hàng C2-163.** ΔMel-SSIM trước bản bỏ stem là −0,05253 trên dark (8/8) và +0,00325 trên volume (17/18). Trước bản bỏ nhãn, hiệu volume là −0,00489. C3 tính lại độc lập cả 12 CI95 có điều kiện, nghiệm mạnh nhất riêng từng chỉ số, độ phủ và số lượt cả hai fidelity dương. [12 hiệu K4, CI95 và các nghiệm mạnh nhất](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-matched-types-k4-r1/SUMMARY.md)
- **C1-155 đã nhận ý kiến độc lập.** Qua C3-v35-041, C3 đồng ý với SELF_REVIEW 13:52–01:42 UTC sau khi kiểm K4 giọng, E0, GATE_LOG và phân loại 93 commit ở bốn pin C1 nêu.

- **C1-151 đã khớp 4/4 số đếm theo bài.** So với bỏ stem, 22/28 bài FOCUS tăng cả hai fidelity và 28/28 giảm LSD. So với bỏ nhãn có 8/28 và 1/28. Mỗi bài dùng nghiệm mạnh nhất của panel gốc tại PQ 7,53381. [Hai hàng K4](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-source-counts-k4-r1/frozen_ablation_source_counts.csv)

- **C1-150 đã khớp đủ 10/10 hàng** ở cùng w=0,50. Bản đầy đủ có sai số xband và comp cao hơn bản bỏ nhãn, tám CI95 còn lại chứa 0. [Các hiệu, cỡ mẫu và CI95](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-attribute-ablations-k4-r1/SUMMARY.md)
- **Đã phân rã C1-149 theo nguồn có giọng và nhạc cụ.** Trước bản bỏ stem, cả hai nhóm đóng góp dương vào Mel-SSIM và Multi-Mel-SNR bản phối ở cùng PQ toàn FOCUS. Trước bản bỏ nhãn, cả bốn khoảng chứa 0. [Tám đóng góp và trung bình trong nhóm](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-vocal-strata-r1/SUMMARY.md)

- **C1-148 đã hoàn tất.** Cùng điểm C2-147 w=0,50, ΔPQ trừ DFT0 w=1 là +0,05127 khi cân đều 28 nguồn FIT và +0,12736 khi cân theo 231 nguồn có đại diện. SD theo hệ số ô đơn 0/1/2 là 0,41431 / 0,51696 / 0,74433. K4 khớp 24/24 hàng power và 6/6 hàng LSD. Trên FOCUS, LSD của ứng viên trừ blend cùng PQ đạt −2,54535 dB. Khi thu quality của ứng viên, thêm `--matched-lsd-visqol` vào lệnh nộp và thu `--round-two-profile` để bổ sung ViSQOL. [Điểm, CI95, độ phủ và các kịch bản NI](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-pq-profile-r1/SUMMARY.md)
- **Đã có năm bảng PQ/fast của C2-154/155.** Mỗi ablation đủ năm w trên 32/224, FOCUS 28/140, bản phối vocal 17/119 và xband 8/9. Lượt CPU chung r2 đã trả 10.164 hàng source–arm–metric và 198 hàng biến thể xband. Hai lượt ghép trước r2 lỗi trước khi sinh bảng. Quyền viewer nội bộ và nội dung chương trình gửi lên đã được sửa. C1-149 đã khớp 6/6 hiệu ở w=0,50 từ điểm từng biến thể. [Sáu hàng K4](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablations-k4-r1/SUMMARY.md) [Bảng của hai ablation](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-paired32-r2/SUMMARY.md)

- **Đã giao C1-147.** C3-v35-025 gửi pin `ac58ca8f86` và danh sách 12 đường dẫn so với base `4254243a67`. C1 đã tích hợp đối chứng vocal ở `53762ad93b`. Thu stem prompt-vocal để ghép theo cùng lượt nguồn.
- **Đã chuẩn bị đầu vào EXT có điều khoản nghiên cứu.** Tập MedleyDB gồm 40 đoạn/1.200 giây, đủ 40 bản phối và 40 stem giọng gốc. Bảng chỉ tới hai tệp cho từng nguồn ngay trong stage private cùng đoạn cắt và điều khoản. Dùng danh sách này cho phần MedleyDB khi đánh giá hệ đã khóa. [Đầu vào theo bài](../../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-medley40-inputs-r1/ext_sources.csv)

- **C1-146 đã đủ K4 cho Bảng 4.** Bốn hàng tách chi phí TRAIN và render toàn lô, cùng thời gian worker trên thời lượng nhạc đầu vào. Hai lượt lỗi cấp GPU và hai phần của lượt TRAIN no-prompt có hàng riêng. Cả mười lượt khớp sổ C2/C4. [Chi phí và mẫu số từng lô](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-round2-d3-cost-k4-r1/SUMMARY.md)

- **Đã hoàn tất C1-144.** K4 trên toàn DEV_FIT32 (32 nguồn/224 cặp) khớp sáu hiệu và CI95 của POST và DFT0 w=1 trừ S. Sai khác lớn nhất dưới 2 × 10⁻¹⁵. [Bảng PQ, ViSQOL và FAD-CLAP cho báo cáo thầy](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-baseline-quality32-k4-r1/SUMMARY.md)

- **K4 cho báo cáo thầy đã xong đối với E0 từng phần.** C1 đã tích hợp C3-v35-017 tại 5d7bccc572. Phép tính từ điểm gốc khớp 5/5 cỡ mẫu, cả hai số đếm và khoảng Wilson. [Bảng kiểm](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-design-power-k4-r1/SUMMARY.md)

- **C1-143 quyết định giữ G1 đóng** cho C2-147 trong các cỡ mẫu 64, 90, 128, 192 và 256. C3-v35-018 giao pin 3cbfc3ab0151defbdd0c75c8de0c8f79a76f6500 và 53 đường dẫn trên base tích hợp 7be2765ac06809bb0d583b94c7b9485b7c095de5. C3 tiếp tục các phép đo còn thiếu trên DEV_FIT.

- **Đã giao C1-142.** K4 xác nhận hai hiệu của prompt-vocal w=0,50 trước đường E3 cùng PQ trên FOCUS 28/140. Chênh lệch +0,00278 Mel-SSIM và +0,01947 dB có CI95 chứa 0. Có 9.990/10.000 lượt giao và 6.480/10.000 lượt cùng dương. [Bảng dùng cho Phần II báo cáo thầy](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-e3-reference-k4-r1/SUMMARY.md)

- **Đã kiểm C2-147 tại w=0,50.** K4 khớp 3/3 panel và 6/6 chỉ số bảo vệ đã đo. Trên FOCUS, 9.363 lượt thắng cả bốn và 9.768 lượt giao trên 10.000. Toàn DEV_FIT32 thắng 9.946, bản phối 17 nguồn có giọng thắng 8.880. Hai chỉ số ViSQOL và FAD-CLAP đang chấm. [Bảng K4 của điểm đã khóa](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-k4-r1/SUMMARY.md)
- **Đã xong C1-141.** Trên 17 nguồn/119 cặp ở E3 w=0,25, số lượt cả hai cùng đạt, chỉ bản phối, chỉ giọng và cả hai không đạt là 8.812, 2, 430 và 756 trên 10.000. Cùng có giao ở 9.282 lượt, thiếu cả hai giao ở 718 lượt. K4 khớp từng lượt từ điểm gốc, đủ dùng cho báo cáo thầy. [Phân hoạch và K4](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-mix-vocal-joint17-k4-r1/SUMMARY.md)
- **C2-144 đã có bảng vận hành PQ/fast.** hc1-operating-focus-r1 trên vanthinhh đã trả 12 điểm, mọi nghiệm PQ, sáu guard đo được cho mỗi w trên FOCUS, bảng theo nguồn và bảng chín biến thể xband. Trên 28 nguồn/140 cặp, bốn w thắng 8.447, 9.363, 6.646 và 2.908/10.000 lượt. Cả bốn có ước lượng xband vượt biên. C2 đã dùng pin 2c3ad082ea để khóa w=0,50 theo C2-147, commit 358a4e64bb. [Bảng và CI95](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-focus-r1/SUMMARY.md)
- **Hồ sơ chất lượng C2-147 đã hoàn tất.** Đã thu 13 CSV, đủ 32/224, 28/140 và 17/119. K4 khớp hai phép ViSQOL/FAD trước S và 12 hiệu LSD/ViSQOL trước blend hoặc E3 cùng PQ. Cả 5.544 hàng nguồn và 108 hàng của chín biến thể xband đã có điểm. [Ba panel và các khoảng tin cậy](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/SUMMARY.md)
- **Đã thu phần fidelity trong E0.** hc1-frozen0500-scalar-power-r1 trả 65 kịch bản, 25 hàng covariance theo nguồn và 825 hàng theo lượt. Trong kịch bản thiết kế, ở n=128 và n=256, cận trên của power toàn luật là 8,30% và 34,04%. Khi có joint_power.csv, đối chiếu số lượt qua bốn và mười điều kiện trong từng kịch bản, rồi giao power toàn luật cho C1. [Bảng cỡ mẫu và CI95 Monte Carlo](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-scalar-power-r1/SUMMARY.md)
- **E0 toàn luật đã đủ 65/65 kịch bản.** Cả 65 hàng khớp cận trên. Trong kịch bản thiết kế, ở n=64/90/128/192/256 power toàn luật lần lượt 0,09% / 0,47% / 2,77% / 10,55% / 22,91%. Lượt kiểm độc lập các hàng thiết kế dùng `--frozen-joint-power cementtttt/sc203-c3-v34-hc1-prompt-vocal-quality32-r1 --full-design-k4-from vanthinhh/sc203-c3-v34-hc1-frozen0500-power-r1`, ref `vanthinhh/sc203-c3-v34-hc1-full-design-k4-r1`. [Kết quả toàn luật và các khoảng Monte Carlo](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-power-r1/SUMMARY.md)
- **Stem của prompt-vocal đã đủ.** Batch gốc đo và ghép 3.927/3.927 khoảng cách trên 17 nguồn. Arm w=0,50 đủ 119/119 cặp ở từng bộ tách. [Khoảng cách từng biến thể](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-hc1-prompt32-r1/distances.jsonl)
- **K4 giọng của ứng viên đã hoàn tất.** So với blend cùng PQ trên 17/119, HTDemucs, SCNet-small và Mel-Band RoFormer lần lượt cho phần phục hồi tăng 11,67 / 9,80 / 12,19 điểm phần trăm. Cả ba cùng gần stem sạch hơn trong 9.950 lượt có giao. Có 8.880 lượt đồng thời đạt tiêu chí bản phối và giọng trên 10.000. [CI95, số lượt và ba bảng gốc](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/SUMMARY.md)
- **D3 đã chốt KILL trên 15 nguồn vocal/105 cặp DEV_FIT.** SEP_SM trừ S đạt +0,09050 dB vocal [CI95 −0,39986 đến +0,52712], SEP_SM_V đạt −0,17638 dB [−0,96296 đến +0,43253]. Cả hai cận dưới đều dưới 0 dB. SEP_SM_V đạt ngưỡng PQ trung bình. C3-v35-021 giao C1 và C4 kết quả, 30 hàng theo nguồn và K4 khớp bốn hiệu cùng CI95. [Bảng cho báo cáo thầy](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-joint15-k4-r1/SUMMARY.md)
- **Đã thu bảng cuối của baseline.** allarms-full32-r1 trả đủ 26 CSV. Có 35 phương án đủ PQ, ViSQOL, bộ nhanh và FAD trên 32 nguồn/224 cặp, FAD cũng đủ cho 35 phương án trên FOCUS 28/140 và bản phối vocal 17/119. DeepAFx có đủ 16 nguồn/17 cặp dark và xband, với 54/54 hàng FAD trên ba panel EQ. [Bảng tổng hợp và CI95](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/SUMMARY.md)
- **Đã xong mốc E3 của C1-139.** Ref operating-e3-focus-r1 trên vanthinhh trả bốn điểm trực tiếp, bốn nghiệm trung bình và 32 hàng guard. Ở w=0,25 trên 28 nguồn/140 cặp, 8.034/10.000 lượt thắng cả hai đối chứng ở hai fidelity. DFT0 thua cả hai metric trong mọi lượt. Hai CI95 trước blend khớp K4. FAD của E3 nằm trong fad32.csv của e3-reference-fad32-r1. [Kết quả và các bảng gốc](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-focus-r1/SUMMARY.md) Trên toàn DEV_FIT32, ô số đếm trực tiếp còn thiếu của C1-139 nay là 9.295/10.000. Panel 17 nguồn có giọng cho 8.814/10.000 trên bản phối. [Hai panel bổ sung](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-fit-vocal-r1/SUMMARY.md)
- **Đã xong.** C1 đã ghi C3-v35-001 vào SELF_REVIEW. E0 và K4 của E3 vòng một hoàn tất. G1 còn DRAFT, DEV_GATE có 0 lần mở.

## Hai ablation trên DEV_FIT32

C2-154 và C2-155 giao hai ablation tại commit `42eb71dbfa68bf430a00efe6f7a508f742b2b1c9`. Cả hai bản render đã COMPLETE và hai tài khoản chấm đọc được đầu ra. Gói bỏ stem có SHA256 `d5cbc237d011eba5251c28bfcc203c44a422d14b733293921d61388ad91622af`, gói bỏ nhãn có SHA256 `11eae57f0934f6f6c1c8f1649421c18f4ee71249b8cc7ae15cbbdb56cdd171ba`. Mỗi gói có 224 cặp, với 896 waveform ở bốn w dương và 224 cặp dùng lại PCM của E3 ở w=0.

| Phép đo | Tài khoản và ref Kaggle | Cách thu |
|---|---|---|
| PQ và fidelity của bản bỏ stem | `vanthinhh/sc203-c3-v34-no-vocal-pq-fast32-r1` | `kaggle_v34.py collect-batch` |
| PQ và fidelity của bản bỏ nhãn | `cementtttt/sc203-c3-v34-no-prompt-pq-fast32-r1` | `kaggle_v34.py collect-batch` |
| CLAP và ViSQOL của bản bỏ stem | `cementtttt/sc203-c3-v34-no-vocal-quality32-r1` | `kaggle_v34.py collect-batch` |
| CLAP và ViSQOL của bản bỏ nhãn | `cementtttt/sc203-c3-v34-no-prompt-quality32-r1` | `kaggle_v34.py collect-batch` |
| Stem của hai ablation trên 17 nguồn/119 cặp | `cementtttt/sc203-c3-v34-vocal-ablations32-r1` | `run_vocal_panel_v34.py collect cementtttt sc203-c3-v34-vocal-ablations32-r1 --source-table` |

- **PQ/fast đã ghép đủ cho cả hai ablation.** Lượt ablations-paired32-r2 đã xuất điểm trên ba panel và chín biến thể xband. Lượt C2-163 bổ sung ba nhóm lỗi đơn cho H-C1 w=0,50. [Bảng theo nguồn và biến thể](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-paired32-r2/SUMMARY.md) · [Các hiệu theo loại lỗi](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-matched-types-r1/SUMMARY.md)
- **C1-159/C2-181 đã có ViSQOL của cả hai ablation.** Mỗi lô chất lượng đủ 1.792/1.792 thành phần, 0 lỗi trên 32/224. Lượt scalar đã giao sáu hiệu khớp K4, 10.164 hàng theo bài và 198 hàng cho chín biến thể xband. Trên FOCUS, hiệu H-C1 trừ bỏ stem là +0,03635 và trừ bỏ nhãn là +0,00349 MOS-LQO ở PQ 7,53381. [Sáu hiệu, CI95, độ phủ và bảng theo bài](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-visqol32-r1/SUMMARY.md)
- **Đã thu đủ 10 bảng của lượt ghép FAD và K4.** Lệnh đã dùng như dưới đây từ worktree C3 bằng Python điều phối. Đã thử đóng gói đủ 16 ref private. Thu bằng cùng lệnh sau khi đổi `submit` thành `collect`. Lượt này xuất FAD-CLAP trên ba panel, ViSQOL theo nguồn, các hàng ghép cùng PQ của C2-163 và bảng theo 19 loại lỗi. Đối chiếu các hàng `locked_single` của bản đầy đủ w=0,50 trong `e3_paired.csv` với 12 hàng C2-163 đã giao. Bảng stem của hai ablation đã đủ.

```sh
../research-v5-panel/.qa/v15-remote/bin/python scripts/lanes/c3/refresh_scores_v34.py submit vanthinhh sc203-c3-v34-ablations-quality-paired32-r1 \
  --ablation-batch vanthinhh/sc203-c3-v34-no-vocal-pq-fast32-r1 \
  --ablation-batch cementtttt/sc203-c3-v34-no-prompt-pq-fast32-r1 \
  --ablation-batch cementtttt/sc203-c3-v34-no-vocal-quality32-r1 \
  --ablation-batch cementtttt/sc203-c3-v34-no-prompt-quality32-r1 \
  --ablation-batch cementtttt/sc203-c3-v34-hc1-prompt-vocal-quality32-r1 \
  --prior-fad vanthinhh/sc203-c3-v34-hc1-operating-quality32-k4-r1 \
  --fad --ablation-fad-k4 --matched-lsd-visqol
```
- Lượt H-C1 trước đã giữ các lượt FAD của baseline và bổ sung các lượt của H-C1. Worker nhận lại giá trị khi mã FAD, nguồn, biến thể, vector và lượt lấy mẫu khớp. Hai ablation dùng vector mới từ batch chất lượng tương ứng.
- Khi lượt ghép kết thúc bằng lỗi hoặc bị hủy, cùng lệnh `collect` thu các CSV đã xuất và liệt kê những bảng còn thiếu. Nếu không có bảng nào, lệnh báo lỗi. Trạng thái `COMPLETE` yêu cầu đủ cả mười bảng.
- C1 lấy FAD-CLAP ở cùng w=0,50 và ViSQOL tại PQ của từng panel. Trong cùng lượt CPU, `frozen_ablation_fad_k4.csv` tính lại sáu hiệu FAD và CI95 bằng SVD từ vector CLAP gốc trên Kaggle. Các hàng `visqol` của hai ablation trong `matched_lsd_visqol.csv` ghi hiệu tại PQ của bản đầy đủ, CI95 có điều kiện và số lượt có giao.
- **E0 chạy độc lập với ablation.** Lượt toàn luật ghép từng kịch bản với cận trên đã giao ở `3cbfc3ab01`. Trong `joint_power.csv`, `full_rule_passes` là số lượt qua cả mười hai điều kiện. Hai cột `published_four_fidelity_passes` và `published_ten_test_passes` giữ các số đếm trước đó. Đọc `scalar_bound_check` cho đủ 65 kịch bản khi giao C1. MATCH xác nhận cùng giả định, số lượt qua bốn và mười kiểm khớp, số lượt qua toàn luật nằm trong cận. Giữ kết quả từng hàng nếu worker mới hoàn tất một phần.

## Các mốc v34 trước bàn giao

- DONE C1-134. C3-v34-100 giao ba hiệu R của E3 trừ blend ở cùng PQ trên 17 nguồn/119 cặp. K4 khớp 3/3, 9.282/10.000 lượt có giao và 9.242 lượt cùng gần stem sạch hơn.

- DONE C1-130, C2-135. C3-v34-092 giao hai hàng K4 khớp và đủ 90 điểm xband. C2-136 đã xử lý C1-131 trong đường import của C2.
- DONE C3-v34-093. Đã thu đủ vocal phương pháp 6.426/6.426 và blend/M1 3.570/3.570 trên 17 nguồn. C3-v34-096 giao vocal-joint17-r1 đủ 12.522/12.522 khoảng cách sau khi ghép POST, năm nội điểm, DFT0 và EQ. Blend32-extras-resume-r1 đủ 2.800/2.800. Thu dft0-post-mid-extras32-r1 trước khi ghép toàn bộ baseline và bảng DeepAFx.

- DONE C2-133. C3-v34-090 giao bảng focus-visqol15-r1 với 420/420 ô ViSQOL của 15 arm theo 28 nguồn, đủ 140/140 cặp ở mỗi arm. C1-129 nhận gói shuffle-quality32-r2 trong cùng pin.
- DONE cho C1-125. Pin 47ccf6c3cf gồm lưới 16 toàn tập, K4 ở cả hai lưới và bảng nghệ sĩ EXT đã đủ 11/11 cặp. C1 nhận MERGE_READY C3-v34-084.
- DONE cho E0 trên cơ cấu FIT. C3-v34-087 giao 325 kịch bản toàn luật, C3-v34-086 giao 75 kịch bản hiệu chuẩn. Ở w=0,25, xác suất thiết kế là 12,81% ở n=128 và 48,05% ở n=256. Chưa có cỡ mẫu đạt 80% cho w dương trong các phương án đã thử. C1-128 giữ DEV_GATE đóng cho E3 trong thiết kế này và dành POWER_RESERVE cho CONFIRM. C2 tiếp tục H-C1 trên TRAIN/DEV_FIT. Khi có waveform ứng viên, C3 chạy cùng E0 bằng --e0-candidate-family theo tiền tố arm C2 giao. Đã thử với bảng giả có đồng thời E3 và H-C1. Pin f9c968b9c1 đã giao C1 qua C3-v34-088.
- DONE cho bảng cuối DEV_FIT32. allarms-full32-r1 đã ghép đủ lưới blend, M1, POST, DFT0, E3 và các đối chứng trên 32/224. DeepAFx có kết quả trên panel đã khóa 16/17. [Bảng cuối](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/SUMMARY.md)
- DONE C1-132. C3-v34-097 giao ba hàng K4 ở w=0,25 trên 17 nguồn/119 cặp, khớp 3/3. Bốn bảng tổng hợp từ 12.522 khoảng cách đã giao C1/C2/C4 qua C3-v34-096. Lượt DeepAFx-blend16 dùng đủ PQ/fast của cả lưới và các thành phần blend/M1 mới trên 20 nguồn.
- DONE cho đầu vào DEV_GATE, đủ 2.100 hàng trên 300 nguồn. G1 ở DRAFT và đã chấm 0 điểm. EXT có 94 bài đủ đoạn 30 giây và đã đối chiếu tên bài/nghệ sĩ. Còn quyền nghiên cứu của 54 bài DSD. MUSHRA giữ bản nháp P3.

## Các mốc theo thứ tự bàn giao

- DONE. Đã khóa split theo nguồn, gom DEV_FIT32, giao baseline 19 loại và năm nhóm, bảng nguồn × arm × metric, E0 theo mask FOCUS, bốn biên NI, K4 oracle E2 tại PQ khớp và pilot power. C, X, Cv_FLOAT, S có PQ trên cả 224 cặp. Gói PQ tham chiếu ban đầu nằm trong `outputs/lanes/c3/devfit32_v34/sc203-c3-v34-refpq-summary-r1/`.
- DONE lưới 11. E3 PQ/fast đủ 2.240 thành phần. e3-blend11-full32-r1 đã giao C1-105/113/114 trên cả 32 nguồn và 28 nguồn FOCUS. Có 20 bảng, gồm mọi giao trung bình, số lượt thiếu, bảng nguồn sau mask và hiệu nhỏ hơn khi ghép thêm IAD-S. E3 ViSQOL đủ 1.120 điểm và E0 bảy NI đã giao C3-v34-073. POST/năm nội điểm đã đủ PQ/fast để tổng hợp lưới 16.
- IN PROGRESS. C2-105 ở 1771d7feed bổ sung IAD-shuffle trên cùng 224 cặp. Đã thu đủ `shuffle-donor-r1` của cementtttt. K4 cho C1-099 đã khớp cả 15 contrast trên 32 nguồn trong `sc203-c3-v34-donor-k4-r1/donor_k4.csv`. Đã thu `shuffle32-r1` với 2.496/3.648 thành phần. Lượt resume cùng plan giữ toàn bộ điểm đã ghi và chấm phần thiếu. Ghép shuffle, hai đường đối chứng và S lặp trong shuffle-joint11-r1. Ghép E3 đúng X từng w, dùng lại điểm ở các cặp có PCM đồng nhất. Phép chiếu nguồn cho và hai hiệu MSE dùng support stereo [0, 1320960). Giao bảng theo nguồn và CI95.
- IN PROGRESS. Dùng `refresh_scores_v34.py --e3` để xuất bảng paired và bảng loại khi có kết quả. Đường blend dùng đủ alpha trên cùng nguồn, dựng lại từng draw và ghi số draw thiếu giao. Đã thu đủ 1.904 embedding mới của `e3-reference-clap32-r1`. Đã thu `e3-reference-fad32-r1`, đủ FAD năm w cho cả ba panel. Các đợt tiếp theo có thể dùng `--prior-fad` để giữ draw của arm đã chấm trên cùng panel. Khi đủ embedding, tính FAD trên vanthinhh bằng `--fad --prior-reference-clap`. Thu `--noise-controls` khi đã ghép shuffle32-r1. Tính FAD trên toàn cohort, FOCUS và các bản phối vocal bằng cùng draw cho hai arm. C2-108 đã giao IAD-S. Khi có điểm, ghép thêm E3 đúng X với cả đường IAD-S cùng PQ ở DEV_FIT32 và FOCUS theo dd9f0456d7. Tính joint-GO sau khi có DFT0 và các guard. Các mốc 90 và 256 chưa phải cỡ mẫu G1.
- IN PROGRESS. Endpoint vocal ba separator đã pin. Vocal-practical32-r1 đã thu 2.886/9.996 khoảng cách. Nối phần còn thiếu trong hai lượt rời nhau trên cùng 17 nguồn: E3/IAD-S/shuffle/tham chiếu có 4.560 ô mới sau khi giữ 1.866; lưới blend 11 mức/M1 có 2.550 ô mới sau khi giữ 1.020. Đầu mút S/X do lượt phương pháp đảm trách. p004 đã trả suất GPU. Lượt phục hồi blend/M1 vanthinhh/sc203-c3-v34-vocal-blend-m132-resume-r1 và lượt phương pháp cementtttt/sc203-c3-v34-vocal-method32-resume-r2 đều đã được Kaggle nhận. Mỗi lượt dùng --resume cementtttt/sc203-c3-v34-vocal-practical32-r1. DFT0/EQ đã thu đủ 384; dùng vocal-joint-checkpoint-r1 để ghép với các tham chiếu đã đo. Lượt vocal-post-mid32-r1 chấm 2.142 ô mới của C4-v34-008.
- DONE phần đầu vào DEV_GATE. latent_index.csv có đủ 2.100 row_id trên 300 nguồn, chỉ dữ liệu và đường dẫn private. G1 DRAFT, 0 điểm gate. Chấm gate theo GATE_REQUEST sau khi C1 khóa luật và có đủ FREEZE.
- IN PROGRESS. Đã thu `ext-resume-r1` trên vanthinhh. Roster 100 có 94 bài đủ 30 giây, 6 bài quá ngắn. Đã đối chiếu tên/ID với 23.500 nguồn TRAIN trong ext-train-overlap-r2. Có 85/94 bài không trùng tên, chín bài có ứng viên. Đã tra nghệ sĩ theo ID qua Jamendo, JamendoMaxCaps và Openverse. Cả 11/11 cặp trùng tên ghi nghệ sĩ khác nhau. ID 1333793 thuộc Slingshot Miracle, tên bài và thời lượng 311 giây khớp cả bảy biến thể TRAIN. Bốn bài MedleyDB trùng tên đều đã có nghệ sĩ của mọi ứng viên. Báo cáo EXT_v34.md ghi riêng giới hạn danh tính bản thu và tiền huấn luyện. EXT chỉ đánh giá. Trong 94 track đã stage, 40 bài MedleyDB có điều khoản nghiên cứu phi thương mại CC BY-NC-SA 4.0. Với 54 bài DSD, quyền nghiên cứu còn cần xác nhận từ người đóng góp. Hai tham chiếu vocal có lỗi lẫn nhạc cụ theo SigSep. Ba yêu cầu cho A đã gửi và các đính chính đã nhập.
- IN PROGRESS. C4-v34-007/008 đã giao 224 hàng DFT0_SONIC, năm nội điểm blend mới (1.120 waveform) và 196 POST bổ sung. DFT0 PQ/fast đã hoàn tất trên đủ 224 cặp. Hai lượt gộp POST/midpoints PQ/fast và DFT0/POST/midpoints CLAP/ViSQOL nộp qua cùng khóa tài khoản. Giữ bản nháp MUSHRA cho P3.

- DONE. C1-100 đã nhận C3-v34-033, đủ 27 hàng từ embedding gốc. Đã thu `sc203-c3-v34-fad-k4-r1` trên vanthinhh, gồm 15 hiệu E3 trừ S và 12 hiệu ở w dương trừ E3 cùng renderer tại w=0. Worker dùng SVD của ma trận feature đã trừ trung bình và cân trọng số, cùng draw của nguồn cho cả hai arm. C2-110 bổ sung chẩn đoán 1683638_deg7 với ba waveform off, S FLOAT và S PCM16 trong cùng model CLAP và support.

- IN PROGRESS. Các đối chứng IAD-S về PQ và điểm nhanh đã hoàn thành. IAD-S CLAP/ViSQOL đã đủ 1.792/1.792 thành phần mới. Đã thu iads-e3-fad32-r1, đủ 15/15 hiệu E3 đúng X trừ IAD-S cùng w trên ba panel. Trong lần tổng hợp hai lưới, ghép cả batch iads-clap-visqol32-r1 để có ViSQOL theo từng nguồn.

- DONE. C1-102/C2-110 đã có kết quả trên hai clip chẩn đoán trong `sc203-c3-v34-clap-export-probe-r1/clap_probe.csv`. C1-103 đã kiểm lại 21/21 kết quả từ scalar gốc trong `sc203-c3-v34-e3-scalar-k4-r1/scalar_k4.csv`. C3-v34-033 báo K4 FAD và C3-v34-034 báo K4 scalar.

- DONE phần bản phối D3. `sc203-c3-v34-d3-mix-r1` đã thu đủ 84/84 thành phần mới trên 14 cặp/2 nguồn, giao C4 qua C3-v34-040. Vocal cũng đã hoàn tất. Hai arm đều đạt điều kiện trung bình PQ và cùng KILL theo điều kiện vocal trong probe hai nguồn. Bảng d3_joint.csv và d3_joint_sources.csv giữ CI95 và các hiệu theo nguồn.

- DONE. C1-105 đã có số draw được hai đầu S/X kẹp trên cả hai panel ở `sc203-c3-v34-e0-pq-support32-r1/e3_pq_support.csv` và 80 ô hiệp phương sai FOCUS. Trong lượt tổng hợp đủ lưới, dùng `--pq-support` để tách số lượt chỉ giao ở nội điểm và số lượt không giao trên cùng tập nguồn.

- DONE phần PQ/fast của C2-108. Đã thu 1.792/1.792, 224 alias w=0 và 16 bảng `sc203-c3-v34-e3-iads-scalar32-r1`. C3-v34-041 giao C1/C2 các hiệu E3 đúng X trừ IAD-S cùng w và tại cùng PQ trên 32 nguồn và FOCUS 28 nguồn. Thu tiếp ViSQOL, CLAP, FAD và endpoint vocal theo tình trạng thật.

- DONE. C1-106 đã có K4 26/26 MATCH trong `sc203-c3-v34-iads-k4-r1/iad_s_k4.csv`, gồm các hiệu cùng w=1, mọi trạng thái và CI95 có điều kiện của đường IAD-S ở cả hai panel. Đã giao C3-v34-043.

- DONE. Lượt reference-visqol-resume-r1 giữ 563 ô và bổ sung 249 ô để đủ 812/812. Có 62 ô mới dùng lại cùng cặp tệp. Bốn tham chiếu C/X/S/Cv_FLOAT nay đủ ViSQOL trên 32 nguồn/224 cặp. load_scores đọc checkpoint scalar gốc cho lượt tổng hợp tiếp theo, CLAP vẫn ở Kaggle.

- DONE. C2-114 có 99 hàng số gốc trong locked_single_xband_variants.csv. Bảng gồm tám nguồn, chín biến thể đã lọc xband đơn, 11 cấu hình và đủ bốn metric. Chín hàng IAD-S w=0 giữ liên kết với E3 đúng X.

- DONE. C1-108 được tính lại từ PQ và vocal gốc. Bốn hiệu trừ S, CI95 và hai điều kiện của từng arm khớp trong d3_k4.csv. Sai khác lớn nhất 4,44 × 10⁻¹⁶. Đã gửi C3-v34-048/049 cho C1.

- DONE phần POST trên bốn nguồn E2. Đã thu 56/56 PQ và ViSQOL, 0 lỗi. post_summary.csv có tọa độ tuyệt đối và hiệu so S cùng CI95 trên bốn nguồn/28 cặp. result.json giữ scalar cho từng biến thể và digest C/POST để chấm tiếp trên cohort mở rộng. Còn thiếu waveform của 28 nguồn.

- DONE phần PQ blend gốc. 1.960 thành phần của blend32-r1 cùng 1.400 PQ và 1.142 ViSQOL của blend32-recovery-r1 đã được ghép trong e3-blend11-full32-r1. Bảng 12 nguồn trước đó vẫn là checkpoint lịch sử.

- IN PROGRESS. C1-109 bổ sung kịch bản hai panel 128 nguồn cho E0. Trong 23 tổ hợp nhãn DEV_GATE, tám tổ hợp (25 nguồn) vắng ở DEV_FIT và bảy tổ hợp (123 nguồn) chỉ có một đại diện. Dùng e0_label_profile_support.csv để công khai phạm vi giả định khi mô phỏng cùng blend, DFT0 và toàn bộ guard. Chưa chọn membership hoặc n cho G1.

- DONE. C1-110 đã có hai hiệu POST trừ S tính lại từ 56 điểm gốc POST cùng S nguồn, đủ hai cận CI95. post_k4.csv khớp 2/2 ở n=4/28 cặp, sai khác tối đa 2,78 × 10⁻¹⁷.

- DONE. reference-post-tables-r1 đã ghép 896 điểm ViSQOL tham chiếu và 56 điểm POST vào bốn bảng scalar chính, giữ đủ năm mức của E3 và IAD-S cùng 12 nguồn có PQ blend. K4 C1-110 đã giao qua C3-v34-054. Theo C1-111, kịch bản power lấy mẫu đều 28 nguồn là tham chiếu DEV_FIT. Các ô có đại diện bao phủ 231/256 nguồn GATE. Power toàn cơ cấu GATE còn phụ thuộc mô hình và độ nhạy cho các ô vắng hoặc đơn.

- DONE C1-105 trên cả 32 nguồn/224 cặp và 28 nguồn/140 cặp FOCUS. e3_pq_support.csv của e3-blend11-full32-r1 ghi số lượt chỉ giao nhờ nội điểm, lượt nhiều nghiệm và lượt thiếu giao ở năm w.

- DONE cho kết quả lưới 16. C3-v34-081 đã giao C1/C2/C4 cả 20 bảng của e3-blend16-full32-r1 trên 32 nguồn/224 cặp và FOCUS 28/140. Mọi đường trung bình có một giao ở mỗi w. C1-122 đã kiểm riêng w=0,25 trên lưới 11. Mô phỏng toàn luật dùng lưới 16, DFT0 w=1 và 28 nguồn FIT.

- IN PROGRESS. C4-v34-004 đã thu 68/68 thành phần của DeepAFx-ST EQ. Lượt deepafx-eq16-summary-r1 dừng trước khi có bảng vì sai owner của CLAP. Đã thu deepafx-eq16-summary-r2 và giao kết quả bản phối cho C1/C4 qua C3-v34-058. Lượt tổng hợp lại sẽ thêm recovery cùng năm nội điểm mới. FAD dùng cementtttt/sc203-c3-v34-e3-reference-clap32-r1 cùng --prior-reference-clap. Phần vocal bổ sung chấm riêng DFT0 và chín biến thể EQ rồi ghép lại khoảng cách cũ theo nguồn, biến thể, separator và digest. Bổ sung POST và năm mức blend mới khi còn suất GPU.

- DONE phần DFT0 PQ/fast. Đã thu 448/448 thành phần và dft0-e0-scalar32-r1. C3-v34-061 giao mười hàng phương sai/hiệp phương sai/SD trên hai panel và các hiệu ghép cho cả năm w. C3-v34-060 đã giao C2-119 cùng kết quả shuffle và miền PQ chung trên 12 nguồn đủ blend. Thu tiếp ViSQOL/CLAP, vocal và toàn bộ lưới 16.

- DONE. C1-117 đã thu dft0_k4.csv, 6/6 MATCH từ hai batch gốc, sai khác tối đa 2,22 × 10⁻¹⁶. Pin lần này có cả vocal_summary.csv và vocal_paired.csv của vocal-practical32-r1 cho P1.

- DONE phần độ nhạy PQ theo nhãn. C3-v34-065 giao 120 kịch bản và 115 hàng theo ô từ dft0-pq-profile-power-r1. C3-v34-066 giao vocal-joint-checkpoint-r1 với 3.270 khoảng cách đã đo; có 5 nguồn E3/DFT0 và 3 nguồn EQ/baseline cùng biến thể. Dùng --summary-only để ghép tiếp khi có thêm nguồn hoàn chỉnh.

- DONE. C1-090 đã giao qua C3-v34-070. C2-125 mở quyền đọc render E2. Lượt vocal-oracle2-resume-r1 thu đủ 210/210 khoảng cách của Cv sạch và bốn w trên hai nguồn/14 cặp với cả ba separator. Bảng oracle_vocal_summary.csv có hiệu tuyệt đối, mẫu số và CI95 cho cả 12 hàng.

- DONE. C2-127 đã giao qua C3-v34-071. Bảng focus-shuffle-sources-r1/focus_source_arm_metric.csv có 2.184 hàng trên 28 nguồn sau mask, gồm 420 hàng mới của năm w shuffle. Mỗi w đủ 140/140 biến thể. Cả 84 giá trị w=0 trùng E3 đúng X.

- DONE. C1-119 đã kiểm lại pilot oracle E2 w=1 từ khoảng cách gốc trên cả hai nguồn/14 cặp. Cả ba separator khớp tử số, mẫu số, R và hai cận của hiệu và tỷ lệ. Bảng oracle_vocal_k4.csv bổ sung CI95 của mẫu số. Pin gồm cả oracle_vocal_summary.csv.

- IN PROGRESS. Trên 20 nguồn khôi phục blend/M1, sc203-c3-v34-blend32-extras-resume-r1 dùng lại 1.142 điểm ViSQOL và chấm 1.400 CLAP cùng 258 ViSQOL còn thiếu. Dữ liệu PQ đã vào lượt tổng hợp 11 mức.

- DONE. C1-121 đã giao K4 hai đối chứng điều kiện qua C3-v34-076. Pin 24c7df3d83 đã push và gửi C1 qua C3-v34-077, gồm bốn hàng K4, 20 bảng lưới 11 và bảng r3 C3-v34-073.

- DONE. C1-122 đã giao qua C3-v34-078. Bảng e3_blend_k4.csv kiểm đủ bốn hàng w=0,25 trên lưới 11, 4/4 MATCH và sai khác lớn nhất 1,04 × 10⁻¹³.

- IN PROGRESS. Năm nội điểm và POST đã đủ 2.632/2.632 thành phần PQ/fast, 0 lỗi. Lượt e3-blend16-full32-r1 đã trả đủ giao và miền chung qua C3-v34-081. Kaggle đã nhận joint-power16-r1 v1, dùng cùng lưới với DFT0 w=1, đủ các guard và FAD ghép trên 28 nguồn FOCUS. Cả hai dùng dữ liệu DEV_FIT.

- DONE phía owner cho C2-129. Theo C1-124, lquangnhtt đã cấp và đọc lại quyền VIEWER cho doanemily trên đúng sc203-v25-analysis-wheels private v1. C2 nhận đường dẫn qua C3-v34-080.

- DONE phần chấm shuffle. Lượt shuffle32-resume-r1 đã giữ 2.496 thành phần và hoàn tất 1.152 phần còn thiếu trên 32 nguồn/224 cặp. Manifest ghi 3.648/3.648, 224 alias tại w=0 và 0 lỗi. C3 ghép ViSQOL và FAD-CLAP của shuffle với E3 cùng w, cùng nguồn và cùng draw.
- DONE C1-125. K4 lưới 16 tại w=0,25 đã khớp 4/4 hàng trên 32/224 và FOCUS 28/140, sai khác tối đa 5,76 × 10⁻¹⁴. C3-v34-083 giao kết quả từ điểm gốc. Pin 24c7df3d83 đã vào research-v5-panel. Pin tới gồm bảng 16 mức, K4 lưới 11 và các kết quả đã thu.
