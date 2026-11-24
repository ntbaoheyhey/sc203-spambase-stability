Hai ablation đã có đủ 4.284/4.284 khoảng cách giọng, 0 lỗi. Mỗi hệ ở từng mức trong năm w có đủ 17 bài/119 cặp ở cả HTDemucs, SCNet-small và Mel-Band RoFormer. Bảng theo nguồn có 612 hàng, mỗi hàng đủ bảy biến thể. [Khoảng cách từng biến thể](distances.jsonl) · [Các thành phần theo bài](vocal_sources.csv)

Ở cùng w=0,50, tỷ lệ phục hồi R dưới đây lấy hiệu khoảng cách so với S rồi chia cho khoảng cách của S vượt sàn. Đơn vị là phần trăm và khoảng trong ngoặc là CI95 lấy lại theo bài.

| Hệ | HTDemucs | SCNet-small | Mel-Band RoFormer |
|---|---:|---:|---:|
| Bỏ stem đầu vào | 17,18 [12,23 đến 23,19] | 17,96 [13,28 đến 23,32] | 20,78 [14,94 đến 28,09] |
| Bỏ nhãn lỗi | 19,36 [13,72 đến 27,14] | 18,91 [13,83 đến 24,90] | 21,57 [15,63 đến 29,12] |

Lô GPU trên Kaggle private gồm mười arm ablation, S và E3 w=0 trên cùng panel DEV_FIT mà SonicMaster đã thấy khi huấn luyện. C2 có thể ghép nguồn với PQ của bản phối và khoảng cách của H-C1 để so tại cùng PQ. [Tổng hợp các mức w](vocal_summary.csv) · [Bản phối theo nguồn](../sc203-c3-v34-ablations-paired32-r2/round_two_source_arm_metric.csv) · [Stem của H-C1](../sc203-c3-v34-vocal-hc1-prompt32-r1/distances.jsonl)
