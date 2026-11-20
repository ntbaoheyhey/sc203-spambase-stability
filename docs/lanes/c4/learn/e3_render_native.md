# Renderer E3 phải dùng latent Sonic native

DFT0 E3 cần render z_hat của SonicMaster bằng checkpoint no-X E3 đã hoàn tất; renderer oracle E2 không đại diện cho baseline thực tế này.

Nguồn đã đọc: (1) C2 src/lanes/c2/iad/render.py tại dae668e5c6314fb41081e9305cefb302917c974b: nhánh sonic bắt buộc manifest/contract/data root, DFT0_SONIC chỉ w=1 và X=None; (2) scripts/lanes/c2/iad_render_worker.py và bind_latent_release.py tại 70db88189750e2a37fd36254fb9500af7bdda757: dùng manifest TRAIN147 nhúng, giữ parent data root và native record hashes; (3) docs/lanes/c2/E3_HANDOFF.md tại cùng pin: DEV_FIT4 đã phát hành trước outcome, không đổi membership hoặc ngân sách; (4) C3 latent-fit4-r1 tại 67fdfef62d7f4e5a3962e794bcfedcdb2e0527d7 và consumer28 đã được C4 intake: cùng contract NCT, source-disjoint TRAIN147, C/X file và PCM giống stage4.

Áp dụng: dùng đúng 28 cặp/bốn nguồn ban đầu để khớp C2 round1, giữ cohort196 mới cho baseline mở rộng riêng. Không thay bằng clean-latent, không flatten native chunks hoặc đưa X/z_x vào mô hình DFT0. Full1323000/support1320960, starts[0,880640], valid[1320960,442360], FLOAT output. Byte-hash checkpoint và complete2000/147 là điều kiện thực, không suy từ RUNNING hay thời gian. C3 giữ scoring và source CI. Readiness metadata không là quyền save hoặc bằng chứng GPU/render.
