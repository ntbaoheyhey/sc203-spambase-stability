# V0 — chẩn đoán codec trên mix và stems, khóa trước outcome

## Câu hỏi và phạm vi

Trong EQ/Reverb TRAIN vocal đã khóa ở V_SCOPE, việc tách trước Oobleck encode có giảm lỗi reconstruction/proxy-vocal so với encode cả mix, sau khi tính cả lỗi separator không? Đây là phép screen cơ chế, không kiểm hiệu quả SonicMaster đầy đủ và không xác nhận nhãn robotic. Không dùng diffusion/restoration trong V0 để giữ can thiệp rẻ và cô lập codec.

Cohort dự kiến 72 nguồn vocal mới từ batch2 có T6 C-only labels: diagnostic8 (4 EQ/4 Reverb), pilot16 khác (8/8), scale48 khác (24/24). Chọn theo phase diagnostic→pilot→scale, group EQ→Reverb, lấy source hash-rank đầu tiên còn khả dụng; variant cùng group có rank nhỏ nhất. Seed20261117. Loại mọi cohort/registry cũ, ngoại lệ duy nhất là recruitment T6 C-only đúng SHA. Không đụng nguồn pilot/scale trước gate. Thiếu frame phải báo feasibility, không lấp bằng nguồn cũ.

## Separator, codec và arms

Separator chính: HTDemucs4.0.1 model `htdemucs`, checkpoint và setting của `t6-vocals-train198-r1/collected/v25-vocals/environment.json`; cùng wrapper normalization mono mean/std, FP32, shifts0, overlap0.25, split. Chọn vì runtime T4 đã được chứng minh và checkpoint ghim, không claim SOTA2026. Lấy đủ4 stems trong memory trước CLI clipping/rescale/export; không sửa T6 cũ. Kiểm licence code/weights trước launch inference.

F(w)=decode(mode(encode(w))) của đúng Oobleck VAE đã ghim trong k0 runtime. FP32/TF32 như reference K; không clamp waveform nội bộ, không limiter/gain fitting. Input30s; chấm common support thực 1320960, không pad outcome thiếu. Lưu raw lengths và over-range; các arm giữ cùng source/clock/seed.

Cho W=C (clean) và W=X (degraded), đặt v=Sep(W).vocals, a=sum ba native non-vocal stems, R=v+a, a_res=W−v. Các arm bắt buộc:

| Arm | Biểu thức | Vai trò |
|---|---|---|
| identity | W | Control gốc, cùng support |
| separation_only | R | Tách rồi re-sum native, không codec/restoration |
| codec_only | F(W) | Codec cả mixture, baseline chính |
| codec_after_resum | F(R) | Input-matched control cho nonlinearity trên native decomposition |
| split_native | F(v)+F(a) | Cùng separator output, hai lần encode/decode |
| split_residual | F(v)+F(a_res) | Candidate chính định trước, decomposition cộng lại đúng W |

Residual identity v+a_res=W phải kiểm sai số float; đó là identity thiết kế, không bằng chứng separator không tạo artifacts trong từng stem. Native separation-only luôn báo riêng. Không coi F là tuyến tính; split_native−codec_after_resum tách tương tác codec khỏi khác input R/W. Không đổi candidate chính sang native sau số.

Giữ riêng v và F(v) cho kiểm reconstruction proxy khi isolated; không đánh đồng contrast đó với causal vocal damage của mixture. Mọi output mix được đưa qua cùng extractor frozen để đo vocal; reference stem duy nhất theo source là Sep(C).vocals. Không dùng stem riêng của một arm làm reference cho chính arm đó. Extractor chạy trên cùng support; ghi rõ bias và không coi là true stem.

## Scoring và bất định

Pinned evaluator như K cho mix và vocal pseudo-stem: PQ, ViSQOL audio-mode, Mel-SSIM, KL, CLAP embeddings/FAD; stereo attribute trên mix. Whole common support và ba vùng10s mô tả nếu đủ support; không gọi ViSQOL dưới3s. Raw/aligned side by side; lag từ candidate/reference waveform, cùng crop/support sau alignment. Không gain-align primary. Lưu RMS/peak/over-range, residual error, delay, missingness. SI-SDR bổ trợ chỉ khi reference không silent; không gọi metric đó là validated robotic score.

Delta=arm−codec_only. Source-bootstrap percentile CI95,10000 paired draws, seed20261117; mỗi source được resample cùng mọi arm và C/X. FAD là cohort statistic, diagnostic chỉ point mô tả; không bootstrap windows làm n độc lập. Không pooling vocal/mix hoặc clean/degraded thành một mẫu lớn. Nhãn “clean”/“degraded” không phải hai nguồn độc lập. Không sửa epsilon/gates khi thấy số.

## Gate V0, cố định trước scoring

GO_TO_FRESH_PILOT chỉ khi **split_residual** thỏa tất cả:
1. Ở nhánh clean C, proxy-vocal raw delta đạt ít nhất +0.05 ViSQOL **hoặc** +0.10 PQ (headroom screen).
2. Ở nhánh degraded X, proxy-vocal raw point delta >0 trên ít nhất một primary, và primary còn lại không giảm quá margin ViSQOL−0.02/PQ−0.05.
3. Trên mix, cả C và X không giảm quá point margins ViSQOL−0.02/PQ−0.05. Các metric khác báo nguyên trạng; pilot chưa là WIN và scale cần đầy đủ NI theo v26.
4. Đủ source/arm/reference/support/hash và không có nonfinite hoặc thiếu primary. Không bỏ nguồn khó theo score.

Nếu đủ dữ liệu nhưng không qua các điều kiện: **KILL_V0_TESTED_ROUTE**; không mở pilot để “thử may”. Kết luận chỉ cho separator/codec/scope đã khóa, không chứng minh mọi separator vô ích. Nếu missingness/runtime khiến không kiểm được gate: **INCONCLUSIVE_TECHNICAL**, tối đa3 remedy cho code, sau đó park. CI vẫn báo dù gate screen dùng points; không gọi GO là WIN hoặc chứng minh nguyên nhân cảm nhận. Native/control/isolated-stem chỉ giải thích, không được chọn lại candidate.

## Execution và giới hạn

Mọi waveform/model/metric/bootstrap trên Kaggle, chỉ approved accounts. Mac khóa metadata, viết code, hash và thu bảng. Stage có thể CPU; inference chỉ GPU với quota thật/capacity/exact-ref guard. Không human listening; không official test/panel192 selection; không download audio/model về Mac. Chi phí dự báo tối đa một diagnostic inference và các scorer/aggregate cần thiết; không grid search separator. Nếu GO, viết V1 riêng trước pilot có official SonicMaster baseline và fresh sources. Nếu chưa có bằng chứng true stems, paper phải giữ giới hạn pseudo-reference.
