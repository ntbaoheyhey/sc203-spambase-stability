# Code chung cho smoke IAD và DFT0

Đã kiểm mechanics trên Kaggle CPU tại commit c2e18eb14ba516ceff9942aa42082f7cf0e971a7: 7/7 test và pinned VAE đều pass; đây chưa là smoke TRAIN hoặc chất lượng DEV_FIT. Proof: outputs/lanes/c2/iad_mechanics_verified_v33.json.

Recipe/argv chính thức ở outputs/lanes/c2/shared_smoke_recipe_v33.json. C4 lấy đúng source bytes từ code_commit này, giữ toàn bộ argv, chỉ thêm --no-x và đổi output directory. Các biến C3_ROOT, VAE_DIR, OUTPUT là vị trí mount riêng mỗi account. Không thay LR, steps, crop/halo, seed/order, loss, precision, accumulation hay fixed probes. Cờ TF32 True/True theo C1; FP32 không autocast. No-X mở toàn decoder, encoder đóng băng, không mở file X. Báo số tham số khác IAD.

Mỗi smoke: 200 optimizer steps, batch1/accum4, tám nguồn TRAIN C3, checkpoint50, server7200giây, trainer7020giây, cap arm10 GPU-giờ. Dual T4 dự trữ4 GPU-giờ cho cả setup/failure; không coi thời gian training là toàn allocation. Checkpoint có fixed-probe baseline và state để resume đúng. C4 giữ failure ở LR chung; đổi cấu hình phải đối xứng prospectively trước run tiếp. Không gọi 200 steps là full E2 budget.

C4 sở hữu E2a/DFT0; C2 sở hữu E2b. Allocation C4 trong cap100 là E2a10 + E3DFT0 vòng1 20, đã ACK C4-029. Chưa có quyền DEV_GATE hoặc positive result. Full E2 recipe/step budget sẽ khóa sau throughput smoke, trước outcome DEV_FIT.
