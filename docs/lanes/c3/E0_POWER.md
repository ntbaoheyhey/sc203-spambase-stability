# E0 v33 — ước lượng ban đầu trên DEV_FIT

Đã có PARTIAL_E0 cho các contrast baseline dưới đây; chưa đủ căn cứ khóa G1 hoặc phân bổ panel. Các số chỉ được định dạng lại từ kết quả Kaggle đã kiểm binding; không tính thống kê trên Mac.

Kết quả: `outputs/lanes/c3/jobs/c3-v33-e0-baselines-fast-r1/collected/c3-v33-e0/result.json`; SHA256 `1c95a071fb24ae78e3f34c4dceaa3720395dbf556a4deddac67367c1d0579ca3`. Receipt: `outputs/lanes/c3/provenance/c3-v33-e0-baselines-fast-r1_verified.json`. Kernel private: `vanthinhh/sc203-c3-v33-e0-baselines-fast-r1`, version 1.

Split lock `6ad25f1cb7d886edb7010421208c6a81cb4cdd92bb7aa6b7bfc6f63e1308f571`. Scorer API `c3-v33-devfit-v1.1`, numerical pin `aa1b21ce3106d75e6d771af9cf671dc9d2008ecc`. Đầu vào score và source hashes giữ trong JSON. Cv_FLOAT là D(E(X)), không phải C_ORACLE_ROUNDTRIP=D(E(C)); S là author PCM16 reload. Mọi contrast bên dưới có chiều candidate − S.

Đơn vị độc lập là nguồn: trung bình đều các variant có cặp trong nguồn, rồi trung bình đều nguồn. Trong từng nhóm/loại chỉ lấy variant đủ điều kiện; nhóm/loại đồng xuất hiện có thể dùng chung nguồn, không cộng các n thành tổng độc lập. Bootstrap percentile 95%, 10.000 draw, seed 20261120; các endpoint có cùng membership dùng cùng chỉ số nguồn.

## Bổ sung PQ từ full reference

Đã có PQ cho Cv_FLOAT−S trên cùng 4 nguồn/28 cặp trong [E0_REFERENCE_FULL_v33.md](E0_REFERENCE_FULL_v33.md), result `31dfe57800ecc848472a4261efda0d692162e73e99cff534f94caf657ffda4d6`. Mean delta −0,679323 [CI95 −0,932318; −0,375273], paired SD 0,309133 [0,000889182; 0,37166]. Với giả định true delta PQ=0 và NI margin −0,05, n80 lần lượt là 238/366/493 ở alpha 0,05/0,0125/0,003125. Đây là sensitivity từ 4 nguồn, không phải cỡ panel được chấp thuận; mean quan sát không được thay bằng giả định 0 để kết luận NI.

Báo cáo bên dưới giữ nguyên 324 bảng/54 covariance của fast E0 và các contrast BLEND_01, BLEND_02, M1. Các ô PQ trống bên dưới thuộc phiên fast lịch sử; PQ Cv_FLOAT hiện dùng báo cáo bổ sung. Hai báo cáo dùng cùng nguồn nên không gộp như mẫu độc lập. PQ BLEND/M1, matched-PQ, whole-functional FAD và joint-GO vẫn chưa có.

## Endpoint toàn bộ nguồn

| Contrast | Metric | n nguồn / variant có cặp | Mean delta [CI95] | Paired SD [CI95] |
|---|---|---:|---|---|
| Cv_FLOAT-S | mel_ssim | 4 / 28 | -0.0621859 [-0.0883574; -0.0360144] | 0.0305223 [0.000551443; 0.0332353] |
| Cv_FLOAT-S | mmsnr | 4 / 28 | -3.28477 [-3.83261; -2.47783] | 0.812145 [0.0589559; 0.976067] |
| Cv_FLOAT-S | pq | 0 / 0 | — — | — — |
| BLEND_01-S | mel_ssim | 4 / 28 | 0.0154576 [0.00417474; 0.0306574] | 0.0152312 [0.00045588; 0.0182332] |
| BLEND_01-S | mmsnr | 4 / 28 | 0.556826 [0.339156; 0.79035] | 0.282458 [0.0556593; 0.339672] |
| BLEND_01-S | pq | 0 / 0 | — — | — — |
| BLEND_02-S | mel_ssim | 4 / 28 | 0.0386978 [0.0170284; 0.0642793] | 0.0269606 [0.00279651; 0.0324327] |
| BLEND_02-S | mmsnr | 4 / 28 | 0.713072 [0.516734; 0.936444] | 0.245123 [0.044055; 0.294492] |
| BLEND_02-S | pq | 0 / 0 | — — | — — |
| M1-S | mel_ssim | 4 / 28 | 0.125971 [0.102508; 0.149435] | 0.0294208 [0.00452001; 0.034967] |
| M1-S | mmsnr | 4 / 28 | 2.16318 [-1.02761; 5.35398] | 3.74796 [0.205077; 4.15908] |
| M1-S | pq | 0 / 0 | — — | — — |

## n để đạt power phát hiện 80%, chưa phải joint GO

One-sided paired noncentral-t, giả định hiệu nguồn độc lập và phân phối chuẩn. Mel-SSIM phát hiện true delta +0,03 so với null 0; Multi-Mel-SNR phát hiện +0,5 dB so với 0. PQ dùng raw scale, NI margin −0,05 và true delta giả định 0. Ba alpha chỉ là sensitivity lập kế hoạch, không tự bảo đảm FWER hoặc cho phép dùng lại gate.

| Contrast | Metric | n tại α=0,05 | n tại α=0,0125 | n tại α=0,003125 | n từ hai biên CI của SD, α=0,0125 |
|---|---|---:|---:|---:|---|
| Cv_FLOAT-S | mel_ssim | 8 | 13 | 18 | 2, 15 |
| Cv_FLOAT-S | mmsnr | 18 | 28 | 38 | 3, 39 |
| Cv_FLOAT-S | pq | — | — | — | — |
| BLEND_01-S | mel_ssim | 4 | 6 | 8 | 2, 7 |
| BLEND_01-S | mmsnr | 4 | 6 | 8 | 3, 8 |
| BLEND_01-S | pq | — | — | — | — |
| BLEND_02-S | mel_ssim | 7 | 11 | 15 | 3, 14 |
| BLEND_02-S | mmsnr | 4 | 6 | 7 | 3, 7 |
| BLEND_02-S | pq | — | — | — | — |
| M1-S | mel_ssim | 8 | 12 | 17 | 3, 16 |
| M1-S | mmsnr | 349 | 537 | 723 | 5, 661 |
| M1-S | pq | — | — | — | — |

CI của SD và n từ hai biên chỉ mô tả độ nhạy, không là CI đã hiệu chuẩn cho n cần. JSON giữ thêm SD ×0,5/1/1,5/2 và các scenario PQ true delta −0,04/−0,025/0/+0,025 khi PQ có số. Với 2–4 nguồn, bootstrap có thể suy biến và rất lạc quan; không lấy những n nhỏ này làm panel chính thức.

## Coverage theo 5 nhóm, 19 loại và vocal

Các ô thiếu giữ nguyên, không được thay bằng 0. n/variant là số có cặp theo từng metric; mẫu số eligible và danh sách missing nằm trong JSON. Với một nguồn chỉ có mean mô tả, không có SD/CI/power.

| Contrast | Phân tầng | Metric | n / variant có cặp | Mean [CI95] | SD [CI95] | n80 tại α=0,0125 |
|---|---|---|---:|---|---|---:|
| Cv_FLOAT-S | group: Amplitude | mel_ssim | 4 / 14 | -0.0645594 [-0.0940683; -0.0350506] | 0.0371834 [0.0078036; 0.0440498] | 18 |
| Cv_FLOAT-S | group: Amplitude | mmsnr | 4 / 14 | -3.03839 [-4.12878; -1.94799] | 1.36989 [0.225062; 1.62833] | 74 |
| Cv_FLOAT-S | group: Amplitude | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | group: Dynamics | mel_ssim | 3 / 6 | -0.0629571 [-0.125528; -0.0272816] | 0.0543658 [0; 0.0567228] | 34 |
| Cv_FLOAT-S | group: Dynamics | mmsnr | 3 / 6 | -4.49132 [-6.56112; -3.13385] | 1.82129 [0; 1.97873] | 129 |
| Cv_FLOAT-S | group: Dynamics | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | group: EQ | mel_ssim | 4 / 14 | -0.0708224 [-0.112072; -0.0295729] | 0.0476465 [0.000437248; 0.0484581] | 27 |
| Cv_FLOAT-S | group: EQ | mmsnr | 4 / 14 | -3.38625 [-4.32219; -2.29799] | 1.26417 [0.0848715; 1.54346] | 64 |
| Cv_FLOAT-S | group: EQ | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | group: Reverb | mel_ssim | 3 / 6 | -0.0713752 [-0.140748; -0.0321481] | 0.0602501 [0; 0.0627003] | 41 |
| Cv_FLOAT-S | group: Reverb | mmsnr | 3 / 6 | -1.43402 [-2.40131; -0.809568] | 0.849447 [0; 0.918993] | 31 |
| Cv_FLOAT-S | group: Reverb | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | group: Stereo | mel_ssim | 2 / 4 | -0.0739719 [-0.150227; 0.00228308] | 0.107841 [0; 0.107841] | 126 |
| Cv_FLOAT-S | group: Stereo | mmsnr | 2 / 4 | -2.16747 [-2.2661; -2.06885] | 0.139478 [0; 0.139478] | 4 |
| Cv_FLOAT-S | group: Stereo | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: airy | mel_ssim | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: airy | mmsnr | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: airy | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: big | mel_ssim | 1 / 1 | -0.0394314 — | — — | — |
| Cv_FLOAT-S | type: big | mmsnr | 1 / 1 | -1.09976 — | — — | — |
| Cv_FLOAT-S | type: big | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: boom | mel_ssim | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: boom | mmsnr | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: boom | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: bright | mel_ssim | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: bright | mmsnr | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: bright | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: clarity | mel_ssim | 1 / 3 | -0.125719 — | — — | — |
| Cv_FLOAT-S | type: clarity | mmsnr | 1 / 3 | -4.15217 — | — — | — |
| Cv_FLOAT-S | type: clarity | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: clip | mel_ssim | 4 / 9 | -0.0660284 [-0.0944965; -0.0364783] | 0.0364933 [0.00726782; 0.0436687] | 17 |
| Cv_FLOAT-S | type: clip | mmsnr | 4 / 9 | -3.89025 [-5.97089; -1.96666] | 2.5287 [0.0360056; 3.07567] | 246 |
| Cv_FLOAT-S | type: clip | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: comp | mel_ssim | 3 / 4 | -0.0769441 [-0.125528; -0.044001] | 0.0429553 [0; 0.0470699] | 23 |
| Cv_FLOAT-S | type: comp | mmsnr | 3 / 4 | -6.43977 [-11.4466; -3.779] | 4.33894 [0; 4.42691] | 719 |
| Cv_FLOAT-S | type: comp | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: dark | mel_ssim | 1 / 1 | -0.0103881 — | — — | — |
| Cv_FLOAT-S | type: dark | mmsnr | 1 / 1 | -1.5604 — | — — | — |
| Cv_FLOAT-S | type: dark | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: mic | mel_ssim | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: mic | mmsnr | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: mic | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: mix | mel_ssim | 2 / 3 | -0.0304343 [-0.0360038; -0.0248648] | 0.00787644 [0; 0.00787644] | 4 |
| Cv_FLOAT-S | type: mix | mmsnr | 2 / 3 | -1.6203 [-2.72123; -0.519378] | 1.55694 [0; 1.55694] | 95 |
| Cv_FLOAT-S | type: mix | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: mud | mel_ssim | 2 / 3 | -0.0455913 [-0.0635641; -0.0276185] | 0.0254173 [0; 0.0254173] | 10 |
| Cv_FLOAT-S | type: mud | mmsnr | 2 / 3 | -3.73395 [-4.01622; -3.45167] | 0.399202 [0; 0.399202] | 9 |
| Cv_FLOAT-S | type: mud | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: punch | mel_ssim | 2 / 2 | -0.010691 [-0.0108197; -0.0105623] | 0.000181988 [0; 0.000181988] | 2 |
| Cv_FLOAT-S | type: punch | mmsnr | 2 / 2 | -1.92482 [-2.17405; -1.67559] | 0.35246 [0; 0.35246] | 8 |
| Cv_FLOAT-S | type: punch | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: real | mel_ssim | 1 / 1 | -0.140748 — | — — | — |
| Cv_FLOAT-S | type: real | mmsnr | 1 / 1 | -1.09119 — | — — | — |
| Cv_FLOAT-S | type: real | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: small | mel_ssim | 1 / 1 | -0.0516807 — | — — | — |
| Cv_FLOAT-S | type: small | mmsnr | 1 / 1 | -1.76147 — | — — | — |
| Cv_FLOAT-S | type: small | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: stereo | mel_ssim | 2 / 4 | -0.0739719 [-0.150227; 0.00228308] | 0.107841 [0; 0.107841] | 126 |
| Cv_FLOAT-S | type: stereo | mmsnr | 2 / 4 | -2.16747 [-2.2661; -2.06885] | 0.139478 [0; 0.139478] | 4 |
| Cv_FLOAT-S | type: stereo | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: vocal | mel_ssim | 1 / 1 | -0.159705 — | — — | — |
| Cv_FLOAT-S | type: vocal | mmsnr | 1 / 1 | -3.0465 — | — — | — |
| Cv_FLOAT-S | type: vocal | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: volume | mel_ssim | 4 / 5 | -0.0533247 [-0.0972442; -0.0231314] | 0.0433863 [0.000167197; 0.051587] | 23 |
| Cv_FLOAT-S | type: volume | mmsnr | 4 / 5 | -1.66926 [-2.27524; -1.06328] | 0.702566 [0.0364742; 0.739701] | 22 |
| Cv_FLOAT-S | type: volume | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: warm | mel_ssim | 1 / 1 | -0.0394314 — | — — | — |
| Cv_FLOAT-S | type: warm | mmsnr | 1 / 1 | -1.09976 — | — — | — |
| Cv_FLOAT-S | type: warm | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: xband | mel_ssim | 3 / 5 | -0.0538966 [-0.0926939; -0.0343883] | 0.0335996 [0; 0.0336627] | 15 |
| Cv_FLOAT-S | type: xband | mmsnr | 3 / 5 | -3.84743 [-4.7894; -2.29447] | 1.35504 [0; 1.44045] | 73 |
| Cv_FLOAT-S | type: xband | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | vocal_label: instrumental | mel_ssim | 2 / 14 | -0.0593017 [-0.087806; -0.0307975] | 0.0403111 [0; 0.0403111] | 20 |
| Cv_FLOAT-S | vocal_label: instrumental | mmsnr | 2 / 14 | -3.71671 [-3.94851; -3.48491] | 0.32781 [0; 0.32781] | 7 |
| Cv_FLOAT-S | vocal_label: instrumental | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | vocal_label: vocal | mel_ssim | 2 / 14 | -0.0650701 [-0.0889089; -0.0412313] | 0.0337131 [0; 0.0337131] | 15 |
| Cv_FLOAT-S | vocal_label: vocal | mmsnr | 2 / 14 | -2.85283 [-3.60283; -2.10283] | 1.06066 [0; 1.06066] | 46 |
| Cv_FLOAT-S | vocal_label: vocal | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | group: Amplitude | mel_ssim | 4 / 14 | 0.0220601 [0.00566442; 0.0404278] | 0.0202861 [0.0037012; 0.0244093] | 8 |
| BLEND_01-S | group: Amplitude | mmsnr | 4 / 14 | 0.863304 [0.517715; 1.20653] | 0.436034 [0.10187; 0.517371] | 10 |
| BLEND_01-S | group: Amplitude | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | group: Dynamics | mel_ssim | 3 / 6 | 0.0176709 [0.00565344; 0.0413884] | 0.0205405 [0; 0.0206316] | 8 |
| BLEND_01-S | group: Dynamics | mmsnr | 3 / 6 | 0.433034 [0.385534; 0.482551] | 0.0485399 [0; 0.0560127] | 3 |
| BLEND_01-S | group: Dynamics | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | group: EQ | mel_ssim | 4 / 14 | 0.0116676 [0.00233518; 0.0249597] | 0.014111 [0.00123715; 0.0172079] | 5 |
| BLEND_01-S | group: EQ | mmsnr | 4 / 14 | 0.328994 [0.0594569; 0.598532] | 0.321134 [0.0346433; 0.364581] | 7 |
| BLEND_01-S | group: EQ | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | group: Reverb | mel_ssim | 3 / 6 | 0.00581631 [0.000160506; 0.0113884] | 0.0056144 [0; 0.00648241] | 3 |
| BLEND_01-S | group: Reverb | mmsnr | 3 / 6 | 0.00460693 [-0.0331849; 0.0454732] | 0.0394191 [0; 0.0454133] | 3 |
| BLEND_01-S | group: Reverb | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | group: Stereo | mel_ssim | 2 / 4 | 0.0022656 [8.03595e-05; 0.00445083] | 0.00309039 [0; 0.00309039] | 3 |
| BLEND_01-S | group: Stereo | mmsnr | 2 / 4 | 0.0610504 [-0.0166084; 0.138709] | 0.109826 [0; 0.109826] | 4 |
| BLEND_01-S | group: Stereo | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: airy | mel_ssim | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: airy | mmsnr | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: airy | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: big | mel_ssim | 1 / 1 | 0.000133374 — | — — | — |
| BLEND_01-S | type: big | mmsnr | 1 / 1 | 0.00683045 — | — — | — |
| BLEND_01-S | type: big | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: boom | mel_ssim | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: boom | mmsnr | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: boom | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: bright | mel_ssim | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: bright | mmsnr | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: bright | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: clarity | mel_ssim | 1 / 3 | 0.0517346 — | — — | — |
| BLEND_01-S | type: clarity | mmsnr | 1 / 3 | 0.979563 — | — — | — |
| BLEND_01-S | type: clarity | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: clip | mel_ssim | 4 / 9 | 0.0332873 [0.0105237; 0.0560509] | 0.0287108 [0.00853487; 0.0335304] | 12 |
| BLEND_01-S | type: clip | mmsnr | 4 / 9 | 1.38785 [0.799409; 1.97628] | 0.716923 [0.155777; 0.823744] | 23 |
| BLEND_01-S | type: clip | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: comp | mel_ssim | 3 / 4 | 0.0149456 [0.00163135; 0.0413884] | 0.0229003 [0; 0.0229537] | 9 |
| BLEND_01-S | type: comp | mmsnr | 3 / 4 | 0.218728 [0.0913429; 0.431015] | 0.185069 [0; 0.19611] | 5 |
| BLEND_01-S | type: comp | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: dark | mel_ssim | 1 / 1 | 0.0071211 — | — — | — |
| BLEND_01-S | type: dark | mmsnr | 1 / 1 | 0.550093 — | — — | — |
| BLEND_01-S | type: dark | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: mic | mel_ssim | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: mic | mmsnr | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: mic | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: mix | mel_ssim | 2 / 3 | 0.0152685 [0.00789368; 0.0226434] | 0.0104296 [0; 0.0104296] | 4 |
| BLEND_01-S | type: mix | mmsnr | 2 / 3 | 0.0426771 [-0.00376564; 0.0891198] | 0.0656799 [0; 0.0656799] | 3 |
| BLEND_01-S | type: mix | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: mud | mel_ssim | 2 / 3 | 0.00183591 [0.00147597; 0.00219585] | 0.000509032 [0; 0.000509032] | 2 |
| BLEND_01-S | type: mud | mmsnr | 2 / 3 | 0.0766399 [0.0496591; 0.103621] | 0.0381567 [0; 0.0381567] | 3 |
| BLEND_01-S | type: mud | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: punch | mel_ssim | 2 / 2 | 0.0099002 [0.00967553; 0.0101249] | 0.000317729 [0; 0.000317729] | 2 |
| BLEND_01-S | type: punch | mmsnr | 2 / 2 | 0.755501 [0.679726; 0.831277] | 0.107163 [0; 0.107163] | 3 |
| BLEND_01-S | type: punch | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: real | mel_ssim | 1 / 1 | 0.000160506 — | — — | — |
| BLEND_01-S | type: real | mmsnr | 1 / 1 | -0.0331849 — | — — | — |
| BLEND_01-S | type: real | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: small | mel_ssim | 1 / 1 | 0.00191278 — | — — | — |
| BLEND_01-S | type: small | mmsnr | 1 / 1 | -0.0418199 — | — — | — |
| BLEND_01-S | type: small | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: stereo | mel_ssim | 2 / 4 | 0.0022656 [8.03595e-05; 0.00445083] | 0.00309039 [0; 0.00309039] | 3 |
| BLEND_01-S | type: stereo | mmsnr | 2 / 4 | 0.0610504 [-0.0166084; 0.138709] | 0.109826 [0; 0.109826] | 4 |
| BLEND_01-S | type: stereo | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: vocal | mel_ssim | 1 / 1 | 2.13047e-07 — | — — | — |
| BLEND_01-S | type: vocal | mmsnr | 1 / 1 | -3.19084e-05 — | — — | — |
| BLEND_01-S | type: vocal | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: volume | mel_ssim | 4 / 5 | 5.17456e-05 [5.65591e-06; 0.000102132] | 6.06581e-05 [2.7508e-06; 7.37725e-05] | 2 |
| BLEND_01-S | type: volume | mmsnr | 4 / 5 | 0.00266844 [0.000376095; 0.00524925] | 0.00305746 [0.000129531; 0.00372793] | 2 |
| BLEND_01-S | type: volume | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: warm | mel_ssim | 1 / 1 | 0.000133374 — | — — | — |
| BLEND_01-S | type: warm | mmsnr | 1 / 1 | 0.00683045 — | — — | — |
| BLEND_01-S | type: warm | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | type: xband | mel_ssim | 3 / 5 | 0.010256 [0.00262019; 0.0224792] | 0.0106947 [0; 0.0114656] | 4 |
| BLEND_01-S | type: xband | mmsnr | 3 / 5 | 0.434996 [0.0845797; 0.967185] | 0.468539 [0; 0.509573] | 12 |
| BLEND_01-S | type: xband | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | vocal_label: instrumental | mel_ssim | 2 / 14 | 0.0241331 [0.0110847; 0.0371816] | 0.0184533 [0; 0.0184533] | 7 |
| BLEND_01-S | vocal_label: instrumental | mmsnr | 2 / 14 | 0.658505 [0.394815; 0.922195] | 0.372914 [0; 0.372914] | 8 |
| BLEND_01-S | vocal_label: instrumental | pq | 0 / 0 | — — | — — | — |
| BLEND_01-S | vocal_label: vocal | mel_ssim | 2 / 14 | 0.00678197 [0.00156751; 0.0119964] | 0.00737437 [0; 0.00737437] | 4 |
| BLEND_01-S | vocal_label: vocal | mmsnr | 2 / 14 | 0.455147 [0.283496; 0.626798] | 0.242751 [0; 0.242751] | 5 |
| BLEND_01-S | vocal_label: vocal | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | group: Amplitude | mel_ssim | 4 / 14 | 0.0545584 [0.0220228; 0.0851963] | 0.0364216 [0.00600967; 0.0441189] | 17 |
| BLEND_02-S | group: Amplitude | mmsnr | 4 / 14 | 1.07651 [0.624083; 1.56249] | 0.5271 [0.0490207; 0.641947] | 14 |
| BLEND_02-S | group: Amplitude | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | group: Dynamics | mel_ssim | 3 / 6 | 0.0412797 [0.0177845; 0.0879392] | 0.0404087 [0; 0.0405039] | 20 |
| BLEND_02-S | group: Dynamics | mmsnr | 3 / 6 | 0.59395 [0.0220171; 1.01487] | 0.513364 [0; 0.573224] | 13 |
| BLEND_02-S | group: Dynamics | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | group: EQ | mel_ssim | 4 / 14 | 0.0273155 [0.00744772; 0.0521762] | 0.0276886 [0.00406604; 0.0338129] | 11 |
| BLEND_02-S | group: EQ | mmsnr | 4 / 14 | 0.39869 [0.099242; 0.782946] | 0.422343 [0.0799363; 0.515084] | 10 |
| BLEND_02-S | group: EQ | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | group: Reverb | mel_ssim | 3 / 6 | 0.0166909 [-0.000255282; 0.0306109] | 0.015654 [0; 0.0178206] | 6 |
| BLEND_02-S | group: Reverb | mmsnr | 3 / 6 | -0.0142574 [-0.0805891; 0.0565567] | 0.0686827 [0; 0.0791812] | 3 |
| BLEND_02-S | group: Reverb | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | group: Stereo | mel_ssim | 2 / 4 | 0.00795741 [-0.000127392; 0.0160422] | 0.0114336 [0; 0.0114336] | 5 |
| BLEND_02-S | group: Stereo | mmsnr | 2 / 4 | 0.109046 [-0.0403302; 0.258422] | 0.21125 [0; 0.21125] | 5 |
| BLEND_02-S | group: Stereo | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: airy | mel_ssim | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: airy | mmsnr | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: airy | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: big | mel_ssim | 1 / 1 | 0.000324627 — | — — | — |
| BLEND_02-S | type: big | mmsnr | 1 / 1 | 0.0153082 — | — — | — |
| BLEND_02-S | type: big | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: boom | mel_ssim | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: boom | mmsnr | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: boom | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: bright | mel_ssim | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: bright | mmsnr | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: bright | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: clarity | mel_ssim | 1 / 3 | 0.103676 — | — — | — |
| BLEND_02-S | type: clarity | mmsnr | 1 / 3 | 0.485539 — | — — | — |
| BLEND_02-S | type: clarity | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: clip | mel_ssim | 4 / 9 | 0.0845138 [0.0421154; 0.126912] | 0.0530827 [0.00212084; 0.063437] | 33 |
| BLEND_02-S | type: clip | mmsnr | 4 / 9 | 1.80309 [1.06474; 2.95764] | 1.15471 [0.0667536; 1.38068] | 54 |
| BLEND_02-S | type: clip | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: comp | mel_ssim | 3 / 4 | 0.0329495 [0.00500291; 0.0879392] | 0.0476246 [0; 0.0478833] | 27 |
| BLEND_02-S | type: comp | mmsnr | 3 / 4 | 0.17414 [0.0220171; 0.299213] | 0.140564 [0; 0.160039] | 4 |
| BLEND_02-S | type: comp | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: dark | mel_ssim | 1 / 1 | 0.0250574 — | — — | — |
| BLEND_02-S | type: dark | mmsnr | 1 / 1 | 1.23669 — | — — | — |
| BLEND_02-S | type: dark | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: mic | mel_ssim | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: mic | mmsnr | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: mic | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: mix | mel_ssim | 2 / 3 | 0.0437179 [0.0265385; 0.0608972] | 0.0242953 [0; 0.0242953] | 9 |
| BLEND_02-S | type: mix | mmsnr | 2 / 3 | 0.0420285 [-0.0527877; 0.136845] | 0.13409 [0; 0.13409] | 4 |
| BLEND_02-S | type: mix | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: mud | mel_ssim | 2 / 3 | 0.00606108 [0.00535932; 0.00676285] | 0.000992445 [0; 0.000992445] | 2 |
| BLEND_02-S | type: mud | mmsnr | 2 / 3 | 0.116461 [0.0386827; 0.194239] | 0.109995 [0; 0.109995] | 4 |
| BLEND_02-S | type: mud | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: punch | mel_ssim | 2 / 2 | 0.0304451 [0.0303242; 0.0305661] | 0.000171049 [0; 0.000171049] | 2 |
| BLEND_02-S | type: punch | mmsnr | 2 / 2 | 1.50963 [1.28874; 1.73053] | 0.312393 [0; 0.312393] | 7 |
| BLEND_02-S | type: punch | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: real | mel_ssim | 1 / 1 | -0.000255282 — | — — | — |
| BLEND_02-S | type: real | mmsnr | 1 / 1 | -0.0805891 — | — — | — |
| BLEND_02-S | type: real | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: small | mel_ssim | 1 / 1 | 0.00607418 — | — — | — |
| BLEND_02-S | type: small | mmsnr | 1 / 1 | -0.104019 — | — — | — |
| BLEND_02-S | type: small | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: stereo | mel_ssim | 2 / 4 | 0.00795741 [-0.000127392; 0.0160422] | 0.0114336 [0; 0.0114336] | 5 |
| BLEND_02-S | type: stereo | mmsnr | 2 / 4 | 0.109046 [-0.0403302; 0.258422] | 0.21125 [0; 0.21125] | 5 |
| BLEND_02-S | type: stereo | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: vocal | mel_ssim | 1 / 1 | 4.98321e-07 — | — — | — |
| BLEND_02-S | type: vocal | mmsnr | 1 / 1 | -7.13269e-05 — | — — | — |
| BLEND_02-S | type: vocal | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: volume | mel_ssim | 4 / 5 | 0.000122748 [1.28438e-05; 0.000248249] | 0.00014755 [6.274e-06; 0.000180081] | 2 |
| BLEND_02-S | type: volume | mmsnr | 4 / 5 | 0.00598755 [0.000844747; 0.0117655] | 0.00685258 [0.000292887; 0.00835389] | 2 |
| BLEND_02-S | type: volume | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: warm | mel_ssim | 1 / 1 | 0.000324627 — | — — | — |
| BLEND_02-S | type: warm | mmsnr | 1 / 1 | 0.0153082 — | — — | — |
| BLEND_02-S | type: warm | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | type: xband | mel_ssim | 3 / 5 | 0.0290024 [0.00881235; 0.0605267] | 0.0276576 [0; 0.0298573] | 11 |
| BLEND_02-S | type: xband | mmsnr | 3 / 5 | 0.722198 [0.164117; 1.7006] | 0.850119 [0; 0.887091] | 31 |
| BLEND_02-S | type: xband | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | vocal_label: instrumental | mel_ssim | 2 / 14 | 0.0535159 [0.0319891; 0.0750427] | 0.0304435 [0; 0.0304435] | 13 |
| BLEND_02-S | vocal_label: instrumental | mmsnr | 2 / 14 | 0.686037 [0.641982; 0.730092] | 0.0623031 [0; 0.0623031] | 3 |
| BLEND_02-S | vocal_label: instrumental | pq | 0 / 0 | — — | — — | — |
| BLEND_02-S | vocal_label: vocal | mel_ssim | 2 / 14 | 0.0238796 [0.0101772; 0.0375821] | 0.0193782 [0; 0.0193782] | 7 |
| BLEND_02-S | vocal_label: vocal | mmsnr | 2 / 14 | 0.740106 [0.445614; 1.0346] | 0.416475 [0; 0.416475] | 10 |
| BLEND_02-S | vocal_label: vocal | pq | 0 / 0 | — — | — — | — |
| M1-S | group: Amplitude | mel_ssim | 4 / 14 | 0.0645777 [0.0207078; 0.101092] | 0.0483139 [0.010898; 0.0583926] | 28 |
| M1-S | group: Amplitude | mmsnr | 4 / 14 | 5.27343 [-0.618132; 11.165] | 6.85735 [0.618132; 7.31428] | 1791 |
| M1-S | group: Amplitude | pq | 0 / 0 | — — | — — | — |
| M1-S | group: Dynamics | mel_ssim | 3 / 6 | 0.179437 [0.0601173; 0.319317] | 0.130817 [0; 0.149649] | 184 |
| M1-S | group: Dynamics | mmsnr | 3 / 6 | -2.20692 [-4.88317; 0.395894] | 2.6403 [0; 3.04787] | 268 |
| M1-S | group: Dynamics | pq | 0 / 0 | — — | — — | — |
| M1-S | group: EQ | mel_ssim | 4 / 14 | 0.157057 [0.119279; 0.206481] | 0.0540946 [0.00597744; 0.0661577] | 34 |
| M1-S | group: EQ | mmsnr | 4 / 14 | -1.48284 [-3.14295; 1.30702] | 2.85211 [0.0838914; 3.41013] | 312 |
| M1-S | group: EQ | pq | 0 / 0 | — — | — — | — |
| M1-S | group: Reverb | mel_ssim | 3 / 6 | 0 [0; 0] | 0 [0; 0] | — |
| M1-S | group: Reverb | mmsnr | 3 / 6 | 0 [0; 0] | 0 [0; 0] | — |
| M1-S | group: Reverb | pq | 0 / 0 | — — | — — | — |
| M1-S | group: Stereo | mel_ssim | 2 / 4 | 0.0826547 [0.0824783; 0.0828311] | 0.000249478 [0; 0.000249478] | 2 |
| M1-S | group: Stereo | mmsnr | 2 / 4 | -1.36847 [-1.50067; -1.23626] | 0.186963 [0; 0.186963] | 5 |
| M1-S | group: Stereo | pq | 0 / 0 | — — | — — | — |
| M1-S | type: airy | mel_ssim | 0 / 0 | — — | — — | — |
| M1-S | type: airy | mmsnr | 0 / 0 | — — | — — | — |
| M1-S | type: airy | pq | 0 / 0 | — — | — — | — |
| M1-S | type: big | mel_ssim | 1 / 1 | 0 — | — — | — |
| M1-S | type: big | mmsnr | 1 / 1 | 0 — | — — | — |
| M1-S | type: big | pq | 0 / 0 | — — | — — | — |
| M1-S | type: boom | mel_ssim | 0 / 0 | — — | — — | — |
| M1-S | type: boom | mmsnr | 0 / 0 | — — | — — | — |
| M1-S | type: boom | pq | 0 / 0 | — — | — — | — |
| M1-S | type: bright | mel_ssim | 0 / 0 | — — | — — | — |
| M1-S | type: bright | mmsnr | 0 / 0 | — — | — — | — |
| M1-S | type: bright | pq | 0 / 0 | — — | — — | — |
| M1-S | type: clarity | mel_ssim | 1 / 3 | 0.0400782 — | — — | — |
| M1-S | type: clarity | mmsnr | 1 / 3 | -1.42232 — | — — | — |
| M1-S | type: clarity | pq | 0 / 0 | — — | — — | — |
| M1-S | type: clip | mel_ssim | 4 / 9 | 0 [0; 0] | 0 [0; 0] | — |
| M1-S | type: clip | mmsnr | 4 / 9 | 0 [0; 0] | 0 [0; 0] | — |
| M1-S | type: clip | pq | 0 / 0 | — — | — — | — |
| M1-S | type: comp | mel_ssim | 3 / 4 | 0.115121 [0; 0.285247] | 0.150368 [0; 0.164687] | 242 |
| M1-S | type: comp | mmsnr | 3 / 4 | -4.11875 [-10.2228; 0] | 5.39279 [0; 5.90211] | 1109 |
| M1-S | type: comp | pq | 0 / 0 | — — | — — | — |
| M1-S | type: dark | mel_ssim | 1 / 1 | 0.37577 — | — — | — |
| M1-S | type: dark | mmsnr | 1 / 1 | 8.28714 — | — — | — |
| M1-S | type: dark | pq | 0 / 0 | — — | — — | — |
| M1-S | type: mic | mel_ssim | 0 / 0 | — — | — — | — |
| M1-S | type: mic | mmsnr | 0 / 0 | — — | — — | — |
| M1-S | type: mic | pq | 0 / 0 | — — | — — | — |
| M1-S | type: mix | mel_ssim | 2 / 3 | 0 [0; 0] | 0 [0; 0] | — |
| M1-S | type: mix | mmsnr | 2 / 3 | 0 [0; 0] | 0 [0; 0] | — |
| M1-S | type: mix | pq | 0 / 0 | — — | — — | — |
| M1-S | type: mud | mel_ssim | 2 / 3 | 0.219095 [0.136035; 0.302154] | 0.117464 [0; 0.117464] | 149 |
| M1-S | type: mud | mmsnr | 2 / 3 | -2.84475 [-3.11679; -2.5727] | 0.384729 [0; 0.384729] | 9 |
| M1-S | type: mud | pq | 0 / 0 | — — | — — | — |
| M1-S | type: punch | mel_ssim | 2 / 2 | 0.33557 [0.317752; 0.353387] | 0.0251976 [0; 0.0251976] | 10 |
| M1-S | type: punch | mmsnr | 2 / 2 | 0.624105 [0.456423; 0.791787] | 0.237138 [0; 0.237138] | 5 |
| M1-S | type: punch | pq | 0 / 0 | — — | — — | — |
| M1-S | type: real | mel_ssim | 1 / 1 | 0 — | — — | — |
| M1-S | type: real | mmsnr | 1 / 1 | 0 — | — — | — |
| M1-S | type: real | pq | 0 / 0 | — — | — — | — |
| M1-S | type: small | mel_ssim | 1 / 1 | 0 — | — — | — |
| M1-S | type: small | mmsnr | 1 / 1 | 0 — | — — | — |
| M1-S | type: small | pq | 0 / 0 | — — | — — | — |
| M1-S | type: stereo | mel_ssim | 2 / 4 | 0.0826547 [0.0824783; 0.0828311] | 0.000249478 [0; 0.000249478] | 2 |
| M1-S | type: stereo | mmsnr | 2 / 4 | -1.36847 [-1.50067; -1.23626] | 0.186963 [0; 0.186963] | 5 |
| M1-S | type: stereo | pq | 0 / 0 | — — | — — | — |
| M1-S | type: vocal | mel_ssim | 1 / 1 | 0.164957 — | — — | — |
| M1-S | type: vocal | mmsnr | 1 / 1 | -3.00134 — | — — | — |
| M1-S | type: vocal | pq | 0 / 0 | — — | — — | — |
| M1-S | type: volume | mel_ssim | 4 / 5 | 0.159673 [0.0572222; 0.236515] | 0.111739 [0.00762608; 0.136694] | 135 |
| M1-S | type: volume | mmsnr | 4 / 5 | 16.5571 [-1.23626; 36.0611] | 23.4276 [1.23626; 28.4915] | 20870 |
| M1-S | type: volume | pq | 0 / 0 | — — | — — | — |
| M1-S | type: warm | mel_ssim | 1 / 1 | 0 — | — — | — |
| M1-S | type: warm | mmsnr | 1 / 1 | 0 — | — — | — |
| M1-S | type: warm | pq | 0 / 0 | — — | — — | — |
| M1-S | type: xband | mel_ssim | 3 / 5 | 0.133111 [0; 0.223137] | 0.117642 [0; 0.128828] | 149 |
| M1-S | type: xband | mmsnr | 3 / 5 | -2.58903 [-3.88611; 0] | 2.24217 [0; 2.24365] | 194 |
| M1-S | type: xband | pq | 0 / 0 | — — | — — | — |
| M1-S | vocal_label: instrumental | mel_ssim | 2 / 14 | 0.102508 [0.0892085; 0.115807] | 0.018808 [0; 0.018808] | 7 |
| M1-S | vocal_label: instrumental | mmsnr | 2 / 14 | 1.6525 [-1.84391; 5.14891] | 4.94467 [0; 4.94467] | 933 |
| M1-S | vocal_label: instrumental | pq | 0 / 0 | — — | — — | — |
| M1-S | vocal_label: vocal | mel_ssim | 2 / 14 | 0.149435 [0.144915; 0.153955] | 0.00639225 [0; 0.00639225] | 3 |
| M1-S | vocal_label: vocal | mmsnr | 2 / 14 | 2.67387 [-0.211313; 5.55906] | 4.08027 [0; 4.08027] | 636 |
| M1-S | vocal_label: vocal | pq | 0 / 0 | — — | — — | — |

## Covariance và phạm vi còn thiếu

Covariance/correlation giữ đúng thứ tự cột, chỉ trên cùng nguồn và cùng variant giữa mọi cột được đưa vào. Không bù PQ thiếu, không coi covariance baseline là variance IAD. Các ma trận toàn nguồn trong kết quả:

- `c3-v33-blend-m1-fast-r1`: n=4; cột `[{"contrast": "BLEND_01-S", "metric": "mel_ssim"}, {"contrast": "BLEND_01-S", "metric": "mmsnr"}, {"contrast": "BLEND_02-S", "metric": "mel_ssim"}, {"contrast": "BLEND_02-S", "metric": "mmsnr"}, {"contrast": "M1-S", "metric": "mel_ssim"}, {"contrast": "M1-S", "metric": "mmsnr"}]`; covariance `[[0.00023198980873958592, 0.004066706839064009, 0.00040630285622920395, 0.0010942579311125759, -0.0001714355528900277, 0.014478015951431621], [0.004066706839064009, 0.07978228834728998, 0.007361204554742242, 0.037779297947120566, -0.0013603043159235164, 0.215247099357125], [0.00040630285622920395, 0.007361204554742242, 0.0007268752237023672, 0.0027882772518344466, -0.0003140086898855421, 0.013731752941080306], [0.0010942579311125759, 0.037779297947120566, 0.0027882772518344466, 0.0600854638950098, 0.00034896380192978407, -0.44534532224675116], [-0.0001714355528900277, -0.0013603043159235164, -0.0003140086898855421, 0.00034896380192978407, 0.0008655813571880246, 0.05567055127532481], [0.014478015951431621, 0.215247099357125, 0.013731752941080306, -0.44534532224675116, 0.05567055127532481, 14.04718647184335]]`; correlation `[[1.0000000000000002, 0.9452684619643557, 0.9894309450245441, 0.29308968918463657, -0.3825713926993862, 0.25361791248328314], [0.9452684619643557, 1.0, 0.966642106575633, 0.5456522238183051, -0.16369253883384927, 0.20332434855044682], [0.989430945024544, 0.9666421065756331, 1.0000000000000002, 0.42191145178506073, -0.3958747362363002, 0.13589434178030052], [0.2930896891846366, 0.5456522238183051, 0.42191145178506073, 0.9999999999999999, 0.04838845141957373, -0.48474965866401915], [-0.3825713926993862, -0.16369253883384927, -0.39587473623630026, 0.04838845141957373, 1.0, 0.5048669030247842], [0.25361791248328314, 0.2033243485504468, 0.13589434178030052, -0.48474965866401915, 0.5048669030247842, 0.9999999999999999]]`; cột thiếu `[{"contrast": "BLEND_01-S", "metric": "pq"}, {"contrast": "BLEND_02-S", "metric": "pq"}, {"contrast": "M1-S", "metric": "pq"}]`.
- `c3-v33-reference28-fast-r1`: n=4; cột `[{"contrast": "Cv_FLOAT-S", "metric": "mel_ssim"}, {"contrast": "Cv_FLOAT-S", "metric": "mmsnr"}]`; covariance `[[0.0009316091057434233, 0.014663061695279499], [0.014663061695279499, 0.6595803111035665]]`; correlation `[[1.0, 0.5915261627483541], [0.5915261627483541, 1.0]]`; cột thiếu `[{"contrast": "Cv_FLOAT-S", "metric": "pq"}]`.

Đây là biến thiên giữa nguồn của baseline proxy, chưa phải repeat/numerical noise. Các bootstrap SD bằng 0 được giữ và đếm trong `zero_sd_bootstrap_draws`; draw undefined và missingness không bị loại âm thầm.

Joint-GO, whole-functional FAD và matched-PQ chưa ước lượng. Cần bổ sung PQ/full, mở rộng nguồn DEV_FIT theo thứ tự đã khóa và có vector hiệu thực/covariance cho simulation toàn quy tắc. Ở true effect đúng mean threshold, không hứa 80% GO chỉ bằng tăng n. FAD phải tính lại functional theo source draws; matched-PQ phải nội suy lại target và alpha trong mỗi draw.

Đề xuất hành động là hoàn thiện full endpoint và E0 trên DEV_FIT trước khi C1 quyết panel. POWER_RESERVE, DEV_GATE, CONFIRM và OFFICIAL chưa được dùng; không đổi membership hoặc margin. Đây không phải chứng nhận metric đầy đủ hay kết luận efficacy IAD.
