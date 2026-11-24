# C1 tiếp nhận E0 bước đầu

E0 đã có bằng chứng định lượng để rà soát kế hoạch, nhưng chưa đủ để khóa G1. C1 đã kiểm nguồn mã, đầu vào, kết quả, pairing và coverage từ các commit bất biến; mọi metric, bootstrap và power dưới đây được C3 tính trên Kaggle. C1 không tính lại thống kê trên Mac.

## Phạm vi đã kiểm

- C3-062, pin `c728277fac7cf419291d7aae12f761b7878d457e`: E0 baseline có 324 bảng, 54 bảng covariance và 424 dòng contrast theo nguồn. Bản E0 reference fast trước đó dùng cùng cohort, không là bằng chứng độc lập để cộng n. All-alpha summary có 1.920 bảng và 3.624 dòng theo nguồn, đủ 11 alpha cùng M1. C1 chạy lại các verifier metadata trong sandbox riêng và đối chiếu bản ghi kết quả, không chạy phép thống kê.
- C3-068, pin `2660ea5c0103021e97723e6d0155a6d072f7b6c3`: E0 reference full có 81 bảng, 27 covariance và 159 dòng theo nguồn. C1 kiểm độc lập source/result/input hashes. Gói này bổ sung PQ trên cùng bốn nguồn, không tăng số nguồn độc lập.
- Vocal reference có 84 hàng trên 28 cặp thuộc bốn nguồn; các control separator, silence và méo tổng hợp đã có kết quả. Chưa có nhãn người hợp lệ để xác nhận metric nhận ra giọng robot. Không dùng test60 để bổ sung nhãn.

Receipt C1: `outputs/v33/provenance/c3_e0_curve_merge_intake_v33.json` và `c3_e0_pq_info_review_v33.json`. C3-077 đã thay các request cũ và được tích hợp tại `a85f45b39522bed302c8c6465599e511b068c558`. Artifact mount-audit gzip khớp nguyên 2.677 bytes và SHA đã khai báo; manifest đã trỏ đúng archive. E0/PQ cùng paired E2 đã nằm trong bản tích hợp này. Receipt mới: `c3_paired_e2_consumer_merge_intake_v33.json`.

## Những gì số hiện tại cho phép nói

| Phép so trên DEV_FIT | n nguồn / cặp | Delta trung bình [CI95] | Ý nghĩa trong lượt này |
|---|---:|---|---|
| BLEND alpha 0,2 − S, Mel-SSIM | 4 / 28 | +0,03870 [+0,01703; +0,06428] | Fidelity đơn lẻ có thể vượt ngưỡng dự thảo ngay với blend; chưa có matched-PQ để kết luận frontier. |
| BLEND alpha 0,2 − S, Multi-Mel-SNR | 4 / 28 | +0,7131 dB [+0,5167; +0,9364] | Giữ yêu cầu so IAD với blend ở PQ khớp; không chọn alpha từ bảng này. |
| Cv_FLOAT − S, Audiobox PQ | 4 / 28 | −0,6793 [−0,9323; −0,3753] | Cv_FLOAT là D(E(X)); đây là contrast baseline, không phải hiệu quả hoặc variance đã đo của IAD. |

Hai hàng blend lấy từ result SHA `0fb737f4430b3fa8012cc01b62a22f204bdc6e02682181ea9b82bf89b712e4b4`; hàng PQ lấy từ SHA `31dfe57800ecc848472a4261efda0d692162e73e99cff534f94caf657ffda4d6`. CI là percentile theo nguồn, 10.000 draw, seed 20261120, pointwise và chỉ thăm dò. Không cộng variant, nhóm hoặc các báo cáo cùng cohort thành nguồn độc lập.

Paired SD của PQ trong contrast Cv_FLOAT − S là 0,309133. Trong scenario giả định true delta bằng 0 và biên NI −0,05, C3 báo n cho power 80% lần lượt 238, 366 và 493 tại alpha 0,05; 0,0125; 0,003125. Đây là sensitivity của phép kiểm một endpoint dưới giả định phân phối chuẩn, dùng SD proxy từ bốn nguồn. Không lấy n = 366 hoặc 493 làm yêu cầu mẫu IAD đã được xác lập; chưa có joint-GO, matched-PQ, type NI hay độ bất định đủ tin cậy của variance.

## Quyết định C1 trước outcome gate

1. Giữ `DRAFT_E0_REQUIRED`, gate count bằng 0 và các ngưỡng hiện có. Không chia 300 nguồn DEV_GATE thành bốn panel bằng nhau hoặc mở POWER_RESERVE từ các n proxy này.
2. Nhận paired summaries của E2 trên đúng nguồn/crop và giữ riêng clean oracle, IAD oracle, DFT0 oracle, X, Cv_FLOAT và S. E2 không thay cho E3 với latent dự đoán. Render completion hoặc loss TRAIN không là kết quả quality.
3. Hoàn tất các endpoint PQ/full/vocal đã được lên kế hoạch trong ngân sách, rồi báo covariance trên cùng nguồn và cùng variant. Baseline proxy, variance IAD thực và sai số repeat phải có nhãn riêng. Các nhóm/loại hiện chỉ có 0–1 nguồn giữ thiếu SD/CI, không điền 0.
4. Trước LOCKED vẫn cần biên NI theo loại có lý do khoa học; estimator và support rule cho matched-PQ/FAD; xử lý mọi draw không xác định; joint-GO sensitivity cho true effects ở biên và trên biên; cuối cùng mới chốt n và nguồn cho từng sự kiện mới.
5. Không đổi scorer, chọn w/alpha, thay cấu hình hoặc cấp thêm GPU từ nhận xét này. Các điểm CI đẹp trong mẫu bốn nguồn chưa là WIN. G1 chỉ được mở sau E0 đủ căn cứ và các FREEZE tương ứng.

Tham chiếu quy tắc: [E0_INTAKE](E0_INTAKE.md), [STATS_PLAN](STATS_PLAN.md), [G1_RULE](G1_RULE.md). Nội dung này lấp E0/T0 và điều kiện suy luận H-B trong CLAIMS_MAP; chưa điền ô kết quả khẳng định của paper.

## Bổ sung clean CLAP, chưa có FAD

C1 đã kiểm bytes gốc và source/C/S bindings của clean CLAP C3 `02b035a9cdb0ab8efd591b2548b571426b2616d2`, được tích hợp qua C2-092 tại `19b0beab246285b50f591f96351efd44bbfbaec6`. Bốn clean embedding và bốn S repeat có 512 chiều, tám CPU model calls trên Kaggle; không thêm nguồn độc lập. Anchor không bit-exact: maximum absolute drift do Kaggle báo nằm từ 9,070083e−8 đến 1,462860e−7. C1 chỉ kiểm schema/binding và giữ nguyên vector, không tính sai lệch hoặc FAD trên Mac.

Đây là đầu vào để C3 kiểm whole-functional FAD và sensitivity theo kế hoạch hiện có. Đơn vị embedding không phải đơn vị biên NI của FAD; không suy FAD đạt parity/NI từ drift nhỏ, không hạ ngưỡng hoặc chạy lại model. G1 vẫn DRAFT_E0_REQUIRED/gate0. Receipt `outputs/v33/provenance/c2_clean_clap_e3_checker_merge_intake_v33.json`.
