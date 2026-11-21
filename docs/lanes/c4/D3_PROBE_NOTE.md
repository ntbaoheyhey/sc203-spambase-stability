# Ghi chép suy luận D3 trên hai nguồn pilot

C3 đã chấm xong 14 cặp của hai nguồn dưới đây. Cả hai phương án nhận KILL trong pilot. Panel quyết định của v35 gồm 15 nguồn vocal khác. Các số đo pilot, tình trạng chấm panel quyết định và kết luận của C4 được cập nhật ở [D3_VERDICT_v34.md](D3_VERDICT_v34.md).

## Ghi chép v33 trước khi C3 giao điểm vocal và PQ

D3 đã tạo đủ hai biến thể SEP_SM và SEP_SM_V trên 14 cặp của hai nguồn vocal 1492585 và 1683638. C4 đã tiếp nhận 42 hàng fast score tại `D3_FAST_RESULTS_v33.md`; điểm vocal/PQ và CI95 vẫn thiếu, nên chưa có kết luận GO/KILL cho panel vocal DEV_FIT. Review metadata mới tại `D3_SCORING_CONTINUATION_v33.md` xác nhận hai request runtime C3 giữ nguyên items/renderer, nhưng gói full PREPARED chưa chứa vocal component; cần kế hoạch chấm mix/vocal có thời gian và ngân sách rõ ràng.

Kernel hoangan269/sc203-c4-v33-d3-p001-r2 COMPLETE/private v1; result SHA c7566be7b9316a1af2b7d29be781d8960b6f3e2b4457ac895340d56672613c14. C4 đã đối chiếu source/result và mọi input/output binding với request. Worker 633.5916644419999 giây; chỉ dùng GPU0, không suy attributable GPU-giờ từ quota account vì full E2 chạy đồng thời. R1 khanhvyk không submit do inventory404; failure/absence được giữ.

| Kiểm tra | Phạm vi đã xác minh |
|---|---|
| Coverage | 7 cặp, 1 nguồn vocal, 14 outputs; S đối chứng có trong fast/full request |
| HTDemucs generator | Weight SHA8726e21a993978c7ba086d3872e7608d7d5bfca646ca4aca459ffda844faa8b4; shifts1, seed0, overlap.25, segment mặc định; runtime FP32/TF32false,true |
| SM5 | 14 lần gọi giữ nguyên AST tác giả, FP32/no autocast/TF32true,true, S/stem output PCM16; không prompt search |
| Geometry | X/S full1323000, run hai stem trước cộng rồi crop1320960; FLOAT export; không rescale vì peak vượt1 |
| Số liệu | 0 metric calls, 0 clean reads ở renderer; CI95 chưa có |

C3 chấm bằng extractor đã pin riêng: shifts0, seed20261118, segment7.8, TF32false,false. Không trộn recipe sinh arm với recipe chấm. Requests outputs/lanes/c4/requests/v33_d3_p001_fast.json và v33_d3_p001_full.json đã qua metadata validator APIv1.1. Canonical locks cho hai shard đã được C1-061 tạo và C4 kiểm trực tiếp; C4-087 đã báo C3. Quyền đọc của scorer và kết quả chấm vẫn cần receipt riêng từ C3.

Luật trước run giữ nguyên: mỗi biến thể GO chỉ khi paired source-bootstrap10000/seed20261120 cho vocal MMSNR có CI95 lower>0 và mean mix deltaPQ≥−0.05; báo cả CI95 PQ. Không đạt thì KILL biến thể. Hai nguồn đã render là panel thăm dò nhỏ; chỉ áp luật sau khi C3 giao đủ vocal/PQ và CI cặp trên cả hai nguồn, không suy verdict từ waveform. Hạn tối đa một tuần, không đổi metric/cấu hình theo outcome. Bằng chứng: outputs/lanes/c4/provenance/d3_p001_verified_v33.json và result remote metadata đã thu.

Shard p002-r1 trên hoangan269 COMPLETE/private v1 và VERIFIED 14 outputs/7 cặp/source1683638; result SHA5dbe6cc59f38aaf255f195148d421d9f76ce3ced34011b40ccea67416d4b0c66, wall680.82110315s. Cả14 SM5 invocation giữ nguyên AST/FP32/TF32true,true, đầy đủ geometry/input/PCM/output binding. Hai requests fast/full tại outputs/lanes/c4/requests/v33_d3_p002_{fast,full}.json đã qua C3 metadata validator. Tổng hai shard có28outputs/14cặp/2nguồn; chưa điểm vocal/PQ và không suy CI hoặc verdict từ waveform.
