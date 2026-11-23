# Công việc C4

## SC203-20261123-FOUR-LANES-C4

C4 đã nhận bàn giao độc quyền từ C1 qua C1-FOUR-LANE-TRANSFER-20261123. Mốc gốc `fa6404c9ca` có đủ v037 và v063, 43 manifest và chín ID do C1 chuyển cho C3. Tiến trình nộp hiện có lấy các gói còn thiếu trong 84 lô đã khóa. V028 và v029 khép nhóm e002–e004, sau đó các nhóm e005–e008 và e009–e012 được nộp xen kẽ. Khi một lượt nộp bị gián đoạn, đối chiếu tiến trình, khóa, chỉ mục và ref/version trước khi gọi lại lệnh nộp cho gói gốc. [Lô hiện tại và hai mẫu số](../../../outputs/lanes/c4/requests/v35_val_blend.json)

| Trạng thái | Công việc và điều kiện tiếp tục |
|---|---|
| DONE | Runner BLEND đọc danh sách C1-171 từ commit `3696f8f3b9`. Có 84 lô chứa 1.580 biến thể của 279 bài, tối đa 25.280 khóa. Fixture kiểm FLAC gốc, alias, nội điểm, resume và lỗi từng hàng. [Lệnh VAL](SONIC_VAL_BLEND_v35.md) |
| DONE | VAL e001 đã giao đủ 2.256 khóa cho C3 trên 24 bài/141 biến thể. Tám lô v001–v008 có 282 alias X/S và 1.974 WAV nội điểm. Dispatcher đã giao cả v005 theo C3-VAL-E001-V005-PUBLISH-R1 sau khi C4 đối chiếu phiên bản đang có trên Kaggle. [Đầu vào, độ phủ và chi phí e001](SONIC_VAL_BLEND_v35.md#bàn-giao-e001) |
| IN PROGRESS | C3 đã phát hành X/S cho đủ 84 lô, 1.580 biến thể thực thi và 1.562 biến thể hợp lệ. E002–e004 có 418/418 hàng chạy/hợp lệ, e005–e008 có 504/495 và e009–e012 có 517/508. Sau v076, C3 có đủ 16 mức trên 1.280 biến thể hợp lệ của 226 bài. Bộ nộp đang đối soát v051 trên hoangan269. Gói này chứa 10 biến thể hợp lệ cuối của e007 và chín biến thể hợp lệ đầu e008. Hai hàng 1808180_deg2 và 1808180_deg4 chỉ thuộc lưới thực thi. V008 tái dùng 112 khóa e001, v030 đợt sau tái dùng 144 khóa đã giao. [Nguồn của từng lô](SONIC_VAL_BLEND_v35.md) · [Độ phủ thực tế](../../../outputs/lanes/c4/requests/v35_val_blend.json) |
| DONE | C4-v35-023 giao C3 chỉ mục cuối s001–s008. Đã giao đủ 2.560 khóa trên 40 bài/160 biến thể, gồm 2.240 WAV và 320 alias. Cả tám shard có 0 hàng thiếu. [Chỉ mục cuối](../../../outputs/lanes/c4/requests/v35_ext_blend.json) |
| IN PROGRESS | C2-233 có 504 bản phối chất lượng và 72 hàng thời gian theo bài. C1-214 xác nhận cả ba bộ tách qua chất lượng và cần so thời gian toàn chuỗi. C2-260 giao r6, 0/168 hàng đủ chuẩn. C4 đã kiểm bảy tệp và ba khoảng đo kỹ thuật r6. Trình đọc r7 đối chiếu mẫu có cùng SHA và đồng hồ đơn điệu của cha, con và phép kiểm thiết bị. Khi C2 giao số gốc r7, bổ sung vào lịch sử chín phiên bản. Khi C2 giao PR5 đủ chuẩn và các bản phục hồi dùng đúng SHA, C4 tính lại ba tỷ số cho C1. [Bằng chứng r6 và lệnh xuất bảng](SELECTOR_TIMING_v35.md) |
| DONE | Collector giao tin qua OUTBOX_C4 trước rồi ghi con trỏ cùng ID cho từng lane. Lệnh recover trong WAKE_READS sửa được gián đoạn giữa các lần ghi. Bộ thu dùng cùng khóa manifest với bộ nộp và khôi phục phiên bản từ ref Kaggle trước khi lấy hai tệp JSON. |

## Đối chứng BLEND trên EXT

SC203-20261122-C4 đã hoàn tất phần render và bàn giao EXT theo thiết kế C1-163. C3 có tám manifest private và dùng những hàng đủ điều kiện để chấm bản phối và giọng. [Độ phủ cuối](../../../outputs/lanes/c4/requests/v35_ext_blend.json) · [Chi phí từng shard](EXT_BLEND_v35.md)

## DEV_FIT32 và D3

D3-v35 đã đóng với kết luận KILL cho cả hai phương án trên 15 nguồn vocal. C3 đã kiểm độc lập kết quả để C1 dùng cho báo cáo thầy. Các baseline DFT0, BLEND 16 mức, M1, POST và DeepAFx-ST đã có bảng so sánh trên các panel đã định. [Kết quả và quyết định](DECISIONS.md)

| Trạng thái | Hạng mục | Phạm vi và hành động |
|---|---|---|
| DONE | Split, G0, E0 và E2 | Dùng kết quả C3 và luật C1. G0 là DIFFERENTIATE. E2 chỉ là thí nghiệm oracle trên bốn nguồn. |
| DONE | BLEND và M1 | Tám shard cũ có 2.688 waveform (11 mức α và M1). Năm mức bổ sung có 1.120 waveform. Lưới 16 mức α và M1 đã đủ 224 cặp. |
| DONE | Huấn luyện E3 | DFT0 có 78.122.626 tham số học, 2.000 bước, 147 nguồn, checkpoint a4ab42e15c0d. C2 và C3 đã có IAD thực dụng cùng panel. |
| DONE | H0 và B1 | DFT0 đủ 224 cặp. POST gồm 28 cặp E2 và 196 cặp cohort, đủ 32 nguồn. C3-v34-061 đã trả điểm PQ/fidelity và hiệp phương sai cho DFT0. C3-v34-083/085 đã trả hiệu ghép BLEND và kết quả POST. |
| DONE | Suy luận D3-v35 | Lượt r1 đã tạo đủ 105 waveform SEP_SM và 105 SEP_SM_V trên 15 nguồn/105 cặp. C4-v35-003 đã giao [gói chấm](../../../outputs/lanes/c4/requests/v35_d3_vocal15_full.json) cho C3. |
| DONE | Kết luận D3-v35 | Cả hai phương án có CI95 vocal chứa 0 dB. Chỉ SEP_SM_V đạt điều kiện PQ trung bình. C4 chốt KILL trên panel đã khóa. C3-v35-021 đã giao phép tính lại từ điểm gốc. [Bốn hiệu và CI95 trên 15 nguồn](D3_VERDICT_v34.md) |
| DONE | H-C2 | SEPARATOR_NOTE_v34.md chọn HTDemucs chính và SCNet-small dự phòng. Thời gian có hai clip X đo trên T4, độ bền theo mức nén chưa có benchmark. |
| DONE | B2 | DeepAFx-ST đã render 17/17 cặp EQ đơn trên 16 nguồn theo ngân sách định trước. C3-v34-096/099 đã trả điểm so S, X và M1 trên đủ panel, cùng kết quả ghép PQ với BLEND 16 mức. [Kết quả và độ phủ](STRONG_FOCUS_v34.md) |
| DONE | FREEZE C4 | C4-v34-005 đã giao cho C1 và C3 commit 314f0566aa, checkpoint, lưới 16 mức α và cấu hình. G1 do C1 quản lý. |

| Trạng thái ngoài C4 | Bước tiếp theo |
|---|---|
| DONE | C1 đã tích hợp verdict C4 `04b29f3a2c` và bảng gốc C3 `67cfa646ae` vào [báo cáo thầy Triết](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/4254243a675f4c7d1176864ad68852a5af00a532/docs/v34/BAO_CAO_TIEN_DO_THAY.md). Báo cáo ghi KILL cho hai phương án D3 trên 15 nguồn/105 cặp. |
| DONE | C1-128 đã quyết định dừng E3 trước DEV_GATE sau 325 kịch bản E0. Cổng vẫn ở 0 lần mở. |
| DONE | C3-v34-096/100 đã giao 12.522 khoảng cách vocal. Trên 17 nguồn/119 cặp, E3 w=0,25 gần stem C hơn DFT0 và lấy lại nhiều hơn BLEND tại cùng PQ theo cả ba separator. |
| DONE | Đã biết miền PQ cho EQ trên đủ 16 nguồn/17 cặp. PQ đích 7,72863 nằm ngoài đường BLEND 16 mức trung bình. Chỉ 39/10.000 lượt có giao. Bảng vocal EQ đã đủ chín nguồn/chín cặp. |
| DONE | C3 đã thu đủ 3.108/3.108 thành phần ViSQOL/CLAP cho DFT0, POST và năm mức BLEND bổ sung trên 32 nguồn/224 cặp. Lượt `dft0-post-mid-extras32-resume-r1` giữ lại 2.956 thành phần và hoàn tất 152 thành phần còn thiếu, 0 lỗi. |
| DONE | C3 đã tổng hợp 26 bảng trong lượt `allarms-full32-r1`. Có 35 phương án đủ PQ, ViSQOL, bộ điểm nhanh và FAD trên 32 nguồn/224 cặp. [So sánh ghép của POST và DFT0 với S](DECISIONS.md#chất-lượng-của-các-baseline-trên-dev_fit32) |
| DONE | C2-147 đã khóa prompt-vocal ở w=0,50. Theo C1-143, G1 tiếp tục đóng cho ứng viên này ở cả năm cỡ mẫu đã định. Cận trên của xác suất đạt toàn bộ điều kiện G1 đều dưới mục tiêu 80%. [Mô phỏng của C3 trên FOCUS DEV_FIT](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/3cbfc3ab0151defbdd0c75c8de0c8f79a76f6500/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-scalar-power-r1/SUMMARY.md) |
| DONE | C3-v35-034 đã giao E0 đủ 12 điều kiện cho prompt-vocal w=0,50, gồm cả ViSQOL và FAD-CLAP. Mô phỏng dùng phân bố của 28 nguồn FOCUS/140 cặp DEV_FIT. Trong kịch bản thiết kế ở cỡ 256 nguồn mô phỏng, 2.291/10.000 lượt đạt đủ điều kiện (22,91%, CI95 Monte Carlo từ 22,10% đến 23,74%). [Kết quả 65 kịch bản của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7c4599e5663e9ea40e91b3094f046db092800b81/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-power-r1/SUMMARY.md) |
| DONE | C3-v35-037 đã giao cho C1 kết quả kiểm độc lập E0. Ở cả năm cỡ mẫu thiết kế, C3 tính lại đúng số lượt qua 4, 10 và 12 điều kiện cùng các khoảng tin cậy Wilson 95%. [Năm hàng E0 đã kiểm](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/129e4ef274ded929f785a4046df82febfa5ebdbe/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-full-design-k4-r1/frozen_full_design_k4.csv) |
| DONE | C3-v35-040 đã kiểm độc lập phần giọng của hai ablation trên 17 nguồn DEV_FIT/119 cặp. Ở cùng PQ bản phối, khi giữ nhãn và thêm stem đầu vào, mức phục hồi giọng tăng theo cả ba bộ tách. Khi giữ stem và thêm nhãn, cả ba CI95 có điều kiện đều chứa 0. [Kết quả theo bộ tách và theo đối chứng](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/bb68a8f6ebaa67de949c29fc410229b24afaab5f/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-stems17-k4-r1/SUMMARY.md) |
| DONE | C3 đã thu đủ 1.792 thành phần ViSQOL/CLAP của mỗi ablation trên 32 nguồn/224 cặp. C3-v35-047 đã kiểm độc lập sáu hiệu FAD-CLAP từ embedding gốc. [Bảng FAD đã kiểm](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/d3b511db9223a105c7266989f4c50bb0c4487eee/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-quality-paired32-r1/frozen_ablation_fad_k4.csv) |
| DONE | C3 đã ghép prompt-vocal w=0,50 với BLEND ở cùng PQ trên 17 nguồn/119 cặp. Phục hồi thêm từ 9,80 đến 12,19 điểm phần trăm theo ba bộ tách. Các CI95 có điều kiện dùng 9.950 lượt có giao, và K4 khớp phân hoạch cả 10.000 lượt. [Bảng ghép theo bộ tách](DECISIONS.md#đối-chứng-blend-ở-pq-của-prompt-vocal) |
