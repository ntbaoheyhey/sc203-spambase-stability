# Đối chiếu bài gốc trước R2

Nguồn đã mở: bản ICML 2026/PMLR 306, Melechovsky, Mehrish và Herremans, *SonicMaster: Towards Controllable All-in-One Music Restoration and Mastering*. PDF `outputs/v8_20261107T051659Z/sources/sonicmaster-published.pdf`, SHA256 `71967498502bff702d3e0d9503282627c7c881be1344d8c127ae472e6b745df2`; URL và thời điểm trong receipt bên cạnh. Đã xem trực tiếp toàn trang 7 và 8, đối chiếu text trang 5–6, 17–23. Code upstream khóa `ab32b2d456e461b6bbc188d666caf2eabefa2f31`. Dataset khóa `04cc0dd51ff748b41373308d9ee152796c840233`.

| Bảng / trang | Protocol và số bài | Protocol ta / DEVIATION | Trạng thái trước kết quả |
| --- | --- | --- | --- |
| 1 / 7, snippet | 10 EQ; mean absolute error, riêng mic/xband là cosine spectral profile; test 7000 biến thể/1000 nguồn, 44.1 kHz, đoạn 30 giây | Mẫu 474 nguồn/474 clip bao phủ 19 thuộc tính; một biến thể/nguồn; prefix 1320960 mẫu. So SonicMaster và copy-input; không chạy lại Text2FX/Mel2Mel | Chờ R2; tái lập một phần |
| 2 / 7, snippet | 4 reverb (MSD), comp (RMS std), punch (onset), clip (spectral flatness ×1000), volume (RMS), stereo (side/mid RMS) | Như trên; áp đúng công thức upstream, không đổi đơn vị | Chờ R2 |
| 3 / 8, snippet | FAD-CLAP, KL ×1000, mel-SSIM, Audiobox PQ; nhóm single, double+triple, all. Input all: 0.106, 5.131, 0.777, 7.026. SonicMaster: 0.073, 0.888, 0.609, 7.705; GT PQ 7.886 | Báo riêng FAD theo upstream HTSAT-tiny/default 630k-audioset và FAD v5 HTSAT-base/ba crop; không tráo tên. Mẫu nhỏ ảnh hưởng FAD. PQ checkpoint đã pin, upstream không pin phiên bản | Chờ R2; xác minh 0.777 > 0.609 là thật |
| 1–3 / 7–8, full song | Toàn bài hát, chunk 30 s, overlap 10 s, conditioning từ đoạn trước. T3 all input: 0.142, 4.308, 0.758, 6.965; SonicMaster: 0.101, 1.002, 0.374, 7.552 | Dataset phát hành đã kiểm chỉ chứa đoạn 30 s; không dựng full song từ snippet | Chưa tái lập; blocker dữ liệu |
| 4 / 8 | Piano lịch sử, CE/CU/PC/PQ; Original 6.94±0.48 / 7.29±0.43 / 3.45±0.36 / 6.70±0.50; SonicMaster 6.87±0.55 / 7.25±0.50 / 3.86±0.39 / 6.93±0.52; BABE-2 PQ 7.05±0.27 | Ngoài test official SonicMaster; danh sách file và ý nghĩa ± chưa xác minh; không coi là CI tự động | Chưa tái lập; cần asset và protocol |
| 8 / 21 | EQ, cùng 10 thuộc tính bảng 1; các solver, kích thước và điều kiện; baseline lặp số bảng 1 | R2 chỉ default; B2 cũ là validation subset, không phải tái lập bảng 8 | Không chạy thêm sweep |
| 9 / 22 | Cùng 9 thuộc tính bảng 2; baseline lặp số bảng 2 | Như bảng 8 | Không chạy thêm sweep |
| 10 / 23 | FAD/KL/SSIM/PQ, single/multi/all theo ablation; baseline lặp bảng 3 | Như bảng 8; thiếu checkpoint các kiến trúc khác | Chưa tái lập các ablation |
| 5 / 13; 6 / 15; 7 / 16; 11 / 29 | Bảng taxonomy genre, hàm suy giảm, xác suất lấy mẫu, prompt; không phải bảng kết quả định lượng mô hình | Dùng metadata thật cho stratification; giữ prompt original | Đã phân loại |

Bảng 1 snippet, theo thứ tự clarity/boom/airy/bright/dark/mud/warm/vocal/mic/xband: input = 0.0238/0.3601/0.0049/0.0143/0.0893/0.4560/0.4345/0.2525/0.2393/0.1782; SonicMaster = 0.0114/0.0834/0.0019/0.0059/0.0058/0.0388/0.0617/0.0576/0.0088/0.0358.

Bảng 2 snippet, theo thứ tự small/big/mix/real/comp/punch/clip×1000/volume/stereo: input = 0.4457/0.4243/0.5045/0.4639/0.0496/0.1200/5.122/0.1813/0.4183; SonicMaster = 0.3663/0.3726/0.3935/0.3109/0.0193/0.0871/1.506/0.0468/0.1058.

Bảng 3 single: input 0.061/3.859/0.838/7.321, SonicMaster 0.069/0.696/0.624/7.743; multi: input 0.184/6.827/0.696/6.632, SonicMaster 0.082/1.145/0.589/7.654. FAD single của SonicMaster xấu hơn input; không được giả định mọi metric đều tăng.

## Sai khác cần giữ trong mọi diễn giải

1. Cohort phân tầng nhỏ, một biến thể mỗi nguồn; không đại diện nguyên tỷ lệ 4 single+2 double+1 triple/nguồn. Báo n và CI theo nguồn, không dùng số này chọn config.
2. Adapter frozen dùng transformer FP16, T5/VAE FP32, không TF32; prefix chung 1320960/1323000 (~29.954 s), output float32 clamp [-1,1]. Upstream ghi FLAC mặc định (PCM16) và có inference batch nghiên cứu đang hard-code 100 bước/no-text; cấu hình mặc định của bài (A.9) và CLI là Euler 10/guidance 1/prompt thật, không lấy hard-code ablation làm default.
3. Metric FAD upstream gọi `CLAP_Module(enable_fusion=False)` rồi `load_ckpt()`: với laion-clap 1.1.7 là HTSAT-tiny, `630k-audioset-best.pt`, một random crop 10 giây và quantize int16. Paper không khóa version hoặc crop RNG. Ta pin checkpoint cùng repo revision đã dùng ở v5, pin seed theo clip trước tính. FAD v5 tiếp tục báo riêng.
4. PQ upstream khởi tạo default nhưng không ghi revision/version. Ta dùng checkpoint Audiobox đã pin và FP32; không tự khẳng định byte tương đương môi trường bài.
5. Các baseline khác, human study và RemFX Figure 2 (Dynamics 47.11 dB, Reverb 45.76 dB) không được chạy lại trong R2; chúng cần dữ liệu/protocol khác. SI-SDR trên SonicMasterDataset không so trực tiếp với RemFX.
6. Bài không báo CI cho bảng 1–3. Dung sai là tiêu chí tái lập do ta khóa trước, không phải sai số đã công bố của tác giả.
