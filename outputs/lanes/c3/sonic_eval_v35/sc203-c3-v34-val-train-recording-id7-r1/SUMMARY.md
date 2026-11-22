Có năm liên kết bản thu giữa bốn bài SonicMaster VAL và năm bài thuộc POOL_TRAIN. Bốn cặp có PCM stereo trùng chính xác trên toàn đoạn đã căn. Một cặp đạt tiêu chí waveform v14 trên 28 giây hoạt động. Hai cặp còn lại chưa phân định.

| VAL | POOL_TRAIN | Giao theo timeline gốc (giây) | Độ dịch còn lại (khung ở 44,1 kHz) | Giây hoạt động đã kiểm | Kết quả |
|---|---|---|---:|---:|---|
| 1808180 | 1534935 | [106, 135) | 0 | 29 | Trùng PCM stereo |
| 1879672 | 1557846 | [76, 81) | 1102 | 4,975011 | Chưa phân định |
| 1879672 | 1907216 | [100, 106) | 0 | 6 | Trùng PCM stereo |
| 1879672 | 2035796 | [78, 106) | 0 | 28 | Đạt tiêu chí waveform v14 |
| 1879672 | 2218177 | [76, 91) | 0 | 15 | Chưa phân định |
| 1948933 | 1948919 | [104, 109) | 0 | 5 | Trùng PCM stereo |
| 2137220 | 2137323 | [74, 89) | 0 | 15 | Trùng PCM stereo |

Độ dịch dương đưa điểm đầu phía VAL về sau trên trục bài gốc. Với cặp 1879672/1557846, khoảng đã kiểm ở VAL là [3352702, 3572100) khung và ở TRAIN là [3351600, 3570998) khung. Cả bảy cặp có tín hiệu hoạt động trên toàn khoảng đã kiểm. Hai cặp ngắn chưa phân định vẫn có thể cùng bản thu. [Hai locator Parquet, ordinal, SHA của FLAC, khoảng khung và phép kiểm từng cặp](pairs.csv)

Trên manifest C1-171, bốn ID VAL có 28 biến thể, trong đó 18 hàng thuộc FOCUS/vocal. Hai ID 1879672 và 1948933 có tổng cộng 14 hàng vocal. Bảy peer ở TRAIN chỉ thuộc POOL_TRAIN trong danh mục C1 và đều có cờ other_in_e3_training_log=False. Mức phơi nhiễm của checkpoint SonicMaster tác giả vẫn chưa rõ. C1 phụ trách quyết định về nhóm bản thu và mẫu số. [Quy tắc nhóm bản thu](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/812e1afd9f505b010817daea2e13f5c524f97cd5/scripts/v34/release_sonic_val.py)

Lượt CPU private v1 dùng 11 hàng gt_flac ở revision `04cc0dd51ff748b41373308d9ee152796c840233`. Hai bản C dùng lại đúng hàng deg1 đã stage, chín bản lấy từ Parquet gốc. SHA-256 độc lập cho bốn cặp PCM trùng, phép giảm theo khối kiểm lại tiêu chí waveform trên các cặp còn đủ dữ liệu. Các hệ số âm học và waveform ở Kaggle. Hai peer bảo vệ, hai cặp rời nhau và 29 cặp chỉ cùng tên vẫn ở phạm vi metadata. [Kết quả của worker](result.json) · [Tiêu chí và phép thử tổng hợp](../../../../../docs/lanes/c3/learn/sonic_recording_identity_v35.md)
