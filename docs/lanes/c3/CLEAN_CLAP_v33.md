# Clean CLAP cùng nguồn cho DEV_FIT

Đã trích xuất bốn embedding clean bằng recipe C1 và lặp lại bốn anchor S trên Kaggle CPU; embedding anchor không khớp bit tuyệt đối, nên giữ và báo toàn bộ sai lệch thay vì gọi là exact parity.

Kết quả `vanthinhh/sc203-c3-v33-clean-clap-r1`, private version 1; result SHA256 `9c3e024fccb3f44c5c8195c7b343de4e768a8ad5c05700518c84e48e2f1a2712`. Receipt `outputs/lanes/c3/provenance/c3-v33-clean-clap-r1_verified.json`; số nguồn n = 4, kích thước embedding = 512, tám model calls trên CPU và không gọi PQ/GPU.

| Nguồn | Anchor S | Sai lệch tuyệt đối lớn nhất do Kaggle tính |
|---|---|---:|
| 1184762 | 1184762_deg1 | 9.07008311109e-08 |
| 1290444 | 1290444_deg1 | 1.08902613973e-07 |
| 1492585 | 1492585_deg1 | 1.46286044334e-07 |
| 1683638 | 1683638_deg1 | 1.21211694681e-07 |

C và S được đối chiếu file hash, decoded PCM hash, support [0,1320960), sample rate 44100, scorer binding và recipe với full-reference đã kiểm. Numerical sources không đổi. Bốn nguồn là cohort E2 ban đầu, không phải cohort DEV_FIT196/28 nguồn mới.

Đây là embedding C1 CLAP, khác recipe MSR FAD-CLAP. Chưa tính FAD, CI hoặc sensitivity của FAD với sai lệch anchor. Không suy chênh lệch embedding thành ngưỡng khoa học; bước FAD sẽ báo ảnh hưởng toàn functional trên Kaggle. Với n = 4, phải giữ cảnh báo bias mẫu hữu hạn và không có gate/Pareto/selection claim.

Collection ban đầu đã lấy toàn bộ result nhưng chưa lấy JSONL riêng. Verifier dựng lại đúng serialization của các row trong result và khớp rows_sha256 từ producer; không tạo file giả hoặc tính lại embedding trên Mac. Allowlist đã bổ sung JSONL cho lần collect kế tiếp, hiện API429 nên chưa có file riêng.
