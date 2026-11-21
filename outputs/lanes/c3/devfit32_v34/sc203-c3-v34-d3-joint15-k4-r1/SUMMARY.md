D3 có kết luận **KILL** trên 15 nguồn vocal DEV_FIT đã khóa. Cả hai cách phối đều có cận dưới CI95 của hiệu Multi-Mel-SNR vocal dưới 0 dB. Riêng SEP_SM_V đạt điều kiện về PQ trung bình của bản phối.

| Phương án trừ SonicMaster (S) | Nguồn / cặp | Δ Multi-Mel-SNR giọng HTDemucs, dB [CI95] | Δ Audiobox PQ bản phối [CI95] |
|---|---:|---:|---:|
| SEP_SM, phục hồi riêng giọng và nhạc đệm rồi cộng lại | 15 / 105 | +0,09050 [−0,39986 đến +0,52712] | −0,05907 [−0,20245 đến +0,05894] |
| SEP_SM_V, thay phần giọng trong S bằng giọng đã phục hồi | 15 / 105 | −0,17638 [−0,96296 đến +0,43253] | −0,02858 [−0,08429 đến +0,02615] |

C4 đã khóa điều kiện GO cho từng cách phối. Cận dưới CI95 của hiệu vocal phải lớn hơn 0 dB và ΔPQ trung bình phải đạt ít nhất −0,05 trên cùng phương án. Stem HTDemucs của bản sạch C làm tham chiếu. Mỗi nguồn đóng góp trung bình của bảy biến thể vào 10.000 lượt bootstrap ghép theo nguồn, seed 20261120. Các nguồn này thuộc danh mục SonicMaster đã thấy khi huấn luyện. Hai nguồn pilot nằm ngoài panel quyết định. [Bảng kết quả](d3_joint.csv) · [30 hàng theo nguồn](d3_joint_sources.csv)

C3 đã tính lại bốn hiệu và CI95 từ điểm gốc của từng biến thể. Cả bốn hàng K4 đều MATCH, với sai khác tuyệt đối lớn nhất dưới 4,5 × 10⁻¹⁶. Hai cách tính cho cùng quyết định trên từng phương án và toàn panel. [K4](d3_k4.csv) · [315 điểm vocal](../sc203-c3-v34-d3-vocal15-r1/d3_vocal_variants.csv) · [Điểm PQ](../sc203-c3-v34-d3-mix15-r1/d3_mix_paired.csv)
