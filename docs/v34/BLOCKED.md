G1 còn ở DRAFT_E0_REQUIRED, số lần mở bằng 0. P1 và báo cáo nội bộ đã có kết quả IAD-S, số lượt PQ của E3 nằm giữa hai đầu blend và điểm bản phối D3. [P1](P1_PARETO.md) · [Báo cáo cho thầy](BAO_CAO_TIEN_DO_THAY.md)

| Sản phẩm còn mở | Bằng chứng hiện tại | Dữ liệu cần để C1 kết luận |
|---|---|---|
| Blend tại PQ của E3 trên toàn DEV_FIT32 | Đủ 11 mức trên bốn nguồn. Ở w=1, PQ đích nằm giữa S và X trong 9.992/10.000 lượt trên 32 nguồn và 9.915/10.000 lượt trên 28 nguồn FOCUS. | C3 giao các nội điểm trên toàn panel, số lượt có hoặc thiếu giao và hiệu fidelity tại các giao điểm theo từng metric. |
| Cỡ mẫu và khóa G1 | Có bốn biên theo loại, các biên chất lượng và hiệp phương sai Mel-SSIM, Multi-Mel-SNR, PQ, KL của E3 trừ S trên 28 nguồn. Có 256 nguồn GATE đủ điều kiện. | C4 giao DFT0 thực dụng theo C1-093. C3 giao phép so E3–DFT0, số E0 blend, các guard còn thiếu và power toàn luật. C1 ấn định n/panel rồi commit luật trước outcome. |
| Lợi ích riêng của X tại PQ khớp | C1-106 đã hoàn tất. Ở w=0,25, E3 trừ IAD-S dương theo cả hai fidelity, với CI95 có điều kiện. Mọi w dương đều có lượt thiếu giao. | Phép quy lợi ích cần một điểm vận hành có support cho hai endpoint theo luật. C2 quyết định vòng hai sau khi có blend đủ nguồn. |
| Chất lượng và giọng hát | Có FAD E3 với hai tham chiếu. Panel vocal r2 đã giao 333/1.323 khoảng cách và một nguồn E2 đủ bảy hàng. D3 đạt tiêu chí PQ trung bình ở cả hai cách phối trên hai nguồn. | C3 giao các bổ sung ViSQOL/FAD, kết quả vocal ba separator và cận dưới CI95 của ΔMulti-Mel-SNR trên stem vocal D3. |
| Xác nhận và tập ngoài | 94/100 bài EXT đã stage và 54 bài DSD còn cần xác nhận quyền nghiên cứu. | Hệ thống freeze, phạm vi EXT đủ điều kiện, F8 có chữ ký trước OFFICIAL. |

C3 phụ trách chấm và bootstrap. C1 sử dụng các bảng tóm tắt để cập nhật hình và áp luật. [Độ phủ blend](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e0-pq-support32-r1/e3_pq_support.csv) · [IAD-S đã tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-iads-k4-r1/iad_s_k4.csv) · [Kế hoạch tiếp theo](../v33/NEXT_ACTIONS.md)
