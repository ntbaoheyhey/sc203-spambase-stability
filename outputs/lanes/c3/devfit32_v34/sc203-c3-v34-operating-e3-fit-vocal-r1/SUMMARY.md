E3 ở điểm đã khóa w=0,25 thắng cả blend cùng PQ và DFT0 trên cả hai chỉ số fidelity trong **9.295/10.000** lượt lấy lại nguồn trên DEV_FIT32. Trên 17 nguồn có giọng, phép đo cả bản phối cho 8.814/10.000 lượt thắng chung. [Tám điểm của đường E3](operating_points.csv)

| Panel · w=0,25 | Nguồn / cặp | Có giao / 10.000 | Thắng cả bốn / 10.000 | ΔMel-SSIM trước blend [CI95] | ΔMulti-Mel-SNR trước blend, dB [CI95] |
|---|---:|---:|---:|---:|---:|
| Toàn bộ DEV_FIT32 | 32 / 224 | 9.307 | 9.295 | +0,03849 [+0,02957 đến +0,04832] | +0,24981 [+0,09602 đến +0,45670] |
| Bản phối của nguồn có giọng | 17 / 119 | 9.282 | 8.814 | +0,03696 [+0,01562 đến +0,04672] | +0,23319 [−0,03597 đến +0,52512] |

Mỗi bảng dùng 10.000 lượt bootstrap theo nguồn, seed 20261120. Các CI95 trước blend có điều kiện trên những lượt khớp PQ. 693 lượt trên toàn bộ DEV_FIT32 và 718 lượt trên panel có giọng thiếu giao, đều góp 0 lượt thắng. E3 vượt DFT0 trên cả hai metric trong đủ 10.000 lượt ở mỗi panel. [Nghiệm trên đường PQ trung bình](operating_crossings.csv)

Các nguồn DEV_FIT thuộc danh mục huấn luyện của SonicMaster. C2 dùng panel FOCUS 28 nguồn/140 cặp để chọn w vòng hai, với E3 đã freeze làm mốc. [Mốc FOCUS](../sc203-c3-v34-operating-e3-focus-r1/SUMMARY.md)
