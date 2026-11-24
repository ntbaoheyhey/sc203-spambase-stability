# K7 — prior art audio được mở lại trước kết quả

Đã đọc [A²SB v2](https://arxiv.org/html/2501.11311v2), §3.6: MultiDiffusion dùng các cửa sổ chồng lấn theo thời gian, lấy trung bình output mỗi step. §4.7 là benchmark bộ nhớ; không tự chuyển thành bảo đảm chất lượng của SC203.

Đã kiểm code tại commit `02ddff01c4dbbe20839e13e09da1988db7dd4be9`: [diffusion.py:27–64](https://github.com/NVIDIA/diffusion-audio-restoration/blob/02ddff01c4dbbe20839e13e09da1988db7dd4be9/diffusion.py#L27) cộng vector fields rồi chia counts; [A2SB_lightning_module.py:122–144](https://github.com/NVIDIA/diffusion-audio-restoration/blob/02ddff01c4dbbe20839e13e09da1988db7dd4be9/A2SB_lightning_module.py#L122) gọi phép gộp trong mỗi vòng sampling trước posterior update. Không phải chỉ crossfade waveform sau cùng.

Suy ra cho SC203: K7b kiểm một adaptation có matched controls trên latent SonicMaster. Khác representation, weighting và Euler update không đủ để nhận novelty tổng quát của consensus cho audio. Giữ câu hỏi thực nghiệm và gate đã khóa; chưa chạy A²SB hoặc kiểm gain của K7. Cần cơ chế, scale evidence và generality cho paper.

Receipt: `outputs/v28/provenance/a2sb_prior_art.json`. AGR22 không cung cấp nguồn đủ dùng; facts trên do Codex tự mở paper/code, không lấy SELF_CHECK làm bằng chứng.
