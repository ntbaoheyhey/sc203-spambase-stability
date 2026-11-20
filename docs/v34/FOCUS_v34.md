C1 khóa bốn loại lỗi `dark`, `xband`, `comp`, `volume` và panel vocal theo nhãn nguồn upstream.

# Tập FOCUS v34

**LOCKED**. Năm tiêu chí bên dưới đã được commit tại `2b1630a6415fa5205313e5c30f43655da851fa54` trước khi chọn. Commit khóa là `0096927e2665a03bf21786d93b3a0c1c21c72ce6`, đã báo cho C2, C3 và C4 bằng INFO C1-084.

## Tiêu chí đã viết trước

1. **SonicMaster còn yếu.** Trên cùng nguồn, dùng khoảng cách giữa S và C qua độ hụt Mel-SSIM (1 − Mel-SSIM) và LSD. Khoảng cách lớn ở cả hai thước đo làm tăng ưu tiên. Đọc thêm chênh lệch Multi-Mel-SNR giữa các đầu ra cùng so với C. SNR khi sai số bằng 0 không cho một mốc hữu hạn để trừ.
2. **Phần lỗi có thể đến từ VAE.** So khoảng cách đến C của vòng mã hóa sạch D(E(C)) với khoảng cách S đến C trên cùng nguồn. Chỉ báo tỷ số khi mẫu số dương. Tỷ số mô tả độ lớn, không phân rã nguyên nhân. Nếu arm do C3 giao là Cv_FLOAT = D(E(X)), ghi đúng tên, đối chiếu thêm X và dùng Phase R để chỉ rõ phần quy nguyên nhân còn chưa xác định.
3. **Thông tin còn trong X.** Ưu tiên gain, bộ lọc có đáp ứng khác 0, nén đơn điệu ngoài vùng bão hòa hoặc phép trộn stereo đủ hạng. Cũng xét các loại mà X gần C hơn S. Đối chiếu với phép sinh thực tế để nhận diện xóa dải tần, mất kênh, clipping và tham số chưa biết.
4. **Liên hệ giọng hát.** Với từng loại, nêu cơ chế có thể đổi âm sắc, mức giọng so với nền hoặc tạo méo tiếng. Robot, chìm và rè là câu hỏi của nhóm. Panel vocal dùng nhãn nguồn upstream.
5. **Số nguồn.** Đếm source ID riêng có ít nhất một biến thể chỉ mang loại lỗi đó trong DEV_FIT32, DEV_GATE và CONFIRM. Báo cả ba số. Tối thiểu ba nguồn thăm dò để tránh chọn một trường hợp cá biệt, và phải có nguồn ở cả hai tập sau. Cỡ mẫu đủ cho suy luận G1 được xét riêng bằng E0.

Trong số loại đủ nguồn, chọn 3–5 loại có bằng chứng cho các tiêu chí trên. Khi hai loại có căn cứ tương đương, ưu tiên loại phủ nhiều nguồn hơn, sau đó ưu tiên cơ chế khác nhau. Phân biệt bằng chứng đo theo loại, tính khả nghịch có điều kiện và bằng chứng VAE toàn tập từ Phase R. Quần thể G1 là hợp các nguồn FOCUS và nguồn vocal, mỗi nguồn chỉ có một trọng số. Chỉ đọc nhãn manifest của DEV_GATE và CONFIRM để đếm. Outcome từ các tập đó, test60, OFFICIAL và bảng IAD theo loại nằm ngoài dữ liệu chọn FOCUS.

## Bằng chứng dùng để chọn

Bốn nguồn E2 và 28 nguồn DEV_FIT196 tạo thành DEV_FIT32, mỗi nguồn có bảy biến thể. Đối với phân tích theo loại, chỉ dùng hàng có đúng một nhãn loại và cờ hidden clipping bằng false. Từ các điểm baseline do C3 xuất, C1 lấy trung bình các hàng đủ điều kiện trong nguồn, sau đó lấy trung bình đều theo nguồn. Bảng dưới là thăm dò. C3 chưa giao CI95 cho đúng các ô đơn lỗi này tại thời điểm khóa. Các số n ở DEV_GATE và CONFIRM đếm từ nhãn split, chưa chấm âm thanh.

| Loại | n FIT32 / GATE / CONFIRM | Mel-SSIM của S / X / M1 | LSD của S / X, dB | Độ hụt Mel-SSIM của Cv sạch chia cho độ hụt của S, trên cùng nguồn | Lý do chọn |
|---|---:|---:|---:|---:|---|
| `dark` | 8 / 40 / 92 | 0,658 / 0,939 / 0,961 | 14,31 / 7,29 | 0,995 (n=1) | High-shelf tăng treble, có thể bù khi biết đáp ứng và còn headroom. X giữ chi tiết phổ liên quan phụ âm và âm xát. |
| `xband` | 8 / 84 / 185 | 0,677 / 0,908 / 0,928 | 11,91 / 7,64 | 0,915 (n=2) | Nhiều bộ lọc peaking có gain hữu hạn làm đổi âm sắc trên nhiều dải, kể cả dải có formant. M1 tận dụng được phần phổ còn trong X. |
| `comp` | 5 / 85 / 185 | 0,672 / 0,894 / 0,830 | 14,46 / 12,21 | 0,993 (n=1) | Nén có attack, release và makeup gain. Envelope còn thông tin về giọng và nền. Score Multi-Mel-SNR của S cao hơn X dù Mel-SSIM thấp hơn, cho thấy hai endpoint trả lời khác nhau. |
| `volume` | 17 / 54 / 113 | 0,651 / 0,915 / 0,915 | 14,58 / 34,37 | 0,936 (n=2) | Gain tác động toàn mix. X giữ hình dạng phổ nhưng peak chuẩn hóa làm mức tuyệt đối mơ hồ. LSD của X bất lợi nên cần kiểm người giải mã có sao chép lỗi mức âm hay không. |

Cv sạch là D(E(C)). Tỷ số là (1 − Mel-SSIM của Cv sạch) / (1 − Mel-SSIM của S), sử dụng đúng các nguồn E2 có cả hai đầu ra và biến thể đủ điều kiện. Các tỷ số có n rất nhỏ, chưa có CI95 do C3 cung cấp cho estimand này. Đây là bằng chứng thăm dò cho tiêu chí (b). Cv_FLOAT = D(E(X)) được giữ riêng. Phase R trên 100 nguồn TRAIN cũng cho thấy suy giảm qua vòng codec trên C. Bảng 1–2 của SonicMaster đo sai số thuộc tính riêng, trong đó “reconstructed input” đi qua codec từ đầu vào lỗi. Thang của mỗi cột khác nhau. [Phase R, phần TRAIN](../v22/PHASE_R_FINAL.md) · [SonicMaster, Bảng 1–2](https://arxiv.org/html/2508.03448v1)

Bản khóa dùng kết quả C3 tại `a99d300362`, các job `c3-v33-blend-m1-fast-r1` và `c3-v33-blend-m1-p002` đến `p008-fast-r1` trong `outputs/lanes/c3/jobs/`, phần `collected/c3-v33-devfit-scores/result.json`. Vòng codec sạch được lấy bằng điều kiện arm bằng đúng `C_ORACLE_ROUNDTRIP` trong bảng điểm E2, trước khi chiếu sang các cột loại/metric. Bảng lựa chọn chỉ dùng baseline. C3 giữ kết quả IAD theo loại tới khi nhận SHA khóa. [Điểm nền E2](../../outputs/lanes/c3/jobs/c3-v33-blend-m1-fast-r1/collected/c3-v33-devfit-scores/result.json) · [Split và nhãn nguồn](../../outputs/lanes/c3/splits_v33/lock.json)

## Quần thể và những loại còn lại

Trong DEV_FIT32 có 26 nguồn mang ít nhất một loại FOCUS đủ điều kiện và 17 nguồn vocal, 15 nguồn thuộc cả hai. **Hợp có 28 nguồn.** DEV_GATE có 207 + 155 − 106 = **256** nguồn đủ điều kiện, CONFIRM có 429 + 306 − 213 = **522**. Đây là lượng nguồn có thể dùng. Cỡ mẫu của từng lần mở G1 do E0 xác định. Với endpoint fidelity/PQ của quần thể chính, mỗi nguồn lấy hợp các hàng FOCUS đủ điều kiện và, nếu là nguồn vocal, cả bảy hàng panel. Hàng trùng chỉ tính một lần trước khi lấy trung bình theo nguồn. Endpoint vocal luôn báo riêng theo separator.

| Loại để mô tả | n FIT32 / GATE / CONFIRM | Lý do |
|---|---:|---|
| airy | 5 / 31 / 50 | Shelf cao hẹp, trùng phần lớn cơ chế của dark, độ phủ thấp hơn. |
| bright | 3 / 34 / 74 | Cùng tần số shelf với dark, ít nguồn thăm dò hơn. |
| boom | 4 / 31 / 61 | Shelf bass liên quan nhiều đến nền trầm, liên hệ giọng gián tiếp hơn. |
| warm | 2 / 40 / 72 | Dưới ba nguồn FIT32. |
| mud | 2 / 33 / 93 | Dưới ba nguồn. Code phát hành dùng đầu ra bandpass. |
| clarity | 4 / 44 / 93 | Low-pass triệt dải cao, phép nghịch đảo dễ khuếch đại nhiễu. |
| mic | 7 / 46 / 125 | IR microphone chưa biết, độ ổn định của phép bù tùy IR. |
| vocal | 3 / 32 / 54 | Trong mã công khai, kết quả bandstop được gán cho out_audio nhưng lệnh ghi FLAC dùng audio. Chưa xác định pin tạo dữ liệu đã phát hành. Panel vocal độc lập với nhãn loại này. |
| punch | 4 / 67 / 115 | Cơ chế thích ứng theo quá độ, trùng nhóm động học với comp và có ít nguồn hơn. |
| small | 2 / 35 / 80 | Dưới ba nguồn, cần ước lượng đáp ứng phòng. |
| big | 1 / 42 / 76 | Một nguồn thăm dò. |
| mix | 3 / 80 / 141 | Nghịch đảo không ổn định khi thiếu đáp ứng của phòng. |
| real | 9 / 81 / 143 | S yếu nhưng tiếng vang chồng lấn và RIR chưa biết hạn chế khôi phục. |
| clip | 18 / 115 / 211 | Nhiều giá trị đỉnh sạch cho cùng một giá trị sau khi cắt. |
| stereo | 10 / 116 / 255 | Generator cộng hai kênh rồi nhân bản. Thành phần side mất đi dù Mel-SSIM của X cao. |

Liên hệ với robot, chìm và rè là giả thuyết cơ chế. Điểm spectral hoặc nhãn vocal upstream chưa phải đánh giá nghe. Các ràng buộc của gain, shelf, bandpass, nhánh vocal và phép cộng kênh đã được đối chiếu trực tiếp. [Hàm DSP](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/deg_functions.py) · [Trình sinh và ghi FLAC](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/degrade_final.py)

## Bổ sung sau khóa, 21/11/2026

C3-v34-006 đã giao CI95 theo đúng mask đơn lỗi của commit 0096927e26. Bảng này bổ sung độ bất định cho số baseline đã dùng.

| Loại | n nguồn | Mel-SSIM của S [CI95] | Mel-SSIM của X [CI95] | LSD của S, dB [CI95] |
|---|---:|---:|---:|---:|
| dark | 8 | 0.658 [0.617, 0.705] | 0.939 [0.905, 0.967] | 14.310 [12.684, 15.984] |
| xband | 8 | 0.677 [0.642, 0.733] | 0.908 [0.876, 0.940] | 11.913 [10.892, 13.213] |
| comp | 5 | 0.672 [0.627, 0.722] | 0.894 [0.850, 0.930] | 14.464 [11.887, 17.110] |
| volume | 17 | 0.651 [0.616, 0.690] | 0.915 [0.876, 0.948] | 14.576 [13.463, 15.712] |

Nguồn C3 theo cùng mask đã khóa. [Điểm và CI95](../../outputs/lanes/c3/devfit32_v34/focus_scores.csv)
