# DFT0 E3: đã bắt đầu phiên đối chứng thực tế

Kaggle đã nhận duy nhất một lần vyonle/sc203-c4-v33-dft0-e3-r1, private version 1, từ commit 80025a7883e7544b8ab1a605deb4e19c899137ef. Trạng thái đọc lại là RUNNING; chưa có kết quả training, quan sát CUDA thật hoặc điểm chất lượng.

Recipe a571502d37c369ab3cdbb1e808a60e6a5e4aa01ba55b241fe802087c0a2080cc giữ fresh 2.000 bước, 147 nguồn POOL_TRAIN, native z_hat, no-X, lr1e-4, accumulation4, FP32 và TF32 true/true. Server14400/trainer14220 giây; phiên đầu reserve8 GPU-giờ trong cap20. E2a giữ6/10 và không hoàn reservation theo walltime.

C1-062/lease v4 chuyển vyonle sang C4. C4 đã kiểm private K0/TRAIN source/version và parent result bằng recipient; manifest COMPLETE147 vẫn chọn từ parent PARTIAL147/200. Full owned inventory ngay trước save:40 kernels/2 trang,0 GPU/0 CPU active, gồm QUEUED; quota6.199029722222223 giờ lúc13:34:12.921695Z. Exact ref authenticated-absent trước save.

Thin transport giữ nguyên C2 science dae668e5c6314fb41081e9305cefb302917c974b; controls30/30 và consumer147 đã verify trước package. Chỉ resume checkpoint DFT0 của chính run, cùng optimizer/RNG/sampler/recipe; không warm-start smoke/E2 hoặc thay steps sau outcome. Checkpoint/audio/tensor giữ Kaggle.

Receipt: outputs/lanes/c4/provenance/e3_submission_v33.json. Manifest/job source ở outputs/lanes/c4/jobs/c4-v33-dft0-e3-r1/. Dispatcher collect-only theo dõi cùng ref; không save lại.
