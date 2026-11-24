Khi w tăng từ 0 đến 1, trung bình Mel-SSIM của H-C1 tăng và trung bình Audiobox PQ giảm ở cả bốn bước trên cả hai panel. Multi-Mel-SNR có ước lượng điểm cao nhất trong lưới ở w=0,75 trên FOCUS và w=0,50 trên bản phối có giọng. Bảng C1-156 có 30 điểm tuyệt đối và CI95 theo bài tại từng w. [CSV cùng định dạng với đường blend và E3](focus_scores.csv)

## FOCUS · 28 bài, 140 biến thể

| w | Audiobox PQ [CI95] | Mel-SSIM [CI95] | Multi-Mel-SNR, dB [CI95] |
|---:|---:|---:|---:|
| 0,00 | 7,58095 [7,31655 đến 7,80979] | 0,63427 [0,60751 đến 0,66387] | 5,98847 [5,16154 đến 6,83889] |
| 0,25 | 7,57044 [7,30219 đến 7,80378] | 0,67680 [0,65329 đến 0,70195] | 6,57907 [5,77851 đến 7,38296] |
| 0,50 | 7,53381 [7,26398 đến 7,77427] | 0,73099 [0,70802 đến 0,75479] | 6,84167 [6,02926 đến 7,64663] |
| 0,75 | 7,48563 [7,20541 đến 7,73906] | 0,76377 [0,73857 đến 0,78923] | 6,85942 [6,04250 đến 7,66784] |
| 1,00 | 7,41664 [7,12501 đến 7,68193] | 0,77793 [0,75212 đến 0,80407] | 6,77817 [5,95621 đến 7,59543] |

## Bản phối có giọng · 17 bài, 119 biến thể

| w | Audiobox PQ [CI95] | Mel-SSIM [CI95] | Multi-Mel-SNR, dB [CI95] |
|---:|---:|---:|---:|
| 0,00 | 7,25702 [6,90289 đến 7,54771] | 0,60721 [0,57591 đến 0,64029] | 5,07015 [4,09621 đến 6,01253] |
| 0,25 | 7,23428 [6,88063 đến 7,52663] | 0,65528 [0,62750 đến 0,68272] | 5,72012 [4,77295 đến 6,62506] |
| 0,50 | 7,16587 [6,82973 đến 7,45405] | 0,71375 [0,69036 đến 0,73561] | 5,94887 [5,01605 đến 6,83171] |
| 0,75 | 7,08445 [6,74685 đến 7,37850] | 0,74384 [0,72299 đến 0,76318] | 5,91156 [5,00122 đến 6,79419] |
| 1,00 | 6,99034 [6,64704 đến 7,29482] | 0,75412 [0,73567 đến 0,77142] | 5,78620 [4,88855 đến 6,66727] |

C3 dùng điểm trung bình của từng bài trên đúng các biến thể thuộc panel đã khóa. Cùng một bộ 10.000 lượt lấy lại bài có hoàn lại được dùng cho mọi w và cả ba chỉ số trong mỗi panel, với seed 20261120. Cả hai panel thuộc danh mục SonicMaster đã thấy khi huấn luyện. [Điểm đầu vào theo bài ở bản 2c3ad082ea](../sc203-c3-v34-hc1-operating-focus-r1/round_two_source_arm_metric.csv)
