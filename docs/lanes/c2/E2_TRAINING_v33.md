# E2b: kết quả huấn luyện oracle vòng 1

E2b đã hoàn thành đủ 400 bước trên 64 nguồn TRAIN với hai T4 thực cấp. Kết quả này xác minh huấn luyện và checkpoint; chưa có chất lượng DEV_FIT hoặc bằng chứng cải thiện khả năng khôi phục.

Kernel hngnguynqucc/sc203-c2-iad-e2b-r1, private v1, được collect lúc 2026-11-20T12:12:01.143588+00:00. Code khoa học c2e18eb14ba516ceff9942aa42082f7cf0e971a7; recipe đối xứng SHA 4c3f190f135c640ccda7d401cf4eb0be0b0c132b9cecb0f3946007dc515ae23c đã C4-056 ACK trước outcome. Khởi tạo mới, không dùng checkpoint smoke; FP32, TF32 matmul/cuDNN True/True, AdamW LR 1e-4, crop96/halo16, accumulation4, seed20333.

Verifier kiểm toàn bộ hash collected artifacts, 400 bước liên tiếp, mọi loss/gradient hữu hạn, membership 64 nguồn và 8 tọa độ probe giữ nguyên trước/sau. Mean fixed TRAIN probe từ 1.5716936886310577 xuống 1.257342368364334 (n = 8 nguồn; đây là diagnostic cố định, không CI cho hiệu quả tổng quát hóa). TRAIN elapsed 2750.7989685879998 giây; toàn worker 2837.403099111 giây. Không suy hoàn GPU-giờ từ hai thời gian này: session full giữ 2 GPU-giờ, E2b tổng charged/reserved 10/10 gồm cả smoke thất bại.

Result SHA ddcee8a55305a167da9d255afe08e9587c76fbe844f3d9be1e39eeff873ea60a. Checkpoint SHA eb6b71ecd60803a4ac2e58a0300d751d5d0dd1794a8674050f23d468d02de120 giữ trên Kaggle; đã nạp checkpoint full và render đủ140 waveform DEV_FIT trên Kaggle. Proof: outputs/lanes/c2/iad_e2b_verified_v33.json, result và history ở outputs/lanes/c2/jobs/c2-iad-e2b-r1/collected/iad-train/.

E2 render đã single-save private v1 từ daf8787474e2e5c669558e56eba2bad484a07b4d, đã COMPLETE/VERIFIED tại hngnguynqucc/sc203-c2-iad-render-e2-p001-r1. Gói giữ đúng 28 DEV_FIT pairs / 4 nguồn ở w = 0, 0.25, 0.5, 0.75, 1. Giữ common support 1.320.960 và waveform gốc 1.323.000 mẫu. C3 kiểm waveform và chấm độc lập API v1.1; E2a do C4 sở hữu, không suy so sánh từ TRAIN probe. E3 thực tế vẫn là experiment riêng và đang chạy.

C2 đã kiểm độc lập bản E2a của C4 tại immutable 6f8fc0541f67af54d4efaf95626ba376865e97f9. Hash của source, wrapper tại submission và 10 artifacts khớp; cả hai arm hoàn tất 400 bước/64 nguồn. Toàn bộ 1.600 lượt lấy mẫu trong 400 bước có cùng source, variant, crop và thứ tự. Tám probe cố định có cùng tọa độ và cùng giá trị ban đầu. Recipe thực tế chỉ khác no_x và architecture tương ứng. Proof outputs/lanes/c2/paired_e2_verified_v33.json có đầy đủ bindings để kiểm lại. Đây là kiểm metadata trên Mac; không tính audio, tensor hoặc thống kê cục bộ.

Đối chứng DFT0 cập nhật 78.122.626 tham số của decoder đầy đủ; IAD cập nhật 229.856 tham số adapter và đóng băng decoder. Vì bất đối xứng này, E2a/E2b là so sánh hai chiến lược thích nghi cùng dữ liệu, bước và hyperparameters; hiệu số của chúng chưa cô lập nhân quả riêng việc thêm X ở cùng capacity. Cần báo rõ trong Method và bảng chi phí. Không chọn w hoặc kết luận hiệu quả từ probe TRAIN. Các bảng DEV_FIT và khoảng tin cậy chất lượng vẫn chưa có.
