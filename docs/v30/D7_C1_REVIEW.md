# D7-C1 — đóng correction1/1, resource chưa được xác minh

Nhập SHA256 `bf8fdf91c5d7dd13fce330f84fb185f7501c21858c991344e4d38d9e36f8431f`; giữ mẫu1/6/8. [Bản A](imports/D7_MSR_PRIOR_WORK_CORRECTED.md). Kiểm19/11/2026.

1. [MSR v1 abstract/§2.1](https://arxiv.org/html/2505.21827v1): nhận nhiệm vụ khôi phục nguồn gốc trước xử lý từ mixture có degradation; khác pseudo-reference localisation không có stem thật. Không nhận mọi câu trong cột quote của A là verbatim.
2. [CUPAudioGroup v1 §2.1–2.2/§3](https://arxiv.org/html/2603.16926v1): nhận BS-RoFormer+MDX23C rồi BSRNN; tác giả báo hạng2. Bypass áp dụng **Percussion**, vì distribution shift/data scarcity và MMSNR gần0; loại diễn giải A thành drum transient sharpness/SNR. Không dùng chọn bypass trên test60.
3. Claim8: UNKNOWN về việc hệ dự thi dùng SonicMaster là phạm vi hợp lệ, không phủ định phổ quát. Nhưng GitHub API exact `repos/yongyizang/music-source-restoration/commits/c81f3d4` trả422 “No commit found” lúc kiểm; không nhận code+weights MIT từ pin này. Licence và quyền dùng checkpoint phải xác minh từng resource riêng trước reuse.

Đây là prior art cho Method B sau verdict test60, chưa baseline đã tái lập hoặc quyền tái sử dụng. Correction1/1 hết; loại phần thiếu bằng chứng, khôngC2.
