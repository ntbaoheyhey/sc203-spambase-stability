# E0 tham chiếu full: bổ sung PQ trên bốn nguồn

C4 đã kiểm độc lập bản bổ sung E0 của C3; đây là mô tả biến thiên giữa bốn nguồn DEV_FIT, chưa là độ nhiễu lặp của metric, variance của IAD hoặc căn cứ chốt panel cổng.

Kết quả tại C3 commit `2660ea5c0103021e97723e6d0155a6d072f7b6c3`, private version 1 `vanthinhh/sc203-c3-v33-e0-reference-full-r1`, result SHA256 `31dfe57800ecc848472a4261efda0d692162e73e99cff534f94caf657ffda4d6`. C4 đã đọc lại private/source/version/result qua API, kiểm mọi input của package tại submission commit, split lock và các identity của bảng. Script: `scripts/lanes/c4/intake_v33_e0_reference_full.py`; bằng chứng và bản sao: `outputs/lanes/c4/scores/v33_e0_reference_full/`.

Bản bổ sung có 81 bảng, 27 bảng covariance và 159 hàng hiệu theo nguồn. Nó dùng đúng full-reference result `eb5a058571c903109227de027f3d902540fe09bb4478292dabfe4908881ca628` mà C4 đã tiếp nhận, cùng 28 cặp từ các nguồn 1184762, 1290444, 1492585, 1683638. Giữ riêng E0 cũ 324 bảng; không coi hai báo cáo trên cùng nguồn là hai bộ bằng chứng độc lập.

| Cv_FLOAT − S | n nguồn / cặp | Mean delta [CI95] | SD giữa nguồn [CI95] |
|---|---:|---|---|
| mel_ssim | 4 / 28 | -0.0621859 [-0.0883574; -0.0360144] | 0.0305223 [0.000551443; 0.0332353] |
| mmsnr | 4 / 28 | -3.28476 [-3.8326; -2.47782] | 0.812148 [0.0589494; 0.976069] |
| pq | 4 / 28 | -0.679323 [-0.932318; -0.375273] | 0.309133 [0.000889182; 0.37166] |

Các số và CI ở bảng được chép từ kết quả Kaggle của C3, không tính lại trên Mac. Bootstrap theo nguồn, 10.000 draw, seed 20261120; CI95 percentile. Các ô có dưới hai nguồn giữ thiếu SD/CI/power, không thay bằng 0. Bốn nguồn có thể cho CI quá lạc quan.

Với PQ, mô hình power one-sided paired noncentral-t của C3 cho n80 lần lượt 238, 366, 493 tại alpha 0,05; 0,0125; 0,003125, dưới giả định true delta bằng 0 và NI margin −0,05. Đây chỉ là sensitivity lập kế hoạch từ proxy Cv_FLOAT − S, không bảo đảm joint-GO, kiểm soát FWER hoặc cho phép tái dùng gate. C1 sở hữu quyết định panel và luật cổng.

Full-reference vẫn `FULL_INCOMPLETE`: vocal supplement chưa ghép và FAD toàn cohort chưa tính. BLEND/M1 full, DFT0, POST và D3 cần các kết quả riêng từ C3. Không chọn alpha hoặc w, không suy Pareto, không dùng DEV_GATE/CONFIRM/OFFICIAL. Công việc này phục vụ H-B, H-0 và R0 trong CLAIMS_MAP; không mở arm mới.
