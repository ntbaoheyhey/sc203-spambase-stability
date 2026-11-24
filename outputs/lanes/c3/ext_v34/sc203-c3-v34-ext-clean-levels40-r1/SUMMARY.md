Cả ba bộ tách có khoảng cách trung bình tới giọng thu gốc tăng sau khi bản phối sạch đi qua codec SonicMaster.

| Bộ tách | Từ C tới V [CI95] | Từ Cv tới V [CI95] | Hiệu sau trừ trước [CI95] | Khoảng cách giữa hai giọng tách [CI95] |
|---|---:|---:|---:|---:|
| HTDemucs | 0,42919 [0,33401 đến 0,54127] | 0,76383 [0,67775 đến 0,86042] | 0,33464 [0,29500 đến 0,37199] | 0,70607 [0,61847 đến 0,80434] |
| SCNet-small | 0,37658 [0,28065 đến 0,49124] | 0,73360 [0,64477 đến 0,83181] | 0,35702 [0,31333 đến 0,39769] | 0,68849 [0,60195 đến 0,78524] |
| Mel-Band RoFormer | 0,37506 [0,26434 đến 0,50600] | 0,78223 [0,68773 đến 0,88714] | 0,40717 [0,34606 đến 0,47049] | 0,69268 [0,60982 đến 0,78155] |

Hai cột tới V và hiệu ghép dùng cùng 38 bài của 30 nghệ sĩ cho mỗi bộ tách. Cột cuối dùng 38 bài/30 nghệ sĩ cho HTDemucs và SCNet-small. Với Mel-Band RoFormer, hai giọng tách ở đoạn *Aimee Norwich – Child* đều dưới ngưỡng năng lượng v29. Khoảng cách giữa chúng vì thế chỉ có 37 bài/29 nghệ sĩ. Stem thu gốc của đoạn này đạt ngưỡng, nên cả hai khoảng cách tới V vẫn xác định và bài vẫn có mặt trong hiệu chính.

Các khoảng lấy 10.000 mẫu lại theo bài, seed 20261120. Bảng CSV có thêm 12 hàng cân đều nghệ sĩ. Mọi phép lấy lại từ bảng GPU gốc khớp bảng đọc lại độc lập từ stem FLOAT trên Kaggle. [24 hàng và độ phủ từng đại lượng](reference_levels.csv) · [Từng bài và lý do thiếu](../sc203-c3-v34-ext-codec-original-k4-r1/distances_k4.csv)
