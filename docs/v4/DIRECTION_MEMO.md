# Quyết định đề xuất v4 — H2, chờ nhóm chọn

**[ASSUMED] Khuyến nghị H2: robust vocal separation dưới degradation có kiểm soát, với adaptation ít tham số và ràng buộc bảo toàn clean performance.** Không tiếp tục hướng paper chỉ đổi thứ tự pre/post. Memo này dưới 3 trang; điểm là judgement có dẫn chứng, không phải xác suất accept.

Hai câu đóng góp dự kiến: (1) Xây protocol corruption cho MUSDB18-HQ với song-level split, held-out degradation compositions, source receipts và phân tích failure/cost có thể recall. (2) Kiểm tra liệu conditioning từ mixture features kết hợp LoRA và clean-preservation loss cải thiện robust vocals hơn unconditional/augmentation-only adaptation, đồng thời giải thích ảnh hưởng hyperparameters và độ ổn định giữa conditions. Đây là **giả thuyết đóng góp**, chưa phải kết quả hoặc tuyên bố “đầu tiên”.

## Baseline, gap và metric

[VERIFIED source] Baseline cụ thể: **Sony BS-RoFormer large 72.2M**, release `v1.0.0`, `bsroformer_large.zip`, bên trong dùng `backbone_model.pth` và config đi kèm theo evaluation guide. Archive metadata: 270,751,876 bytes, SHA256 `d6821c99f72e341aa23b3ddd49faec6942025793e763f586abec2725fb2eab55`; chưa tải weights. Repository revision đã mở: `e172761a0798bef8a549d440a276218529b53edb`. [REPORTED] [README](https://github.com/SonyResearch/mimo-audio-separation/blob/main/README.md) cho **11.40 dB vocals / 18.48 accompaniment**, MUSDB18-HQ test, `museval` median-of-medians, MUSDB-only training; MIMO cùng nguồn cho vocals 11.62. Không dùng 11.99 của paper BS-RoFormer extra-data để đại diện checkpoint này.

[ASSUMED] Số kỳ vọng của nhóm là **Δ ≥ 0.5 dB** robust vocals so với frozen baseline, không dự đoán điểm tuyệt đối trên degraded data. Chưa có số gap đo được. Gate sau khi được phép chạy: trên validation, mean paired clean-input–degraded-input gap phải ≥1.0 dB ở cả noise/reverb và codec, có CI, và còn đủ tín hiệu để học. Gap này là operational headroom, không “khoảng cách tới hoàn hảo” theo trần toán học. SDR không có maximum hữu hạn; IRM/IBM là comparator phụ và có thể thua neural model ([htdemucs](https://arxiv.org/abs/2211.08553), Table 1). Nếu gate không đạt, dừng trước HPO và sửa preregistration, không báo một gap giả.

Metric chính confirm: **mean paired delta của song-level median BSS Eval v4 SDR vocals** trên hai held-out conditions khai báo trước. Báo thêm median-of-songs cSDR để đối chiếu benchmark; không đặt mean delta vào cột median score. SI-SDR, accompaniment SDR, clean retention, RTF và failure rate là secondary. Targets là MUSDB processed stems, không phải dry/raw instruments. Không dùng FAD-CLAP làm metric clip và không cần mang challenge MSR score sang H2.

## Vì sao H2 được chọn

`direction_scores.csv`: H1 **25/45**, H2 **33/45**, H3 **31/45** [ASSUMED]. Cộng điểm ngang trọng số chỉ để hỗ trợ thảo luận; A/A* fit và split sạch là điều kiện quyết định, không thể bù bằng inference rẻ.

[VERIFIED] H1 có baseline winner nhưng [cpjku](https://arxiv.org/abs/2603.04032) đã dùng LoRA, [rsr](https://arxiv.org/abs/2610.08284) đã làm pre/post restoration. Hai official RawStems roster kiểm tra có 45/46 cross-stem train-test overlaps; challenge release thiếu canonical song ID. H1 không tự giải quyết leakage như giả định ban đầu. H3 bị [MSST](https://arxiv.org/abs/2607.23395) và các overlap/architecture ablations phủ nhiều phần; hợp làm phần phân tích hỗ trợ H2 hơn paper độc lập.

H2 giữ official 50-song test, dùng 14-song validation của package `musdb`, train adaptation trên 86 songs còn lại. Backbone public có thể đã thấy 14 validation songs khi pretraining: ghi rõ; validation dùng để chọn adaptation, không gọi đó là đánh giá unseen pretraining. MoisesDB là extension tùy ngân sách, không bắt buộc vì importance stability được kiểm tra trên ≥2 conditions. Cần audit canonical identities/fingerprints và checkpoint data declarations trước confirm.

## Venue và feasibility

[VERIFIED lookup] **ICME: A** ở CORE2023 và ICORE2026, [portal](https://portal.core.edu.au/conf-ranks/?search=Multimedia&by=all&source=CORE2023). [CFP ICME 2027](https://2027.ieeeicme.org/authors/call-for-papers) gồm speech/audio processing; deadline chính thức **30/12/2026 AoE** (ngày kế tiếp tại Việt Nam). CFP đã mở không nêu page limit, nên để UNVERIFIED. **Backup stretch: ACM Multimedia, A*** cùng portal; chưa có next CFP được kiểm chứng, không gán deadline.

[ASSUMED] A* hiện **không phải mục tiêu khả thi để cam kết** trong 100 GPU-h/1 GPU 16GB. Backup A* chỉ xét khi kết quả đủ mạnh và nhóm tăng ngân sách/độ rộng validation; không có lời hứa một backup dễ hơn trong ngân sách này. ICASSP B (CORE2023; latest là Multiconference), ISMIR chưa tìm thấy entry, và journal Q1 không đồng nghĩa CORE A: không dùng chúng để giả đáp ứng yêu cầu TA.

Ngân sách provisional **97 GPU-h** gồm calibration, 64 HPO trials, OAT ×3 seeds, confirmation, final test và reserve (`HPARAM_PLAN.md`). Chưa đo GPU throughput/memory; LoRA vẫn cần activation memory. Baseline 8-second inference trên T4/P100 là gate bắt buộc; nếu OOM phải ghi run lỗi và amendment, không âm thầm thay chunk rồi gọi là reproduction.

Rủi ro lớn nhất là phương pháp chỉ là phối hợp kỹ thuật đã biết. Giảm bằng frozen strong baseline, unconditional LoRA, same-augmentation controls, clean-harm constraint và held-out composition test. Code MIT đã xác minh, nhưng separate checkpoint license chưa nêu rõ; dataset MUSDB có hạn chế noncommercial. Nhóm cần chọn hướng, duyệt storage/download, GPU và mức chấp nhận license/provenance trước khi baseline thật. **Phase này không chạy model hoặc train.**
