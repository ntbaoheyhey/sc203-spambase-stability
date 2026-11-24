# E0 v33 — ước lượng ban đầu trên DEV_FIT

Đã có PARTIAL_E0 cho các contrast baseline dưới đây; chưa đủ căn cứ khóa G1 hoặc phân bổ panel. Các số chỉ được định dạng lại từ kết quả Kaggle đã kiểm binding; không tính thống kê trên Mac.

Kết quả: `outputs/lanes/c3/jobs/c3-v33-e0-reference-full-r1/collected/c3-v33-e0/result.json`; SHA256 `31dfe57800ecc848472a4261efda0d692162e73e99cff534f94caf657ffda4d6`. Receipt: `outputs/lanes/c3/provenance/c3-v33-e0-reference-full-r1_verified.json`. Kernel private: `vanthinhh/sc203-c3-v33-e0-reference-full-r1`, version 1.

Split lock `6ad25f1cb7d886edb7010421208c6a81cb4cdd92bb7aa6b7bfc6f63e1308f571`. Scorer API `c3-v33-devfit-v1.1`, numerical pin `aa1b21ce3106d75e6d771af9cf671dc9d2008ecc`. Đầu vào score và source hashes giữ trong JSON. Cv_FLOAT là D(E(X)), không phải C_ORACLE_ROUNDTRIP=D(E(C)); S là author PCM16 reload. Mọi contrast bên dưới có chiều candidate − S.

Đơn vị độc lập là nguồn: trung bình đều các variant có cặp trong nguồn, rồi trung bình đều nguồn. Trong từng nhóm/loại chỉ lấy variant đủ điều kiện; nhóm/loại đồng xuất hiện có thể dùng chung nguồn, không cộng các n thành tổng độc lập. Bootstrap percentile 95%, 10.000 draw, seed 20261120; các endpoint có cùng membership dùng cùng chỉ số nguồn.

## Endpoint toàn bộ nguồn

| Contrast | Metric | n nguồn / variant có cặp | Mean delta [CI95] | Paired SD [CI95] |
|---|---|---:|---|---|
| Cv_FLOAT-S | mel_ssim | 4 / 28 | -0.0621859 [-0.0883574; -0.0360144] | 0.0305223 [0.000551443; 0.0332353] |
| Cv_FLOAT-S | mmsnr | 4 / 28 | -3.28476 [-3.8326; -2.47782] | 0.812148 [0.0589494; 0.976069] |
| Cv_FLOAT-S | pq | 4 / 28 | -0.679323 [-0.932318; -0.375273] | 0.309133 [0.000889182; 0.37166] |

## n để đạt power phát hiện 80%, chưa phải joint GO

One-sided paired noncentral-t, giả định hiệu nguồn độc lập và phân phối chuẩn. Mel-SSIM phát hiện true delta +0,03 so với null 0; Multi-Mel-SNR phát hiện +0,5 dB so với 0. PQ dùng raw scale, NI margin −0,05 và true delta giả định 0. Ba alpha chỉ là sensitivity lập kế hoạch, không tự bảo đảm FWER hoặc cho phép dùng lại gate.

| Contrast | Metric | n tại α=0,05 | n tại α=0,0125 | n tại α=0,003125 | n từ hai biên CI của SD, α=0,0125 |
|---|---|---:|---:|---:|---|
| Cv_FLOAT-S | mel_ssim | 8 | 13 | 18 | 2, 15 |
| Cv_FLOAT-S | mmsnr | 18 | 28 | 38 | 3, 39 |
| Cv_FLOAT-S | pq | 238 | 366 | 493 | 2, 528 |

CI của SD và n từ hai biên chỉ mô tả độ nhạy, không là CI đã hiệu chuẩn cho n cần. JSON giữ thêm SD ×0,5/1/1,5/2 và các scenario PQ true delta −0,04/−0,025/0/+0,025 khi PQ có số. Với 2–4 nguồn, bootstrap có thể suy biến và rất lạc quan; không lấy những n nhỏ này làm panel chính thức.

## Coverage theo 5 nhóm, 19 loại và vocal

Các ô thiếu giữ nguyên, không được thay bằng 0. n/variant là số có cặp theo từng metric; mẫu số eligible và danh sách missing nằm trong JSON. Với một nguồn chỉ có mean mô tả, không có SD/CI/power.

| Contrast | Phân tầng | Metric | n / variant có cặp | Mean [CI95] | SD [CI95] | n80 tại α=0,0125 |
|---|---|---|---:|---|---|---:|
| Cv_FLOAT-S | group: Amplitude | mel_ssim | 4 / 14 | -0.0645594 [-0.0940682; -0.0350506] | 0.0371835 [0.0078036; 0.0440498] | 18 |
| Cv_FLOAT-S | group: Amplitude | mmsnr | 4 / 14 | -3.03838 [-4.12876; -1.94799] | 1.36988 [0.225072; 1.62832] | 74 |
| Cv_FLOAT-S | group: Amplitude | pq | 4 / 14 | -0.669695 [-1.31001; -0.202169] | 0.661691 [0.0874734; 0.801602] | 1668 |
| Cv_FLOAT-S | group: Dynamics | mel_ssim | 3 / 6 | -0.0629571 [-0.125528; -0.0272816] | 0.0543658 [0; 0.0567228] | 34 |
| Cv_FLOAT-S | group: Dynamics | mmsnr | 3 / 6 | -4.49131 [-6.5611; -3.13383] | 1.82129 [0; 1.97873] | 129 |
| Cv_FLOAT-S | group: Dynamics | pq | 3 / 6 | -0.66883 [-1.30857; -0.31501] | 0.555068 [0; 0.573631] | 1174 |
| Cv_FLOAT-S | group: EQ | mel_ssim | 4 / 14 | -0.0708224 [-0.112072; -0.0295729] | 0.0476465 [0.000437252; 0.0484581] | 27 |
| Cv_FLOAT-S | group: EQ | mmsnr | 4 / 14 | -3.38624 [-4.32218; -2.29798] | 1.26417 [0.0848693; 1.54346] | 64 |
| Cv_FLOAT-S | group: EQ | pq | 4 / 14 | -0.497678 [-0.745134; -0.268327] | 0.300892 [0.00672269; 0.365794] | 347 |
| Cv_FLOAT-S | group: Reverb | mel_ssim | 3 / 6 | -0.0713752 [-0.140748; -0.0321481] | 0.0602501 [0; 0.0627003] | 41 |
| Cv_FLOAT-S | group: Reverb | mmsnr | 3 / 6 | -1.43402 [-2.4013; -0.809562] | 0.849447 [0; 0.918993] | 31 |
| Cv_FLOAT-S | group: Reverb | pq | 3 / 6 | -1.31369 [-2.41757; -0.281526] | 1.06983 [0; 1.23325] | 4355 |
| Cv_FLOAT-S | group: Stereo | mel_ssim | 2 / 4 | -0.0739718 [-0.150227; 0.00228312] | 0.107841 [0; 0.107841] | 126 |
| Cv_FLOAT-S | group: Stereo | mmsnr | 2 / 4 | -2.16747 [-2.2661; -2.06884] | 0.139479 [0; 0.139479] | 4 |
| Cv_FLOAT-S | group: Stereo | pq | 2 / 4 | -0.339498 [-0.472068; -0.206928] | 0.187482 [0; 0.187482] | 137 |
| Cv_FLOAT-S | type: airy | mel_ssim | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: airy | mmsnr | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: airy | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: big | mel_ssim | 1 / 1 | -0.0394314 — | — — | — |
| Cv_FLOAT-S | type: big | mmsnr | 1 / 1 | -1.09975 — | — — | — |
| Cv_FLOAT-S | type: big | pq | 1 / 1 | -1.01959 — | — — | — |
| Cv_FLOAT-S | type: boom | mel_ssim | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: boom | mmsnr | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: boom | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: bright | mel_ssim | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: bright | mmsnr | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: bright | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: clarity | mel_ssim | 1 / 3 | -0.125719 — | — — | — |
| Cv_FLOAT-S | type: clarity | mmsnr | 1 / 3 | -4.15216 — | — — | — |
| Cv_FLOAT-S | type: clarity | pq | 1 / 3 | -1.12695 — | — — | — |
| Cv_FLOAT-S | type: clip | mel_ssim | 4 / 9 | -0.0660284 [-0.0944965; -0.0364784] | 0.0364933 [0.00726782; 0.0436687] | 17 |
| Cv_FLOAT-S | type: clip | mmsnr | 4 / 9 | -3.89024 [-5.97087; -1.96666] | 2.52868 [0.0360218; 3.07564] | 246 |
| Cv_FLOAT-S | type: clip | pq | 4 / 9 | -1.10175 [-1.59044; -0.613046] | 0.5993 [0.118994; 0.696183] | 1369 |
| Cv_FLOAT-S | type: comp | mel_ssim | 3 / 4 | -0.0769441 [-0.125528; -0.044001] | 0.0429553 [0; 0.0470699] | 23 |
| Cv_FLOAT-S | type: comp | mmsnr | 3 / 4 | -6.43975 [-11.4466; -3.779] | 4.33892 [0; 4.4269] | 719 |
| Cv_FLOAT-S | type: comp | pq | 3 / 4 | -0.659982 [-1.30857; -0.284267] | 0.56404 [0; 0.59138] | 1213 |
| Cv_FLOAT-S | type: dark | mel_ssim | 1 / 1 | -0.0103881 — | — — | — |
| Cv_FLOAT-S | type: dark | mmsnr | 1 / 1 | -1.56039 — | — — | — |
| Cv_FLOAT-S | type: dark | pq | 1 / 1 | 0.0713277 — | — — | — |
| Cv_FLOAT-S | type: mic | mel_ssim | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: mic | mmsnr | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: mic | pq | 0 / 0 | — — | — — | — |
| Cv_FLOAT-S | type: mix | mel_ssim | 2 / 3 | -0.0304343 [-0.0360038; -0.0248648] | 0.00787643 [0; 0.00787643] | 4 |
| Cv_FLOAT-S | type: mix | mmsnr | 2 / 3 | -1.6203 [-2.72122; -0.519374] | 1.55694 [0; 1.55694] | 95 |
| Cv_FLOAT-S | type: mix | pq | 2 / 3 | -0.796122 [-1.46435; -0.127892] | 0.945019 [0; 0.945019] | 3398 |
| Cv_FLOAT-S | type: mud | mel_ssim | 2 / 3 | -0.0455913 [-0.0635641; -0.0276185] | 0.0254174 [0; 0.0254174] | 10 |
| Cv_FLOAT-S | type: mud | mmsnr | 2 / 3 | -3.73394 [-4.01622; -3.45166] | 0.399203 [0; 0.399203] | 9 |
| Cv_FLOAT-S | type: mud | pq | 2 / 3 | -1.16779 [-2.02353; -0.312056] | 1.2102 [0; 1.2102] | 5571 |
| Cv_FLOAT-S | type: punch | mel_ssim | 2 / 2 | -0.010691 [-0.0108197; -0.0105623] | 0.000181977 [0; 0.000181977] | 2 |
| Cv_FLOAT-S | type: punch | mmsnr | 2 / 2 | -1.92481 [-2.17403; -1.67559] | 0.352452 [0; 0.352452] | 8 |
| Cv_FLOAT-S | type: punch | pq | 2 / 2 | -0.362232 [-0.378713; -0.345752] | 0.0233072 [0; 0.0233072] | 5 |
| Cv_FLOAT-S | type: real | mel_ssim | 1 / 1 | -0.140748 — | — — | — |
| Cv_FLOAT-S | type: real | mmsnr | 1 / 1 | -1.09119 — | — — | — |
| Cv_FLOAT-S | type: real | pq | 1 / 1 | -2.41757 — | — — | — |
| Cv_FLOAT-S | type: small | mel_ssim | 1 / 1 | -0.0516807 — | — — | — |
| Cv_FLOAT-S | type: small | mmsnr | 1 / 1 | -1.76147 — | — — | — |
| Cv_FLOAT-S | type: small | pq | 1 / 1 | -0.588793 — | — — | — |
| Cv_FLOAT-S | type: stereo | mel_ssim | 2 / 4 | -0.0739718 [-0.150227; 0.00228312] | 0.107841 [0; 0.107841] | 126 |
| Cv_FLOAT-S | type: stereo | mmsnr | 2 / 4 | -2.16747 [-2.2661; -2.06884] | 0.139479 [0; 0.139479] | 4 |
| Cv_FLOAT-S | type: stereo | pq | 2 / 4 | -0.339498 [-0.472068; -0.206928] | 0.187482 [0; 0.187482] | 137 |
| Cv_FLOAT-S | type: vocal | mel_ssim | 1 / 1 | -0.159705 — | — — | — |
| Cv_FLOAT-S | type: vocal | mmsnr | 1 / 1 | -3.04649 — | — — | — |
| Cv_FLOAT-S | type: vocal | pq | 1 / 1 | 1.47343 — | — — | — |
| Cv_FLOAT-S | type: volume | mel_ssim | 4 / 5 | -0.0533247 [-0.0972441; -0.0231313] | 0.0433863 [0.000167216; 0.0515871] | 23 |
| Cv_FLOAT-S | type: volume | mmsnr | 4 / 5 | -1.66926 [-2.27523; -1.06328] | 0.702567 [0.0364718; 0.739702] | 22 |
| Cv_FLOAT-S | type: volume | pq | 4 / 5 | -0.0653815 [-0.800046; 0.837013] | 0.939301 [0.0917058; 1.13108] | 3357 |
| Cv_FLOAT-S | type: warm | mel_ssim | 1 / 1 | -0.0394314 — | — — | — |
| Cv_FLOAT-S | type: warm | mmsnr | 1 / 1 | -1.09975 — | — — | — |
| Cv_FLOAT-S | type: warm | pq | 1 / 1 | -1.01959 — | — — | — |
| Cv_FLOAT-S | type: xband | mel_ssim | 3 / 5 | -0.0538966 [-0.0926939; -0.0343883] | 0.0335996 [0; 0.0336628] | 15 |
| Cv_FLOAT-S | type: xband | mmsnr | 3 / 5 | -3.84742 [-4.78939; -2.29446] | 1.35505 [0; 1.44045] | 73 |
| Cv_FLOAT-S | type: xband | pq | 3 / 5 | -0.494576 [-0.70842; -0.211154] | 0.25583 [0; 0.287097] | 252 |
| Cv_FLOAT-S | vocal_label: instrumental | mel_ssim | 2 / 14 | -0.0593017 [-0.087806; -0.0307975] | 0.0403111 [0; 0.0403111] | 20 |
| Cv_FLOAT-S | vocal_label: instrumental | mmsnr | 2 / 14 | -3.71671 [-3.9485; -3.48491] | 0.327806 [0; 0.327806] | 7 |
| Cv_FLOAT-S | vocal_label: instrumental | pq | 2 / 14 | -0.493049 [-0.72949; -0.256608] | 0.334378 [0; 0.334378] | 428 |
| Cv_FLOAT-S | vocal_label: vocal | mel_ssim | 2 / 14 | -0.0650701 [-0.0889089; -0.0412313] | 0.0337131 [0; 0.0337131] | 15 |
| Cv_FLOAT-S | vocal_label: vocal | mmsnr | 2 / 14 | -2.85282 [-3.60281; -2.10282] | 1.06066 [0; 1.06066] | 46 |
| Cv_FLOAT-S | vocal_label: vocal | pq | 2 / 14 | -0.865598 [-0.999927; -0.731268] | 0.189971 [0; 0.189971] | 140 |

## Covariance và phạm vi còn thiếu

Covariance/correlation giữ đúng thứ tự cột, chỉ trên cùng nguồn và cùng variant giữa mọi cột được đưa vào. Không bù PQ thiếu, không coi covariance baseline là variance IAD. Các ma trận toàn nguồn trong kết quả:

- `c3-v33-reference28-full-r3`: n=4; cột `[{"contrast": "Cv_FLOAT-S", "metric": "mel_ssim"}, {"contrast": "Cv_FLOAT-S", "metric": "mmsnr"}, {"contrast": "Cv_FLOAT-S", "metric": "pq"}]`; covariance `[[0.0009316092197696262, 0.01466297699201448, 0.003074539782052655], [0.01466297699201448, 0.6595845586846416, -0.13790803348188968], [0.003074539782052655, -0.13790803348188968, 0.09556338573029569]]`; correlation `[[1.0, 0.5915208048710291, 0.3258498038139225], [0.5915208048710291, 1.0, -0.5492986878996908], [0.3258498038139224, -0.5492986878996908, 0.9999999999999998]]`; cột thiếu `[]`.

Đây là biến thiên giữa nguồn của baseline proxy, chưa phải repeat/numerical noise. Các bootstrap SD bằng 0 được giữ và đếm trong `zero_sd_bootstrap_draws`; draw undefined và missingness không bị loại âm thầm.

Joint-GO, whole-functional FAD và matched-PQ chưa ước lượng. PQ chỉ có số ở những ô ghi n dương; cần bổ sung các endpoint còn thiếu, mở rộng nguồn DEV_FIT theo thứ tự đã khóa và có vector hiệu thực/covariance cho simulation toàn quy tắc. Ở true effect đúng mean threshold, không hứa 80% GO chỉ bằng tăng n. FAD phải tính lại functional theo source draws; matched-PQ phải nội suy lại target và alpha trong mỗi draw.

Đề xuất hành động là hoàn thiện full endpoint và E0 trên DEV_FIT trước khi C1 quyết panel. POWER_RESERVE, DEV_GATE, CONFIRM và OFFICIAL chưa được dùng; không đổi membership hoặc margin. Đây không phải chứng nhận metric đầy đủ hay kết luận efficacy IAD.
