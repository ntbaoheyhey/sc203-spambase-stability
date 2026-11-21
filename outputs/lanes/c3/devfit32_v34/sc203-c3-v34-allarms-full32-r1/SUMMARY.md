C3 đã ghép đủ PQ, ViSQOL, bộ điểm nhanh và FAD-CLAP cho **35 phương án trên 32 nguồn/224 cặp**. Trong số đó có cả lưới blend 16 mức (S, 14 nội điểm và X), M1, POST và DFT0. Cả 35 phương án cũng đủ FAD trên FOCUS (28/140) và trên bản phối có giọng (17/119). Đây là các nguồn DEV_FIT mà SonicMaster đã thấy khi huấn luyện. [Bảng theo nguồn](source_arm_metric.csv) · [Bảng theo phương án](arm_summary.csv) · [FAD theo panel](fad32.csv)

| Phương án | Audiobox PQ [CI95] | ViSQOL [CI95] | ΔFAD-CLAP trừ S [CI95] |
|---|---:|---:|---:|
| S | 7,63584 [7,39127 đến 7,83975] | 3,82225 [3,74525 đến 3,89744] | +0,00000 [+0,00000 đến +0,00000] |
| X | 7,04944 [6,78419 đến 7,29898] | 3,66884 [3,53731 đến 3,79270] | −0,10064 [−0,12527 đến −0,04024] |
| Blend α=0,20 | 7,57165 [7,33836 đến 7,77603] | 3,84438 [3,76928 đến 3,91804] | −0,03992 [−0,05726 đến −0,02209] |
| M1 | 7,60669 [7,39722 đến 7,79131] | 3,89661 [3,80567 đến 3,98435] | −0,13082 [−0,14971 đến −0,09719] |
| POST | 7,65690 [7,40990 đến 7,86344] | 3,67082 [3,57665 đến 3,76289] | +0,16941 [+0,13096 đến +0,20603] |
| DFT0 w=1 | 7,53519 [7,28869 đến 7,73391] | 3,70026 [3,60991 đến 3,79063] | +0,29646 [+0,23107 đến +0,36808] |

Mỗi hàng dùng đủ 32 nguồn/224 cặp. Hai cột đầu là điểm tuyệt đối. Cột cuối ghép từng phương án với S trên cùng 10.000 lượt lấy lại nguồn, seed 20261120. FAD thấp hơn biểu thị phân bố embedding gần bản sạch hơn.

DeepAFx-ST EQ có đủ 16 nguồn/17 cặp thuộc hai loại đã định, gồm 8/8 dark và 8/9 xband. Trên 16 nguồn, ViSQOL trừ S là +0,07283 [CI95 −0,11593 đến +0,25642], FAD-CLAP trừ S là −0,30741 [−0,39432 đến −0,22924]. PQ trung bình của DeepAFx nằm ngoài miền đường blend trên panel này. Chỉ 39/10.000 lượt có giao. [Kết quả trên đúng panel EQ](focus_eq_summary.csv) · [FAD của EQ](focus_eq_fad.csv)
