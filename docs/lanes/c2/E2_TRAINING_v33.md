# E2b: kết quả huấn luyện oracle vòng 1

E2b đã hoàn thành đủ 400 bước trên 64 nguồn TRAIN với hai T4 thực cấp. Kết quả này xác minh huấn luyện và checkpoint; chưa có chất lượng DEV_FIT hoặc bằng chứng cải thiện khả năng khôi phục.

Kernel hngnguynqucc/sc203-c2-iad-e2b-r1, private v1, được collect lúc 2026-11-20T12:12:01.143588+00:00. Code khoa học c2e18eb14ba516ceff9942aa42082f7cf0e971a7; recipe đối xứng SHA 4c3f190f135c640ccda7d401cf4eb0be0b0c132b9cecb0f3946007dc515ae23c đã C4-056 ACK trước outcome. Khởi tạo mới, không dùng checkpoint smoke; FP32, TF32 matmul/cuDNN True/True, AdamW LR 1e-4, crop96/halo16, accumulation4, seed20333.

Verifier kiểm toàn bộ hash collected artifacts, 400 bước liên tiếp, mọi loss/gradient hữu hạn, membership 64 nguồn và 8 tọa độ probe giữ nguyên trước/sau. Mean fixed TRAIN probe từ 1.5716936886310577 xuống 1.257342368364334 (n = 8 nguồn; đây là diagnostic cố định, không CI cho hiệu quả tổng quát hóa). TRAIN elapsed 2750.7989685879998 giây; toàn worker 2837.403099111 giây. Không suy hoàn GPU-giờ từ hai thời gian này: session full giữ 2 GPU-giờ, E2b tổng charged/reserved 10/10 gồm cả smoke thất bại.

Result SHA ddcee8a55305a167da9d255afe08e9587c76fbe844f3d9be1e39eeff873ea60a. Checkpoint SHA eb6b71ecd60803a4ac2e58a0300d751d5d0dd1794a8674050f23d468d02de120 giữ trên Kaggle; chưa nạp checkpoint full hoặc render audio thật. Proof: outputs/lanes/c2/iad_e2b_verified_v33.json, result và history ở outputs/lanes/c2/jobs/c2-iad-e2b-r1/collected/iad-train/.

Bước tiếp theo: commit/push bằng chứng, đóng gói render đúng 28 DEV_FIT pairs / 4 nguồn ở w = 0, 0.25, 0.5, 0.75, 1. Giữ common support 1.320.960 và waveform gốc 1.323.000 mẫu. C3 kiểm waveform và chấm độc lập API v1.1; E2a do C4 sở hữu, không suy so sánh từ TRAIN probe. E3 thực tế vẫn là experiment riêng và đang chạy.
