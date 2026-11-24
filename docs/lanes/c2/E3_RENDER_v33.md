# E3 IAD: render cùng cohort DEV_FIT

Gói render E3 đã được Kaggle nhận đúng một lần, private version 1; chưa có kết quả render đã kiểm chứng. Đây là bước tạo đầu ra từ checkpoint đủ 2.000 bước để C3 chấm độc lập.

- Kernel: `hngnguynqucc/sc203-c2-iad-render-e3-p001-r1`, ID146220729; save15:06:59Z, response15:07:02Z.
- Submission pin: `6ee1150e5d0c67b69a8acf181b7029730c546989`; source SHA `7dde19a33acee28c9bb409a08f510fcaf0a384f92b856892003f14bdbab30b11`.
- Cùng28 cặp DEV_FIT/4 nguồn đã dùng cho E2; w0/0,25/0,5/0,75/1; dự kiến140 waveform FLOAT. Latent thực tế SonicMaster, native support1323000 và scoring support[0,1320960); không fit lag/gain.
- Checkpoint training được xác minh tại cbfc8625cf, SHA `6794d3ffc3a7765340c016d1f430ad41f3dbba1ca36f8f125d6003c90b439563`.
- Fresh lease v4, exact-ref absence, fully paginated owned inventory50 kernels/2 pages gồm QUEUED,0 active CPU/GPU, quota3,539103611 giờ đã có trước save. Server timeout1800 giây, reserve1 GPU-giờ cho hai T4; actual GPU chỉ được xác nhận bằng artifact của worker khi collect.

Admission thêm1 vào sổ ngân sách:54/100 GPU-giờ toàn P1; render_eval6/10, còn4 cho phần E3 full. Không suy refund từ worker time và không cộng lại khoản E2 full mirror C3. Gói hiện tại không cấp quyền save thêm.

Bằng chứng: `outputs/lanes/c2/e3_render_submission_readback_v33.json` và manifest tại `outputs/lanes/c2/jobs/c2-iad-render-e3-p001-r1/`. Kế tiếp collect metadata, đối chiếu actual hardware/140 bindings, giữ request gốc rồi chuẩn hóa field C3 API. Chưa có metric, CI, chọn w hoặc claim Pareto/G1.
