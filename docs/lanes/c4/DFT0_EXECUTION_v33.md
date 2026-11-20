# C4 nhận E2a/DFT0 trong ngân sách chung

C4 nhận E2a không X để C2 chỉ chạy E2b có X; C4-029 đã ACK C2-035 và báo C1 trước train. Tổng phân bổ C4 là30 GPU-giờ trong cap100 của C2: E2a10, E3 DFT0 vòng1 20. Smoke và failure nằm trong arm tương ứng. Chưa có run train/checkpoint C4; full E2 steps cần C2 pin đối xứng sau throughput smoke, trước DEV_FIT.

Smoke dự kiến dùng200 optimizer steps/8 nguồn POOL_TRAIN, lr1e-4, AdamW weight_decay0, seed20333, FP32, batch1/accumulation4, frames96/halo16, fixed probes8. --no-x mở full decoder; báo khác số tham số với IAD. Chỉ thay --no-x và output trong argv C2. Allowlist C4 đã đọc draft và nhận --split-lock-sha256/--probe-sources; vẫn cần C2 delivery/code pin và nguyên argv trước đóng gói khoa học. Không tự dùng draft như pin đã xác nhận.

Stage8 C3: vanthinhh/sc203-c3-v33-stage8-r1 v1, result SHA4438040c67648879d070c368beb965a90dd7a906b9858d2ce01fc72652f0f909. C3-029 xác nhận viewer khanhvyk; consumer vẫn phải kiểm16 audio file hashes trên Kaggle. Đây là POOL_TRAIN transport/oracle smoke, không là DEV_FIT. Mac chỉ đọc/copy metadata. Không dùng số smoke để lựa riêng ngân sách DFT0.

Trước submit cần mechanics/code pin C2, nguyên argv và hashes, cùng split lock/C3 receipt, runtime/weights pin, kiểm leasev3/live sessions cả QUEUED/quota/exact ref. C4 giữ namespace private sc203-c4-… và không submit trên account C2.

Admission train phải có nhánh v33 riêng, không mở lại Method B hoặc DEV_GATE. Server timeout phải bị chặn bởi thời gian session, quota thật và ngân sách arm còn lại; không áp ngoại lệ FOCUS12h cho v33train. Tính toàn thời gian session × sốGPU được cấp, kể cả GPU thứ hai không dùng; khi chưa có số chính xác giữ nguyên reservation timeout×allocatedGPUs. Không dùng account quota delta có job khác để quy riêng GPU-giờ. Resume checkpoint/optimizer/RNG/sampler/probe cùng recipe, giữ mọi attempt. Không tự mở rộng30 GPU-giờ hoặc chuyển ngân sách giữa arm.

Tiến độ: controls C4r3 đạt23/23, không chứng nhận mechanics IAD. C2 mechanicsr1 lỗi cài diffusers từ mạng trên kernel offline; cần repair từ wheel cache đã pin, không phải lỗi numerical. C4 đã đọc log gốc nhưng không sửa source C2 hoặc chạy trùng mechanics.

Admission đã triển khai trong src/lanes/c4/baselines/v33_training.py và job_c4.py: phase v33-pool-train, hai bucket10/20, khóa flock chung mọi account và ghi reservation trước API save. Failures/unknown acceptance giữ nguyên toàn charge; không refund theo worker wall hoặc quota delta. Nhánh này đi trước FOCUS, đòi đủ quota cho nguyên session đã pin, gồm setup/finalization; không tự rút thời gian IAD. Controls training-budget-r1 privatev1 đã VERIFIED9/9, gồm concurrent reservation và failure charging; không chứng nhận C2 mechanics. Worker/package train và delivery code C2 còn thiếu; chưa có training admission thực.
