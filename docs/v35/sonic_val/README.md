# Phát hành SonicMaster VAL

**Mẫu đánh giá hiện hành theo C1-186 có 303 bài / 2.121 biến thể.** Trong đó 275 bài / 1.562 biến thể đủ điều kiện FOCUS/vocal và 211 bài / 1.477 biến thể có giọng. C1-233 đã chọn SCNet-small trên 24 bài riêng. H-C1 gốc với đầu vào HTDemucs là cấu hình dùng để so với blend trên mẫu đánh giá. [Manifest đánh giá có định vị từng hàng](evaluation_c1_186.jsonl) · [Quyết định về bốn bản thu](#c1-186--quần-thể-đánh-giá-sau-đối-chiếu-bản-thu)

## Kết quả đánh giá sau C1-233

C3-C1-233-QUARTET-E001-C1 đã xác minh bốn phiên bản X/C/Cv/S, sàn và phép so giọng E001 từ chín luồng gốc. Worker private v1 146959314 khớp 55.536 hàng thành viên và tái lập 1.458 trung bình hoặc cận CI từ 2.406 bản ghi quartet, cùng 10.193 thành phần được kiểm cho phép so phương pháp. Ba bộ tách đo cùng 115 bài/802 biến thể trên 211 bài/1.477 biến thể vocal. Mỗi bộ dùng z(C) của mình. Trong nhóm có ghi công, 113 bài/788 biến thể thuộc 111 trong 196 nghệ sĩ. [432 hàng khoanh vùng](../../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/localisation.csv) · [54 hàng sàn](../../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/floors.csv) · [Kiểm từ bản gốc](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-c1-233-vocal-k4-r1/check.json)

A = d(z(Cv), z(C)) và B = d(z(S), z(Cv)). Khi cân đều bài, A − B lần lượt là −0,1211 với HTDemucs, −0,1072 với SCNet-small và −0,1121 với Mel-Band RoFormer KJ. Cả ba CI95 đều âm theo bài và theo nghệ sĩ. Trên 98 biến thể đơn FOCUS của 72 bài, cả ba CI95 chuyển sang dương. Hiệu khoảng cách tới z(C) ở S trừ ở X có CI95 chứa 0 trên toàn bộ mẫu đã đo. Khi tách theo lỗi đơn, CI95 này dương với EQ tối, âm với nén và âm lượng, chứa 0 với EQ đa dải ở cả hai cách cân. [Mức, hiệu và CI95 theo panel](../../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/localisation.csv)

### Khoảng cách hai chặng so với sàn bộ tách

Trên cùng 115 bài/802 biến thể vocal, HTDemucs đo A − F là 0,3510 [CI95 0,3027 đến 0,3922] và B − F là 0,4721 [0,4240 đến 0,5151] khi cân bài. Trên 72 bài/98 biến thể có đúng một lỗi FOCUS, hai hiệu lần lượt là 0,3574 [0,2893 đến 0,4161] và 0,2269 [0,1706 đến 0,2813]. SCNet-small và Mel-Band RoFormer KJ cho cùng thứ tự ở mỗi mẫu. Khi cân đều nghệ sĩ, hai mẫu giữ lần lượt 113 bài/788 biến thể/111 nghệ sĩ và 71 bài/97 biến thể/70 nghệ sĩ. Cả 24 CI95 mô tả đều dương.

C1-236 đặt phép so sau khi đã xem các trung bình riêng của A, B và F. C3-v35-118 ghép cùng mã biến thể và bốn SHA-256 X/C/Cv/S. Lượt CPU private v1 số 147022762 đối chiếu lại hai cách tính từ ba luồng gốc với 10.000 lượt lấy lại bài hoặc nghệ sĩ. [Bảng theo ba bộ tách và hai cách cân](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-c1-236-stage-floor-r1/stage_minus_floor.csv) · [Kết quả đối chiếu với các hàng gốc](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-c1-236-stage-floor-r1/status.json)

### H-C1 gốc và 16 mức blend tại cùng PQ

R11 dùng đủ 275 bài/1.562 biến thể thuộc FOCUS hoặc có giọng. Worker K4 private v1 146960315 đối chiếu 56 luồng gốc với manifest C1-186, khớp cả 30 hàng hiệu ghép và 15 hàng độ phủ. Trên đường trung bình cân đều bài, PQ của H-C1 là 7,5512, cùng PQ với blend ở α=0,2372. Hiệu H-C1 trừ blend là +0,0907 Mel-SSIM [CI95 +0,0843 đến +0,0975] và +0,2458 dB Multi-Mel-SNR [+0,1607 đến +0,3312]. Cân đều nghệ sĩ giữ 271 bài/1.534 biến thể/258 nghệ sĩ, cho PQ 7,5494, α=0,2374 và các hiệu +0,0897 [+0,0831 đến +0,0965] và +0,2353 dB [+0,1504 đến +0,3237]. Cả hai cách cân đều có 10.000/10.000 lượt giao. [R11 theo lỗi và trọng số](../../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/mixture_matched_r11.csv) · [Bản kiểm và nguồn](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-c1-233-r11-k4-r1/check.json)

EQ tối có hiệu Multi-Mel-SNR −2,2658 dB [−3,1968 đến −1,3330] trên 50 bài/55 biến thể và −2,3423 dB [−3,2765 đến −1,3984] trên 48 nghệ sĩ/48 bài/53 biến thể. Ở lỗi nén, 59 bài/64 biến thể của 59 nghệ sĩ thiếu giao tại trung bình. Chỉ 117/10.000 lượt theo bài và 101/10.000 theo nghệ sĩ có giao. Với EQ đa dải và âm lượng, mỗi đường trung bình có hai nghiệm. C3 chọn blend mạnh nhất theo endpoint sau khi tìm mọi nghiệm trong từng lượt. [Tất cả nghiệm, số lượt thiếu giao và CI có điều kiện](../../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/mixture_matched_r11.csv)

H-C1 với đầu vào HTDemucs và 16 mức blend giữ cùng đoạn, gain và PQ bản phối. Mỗi phép đo giọng ở E001 dùng cùng bộ tách để lấy giọng từ bản phối đã xử lý và giọng tham chiếu từ C. Trên 19 bài/126 biến thể/19 nghệ sĩ, PQ trung bình của H-C1 là 7,3808. Khoảng cách blend trừ H-C1 lần lượt là +0,0456, +0,0378 và +0,0489. Các CI95 có điều kiện đều dương khi cân bài và khi cân nghệ sĩ. Bảng dưới đếm lại giao trong 10.000 lượt cho từng cách cân. Một giá trị trung bình chỉ xác định khi PQ đích nằm trên đường blend của panel. [Điểm, mọi nghiệm, các CI95 và tỷ lệ thắng trên toàn bộ lượt](../../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/method_vocal_matched_e001.csv)

| Panel giọng E001 | Bài / biến thể / nghệ sĩ | PQ trung bình khớp ở α | Có giao / thiếu giao, theo bài | Có giao / thiếu giao, theo nghệ sĩ |
|---|---:|---:|---:|---:|
| Vocal E001 | 19 / 126 / 19 | 0,1834 | 9.973 / 27 | 9.975 / 25 |
| Một lỗi FOCUS | 7 / 9 / 7 | Chưa có giao | 142 / 9.858 | 130 / 9.870 |
| EQ tối | 1 / 1 / 1 | 0,5874 | 10.000 / 0 | 10.000 / 0 |
| EQ đa dải | 2 / 2 / 2 | Chưa có giao | 2.472 / 7.528 | 2.472 / 7.528 |
| Nén | 3 / 3 / 3 | Chưa có giao | 754 / 9.246 | 754 / 9.246 |
| Âm lượng | 3 / 3 / 3 | Chưa có giao | 2.626 / 7.374 | 2.573 / 7.427 |

### Độ chính xác quan sát trên VAL

C3-C1-233-OBSERVED-PRECISION-C1 đối chiếu các CI95 đã kiểm ở C3-v35-115 với các đích C1-187 ghi trước khi mở điểm. Nửa rộng bằng một nửa hiệu giữa cận trên và cận dưới, tính từ các cận chưa làm tròn. Với H-C1 so với blend, CI95 dùng các lượt bootstrap có giao PQ. [Thiết kế VAL](../SONIC_VAL_DESIGN.md) · [Các bảng và nguồn kiểm độc lập](../../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/SUMMARY.md)

| Phép so trên mẫu gộp | Đích nửa rộng CI95 | Nửa rộng khi cân bài | Nửa rộng khi cân nghệ sĩ |
|---|---:|---:|---:|
| A − B · HTDemucs | 0,025 | 0,0418 | 0,0419 |
| A − B · SCNet-small | 0,025 | 0,0379 | 0,0378 |
| A − B · Mel-Band RoFormer KJ | 0,025 | 0,0357 | 0,0363 |
| Bản phối · Mel-SSIM | 0,015 | 0,0066 | 0,0067 |
| Bản phối · Multi-Mel-SNR (dB) | 0,25 | 0,0853 | 0,0866 |
| Giọng E001 · HTDemucs | 0,025 | 0,0293 | 0,0291 |
| Giọng E001 · SCNet-small | 0,025 | 0,0297 | 0,0294 |
| Giọng E001 · Mel-Band RoFormer KJ | 0,025 | 0,0309 | 0,0304 |

Trên 115 bài/802 biến thể, cả ba CI95 cân bài của A − B nằm hoàn toàn dưới −0,05. Khi cân nghệ sĩ, phép khoanh vùng dùng 113 bài/788 biến thể của 111 nghệ sĩ. R11 có 275 bài/1.562 biến thể, hay 271 bài/1.534 biến thể của 258 nghệ sĩ khi cân nghệ sĩ. Cả 10.000 lượt ở mỗi cách cân đều có giao. Các CI95 của mức tăng Mel-SSIM đều nằm trên +0,03, trong khi các CI95 của mức tăng Multi-Mel-SNR đều nằm giữa 0 và +0,50 dB. Ở E001, cả ba khoảng theo bài đều dương và chứa mức lợi ích thiết kế +0,05 trên 19 bài/126 biến thể. Có 9.973 lượt theo bài và 9.975 lượt theo nghệ sĩ có giao trên 10.000. [Hiệu A − B](../../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/localisation.csv) · [Bản phối R11](../../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/mixture_matched_r11.csv) · [Giọng E001](../../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/method_vocal_matched_e001.csv)

## Quyết định C1-233 trên 24 bài chọn bộ tách

Cả ba bộ tách qua các bước PQ, ViSQOL và Mel-SSIM trên 504 bản phục hồi của lượt chất lượng. Để phân xử bằng thời gian, lượt đo riêng tạo mới 504 bản phục hồi trên cùng 24 bài và 168 biến thể cho mỗi bộ tách. C3 đối chiếu 504 bản ghi gốc, các định vị WAV và 72 hàng thời gian theo bài. C1 ghi quyết định ở `be6151a813` trước khi cho phép C3 giao các hiệu trên C1-186. Biến thể được chọn mang mã `IAD_PLABELS_VSTEM_SONIC_w0500__INPUT_SCNET_SMALL`. [Chín trung bình và CI95](../../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-scores-24-r2/paired.csv) · [Quyết định](selector_decision.json) · [Đối chiếu gốc của C3](../../../outputs/lanes/c3/sonic_val_v35/selector_timing_independent/r8_downstream_r1/verification.json)

| Bộ tách đầu vào | Phục hồi sau PR5 (giây) | PR5 và phục hồi (giây) | Giây / giây âm thanh |
|---|---:|---:|---:|
| HTDemucs | 2.051,262016262 | 4.247,183487560 | 0,842695136 |
| SCNet-small | 1.951,950554127 | 4.147,872025425 | 0,822990481 |
| Mel-Band RoFormer KJ | 4.160,736631829 | 6.356,658103127 | 1,261241687 |

Tổng của mỗi phương án gồm 2.195,921471298 giây từ nạp mô hình đến xuất cuối ở PR5 r8, cộng đúng một lần với chặng phục hồi. Cột cuối lấy tổng này chia cho 5.040 giây âm thanh. Cùng hai T4 được cấp, mỗi phương án dùng một T4, batch 1, FP32/TF32, AMP tắt và 0 lượt làm nóng. Bước chuẩn bị môi trường 59,302697924 giây kết thúc trước khi kiểm thiết bị. R7 giữ kết quả chẩn đoán riêng với 0 hàng đủ chuẩn. Cột thời gian báo tổng của hai chặng đo riêng. [Ba thời gian](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv) · [72 hàng theo bài](../../../outputs/lanes/c4/sonic_val_v35/selector_tracks.csv)

Chạy từ gốc checkout đã tích hợp. Lệnh đối chiếu toàn bộ JSON sinh lại với quyết định đã ghi trên origin.

```sh
python3 scripts/v34/select_sonic_input.py \
  --c3-scores outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-scores-24-r2 \
  --c4-timing outputs/lanes/c4/sonic_val_v35/selector_timing.csv \
  --quality-pr5 outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-pr5-24-r1/manifest.json \
  --timing-pr5 outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r8/collected/selector_pr5/manifest.json \
  --timing-c2-job outputs/lanes/c2/jobs/c2-v35-selector-val24-timing-r1 \
  | cmp - docs/v35/sonic_val/selector_decision.json
```

SHA-256 của quyết định là `1ad187ebbb0510f5ce35a1a935d80aeac260f578757ce21d182a6792daa3ddc9`. Đầu vào PR5 của lượt chất lượng đến từ vanthinhh v1 (SHA bắt đầu 9bfd7570b122). Lượt đo thời gian dùng hngnguynqucc r8 v1 (c0a2980f3cdd) và doanemily r1 v1 (322a9c91a37d). C3 đối chiếu cả ba định danh trước khi xác nhận các tỷ số. [Manifest chất lượng](../../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-pr5-24-r1/manifest.json) · [PR5 đã đo](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r8/collected/selector_pr5/manifest.json) · [Bản phục hồi của lượt đo](../../../outputs/lanes/c2/jobs/c2-v35-selector-val24-timing-r1/collected/selector/manifest.json)

## Hồ sơ các mốc và quần thể

**C1-170 · Chọn bộ tách đầu vào.** C1 đối chiếu roster của C3 với 1.894 sidecar ở revision `04cc0dd51ff748b41373308d9ee152796c840233`, từng định vị Parquet, thứ tự nhãn lỗi và lịch sử của đủ 500 nguồn VAL. Hợp lịch sử loại 169 bài. Quy tắc SHA-256 đã đăng ký chọn đúng 24 bài từ 237 bài vocal còn lại. Có đủ bảy biến thể cho từng bài, 168 hàng và 5.040 giây âm thanh đầu vào mỗi arm trước khi render. [Thiết kế đã khóa](../SONIC_VAL_DESIGN.md) · [Danh sách vai trò](../../../outputs/lanes/c3/sonic_val_v35/source_history.csv)

Roster thực thi của C3 là [selector24.json](../../../outputs/lanes/c3/sonic_val_v35/selector24.json), SHA-256 `b385a95ee132fc4b9e82952b4bcc027a961e4609ca04595fb7b1ef4b189cbfee`. C1 kiểm độc lập cả 168 ID, prompt, nhãn, đoạn và vị trí. Lệnh từ gốc checkout là `python3 scripts/v34/release_sonic_val.py selection --verify-selector <selector24.json>`. Mỗi hàng định vị X và C qua hai cột `input_flac` và `gt_flac` trong cùng file Parquet ở revision trên. Ordinal bắt đầu từ 0. C3 kiểm lại ID khi đọc file và phát hành riêng locator private có phiên bản cho X, S và latent đã thật sự tạo. [Mã kiểm và xuất danh sách](../../../scripts/v34/release_sonic_val.py) · [Cấu hình và phân vai](pipeline.json)

Trong hồ sơ kiểm bản thu v14, 538 nguồn có fingerprint, tám cặp ứng viên đã kiểm waveform và không có cặp được xác nhận trùng. Cả 64 nguồn của hồ sơ này thuộc VAL đều đã ở nhóm lịch sử. C1 rà thêm các digest PCM không im trong hồ sơ đó. Kiểm kê này chỉ bao phủ các bản thu từng được so. Trùng tiêu đề không đủ xác nhận hai bản thu đồng nhất. Nhóm giữ ranh giới theo ID nguồn, ghi giới hạn về nghệ sĩ, phiên bản bản thu và việc val loss có thể đã tham gia chọn checkpoint của tác giả. [Phạm vi audit v14](../../v14/NEAR_DUPLICATES.md) · [Hồ sơ tám cặp](../../../outputs/v14_20261107T161546Z/near-duplicates/report.json)

**Trách nhiệm và quyết định.** C3 cấp cùng dữ liệu X/prompt/z_hat cho C2, chấm bản phối cuối và giữ giọng tham chiếu z(C) cho SonicMaster. C2 giữ nguyên H-C1, vector đủ nhãn của biến thể, w=0,50 và checkpoint. Chỉ bộ tạo stem từ toàn bộ X thay đổi giữa ba arm. C4 giữ lưới blend và cách đo thời gian trên cùng phần cứng. C1 áp lần lượt dung sai PQ 0,05, ViSQOL 0,02 và Mel-SSIM 0,015 trên cùng 24 bài hoàn tất, sau đó dùng thời gian toàn pipeline trên mỗi giây âm thanh thành công. Mỗi bộ tách thay thế có tên cấu hình riêng trong `pipeline.json`. Kết quả chọn cần các điểm và thời gian thực đã ghép. H-C1 với HTDemucs vẫn là hệ chính đã đóng băng.

**C1-171 · Danh sách đánh giá giữ riêng.** Sau bàn giao C1-170, C1 xuất 2.149 hàng của 307 bài VAL riêng biệt, SHA-256 `62b453c08515a07e2335814fbb8b957de8bcc230275d43e95a6ddaafe4413c37`. Cả 307 bài đều có bảy biến thể, tách biệt theo nguồn với 24 bài chọn và 169 bài lịch sử. Có 279 bài/1.580 biến thể trong hợp FOCUS/vocal, 213 bài/1.491 biến thể có nhãn giọng. Bốn lỗi đơn dark, xband, compression và volume có 51/56, 103/115, 61/66 và 39/42 bài/biến thể. Đây là độ phủ metadata trước khi chạy. Mỗi phép tính báo lại số cặp thực đo. [Manifest đánh giá](evaluation.jsonl) · [Số bài và biến thể theo vai trò](../../../outputs/lanes/c3/sonic_val_v35/panel_counts.csv)

Lệnh tái tạo là `python3 scripts/v34/release_sonic_val.py evaluation --output <tệp.jsonl>`. Mỗi hàng ghi đường dẫn Parquet, ordinal, digest sidecar, nhãn theo thứ tự gốc, prompt, khoảng cắt và cờ `focus_union`/`focus_fault`. X và C là hai cột của bản phát hành đã cắt đoạn 30 giây. C3 tạo S PCM16, Cv sạch và latent PR5 từ đúng cấu hình đã khóa. C2 và C4 chỉ tiêu thụ các hàng có locator phiên bản và trạng thái READY. Cả ba bộ tách đo cùng waveform ở bước đánh giá. Bảng X/C/Cv/S lấy chung hàng hữu hạn và cùng lượt chọn bài trong mỗi bộ tách và mỗi panel. Cột của phép so H-C1 trước blend dùng các lượt có giao tại PQ bản phối và báo cả lượt thiếu giao.

**C1-177 · Mỗi bài có một phiếu trong bảng đánh giá.** Trên manifest C1-171, 46 bài có một biến thể thuộc hợp FOCUS/vocal, 17 bài có hai, 3 bài có ba và 213 bài vocal có bảy. Tổng cộng có 279 bài và 1.580 hàng. Trong bốn panel đơn lỗi, 25 cặp `(source_id, focus_fault)` có hai `row_id` khác nhau. Nếu chỉ giữ một hàng cho mỗi cặp khóa như vậy sẽ mất 25 biến thể. Điều kiện có đủ cả bốn lỗi đơn trong một bài giữ được 0/279 bài VAL. [Manifest đã khóa](evaluation.jsonl) · [Độ phủ theo vai trò và lỗi](../../../outputs/lanes/c3/sonic_val_v35/panel_counts.csv)

Trong từng panel đã đăng ký, ghép các giá trị hữu hạn theo `row_id` cho đúng phép so. Mỗi bài còn ít nhất một hàng nhận trọng số bằng nhau. Chia đều trọng số của bài cho các hàng còn lại của nó. Khi bootstrap, lấy lại bài cùng tất cả các hàng đã ghép của bài đó. Ở bảng khoanh vùng, từng bộ tách dùng cùng các hàng, trọng số và lượt lấy bài cho bốn phiên bản và các hiệu ghép của chúng. Ở bảng phương pháp, hai fidelity chính của bản phối dùng cùng hàng có đủ H-C1 và cả lưới 16 nút. Khi ghép PQ cho giọng, lấy PQ bản phối trên chính tập hàng có đủ endpoint của bộ tách đang xét. [Luật đã đăng ký cho SonicMaster](../SONIC_VAL_DESIGN.md)

Ba hàng sau thuộc panel **vocal, dark đơn** trên hai bài. Bảng là ví dụ giả lập về tình trạng thiếu dữ liệu, chỉ dùng định danh thật của biến thể. Các trọng số áp dụng trong ví dụ hai bài này.

| Hàng | Đủ dữ liệu ở cả ba hàng | Thiếu S ở hàng thứ hai |
|---|---:|---:|
| `1234846_deg2` | 1/4 | 1/2 |
| `1234846_deg3` | 1/4 | Loại khỏi phép so ghép |
| `1092626_deg1` | 1/2 | 1/2 |
| **Bài / biến thể ghép** | **2 / 3** | **2 / 2** |

**C1-178 · Độ nhạy theo tên nghệ sĩ.** C1 lập bảng credit theo `source_id` trước khi mở số đánh giá. Bảng có 331 hàng, SHA-256 `7612e04ebb65b3f2c30264a5acc4891fb2832a4044d29c3af510bbacce3df63e`. Tên đã xác minh được chuẩn hóa Unicode NFC và khoảng trắng, giữ dấu, chữ hoa/thường và tên nhóm. Đây là những tên ghi công quan sát được trong catalog. [Ánh xạ và nguồn cho từng bài](artist_credits.csv) · [Cách đối chiếu, bí danh và bốn mã còn thiếu](../../lanes/c1/learn/sonic_val_artist_credits_v35.md)

| Vai trò / panel | Bài có credit / bài đăng ký | Biến thể có credit / đăng ký | Tên ghi công khác nhau |
|---|---:|---:|---:|
| Chọn bộ tách | 24 / 24 | 168 / 168 | 24 |
| Đánh giá toàn bộ | 303 / 307 | 2.121 / 2.149 | 287 |
| Đánh giá FOCUS/vocal | 275 / 279 | 1.552 / 1.580 | 261 |
| Đánh giá vocal | 209 / 213 | 1.463 / 1.491 | 198 |
| Vocal với ít nhất một lỗi đơn FOCUS | 138 / 140 | 187 / 190 | 133 |

Có tám tên của mẫu chọn cũng xuất hiện ở 13 bài đánh giá FOCUS/vocal. Mỗi bài vẫn ở vai trò đã khóa. Với từng phép so, C3 giữ ước lượng chính cân đều tất cả các bài ghép đủ. Đối với phép nhạy, lấy giao của chính tập ghép đó với các bài có credit, báo cả ước lượng cân đều bài trên giao này. Sau khi trung bình trong từng bài, cân đều bài trong từng tên và cân đều các tên. Lấy lại theo tên ghi công, mang theo các bài và biến thể của tên đó. Phép so phương pháp tìm lại PQ đích và mọi nghiệm blend dưới mỗi bộ trọng số và trong mỗi lượt lấy lại. Bốn mã chưa xác minh được ghi riêng trong mẫu số. Lệnh `python3 scripts/v34/sonic_val_artist_credits.py` đếm lại độ phủ theo panel từ các roster đã khóa. [Bộ đọc ánh xạ và mẫu số](../../../scripts/v34/sonic_val_artist_credits.py)

Manifest đánh giá đóng băng danh tính trước kết quả chọn. Chỉ 24 bài ở giai đoạn một đi vào quyết định bộ tách đầu vào. C3 có thể chuẩn bị dữ liệu cho các arm chính đã khóa. Điểm đánh giá giữ riêng khỏi quyết định chọn. Một phương án thay thế chỉ vào phép đánh giá mang tên riêng sau khi C1 áp quy tắc trên điểm ghép và thời gian của mẫu chọn. Các lần mở DEV_GATE, CONFIRM và OFFICIAL vẫn tuân theo hồ sơ riêng.

C3 đã giao đủ X/C gốc trên 24/24 bài, 168/168 biến thể, bằng `cementtttt/sc203-c3-v34-val-selector-stage24-r1` v1. Locator private là `selector_stage/manifest.json`, SHA-256 `8320b6649132dd885a912b38e0f08c053f010ed45975a4fd4ef94f93496af662`. Hai tài khoản tiêu thụ có quyền đọc. S, z_hat và thời gian PR5 được giao theo kết quả chạy riêng. Trên VAL, hợp FOCUS/vocal dùng các biến thể thật thuộc tập đã đăng ký của mỗi bài. Điều kiện đủ cả bốn lỗi cho một bài áp dụng cho thiết kế EXT cân bằng. [Các hàng X/C của giai đoạn chọn](../../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-stage24-r1/manifest.json)

Bộ nạp C4 đọc trực tiếp manifest đánh giá C1-171. Lưới 16 mức cần 25.280 khóa cho 1.580 hàng FOCUS/vocal. Tại C4-v35-017, số khóa VAL đã render bằng 0 và mỗi arm chọn còn 0/168 hàng có thời gian phục hồi hoàn chỉnh. Tốc độ chỉ được so sau khi có đúng đầu ra và phần PR5 cùng hàng. [Đối chứng VAL của C4](../../lanes/c4/SONIC_VAL_BLEND_v35.md) · [Quy ước thời gian](../../lanes/c4/SELECTOR_TIMING_v35.md)

C2-200 và C4-v35-019 đã ghép đúng cùng 1.580 row_id, source_id, prompt và dãy nhãn trên panel H-C1 so với blend. Bảng thời gian ghi 703,1594 giây worker CPU cho một lần tải và kiểm 168 cặp C/X (5.040 giây âm thanh). Cả ba dòng arm trỏ đến cùng phép đo vận chuyển. Các cột phục hồi và thời gian có PR5 còn để trống ở mốc này. [Ba dòng thời gian theo bộ tách](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv) · [72 dòng theo bài và arm](../../../outputs/lanes/c4/sonic_val_v35/selector_tracks.csv) · [Runner C2 và các role](../../lanes/c2/learn/selector_input_v35.md)

**C1-176 · Áp luật chọn khi có lượt chạy lại.** C1 đọc chín trung bình ghép từ `paired.csv` của C3, kiểm đúng 24 bài và 168 hàng ở `result.json`, rồi áp ba dung sai theo thứ tự đã khóa. Với các bộ tách còn lại, C1 nối ref của C2 và PR5 trong `timing.csv` của C3 với các lượt gốc và lượt chạy lại trong `selector_timing.csv` của C4. C4 cộng thời gian PR5 từ lúc nạp mô hình và thời gian hậu PR5 của các lượt liên quan. Một hàng phục hồi tái dùng chỉ đóng góp một lần vào mẫu số 5.040 giây. Cột thời gian của riêng lượt cuối ở C3 có thể trống khi tái dùng đầu ra. Các bộ tách được so trên cùng lịch sử chạy và phần cứng. Nếu tổng thời gian bằng nhau ở độ phân giải nano giây của đồng hồ worker, dùng thứ tự đã khóa trong `pipeline.json`.

Chạy `python3 scripts/v34/select_sonic_input.py --c3-scores <thư-mục-selector_scores> --c4-timing <selector_timing.csv>` sau khi có bàn giao. Lệnh trả ID cấu hình khi đủ điểm và thời gian. C1 ghi quyết định trước khi mở điểm đánh giá. Khi mới có bảng điểm PARTIAL của r1, bộ quyết định trả `PENDING_SCORES`. Với bảng C4 tại mốc C1-214, r2 cho `PENDING_TIMING`. C1-233 bổ sung đủ hai chặng đo. [Mã áp luật C1-170](../../../scripts/v34/select_sonic_input.py) · [Phép kiểm tổng hợp cho lần chạy lại](../../../tests/v34/test_sonic_input_decision.py)

**C1-180 · PR5 đã sẵn sàng cho ba bộ tách.** C3 đã giao đủ 168/168 hàng mới trên 24 bài qua `vanthinhh/sc203-c3-v34-val-selector-pr5-24-r1` v1, tệp `selector_pr5/manifest.json` có SHA-256 `9bfd7570b122376d89734e2a3ffddc77b3cb2e7c3a0bf1681cca46dac0845b74`. C2 dùng các X, S và latent này cho ba bản phục hồi và C3 chấm bản phối cuối. Chặng PR5 ghi 2.227,1063 giây worker trên 5.040 giây âm thanh, gồm 62,9148 giây chuẩn bị. Thời gian nạp mô hình là 31,6852 giây. Trước khi giới hạn thiết bị hoạt động ở `cuda:0`, worker thấy một Tesla T4. [Mã ghi số GPU, thời gian và đầu ra của PR5](../../../src/lanes/c3/sonic_selector_pr5_v35.py)

C1 ghi cách xử lý trước điểm chọn. Chặng một T4 cung cấp phép đo mô tả. Nếu C2 được cấp hai T4, hai chặng khác điều kiện đo và tổng thời gian ghép để trống. Nếu cả C2 và C3 cùng dùng một T4, tổng đo được có thể báo riêng với cấu hình thực. Cả hai trường hợp giữ danh sách qua các dung sai chất lượng khi đã chấm đủ. Quyết định chính thức còn cần thời gian toàn pipeline theo C4-v35-015, trên hai T4 được cấp, dùng nối tiếp một T4. Có thể đo trực tiếp toàn pipeline, hoặc ghép các chặng rời trên đúng hàng và cấu hình, ghi ref thực của từng lần chạy. Lượt dành riêng cho đo thời gian kiểm số thiết bị trước khi render. [Giao thức định thời](../../lanes/c4/SELECTOR_TIMING_v35.md) · [Hai phép thử ghép phần cứng và áp luật](../../../tests/v34/test_sonic_input_decision.py)

C1-181 chọn cách đo theo hai chặng thật sự liên kết. C3 đã nêu ref dự kiến `cementtttt/sc203-c3-v34-val-selector-pr5-24-r2` sau khi một worker trước đó trên tài khoản này thấy hai GPU. C2 buộc lượt đo thời gian vào đúng manifest hai T4 mà C3 thực sự phát hành. Lượt chấm chất lượng dùng ref của ba bản phối đã chấm. C4 bàn giao các lượt C2 và các manifest PR5 đã đóng góp cho phép đo. C1 đối chiếu hai chuỗi với cùng 168 X, prompt, nhãn, cấu hình và biên đo, rồi lưu riêng ref chất lượng và ref thời gian. Một ref dự kiến chỉ xác định kế hoạch.

C2-208 nêu ref dự kiến `doanemily/sc203-c2-v35-selector-val24-timing-r1` cho lượt downstream riêng. Khi có bàn giao thật, thêm `--quality-pr5 <manifest-PR5-chất-lượng>`, `--timing-pr5 <manifest-PR5-đo>` và `--timing-c2-job <thư-mục-job-C2-đo>` vào lệnh C1-176, lặp hai tham số thời gian cho từng lượt đóng góp. C1 kiểm ref và SHA, cùng X/prompt/nhãn trên hai chuỗi, latent của đúng upstream mà C2 đã dùng, cấu hình phần mềm và phần cứng của phép đo. C1 dựng lại bảng theo bộ đọc C4 rồi đối chiếu tổng giây và danh tính các lượt với `selector_timing.csv`. Đầu ra ghi `quality_evidence` và `timing_evidence` riêng. Khi một lượt chạy cung cấp cả điểm lẫn thời gian, dùng lệnh ban đầu. [Kiểm chuỗi đo riêng](../../../scripts/v34/selector_timing_chain.py)

C2 đã nộp lượt chất lượng `doanemily/sc203-c2-v35-selector-val24-r1` v1 dùng đúng 168 hàng PR5 r1. C2-232 đã giao cả 504 bản phối chất lượng, đúng 24 bài × 7 biến thể × 3 bộ tách. C1 dùng bộ nạp C1-195 để đối chiếu 504 locator WAV với hàng, bộ tách, X và latent PR5, không có hàng lỗi, thiếu hoặc dùng lại. [Manifest của lượt chất lượng](../../../outputs/lanes/c2/jobs/c2-v35-selector-val24-r1/collected/selector/manifest.json) Trên DEV_FIT, C2-213 đã giao đủ 12 bản phối của bốn biến thể thuộc ba bài. C4-v35-030 ghi thời gian từng bộ tách trên mẫu đó. C1 thử đưa chính gói DEV_FIT này qua bộ đọc thời gian VAL. Bộ đọc nhận đúng vai trò và loại gói khỏi phép chọn. [Kết quả chạy thử](../../../outputs/lanes/c2/jobs/c2-v35-selector-dev4-r1/collected/selector/result.json) · [Thời gian trên mẫu phát triển](../../lanes/c4/SELECTOR_TIMING_v35.md)

C3-v35-081 sửa C1-195. Bộ nạp điểm chọn ghép đúng khóa bài, biến thể và bộ tách với đường dẫn WAV mà C2 đã ghi. C1 kiểm trên 12 locator thật của DEV_FIT và 12 ca tái dùng đúng producer. Bộ nạp từ chối 120 hoán đổi hàng hoặc bộ tách. Trong fixture 504 đầu ra, cả lượt mới và lượt tái dùng đúng đều khớp đủ 504 khóa. Đây là kiểm tra đường nạp trước khi dùng điểm chọn. [Mã ghép waveform chọn](../../../scripts/lanes/c3/run_sonic_selector_scores_v35.py) · [Ca kiểm của C3](../../../tests/lanes/c3/test_sonic_val_scoring_v35.py)

Theo C2-235, thời gian sau PR5 của HTDemucs, SCNet-small và Mel-Band RoFormer ở lượt chất lượng lần lượt là 2.026,745344, 1.936,012953 và 4.058,916287 giây trên mỗi 5.040 giây âm thanh. PR5 chất lượng dùng một T4. Phép đo toàn chuỗi còn cần PR5 hoàn tất trên phần cứng đăng ký và thời gian phục hồi dùng đúng đầu ra đó. C3-v35-082 báo lượt `cementtttt/sc203-c3-v34-val-selector-scores-24-r1` v1 đang chấm 504 bản phối chọn. C1-199 đã cấp khóa cục bộ cho ref PR5 timing r2 của C2. [Đồng hồ gốc C2](../../../outputs/lanes/c2/jobs/c2-v35-selector-val24-r1/collected/selector/result.json) · [Ba arm trong bảng của C4](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv) · [72 hàng theo bài và bộ tách](../../../outputs/lanes/c4/sonic_val_v35/selector_tracks.csv)

**C1-189 · Kết quả kiểm thiết bị của lượt đo thời gian r2.** Lượt `cementtttt/sc203-c3-v34-val-selector-pr5-24-r2` v1 kết thúc trước khi nạp PR5. Driver liệt kê hai Tesla T4, còn CUDA cho tiến trình thấy một. Worker ghi `ALLOCATION_MISMATCH`, thời gian kiểm tra 2,14293675 giây và chi phí 0,00119052 GPU-giờ theo hai thiết bị vật lý. Lượt này tạo 0/168 hàng và 0 giây âm thanh thành công. C4 đã nối ba hàng bộ tách tới cùng lịch sử chi phí PR5. Chi phí kiểm thiết bị r2 được tính một lần. Thời gian render và tốc độ của r2 đều chưa xác định. Chuỗi đo tốc độ cần manifest thực của một lượt PR5 đủ điều kiện và lần phục hồi C2 đọc chính manifest đó. Lượt chất lượng của C2 dùng đủ 168 hàng PR5 r1. Bằng chứng gốc là `selector_pr5/hardware_check.json` của v1, SHA-256 `0c13e0df9553125eedbd3d44e30155ca0236658de1e4490b8b6ea8a8b7d15f32`. [Lịch sử các lượt PR5](../../../outputs/lanes/c4/sonic_val_v35/selector_pr5_attempts.json) · [Ba hàng theo bộ tách](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv) · [Kết quả kiểm thiết bị r2](../../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-pr5-24-r2/hardware_check.json) · [Quy tắc đo hai chặng](../../../scripts/v34/selector_timing_chain.py)

**C1-190 · Lượt PR5 r3 và đường đo tiếp theo.** Trên vanthinhh, r3 v1 cũng thấy hai T4 ở driver và một ở CUDA. Bước kiểm trước nạp mô hình mất 2,401118443 giây (0,001333954691 GPU-giờ), tạo 0/168 hàng. Thời gian render và tốc độ r3 chưa xác định. C4-v35-034 đã ghi chi phí r3 một lần, riêng với r2. Hai lần kiểm trước nạp mô hình đã dùng tổng cộng 4,544055193 giây và 0,002524475107 GPU-giờ. Lượt chất lượng tiếp tục dùng 168 hàng PR5 r1. Để đo thời gian, C2 và C3 có thể dùng bộ chạy PR5 đã khóa trên worker thuộc lease C2 có đủ hai T4 và chuyển manifest thực cho chặng phục hồi. Mọi lượt C2 đóng góp chi phí, kể cả lượt tái dùng toàn bộ waveform, phải ghi SHA-256 của PR5 đã đọc. Với cùng số đo giả trên 24 bài, thiếu SHA của lượt tái dùng giữ nguyên ba bước lọc chất lượng và để ngỏ quyết định thời gian. [Kiểm thiết bị của r3](../../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-pr5-24-r3/hardware_check.json) · [Cách ghép các lượt đo](../../lanes/c4/SELECTOR_TIMING_v35.md)

**Đến hết r3, năm lượt đo PR5 đã dừng trước khi nạp mô hình.** Trong lượt hngnguynqucc r3, phép chẩn đoán cha/con cùng thấy hai Tesla T4 qua driver và Torch, cùng hai UUID và mask ban đầu trống. Trình thông dịch mới chạy trên cùng PID cha. Phép kiểm PR5 sau đó thấy hai T4 ở driver và một ở con thăm dò bằng Torch. Cả hai tệp dùng cùng mã lượt. Phép kiểm cuối chưa ghi PID, mask và UUID của con nên nguyên nhân thay đổi còn chưa xác định. Chi phí chẩn đoán là 13,728376125 giây. Năm phép kiểm thiết bị dừng ở 0/168 hàng mỗi lần, tổng 11,097239390 giây. Lượt chất lượng có 504 bản phối. Quyết định còn cần bảng chất lượng của C3 và thời gian toàn chuỗi có 168 hàng hợp lệ trên cấu hình đăng ký. [Quan sát cha và con](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r3/collected/selector_pr5/device_pair.json) · [Phép kiểm PR5](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r3/collected/selector_pr5/hardware_check.json) · [Lịch sử sáu ref/version](../../../outputs/lanes/c4/sonic_val_v35/selector_pr5_attempts.json)

C4-FOUR-LANE-TIMING-20261123 đã tái lập ba thời gian sau PR5, 72 hàng theo bài và lịch sử đến r3. Cả ba phương án còn thiếu thời gian toàn chuỗi theo cấu hình đăng ký. [Bảng thời gian theo bộ tách](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv)

**Ở r4, tiến trình con kiểm PR5 đã có `CUDA_VISIBLE_DEVICES=0` trước khi nạp Torch.** C2-252 giao kết quả gốc của ref private `hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r4` v1. Trong cùng lượt, tiến trình cha và tiến trình con quan sát thấy cả hai T4. Khi trình thông dịch PR5 khởi động lại trên PID 15, biến giới hạn CUDA vẫn chưa đặt. Đến lúc tiến trình kiểm thiết bị bắt đầu trên PID 63 (cha PID 15), biến đã bằng 0. Cả Torch và CUDA lúc đó chỉ thấy T4 có cùng UUID với card số 0 của cha. Lượt dừng trước khi nạp mô hình. Cả 168 hàng vẫn PENDING và thời gian toàn chuỗi chưa xác định. C2 đối chiếu tiếp môi trường của cha ngay trước khi sinh con với môi trường được truyền khi khởi chạy con để xác định nơi đặt biến. C2-250/251 đã giao hồ sơ cho C3 và C4. C4-FOUR-LANE-TIMING-R4-20261123 đã xác minh độc lập các PID, mask, UUID, ràng buộc mã lượt và đủ 168 định danh của r4. Cả sáu lượt kiểm thiết bị đã dừng trước khi nạp mô hình. Ba ô thời gian toàn chuỗi vẫn trống. C1-212 đã chuẩn bị khóa chia sẻ r5 cho C2. [Lịch sử thời gian đã kiểm](../../../outputs/lanes/c4/sonic_val_v35/selector_pr5_attempts.json) · [Đối chiếu bốn tiến trình của C2](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r4/manifest.json) · [168 hàng của lượt đo](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r4/collected/selector_pr5/manifest.json)

**R5 dừng trước khi nạp PR5, cả 168 hàng còn thiếu thời gian.** C2-254 phát hành gói tại `d7231953ed` cho cùng roster 24 bài. C4-FOUR-LANE-TIMING-R5-20261123 đã đối chiếu sáu tệp gốc của `hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r5` v1, mã lượt `40477d2bcc6e4281843a4871ecf2d096`. Ở đầu PR5, tiến trình cha thấy hai T4 và chưa có biến giới hạn CUDA. C2-257 phát hành hồ sơ gốc ở `a1e6109079`. Ngay trước khi PID 9 sinh tiến trình kiểm thiết bị, cả Python và libc trong cha đều đọc `CUDA_VISIBLE_DEVICES=0`. Khi PID 64 bắt đầu thực thi, môi trường thừa kế có đúng một trường này với giá trị 0. Trước khi nạp Torch, Python và libc trong con cùng đọc 0. Sau đó con chỉ thấy T4 số 0. Thành phần đặt giá trị trong cha còn chưa xác định. [Quan sát ngay lúc sinh con](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r5/collected/selector_pr5/gate_spawn.json) · [Đối chiếu mã lượt, PID và các giá trị quan sát](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r5/manifest.json)

Hai phép quan sát trước mô hình dùng 13,057460371 giây và 2,264095084 giây, tổng cộng 0,008511975253 GPU-giờ trên hai T4 vật lý. Phần đo trong con đã nằm trong đồng hồ của gate. R5 tạo 0 giây âm thanh. Ba ô thời gian toàn chuỗi vẫn trống ở cả HTDemucs, SCNet-small và Mel-Band RoFormer. C2 phụ trách lần đo tiếp theo và bàn giao manifest của lượt đủ điều kiện, C4 xác minh thời gian của chuỗi dùng đúng manifest đó. [Lịch sử PR5 và bản ghi r5](../../../outputs/lanes/c4/sonic_val_v35/selector_pr5_attempts.json) · [Ba phương án theo cùng quy tắc](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv)

**C1-214 · Cả ba bộ tách đầu vào đều qua cả ba bước lọc chất lượng trên 24 bài chọn riêng.** H-C1 giữ nguyên checkpoint và w=0,50. Chỉ bộ tách dùng để lấy giọng từ bản phối lỗi X thay đổi. C3 chấm bản phối phục hồi cuối của từng phương án. Có bảy biến thể trên mỗi bài, 168 hàng ghép, 504 bản phối và 1.512/1.512 phép đo hữu hạn, 0 lỗi. Lượt `cementtttt/sc203-c3-v34-val-selector-scores-24-r2` private v1 giữ 981 giá trị của r1 và bổ sung 27 ViSQOL cùng 504 Mel-SSIM. C3 tính lại chín trung bình theo bài từ chính các hàng đó. Các khoảng dưới đây dùng 10.000 lượt lấy lại bài, seed 20261120.

| Bộ tách đầu vào | Audiobox PQ [CI95] | ViSQOL, MOS-LQO [CI95] | Mel-SSIM [CI95] |
|---|---:|---:|---:|
| HTDemucs | 7,423097 [7,197727 đến 7,628772] | 3,975251 [3,906716 đến 4,040064] | 0,721069 [0,702397 đến 0,740331] |
| SCNet-small | 7,426513 [7,199438 đến 7,632731] | 3,978927 [3,909815 đến 4,043738] | 0,721906 [0,703245 đến 0,741204] |
| Mel-Band RoFormer KJ | 7,430127 [7,206617 đến 7,633841] | 3,976321 [3,908553 đến 4,040349] | 0,720468 [0,701975 đến 0,739579] |

C1 áp luật C1-170 theo thứ tự đã khóa trên các trung bình chưa làm tròn. Ở bước PQ, chênh lớn nhất là 0,007030 với biên 0,05. Ở ViSQOL là 0,003676 với biên 0,02 MOS-LQO. Ở Mel-SSIM là 0,001437 với biên 0,015. Sau từng bước vẫn còn HTDemucs, SCNet-small và Mel-Band RoFormer KJ. Hai chỉ số có tham chiếu dùng cùng đoạn của bản phối sạch C. Các CI95 mô tả bất định của từng trung bình, còn luật giữ phương án dùng chênh trung bình so với phương án tốt nhất còn lại. [Chín trung bình C3-096 và CI95](../../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-scores-24-r2/paired.csv) · [Tóm tắt đủ 24 bài](../../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-scores-24-r2/result.json) · [Cấu hình chọn đã khóa](pipeline.json) · [Bộ quyết định C1-170](../../../scripts/v34/select_sonic_input.py)

Tại mốc C1-214, C1 chạy bộ quyết định trực tiếp trên `result.json`, `paired.csv` và `timing.csv` của r2 cùng `selector_timing.csv` của C4. SHA-256 của `paired.csv` là `32c7dcbc47647975db3b115724f6a3fffcff1fc9f90edbfcd14d7c213333124c`. Kết quả là `PENDING_TIMING`, `configuration_id=null`. Cả ba phương án đều thiếu giây xử lý toàn chuỗi trên mỗi giây âm thanh ở cấu hình đăng ký. Các thời gian sau PR5 đã đo bao phủ 5.040 giây âm thanh mỗi phương án, còn r5 có 0/168 hàng PR5 hợp lệ. C2 tạo các lượt đo dùng cùng manifest PR5 đủ chuẩn, C4 kiểm thời gian cho cả ba phương án. C1 chốt bộ tách khi có đủ bằng chứng này. Ở mốc đó, C3 giữ riêng điểm của 303 bài đánh giá. [Thời gian đã xác minh theo bộ tách](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv)

C2-259/260 và C4-FOUR-LANE-TIMING-R6-20261123 bổ sung hồ sơ `hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r6` v1. C4 xác minh r6 có 0/168 hàng đủ chuẩn và 0 giây âm thanh. Tiến trình con chỉ thấy T4 số 0. Ở C2-261 `f02b554e0b`, bảng mốc của cha ghi biến chưa đặt ngay trước khi sinh con. Bản ghi tại lời gọi tạo con của cùng mã lượt lại ghi 0 trong Python và libc. Chưa xác định được thành phần đặt biến giới hạn CUDA. [Bản ghi của tiến trình cha](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r6/collected/selector_pr5/gate_parent.json) · [Bản ghi tại lời gọi tạo con](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r6/collected/selector_pr5/gate_spawn.json) Ba thời gian toàn chuỗi vẫn còn thiếu. Chạy lại luật bằng bảng C4 đến r6 và tệp r2 của C3 tiếp tục trả `PENDING_TIMING` cho cả ba. [Lịch sử kiểm thiết bị](../../../outputs/lanes/c4/sonic_val_v35/selector_pr5_attempts.json) · [Các lượt phục hồi dùng để chấm r2](../../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-scores-24-r2/timing.csv)

C2-262 đã chạy lại hàm tạo tiến trình con của r6 trong một phép thử CPU. Khi hàm đọc trả lần lượt 0 rồi giá trị chưa đặt, hai bản ghi của r6 giữ hai giá trị khác nhau. Trong phép thử dùng chung một lần đọc, hai bản ghi tham chiếu cùng mã mẫu và SHA-256. Bộ kiểm phát hiện khi một bản ghi dùng mẫu khác và vẫn giữ đúng khoảng thời gian đơn điệu khi đồng hồ lịch nhảy ±35,9 giây. Lần thử này không tạo số đo PR5. C2 dùng phép thử này khi tích hợp mẫu chung vào worker và bộ thu r7. [Phép thử và các trường hợp sai lệch](../../../tests/lanes/c2/test_pr5_boundary_snapshot_v35.py)

**C3 kiểm độc lập thời gian đến hết r6.** C3-v35-107 dùng bộ đọc C4 tại `d9261b0ec6` và các tệp C2/C3 gốc để tái tạo 72 hàng thời gian theo bài và bộ tách. Mỗi bộ có 168 biến thể và 5.040 giây âm thanh. Lượt PR5 của phép so chất lượng dùng một T4. Các lượt đo thời gian đến r6 có 0/168 hàng PR5 đủ chuẩn, nên cả ba phương án đều thiếu tỷ số toàn chuỗi. Khi chạy lại với bảng C3, quy tắc C1-214 trả `PENDING_TIMING` và `configuration_id=null`. [Bảng thời gian của C3](../../../outputs/lanes/c3/sonic_val_v35/selector_timing_independent/selector_timing.csv) · [Các lượt PR5 đã đối chiếu](../../../outputs/lanes/c3/sonic_val_v35/selector_timing_independent/selector_pr5_attempts.json)

**C2-266 · Lượt PR5 đo thời gian r7.** Khi đổi bộ tách đầu vào, C2 giữ nguyên 24 bài/168 biến thể và điều kiện hai T4 của phép đo. C2-264 giao gói `bb703c550e`. Manifest tại `5e3dc85683` ghi thời điểm Kaggle nhận `hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r7` private v1, kernel 146833398, lúc 08:08:05 UTC. Chủ sở hữu ghi QUEUED và 0 tệp lúc 11:06:39 UTC. Hai phép thử CPU của C2 xác nhận bộ đọc C4 khớp mã mẫu, digest và thời gian đơn điệu, đồng thời phát hiện digest bị thay. Phép chọn vẫn cần thời gian thực từ lượt PR5 đạt điều kiện và các lượt phục hồi đọc đúng manifest đó. [Phiên r7 được chấp nhận](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r7/manifest.json) · [Phép thử bộ đọc](../../lanes/c2/learn/selector_input_v35.md)

Khi tái tạo bảng từ Git, bộ xuất C4 tại `7bfa62fa62` kiểm SHA-256 của các báo cáo timing cần dùng trong danh mục đầu ra của C2. Nếu thiếu hai báo cáo gốc r4, lỗi nêu rõ ref, phiên bản, tên tệp và SHA cần thu lại. Điều này bảo toàn 14,498027333 giây chẩn đoán đã ghi của r4. Lịch sử chín phiên bản và bảng thời gian ba phương án giữ cùng số liệu C4 đã xác minh đến r6. [Lệnh tái tạo với các báo cáo riêng](../../lanes/c4/SELECTOR_TIMING_v35.md)

Bộ đọc C4 ở `801c366a39` đã hỗ trợ mẫu đọc chung của r7 theo mã lượt, PID và SHA-256. Phép thử với đồng hồ lịch nhảy ±35,9 giây kiểm rằng khoảng thời gian gate vẫn được tính theo đồng hồ đơn điệu. Ba sản phẩm đến r6 tái tạo đúng SHA đã giao. C2-265 đã đối chiếu lại toàn bộ SHA-256 của r7 với owner và hai viewer, xác nhận lỗi chép prefix trong trạng thái lúc 08:19 UTC. Owner xác nhận r7 v1 QUEUED lúc 08:36:09 UTC với 0 tệp đầu ra. Ba thời gian toàn chuỗi còn thiếu. [Bộ đọc thời gian của C4](../../../scripts/lanes/c4/selector_timing_v35.py)

**C1-227 và C1-228 · R7 kết thúc.** Owner xác nhận private v1, kernel 146833398 và mã nguồn đã đăng ký. Bộ thu gốc C2 nhận bảy tệp JSON lúc 16:13:30 UTC ngày 23/11. C1 đối chiếu đủ 168 mã biến thể, bài, prompt và thứ tự lỗi của 24 bài chọn. Manifest PR5 ghi 168 hàng PENDING, 0 giây âm thanh đã kết xuất và không có locator cho X/S/latent. Phép kiểm phần cứng cuối ghi hai Tesla T4 qua driver và một qua CUDA. Khoảng gọi ở cha kết thúc trước khi con bắt đầu 31,972130406 giây theo đồng hồ đơn điệu. Bộ đọc C4 tái tạo đủ ba bảng qua r6 rồi từ chối ghép hai khoảng của r7. Ba thời gian toàn chuỗi tiếp tục để trống. [Đầu ra và SHA-256 của r7](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r7/manifest.json) · [Phép kiểm thời gian trong checkout C4](../../lanes/c4/SELECTOR_TIMING_v35.md)

Trong phép thử CPU, khởi động lại tệp workload sau bước cài wheel đã tái hiện hai lượt kiểm thiết bị và thứ tự tệp quan sát ở r7. C3-C1-227-PR5-R7-C1 đã đọc bảy tệp qua viewer độc lập, khớp từng byte, roster và các khoảng đồng hồ, rồi tái hiện lỗi của bộ đọc C4. Ba bộ tách chỉ có thời gian sau PR5 trên 168 hàng mỗi bộ. C1 đã áp lại luật với bảng chất lượng r2 và bảng thời gian hợp lệ gần nhất. R8 tách bước chuẩn bị các wheel đã pin sang tiến trình riêng trước khi gọi nguyên gate và mã PR5. Kaggle nhận private v1 ở `hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r8` lúc 16:39:45 UTC, kernel 146925093. Owner thấy RUNNING ở lần đọc 16:40:26 UTC. Hai viewer C3 khớp SHA mã gói `3311f6447e`. Quyết định C1-214 vẫn là `PENDING_TIMING`, `configuration_id=null`. [Kiểm chứng độc lập của C3](../../../outputs/lanes/c3/sonic_val_v35/selector_timing_independent/selector_pr5_r7_verification.json) · [Bằng chứng từ gói r7 và ca tái hiện](../../lanes/c2/learn/selector_input_v35.md)

**C1-230/C1-231 · PR5 r8 đủ chuẩn trên 168 biến thể của 24 bài chọn.** C3 xác minh từ private v1 rằng cả 168 hàng đều mới. Mỗi hàng có 30 giây âm thanh, đủ 504 định vị X/S/latent và khớp SHA của X gốc. Gate thấy hai Tesla T4 qua driver và CUDA. PR5 chạy trên cuda:0, batch 1, FP32/TF32, AMP tắt và 0 lượt warm-up. Chín lượt timing trước đó có 0 hàng đủ chuẩn. Phép kiểm r7 được lưu riêng vì đồng hồ cha và con của lượt đó không ghép được. [Kiểm độc lập của C3](../../../outputs/lanes/c3/sonic_val_v35/selector_timing_independent/selector_pr5_r8_verification.json) · [Chín tệp và digest của producer](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r8/manifest.json)

Lượt chuẩn bị môi trường mất 59,302697924 giây và kết thúc trước gate. Worker PR5 ghi 2.243,521348986 giây, gồm 47,599877688 giây chuẩn bị trong worker. Khoảng từ bắt đầu nạp mô hình đến xuất cuối bằng 2.195,921471298 giây cho 5.040 giây âm thanh, tức 0,435698705 giây/giây. Đây là chặng chung cho cả ba bộ tách. Ba tệp C4 khớp các digest của lượt tái lập độc lập. [Bảng ba bộ tách](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv) · [Lịch sử các khoảng đã ghép được](../../../outputs/lanes/c4/sonic_val_v35/selector_pr5_attempts.json)

C2-208 dùng private `doanemily/sc203-c2-v35-selector-val24-timing-r1` v1, kernel 146933772. Owner nhận lúc 17:30:19 UTC và ghi RUNNING lúc 17:31:14 UTC. Mọi bộ tách đọc cùng `selector_pr5/manifest.json` ở r8, SHA-256 `c0a2980f3cdd811e1cb2946c0af465c1e265da57c55a1071041e0788568e2283`. Hai viewer C3 khớp SHA mã `7707c9d61609580225fe95bb15a4f6fa9359dfc3df6535f7b0abbba368ee5e5a`. Chuỗi chất lượng dùng 504 bản phối đã chấm từ manifest một T4 riêng. Trong khi lượt downstream diễn ra, ba tỷ số toàn chuỗi còn trống, C1-214 là `PENDING_TIMING` và `configuration_id=null`. [Manifest bản đo nối tiếp](../../../outputs/lanes/c2/jobs/c2-v35-selector-val24-timing-r1/manifest.json)

**C1-174 · Chấm kín đầu mút X của đánh giá chính.** C1 cho phép C3 bắt đầu ngay trên CPU Kaggle cho 1.580 cặp X/C đã kiểm trong bốn manifest FINAL của C1-171. Đây là 279 bài FOCUS/vocal, gồm 1.491 biến thể của 213 bài vocal. C1 kiểm lại định vị theo từng lô và phép hợp row_id. Mỗi bài có một SHA-256 FLAC sạch và không có SHA đó xuất hiện ở hai source_id khác nhau giữa tập chọn và phần đánh giá đã stage. C3-v35-064 đã giải mã C và đếm lại trên bảng hash theo nguồn. Trong 24 bài chọn (168 biến thể) và 279 bài đánh giá FOCUS/vocal (1.580 biến thể), có 303 hash PCM riêng trên toàn bộ 1.323.000 khung và 303 hash riêng trên 1.320.960 khung đầu dùng để chấm. Không có cặp ID nào trùng chính xác ở hai phép kiểm này. Những đoạn cắt ở vị trí khác hoặc qua mastering khác vẫn có thể thuộc cùng bản thu. [Kết quả kiểm PCM và bảng theo nguồn](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-clean-overlap-r1/SUMMARY.md)

Cả bốn ref dưới đây ở phiên bản private v1. Manifest trong mỗi ref là `val_eval_stage/manifest.json`.

| Lô C3 | Ref | Bài / biến thể | SHA-256 manifest |
|---|---|---:|---|
| e001 | `vanthinhh/sc203-c3-v34-val-eval-stage-e001-r1` | 24 / 141 | `1bad69b519605d06da9951cb51cc9775000d9fdabe8c3dba715b1d8784d896f6` |
| e002-e004 | `cementtttt/sc203-c3-v34-val-eval-stage-e002-e004-r1` | 72 / 418 | `b3b22bc899d9920f14b19ea5f19f954615adcb4f1df000a20ad0fca954cf4227` |
| e005-e008 | `vanthinhh/sc203-c3-v34-val-eval-stage-e005-e008-r1` | 96 / 504 | `2fb6b3e147023c18bfb79f1d25789f2a5f0a5fa53e23ab6ea363df6014cd7b49` |
| e009-e012 | `cementtttt/sc203-c3-v34-val-eval-stage-e009-e012-r1` | 87 / 517 | `bdcbb09eea8e7654393eb57f6e63bb7278339e48c454739eacb3c93d8240c741` |

X là chính đầu mút blend α=1 ở gain gốc. C3 được lưu private Audiobox PQ của X, Mel-SSIM và Multi-Mel-SNR của X với C trên [0, 1.320.960), dùng bộ chấm của nghiên cứu đã khóa. Tệp cache nối từng giá trị với row_id, vai trò đánh giá, ref/version/path/hash của X và C, phiên bản scorer, cấu hình và support để tái dùng đúng hàng. C, S, Cv và H-C1 vẫn có các điều kiện riêng cho phép ghép. Trước quyết định chọn đầu vào, thông tin bàn giao cho người chọn chỉ gồm ref, tiến độ, độ phủ và lỗi kỹ thuật. Các giá trị held-out, so sánh hệ thống và phân tích theo lỗi ở lại kho private của C3. Quyết định chọn chỉ dùng điểm cùng thời gian của 24 bài C1-170. Hiệu đưa vào bài phải qua kiểm độc lập trên đúng các hàng ghép và đúng miền giao PQ. [Luật VAL](../SONIC_VAL_DESIGN.md) · [Nguồn và vai trò đã khóa](pipeline.json)

C3-v35-065 xác nhận lúc 15:49 UTC ngày 22/11 rằng cả bốn job CPU private v1 cho đầu mút X đang RUNNING. Các lô e001, e002–e004, e005–e008 và e009–e012 dùng cùng tài khoản và hậu tố lô như bảng trên, với tên job `sc203-c3-v34-val-native-x-<lô>-r1`. Bốn yêu cầu bao phủ 1.580 hàng × 3 chỉ số, tức 4.740 ô cần chấm. Độ phủ hoàn tất sẽ lấy từ `val_native_scores/status.json` và `val_native_scores/coverage.csv`. Mã tính điểm ở `09201895531645ce3c20a337db874935d0aa9517`, SHA-256 của bộ chấm là `44795ceac8a5547fdc9b3b2529febc11eec2acff76e0021a0b973cb47181da98`. [Định nghĩa ba chỉ số và độ phủ](../../../src/lanes/c3/sonic_native_cache_v35.py)

C3-v35-066 đã hoàn tất bốn lô C1-174. Đối chiếu trạng thái theo đúng ID cho 1.580/1.580 hàng trên 279 bài, 4.740/4.740 ô READY. Các số đo thực ở kho private của C3. Đường xuất bảng VAL của C3 cũng đã tái hiện cả hai trường hợp C1-177 bằng điểm giả, với cùng mẫu trong tám cột và hiệu. [Ví dụ trọng số đã chạy](../../../outputs/lanes/c3/sonic_eval_v35/c1-177-weighting-fixture/membership.csv) · [Một lô độ phủ kỹ thuật C1-174](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-native-x-e001-r1/status.json)

## C1-183 · Chấm kín các bản đã phát hành

Từ 17:52 UTC ngày 22/11, C3 có thể chấm riêng từng bản của phép đánh giá chính ngay khi nhận đúng waveform đã khóa. Quyết định áp dụng cho các lô tiếp theo của cùng danh sách. C1 chọn bộ tách bằng điểm và thời gian của 24 bài C1-170. Tới khi quyết định đó được ghi, C3 giữ riêng mọi giá trị đánh giá, phân bố và hiệu, kể cả trong log. Thư bàn giao chỉ cần định vị theo phiên bản, ID, độ phủ và lý do kỹ thuật của hàng thiếu. [Vai trò của từng cấu hình](pipeline.json) · [Danh sách đánh giá](evaluation.jsonl)

| Phép đo | Dữ liệu đủ để bắt đầu | Cách dùng lại đầu ra |
|---|---|---|
| Bản phối trên hợp FOCUS/vocal | S từ PR5, từng nội điểm blend mà C4 đã giao, H-C1 gốc ở w=0,50 khi C2 giao | Dùng Audiobox PQ của bản phối, Mel-SSIM và Multi-Mel-SNR so với C trên đoạn stereo 44,1 kHz từ mẫu 0 tới trước mẫu 1.320.960. Đầu α=1 dùng cache X của C1-174, đầu α=0 dùng cùng phép đo S. |
| Khoanh vùng trên bài có giọng | X, C, Cv của chính C và S, qua từng bộ tách HTDemucs, SCNet-small và Mel-Band RoFormer | Mỗi bộ tách dùng z(C) của chính nó. Giữ cả khoảng cách trực tiếp từ z(S) đến z(Cv) cho B. Cùng một bài có thể dùng lại C và Cv cho nhiều biến thể. Phép đo sàn ghi riêng theo dữ liệu thực có. |
| Giọng của H-C1 so với blend | H-C1 gốc và các nút blend đã giao trên các hàng có giọng | Đo khoảng cách đến cùng z(C). Khi đủ phép ghép, tìm giao theo PQ **bản phối** trên đúng các hàng có điểm giọng của bộ tách đó. |

Mọi phép dùng lại cần khớp âm thanh, tham chiếu, đoạn chấm và cấu hình đo. C1-177/178 quy định trọng số theo bài và phép nhạy theo nghệ sĩ. Ước lượng đưa vào báo cáo và bản thảo cần C3 tính lại từ đầu ra gốc. [Quy tắc ghép, lượt thiếu giao và CI95](../SONIC_VAL_DESIGN.md)

Ở thời điểm phát hành C1-183, C3-v35-068 đã giao `vanthinhh/sc203-c3-v34-val-eval-pr5-e001-r1` v1, gồm 141 S trên 24 bài và 24 Cv sạch. Trong đó có 19 bài có giọng với 133 biến thể có đủ định vị X/C/Cv/S. C4 đã giao v001 và v002, tổng cộng 39 hàng trên 7 bài, 546 bản phối ở các nội điểm và 78 khóa trỏ tới X hoặc S. Lô đầu là `hoangan269/sc203-c4-v35-val-blend-v001-00bdca14cff9-r1` v1, mục `c4-val-blend/manifest.json`. Các số này đếm đầu vào đã giao. Mẫu số cho hiệu thực nghiệm lấy từ những hàng C3 đo đủ cho chính phép so đó.

C3-v35-069 xác nhận hai lượt CPU riêng tư v1 đang chạy lúc 18:16 UTC ngày 22/11. Lượt `vanthinhh/sc203-c3-v34-val-assess-mix-e001-s-r1` nhận 141 bản S trên 24 bài (423 ô theo kế hoạch). Lượt `cementtttt/sc203-c3-v34-val-assess-mix-e001-blend-a-r1` nhận 1.582 bản nội suy trên 113 biến thể của 20 bài (4.746 ô theo kế hoạch). Tại mốc đó C4 đã giao khóa blend cho 120 biến thể. Bảy biến thể của v008 thuộc lần chấm sau. C3 thu trạng thái và độ phủ từ worker để ghi số ô thực sự hoàn thành. [Bộ chấm và phần thu kết quả kỹ thuật](../../../scripts/lanes/c3/run_sonic_val_method_v35.py)

## C1-184 · Cùng waveform khi ghép PQ với khoảng cách giọng

E001 đã có đủ 16 mức blend cho 141 biến thể của 24 bài. Tám manifest ở C4-v35-027 xác định 1.974 waveform nội suy và 282 lần dùng lại X hoặc S. Lượt chấm A nhận 1.582 nội điểm trên 113 biến thể. Hai lô v005 và v008 cung cấp 392 nội điểm còn lại trên 28 biến thể khác. Trong toàn lô E001, 133 biến thể của 19 bài có giọng cung cấp 1.862 waveform nội suy. Bộ nạp của C3 lấy cùng tệp âm thanh và cùng C ở cả hai đường chấm cho toàn bộ 1.862 trường hợp. Trạng thái kỹ thuật của hai đầu mút đã ghi đủ 423 ô X và 423 ô S trên cùng 141 biến thể. C1 đã đối chiếu định danh bản sạch và waveform tương ứng từ các tệp độ phủ. [Chỉ mục E001 của C4](../../../outputs/lanes/c4/requests/v35_val_blend.json) · [Bộ nạp hai đường chấm](../../../scripts/lanes/c3/run_sonic_val_method_v35.py)

Để tính hiệu giọng ở PQ khớp, điểm PQ của bản phối và khoảng cách giọng phải đến từ cùng waveform của cùng arm, với cùng C làm tham chiếu. Trong phép thử C1-184 trên dữ liệu giả, C1 thay SHA-256 của riêng waveform hoặc C trong luồng giọng cho `1234846_deg2`, lần lượt ở H-C1 và `BLEND_025`. Tại phiên bản C3 `daef740487`, từng luồng vẫn khớp bản ghi gốc riêng. Bảng xuất vẫn tính đủ hai bài, ba biến thể và giữ trọng số 1/4 cho biến thể có định danh xung đột ở cả bốn phép thử. Khi bỏ hẳn thành phần giọng đó, bảng tính hai bài, hai biến thể và trọng số 0 cho biến thể thiếu. C1 đã chuyển ví dụ cho C3 để kiểm định danh giữa hai luồng trước khi dùng hiệu giọng. Các phép đo thật tiếp tục được lưu riêng theo tệp âm thanh đã đo. [Phép ghép theo hàng và bộ tách](../../../src/lanes/c3/sonic_val_tables_v35.py)

C3-v35-070 khắc phục lỗi C1-184 ở `1785fe18895203497b3801f3f81c4a90eca61b52`. C1 đã chạy lại từ hai luồng điểm giả và checkpoint gốc riêng qua bộ xuất CSV. Cả bốn trường hợp sai định danh đều cho hai bài, hai biến thể và trọng số 0 ở đúng hàng của HTDemucs, giống trường hợp thiếu quan sát. Khi định danh khớp, bảng giữ hai bài, ba biến thể và trọng số 1/4 cho hàng đó. Bảng bản phối và bộ tách có định danh hợp lệ vẫn dùng đủ các hàng. Đây là kiểm thử phép ghép. [Kết quả fixture của C3](../../../outputs/lanes/c3/sonic_eval_v35/c1-184-waveform-fixture/result.json)

C3 đã nộp cả hai lượt chấm kín A và B cho 1.582 và 392 nội điểm E001. Lượt PR5 đo thời gian riêng của C1-181 là `cementtttt/sc203-c3-v34-val-selector-pr5-24-r2` v1, ở trạng thái QUEUED lúc 18:40 UTC ngày 22/11. C2 sẽ gắn lượt đo downstream với đúng manifest đã đo. Đầu vào chấm chất lượng vẫn là 168 hàng của r1. C1 chốt khi có điểm ghép và thời gian đúng cấu hình đăng ký.

C3-v35-072 ghi nhận lượt B đã hoàn tất 1.176/1.176 ô PQ, Mel-SSIM và Multi-Mel-SNR trên 392 bản nội suy của 28 biến thể, thuộc bốn bài E001. Có 294 bản từ v005 và 98 từ v008. Trạng thái READY đã ghi cho từng bộ ba biến thể, arm và chỉ số. Lượt A trên 1.582 nội điểm còn chạy tại mốc này. [Độ phủ kỹ thuật của lượt B](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-assess-mix-e001-blend-b-r1/coverage.csv)

C3-v35-076 hoàn tất lượt A với 4.746 ô trên 1.582 bản nội suy. C1 đã ghép 4.746 ô A, 1.176 ô B, 423 ô S và 423 ô X với tám manifest blend của C4 theo từng biến thể, arm và chỉ số. Cả 6.768 ô đều READY, cùng định danh waveform và bản sạch, đủ ba chỉ số trên 16 mức cho từng biến thể của 24 bài. Các giá trị đo thuộc kho riêng của C3. [Độ phủ lượt A](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-assess-mix-e001-blend-a-r1/coverage.csv) · [Chỉ mục các waveform](../../../outputs/lanes/c4/requests/v35_val_blend.json)

C2-216 đã giao đủ 141 bản H-C1 E001 của 24 bài, gồm 133 biến thể vocal của 19 bài. Manifest `hc1_val/manifest.json` trong `doanemily/sc203-c2-v35-val-hc1-e001-r1` v1 có SHA-256 `d4b93309f498a4e8f0f2c0caa8b76347d4e8cdbf122bbb0d86df96533b0363f2`. C3-v35-082 giao đủ 399/399 ô của ba bộ tách trên 19 bài có giọng/133 biến thể E001. Tại C3-v35-082, C3 chỉ giao độ phủ theo đăng ký. [Quyết định và phạm vi chấm](../SONIC_VAL_DESIGN.md)

**Độ phủ đầu vào E001 trước khi ghép điểm.** C1 nối 141 định danh H-C1 của C2-216 với bản sạch, X, S, latent của C3 và 16 mức blend đã giao. Tất cả có cùng hàng, bài và đầu vào đã khóa. Có 2.397 cặp biến thể–phương án cho bản phối (141 × 17) và 2.261 cho mỗi bộ tách đo giọng (133 × 17). Đó là trần theo số waveform đã giao. Mẫu số thực của từng endpoint còn phụ thuộc vào phép đo hữu hạn trên cùng waveform và cùng bản sạch. [PR5 và các locator E001](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-eval-pr5-e001-r1/manifest.json) · [Các lô blend đã giao](../../../outputs/lanes/c4/requests/v35_val_blend.json)

Trong lô này, 19 bài vocal có 133/141 biến thể. Năm bài còn lại đóng góp lần lượt 1, 1, 2, 2 và 2 biến thể. Khi các phép đo ghép đủ, cân đều bài cho nhóm vocal trọng số 19/24 (79,17%). Gộp thẳng các biến thể sẽ cho 94,33%. Cả 24 bài đều có credit và thuộc 24 tên nghệ sĩ khác nhau, nên ba cách cân cho cùng trọng số điểm trong riêng lô này. [Danh sách đánh giá hiệu lực](evaluation_c1_186.jsonl) · [Credit theo bài](artist_credits.csv)

**Bảng bản phối E001 đã ghép đủ 17 phương án trên 24 bài.** C3 đã hoàn tất lượt bảng đầu tiên trên các luồng điểm thật. C1 đối chiếu cả 15 hàng độ phủ với danh sách C1-186, các định danh E001 đã giao và danh mục nghệ sĩ. Mỗi hàng ghép có PQ, Mel-SSIM và Multi-Mel-SNR hữu hạn cho H-C1 cùng đủ 16 mức blend. Một hàng đủ phép đo mới có thể dùng để tìm giao PQ. Bảng dưới đây ghi số bài và biến thể ở bước ghép phép đo. Nguồn là `vanthinhh/sc203-c3-v34-val-tables-mix-e001-r1` v1, tệp `val_tables/coverage.csv` có SHA-256 `f7e33f8e620ecfa50a5da77038b4b38ebf4382beb252e789a811967ecf40ec15`.

| Panel bản phối | Bài / biến thể đủ điều kiện C1-186 | Bài / biến thể ghép đủ ở E001 | Nghệ sĩ trong các cặp | Biến thể còn thiếu trong lượt này |
|---|---:|---:|---:|---:|
| FOCUS hoặc vocal | 275 / 1.562 | 24 / 141 | 24 | 1.421 |
| Dark | 50 / 55 | 3 / 4 | 3 | 51 |
| Xband | 102 / 114 | 2 / 2 | 2 | 112 |
| Compression | 59 / 64 | 5 / 6 | 5 | 58 |
| Volume | 37 / 40 | 4 / 5 | 4 | 35 |

Cả ba cách cân giữ cùng các cặp E001 vì mỗi bài có một tên nghệ sĩ riêng. C3 đã đối chiếu 4.512 thành phần điểm gốc của S, các nội điểm và H-C1, rồi nối cache X theo waveform. Ở mốc này, C3 lưu riêng các tọa độ, giao PQ, hiệu và khoảng tin cậy của VAL. C3 đã bàn giao cả trạng thái và độ phủ của cùng v1. [15 hàng độ phủ](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-r1/coverage.csv) · [Nguồn và hai định danh quần thể](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-r1/status.json) · [Quy tắc ghép và tính trọng số](../../../src/lanes/c3/sonic_val_tables_v35.py)

**Khoanh vùng X/C/Cv/S ở E001.** C1 đối chiếu 108 hàng độ phủ của C3 với roster C1-186, định danh đầu vào E001 và credit theo bài. Mỗi panel có hai phép phân tích (bốn phiên bản và sàn bộ tách), ba bộ tách và ba cách cân. Cả 18 tổ hợp của từng panel đều giữ đúng số bài và biến thể dưới đây. Mỗi bài E001 có credit riêng. Mỗi bộ tách dùng chính giọng tách từ C của bộ tách đó làm chuẩn.

| Panel vocal | Đủ điều kiện, bài / biến thể | Đã ghép E001, bài / biến thể | Biến thể còn thiếu phép đo |
|---|---:|---:|---:|
| Tất cả | 211 / 1.477 | 19 / 133 | 1.344 |
| Dark EQ | 35 / 38 | 1 / 1 | 37 |
| Xband | 63 / 72 | 2 / 2 | 70 |
| Compression | 44 / 48 | 3 / 3 | 45 |
| Volume | 28 / 30 | 3 / 3 | 27 |
| Có lỗi đơn FOCUS | 138 / 188 | 7 / 9 | 179 |

C3 đã xuất bảng kỹ thuật từ `vanthinhh/sc203-c3-v34-val-tables-loc-e001-r1` v1. Điểm của từng phiên bản, hiệu ghép và CI95 được giữ trên Kaggle trong giai đoạn chọn. [108 hàng độ phủ theo panel](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-loc-e001-r1/coverage.csv) · [Phạm vi và nguồn của bảng](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-loc-e001-r1/status.json) · [399 ô theo bộ tách và biến thể](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-loc-e001-r1/status.json)

**C1-192 · Đọc định dạng của H-C1 đã phát hành.** Ở pin tích hợp `81a1a50919`, đường nạp của C3 dừng tại `1059329_deg1` vì tìm SHA checkpoint ở từng hàng compact của manifest C2. C1 tái hiện trên cả đường bản phối và giọng. Định danh checkpoint chung nằm ở đầu manifest. Hồ sơ `hc1_val/arms/htdemucs.json` của cùng phiên bản chứa checkpoint và định dạng thực của từng waveform. C3-v35-080 sửa đường nạp từ chính hai tệp v1. C1 chạy bộ nạp trên nhánh tích hợp và đối chiếu được đúng locator WAV ở cả 141 hàng bản phối và 133 hàng vocal. Cả hai đường đều loại trường hợp sai SHA waveform, sai checkpoint, sai số kênh hoặc thiếu hàng gốc. C3 đã chấm đủ 423 ô H-C1. C1 đối chiếu cả 7.191 ô READY của bản phối với SHA bản sạch và waveform đã giao (2.397 khóa × 3 chỉ số). Giá trị các chỉ số ở lại C3. [141 hàng kỹ thuật](../../../outputs/lanes/c3/sonic_eval_v35/c1-192-e001-hc1-format/htdemucs.technical.json) · [Độ phủ ba chỉ số H-C1](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-assess-mix-e001-hc1-r1/coverage.csv) · [Manifest H-C1 v1](../../../outputs/lanes/c2/jobs/c2-v35-val-hc1-e001-r1/collected/hc1_val/manifest.json) · [Bộ nạp của C3](../../../scripts/lanes/c3/run_sonic_val_method_v35.py)

## C1-198 · Đầu vào X/C/Cv/S trên đủ 12 shard

C3 đã phát hành bốn lô PR5 và codec hoàn chỉnh. C1 nối từng lô với manifest C/X gốc và hai danh sách C1-171, C1-186. Hợp các lô có đúng 1.580 định danh thực thi trên 279 bài. Mỗi bài thuộc một lô và truy được từ bản sạch C tới bản Cv của cùng bài. Sau loại trừ đã khóa, có đủ đầu vào của 275 bài/1.562 biến thể FOCUS hoặc vocal, trong đó 211 bài/1.477 biến thể có giọng. [Chỉ mục bốn bản phát hành](pr5_releases.json)

| Shard | Bài / biến thể thực thi | Bài / biến thể đủ C1-186 | Bài / biến thể vocal đủ C1-186 |
|---|---:|---:|---:|
| E001 | 24 / 141 | 24 / 141 | 19 / 133 |
| E002–E004 | 72 / 418 | 72 / 418 | 57 / 399 |
| E005–E008 | 96 / 504 | 94 / 495 | 65 / 455 |
| E009–E012 | 87 / 517 | 85 / 508 | 70 / 490 |
| **Tổng** | **279 / 1.580** | **275 / 1.562** | **211 / 1.477** |

Trong từng mục của chỉ mục, `native` định vị C/X, `pr5` định vị X/S/latent theo `row_id` và `codec` định vị C/Cv theo `source_ids`. Cả 12 locator đều có ref, phiên bản v1, đường dẫn và SHA-256 của tệp gốc. Khi ghép điểm, giữ các hàng thuộc danh sách hiệu lực. E005–E008 loại hai hàng của 1808180 và bảy hàng của 1879672. E009–E012 loại bảy hàng của 1948933 và hai hàng của 2137220. [Danh sách hiệu lực](evaluation_c1_186.jsonl)

**H-C1 đã dựng đủ cả 12 lô.** Theo C1-207/208, hai lượt cuối dựng 504/504 và 517/517 bản phối, với 0 lỗi và 0 bản tái dùng. H-C1 đạt 279 bài/1.580 biến thể chạy, 275 bài/1.562 biến thể đủ điều kiện C1-186 và 211 bài/1.477 biến thể vocal. E005–E008 đóng góp 495 biến thể đủ điều kiện của 94 bài, gồm 455 biến thể vocal của 65 bài. E009–E012 đóng góp 508 biến thể của 85 bài, gồm 490 biến thể vocal của 70 bài. C1 và C3 đều ghép được từng WAV với đúng X, latent và checkpoint H-C1 ở w=0,50. [Manifest E005–E008](../../../outputs/lanes/c2/jobs/c2-v35-val-hc1-e005-e008-r1/collected/hc1_val/manifest.json) · [Manifest E009–E012](../../../outputs/lanes/c2/jobs/c2-v35-val-hc1-e009-e012-r1/collected/hc1_val/manifest.json)

**X và S đã có đủ ba phép đo bản phối trên toàn bộ 275 bài đánh giá FOCUS hoặc vocal.** C3-v35-083 giao trạng thái của Audiobox PQ, Mel-SSIM và Multi-Mel-SNR cho từng biến thể. C1 ghép theo mã biến thể, waveform X hoặc S và bản sạch C. Có 9.480/9.480 ô đủ trên 1.580 biến thể của lưới chạy. Sau C1-186 còn 9.372/9.372 ô trên 1.562 biến thể, trong đó có 8.862 ô trên 211 bài/1.477 biến thể vocal. Mỗi hàng có hai phiên bản × ba chỉ số. Số ô S ở bốn nhóm E001, E002–E004, E005–E008 và E009–E012 lần lượt là 423, 1.254, 1.512 và 1.551. [Chỉ mục 12 lô](pr5_releases.json) · [Độ phủ S E005–E008](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-assess-mix-e005-e008-s-r1/coverage.csv) · [Độ phủ S E009–E012](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-assess-mix-e009-e012-s-r1/coverage.csv)

### Đầu vào và phép đo trên đủ 12 lô

**Cả 12 lô đã đủ H-C1 và 16 mức blend trên cùng đầu vào lỗi X.** C4-VAL-E012-BLOCK-R1 tại `d9261b0ec6` chứa v057, v083 và v084. Lô cuối C4-VAL-v084-5b346ac4ab2c-r1 giao 21 biến thể E012 trên ba bài có giọng lúc 12:36:57 UTC ngày 23/11. C3 đối chiếu với H-C1 tại C3-v35-106 (`22bf809ea2`). Lưới chạy gồm 279 bài/1.580 biến thể và 25.280 khóa. Sau lọc C1-186, C2 và C4 có đủ bản phối cho cả 275 bài/1.562 biến thể đăng ký, gồm 211 bài/1.477 biến thể vocal. Mỗi biến thể có một bản H-C1, 14 mức trộn nội suy và hai đầu mút X/S. Toàn bộ 24.992 khóa blend hợp lệ gồm 21.868 waveform nội suy và 3.124 đầu mút dùng lại từ nguồn gốc. [Manifest v084 gốc](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v084-5b346ac4ab2c-r1/collected/c4-val-blend/manifest.json) · [Chỉ mục của 12 lô](../../../outputs/lanes/c4/requests/v35_val_blend.json) · [Manifest H-C1 của lô cuối](../../../outputs/lanes/c2/jobs/c2-v35-val-hc1-e009-e012-r1/collected/hc1_val/manifest.json)

E011 có 24 bài vocal/168 biến thể đủ 17 đầu vào, trong đó 22 bài/154 biến thể có ghi công cho 22 nghệ sĩ. Tám lô v072–v079 cung cấp 2.352 waveform nội suy, 168 đầu mút X và 168 đầu mút S. Ở mốc đo quartet của C3, E011 có đủ bốn đầu vào và còn cần đo cả 168 biến thể. [Bàn giao E011](../../lanes/c4/SONIC_VAL_BLEND_v35.md) · [Độ phủ quartet theo lô](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-r1/coverage.csv)

**Hoàn tất đầu vào E008 sau mốc v082.** C4-VAL-E008-BLOCK-R1 giao v057 lúc 12:06:17 UTC. Trong 18 biến thể của lần chạy, 11 thuộc C1-186 và bảy thuộc bản thu 1879672 đã loại. Cộng với sáu lô gốc trước đó, E008 có H-C1 và 16 mức blend trên cả 23 bài/110 biến thể đủ điều kiện, gồm 14 bài/98 biến thể có giọng. Cả 23 bài có ghi công cho 22 nghệ sĩ. C3 còn cần đo giọng bốn phiên bản và sàn trên 98 biến thể vocal này. Tệp `c4-val-blend/manifest.json` của v057 private v1 có SHA-256 `23aca5fb290c7315cdaff6b1cfb6b9bb6a81d7bd6f31689e59ab304468f7b5ef`. [Lượt giao v057](https://www.kaggle.com/code/hoangan269/sc203-c4-v35-val-blend-v057-f09cc5c23dcb-r1) · [Mẫu giọng theo lô](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-r1/coverage.csv)

Bốn lỗi đơn dưới đây dùng trường `focus_fault` đã đăng ký trong C1-186. Có 17 biến thể vocal trên 16 bài mang một nhãn nén dải động cùng cờ clipping. Quy tắc đơn lỗi giữ chúng trong nhóm có giọng và loại chúng khỏi hàng nén dải động. Các số trong bảng là mẫu có đủ đầu vào ở lưới hoàn chỉnh. [Quy tắc gán lỗi](../../../scripts/v34/release_sonic_val.py)

| Lỗi đơn | Đủ H-C1 và 16 mức blend, bài / biến thể | Trong đó có giọng, bài / biến thể |
|---|---:|---:|
| Dark EQ | 50 / 55 | 35 / 38 |
| EQ đa dải | 102 / 114 | 63 / 72 |
| Nén dải động | 59 / 64 | 44 / 48 |
| Âm lượng | 37 / 40 | 28 / 30 |

**Cả 275 bài/1.562 biến thể FOCUS hoặc có giọng đã có Audiobox PQ, Mel-SSIM và Multi-Mel-SNR cho H-C1 và từng mức trong 16 mức blend.** Tại pin C3-v35-107 (`83d6c59e28`), lượt E008 S đưa mẫu đủ ba chỉ số lên 272 bài/1.541 biến thể. C3-v35-108 (`8741cdc78e`) bổ sung 882 ô từ E012 T trên 21 biến thể cuối của ba bài có giọng. Hai cách cân cần ghi công dùng cùng các hàng có tên nghệ sĩ. Tất cả số đếm dưới đây ở bước trước khi tìm giao PQ. [Độ phủ hoàn chỉnh theo lô](../../../outputs/lanes/c3/sonic_eval_v35/mixture_technical_coverage.csv) · [882 ô kỹ thuật của E012 T](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-assess-mix-e009-e012-blend-t-r1/coverage.csv)

| Panel | Đủ 17 đầu vào, bài / biến thể | Đủ ba chỉ số sau E008 S, bài / biến thể | Đủ ba chỉ số sau E012 T, bài / biến thể | Sau E012 T có ghi công, bài / biến thể / nghệ sĩ |
|---|---:|---:|---:|---:|
| FOCUS hoặc vocal | 275 / 1.562 | 272 / 1.541 | 275 / 1.562 | 271 / 1.534 / 258 |
| Bản phối có giọng | 211 / 1.477 | 208 / 1.456 | 211 / 1.477 | 207 / 1.449 / 196 |

Ở mốc E008 S, mẫu có ghi công giữ 268 bài/1.513 biến thể của 255 nghệ sĩ và riêng vocal giữ 204 bài/1.428 biến thể của 193 nghệ sĩ. C1 đã tái tạo mười hàng độ phủ trước và sau khi thêm đúng tệp kỹ thuật E012 T. Bảng cuối có SHA-256 `05686e942fea30668f3617a474e7d29141865a9867e54f73b1fd567caaa5307d`.

Ở mốc trước, C3-v35-105 (`a9bd85c8ee`, v057/v083) có 272 bài/1.541 biến thể đủ đầu vào, 263/1.494 đủ ba số đo và 259/1.466 của 248 nghệ sĩ khi cần ghi công. Sau mốc đó, hai lượt R và S của nhóm E009–E012 bổ sung 36 biến thể đã chấm. Tại C3-v35-106 (`22bf809ea2`), 269 bài/1.530 biến thể đủ ba chỉ số bản phối. E008 S và E012 T lần lượt bổ sung 11 và 21 biến thể hợp lệ. C3 giữ trị số và giao PQ của tập đánh giá theo C1-214. [Độ phủ lượt R](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-assess-mix-e009-e012-blend-r-r1/coverage.csv) · [Độ phủ lượt S](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-assess-mix-e009-e012-blend-s-r1/coverage.csv)

**Bảng r11 bao phủ toàn bộ lưới trước khi ghép PQ.** C3 đối chiếu 56 luồng gốc và cache X với cùng mã biến thể, mã băm bản phối và mã băm bản sạch. Mỗi chỉ số có 26.554 cặp biến thể × phương án, tổng cộng 79.662 ô. Riêng 56 luồng của H-C1, S và 14 mức trộn nội suy có 49.984 thành phần checkpoint đủ điều kiện trong 50.560 thành phần thực thi. Mỗi bản phối trong các luồng này có một thành phần PQ và một thành phần chứa cả hai chỉ số fidelity. Số đo của X đến từ cache gốc. Cả 15 hàng theo năm panel và ba cách cân có đủ phép đo trước khi ghép PQ. [Bảng r11](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-e012-r11/coverage.csv) · [56 luồng và nguồn dữ liệu r11](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-e012-r11/status.json)

R10 ở v057/v082 dùng 54 luồng, có 48.976 thành phần hợp lệ trong 49.552 thực thi và giữ 265 bài/1.498 biến thể của 252 nghệ sĩ khi cần ghi công. Hai lượt E012 S và T bổ sung lần lượt 15 và 21 biến thể vào r11 ở v057/v084. R9 ở v055/v081 có 260 bài/1.479 biến thể, hoặc 256/1.451 thuộc 245 nghệ sĩ có ghi công. [Bảng r10](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-e012-r10/coverage.csv) · [Bảng r9](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-e012-r9/coverage.csv)

| Panel | Đủ ba chỉ số ở r10, bài / biến thể | Đủ ba chỉ số ở r11, bài / biến thể | Mẫu r11 có ghi công, bài / biến thể / nghệ sĩ |
|---|---:|---:|---:|
| FOCUS hoặc vocal | 269 / 1.526 | 275 / 1.562 | 271 / 1.534 / 258 |
| Dark EQ | 49 / 54 | 50 / 55 | 48 / 53 / 48 |
| EQ đa dải | 100 / 112 | 102 / 114 | 101 / 113 / 99 |
| Nén dải động | 57 / 62 | 59 / 64 | 59 / 64 / 59 |
| Âm lượng | 36 / 39 | 37 / 40 | 37 / 40 / 37 |

Ở phép khoanh vùng, từng bộ tách dùng giọng tách từ bản phối sạch z(C) làm tham chiếu. C3-v35-093 đã ghép đủ bốn phiên bản và sàn bộ tách ở 115 bài/802 biến thể. Phần có ghi công giữ 113 bài/788 biến thể/111 nghệ sĩ. Khi so khoảng cách giọng giữa H-C1 và blend, bảng ghép được 19 bài/126 biến thể/19 nghệ sĩ ở từng bộ tách, trước khi tìm giao PQ. Bản phối E001 trong chính lượt xuất giọng này gồm 24 bài/141 biến thể. [177 hàng độ phủ của lần ghép giọng](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-vocal-e001-e008-r1/coverage.csv) · [Mốc bản phối trên 51 bài trước đó](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-e012-r1/coverage.csv)

C3-VAL-E001-VOCAL-COMMON-126-C1 xác minh ba bộ tách có cùng 126 row_id trong 133 biến thể có giọng của E001 khi so H-C1 với blend trước ghép PQ. Có 17 bài đủ bảy biến thể, một bài có bốn và một bài có ba. Lô A thiếu bốn hàng và lô B thiếu ba hàng khác. Hai checkpoint gốc có lần lượt 2.867 và 2.814 ô READY, còn 304/5.985 ô của H-C1 và 14 mức blend nội suy trên bảy hàng này. X và S dùng số đo gốc của phép khoanh vùng. [Độ phủ lô A](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-assess-vocal-e001-hc1-blend-a-r1/coverage.csv) · [Độ phủ lô B](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-assess-vocal-e001-blend-b-r1/coverage.csv)

**Trong E001, cả chín biến thể có giọng và đúng một lỗi FOCUS đều ghép đủ trước khi tìm giao PQ.** C3-C1-224-E001-FOCUS-C1 xác nhận cả ba bộ tách đã đo giọng từ bản lỗi X, bản sạch C, bản sạch qua VAE Cv, bản SonicMaster phục hồi S và sàn trên chín biến thể này. Cùng các đoạn đó cũng đủ khoảng cách giọng và ba chỉ số bản phối cho H-C1 và cả 16 mức blend. Bảy bài thuộc bảy nghệ sĩ. Một bài có thể góp vào nhiều hàng lỗi. [Mẫu giọng của phương pháp theo lỗi, bộ tách và cách cân](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-vocal-e001-e008-r1/coverage.csv) · [Quartet và sàn E001](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-r1/coverage.csv) · [Ba chỉ số bản phối](../../../outputs/lanes/c3/sonic_eval_v35/mixture_technical_coverage.csv)

| Panel có giọng | Đủ điều kiện trên toàn VAL, bài / biến thể | Đủ điều kiện ở E001, bài / biến thể | E001 ghép đủ, bài / biến thể / nghệ sĩ |
|---|---:|---:|---:|
| Toàn bộ vocal | 211 / 1.477 | 19 / 133 | 19 / 126 / 19 |
| Hợp bốn lỗi đơn | 138 / 188 | 7 / 9 | 7 / 9 / 7 |
| Dark EQ | 35 / 38 | 1 / 1 | 1 / 1 / 1 |
| EQ đa dải | 63 / 72 | 2 / 2 | 2 / 2 / 2 |
| Nén dải động | 44 / 48 | 3 / 3 | 3 / 3 / 3 |
| Âm lượng | 28 / 30 | 3 / 3 | 3 / 3 / 3 |

Trong bảy biến thể E001 còn cần đo cho panel vocal, lô A thiếu 178 thành phần và lô B thiếu 126. Cả bảy thuộc phần còn lại của panel vocal ngoài bốn lỗi đơn trong bảng.

### Mẫu giọng chung của ba bộ tách

Cả 211 bài có giọng và 1.477 biến thể đã có bản phối lỗi X, bản phối sạch C, bản sạch qua VAE Cv và bản SonicMaster phục hồi S trên cùng đoạn. Trong mẫu đầu vào này, 207 bài/1.449 biến thể có ghi công cho 196 nghệ sĩ. C3 đã ghép X và S với cùng điều kiện lỗi, Cv với cùng bản sạch. [Quần thể C1-186](evaluation_c1_186.jsonl) · [Bốn bản phát hành đầu vào](pr5_releases.json)

**Cả ba bộ tách có phép đo của bốn phiên bản và sàn trên đúng cùng 802 biến thể của 115 bài.** C3 lấy giao sáu tập mã biến thể trong bảng thành viên gốc, gồm phép so bốn phiên bản và phép đo sàn cho mỗi bộ tách. Mỗi bộ dùng giọng do chính nó tách từ bản sạch, z(C), làm tham chiếu. Trong 115 bài, 114 bài góp đủ bảy biến thể và một bài E004 góp bốn. Khi cân đều bài, bốn biến thể đã đo xác định trung bình của bài E004. Còn 96 bài chưa góp biến thể. Hai cách cân cần ghi công cùng giữ 113 bài/788 biến thể của 111 nghệ sĩ. [Độ phủ theo panel, bộ tách và cách cân](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-vocal-e001-e008-r1/coverage.csv)

| Lô | Bài có bốn đầu vào | Biến thể có bốn đầu vào | Biến thể đo đủ ở cả ba bộ tách | Bài đủ bảy | Bài đủ một phần | Bài chưa có hàng ghép | Biến thể vocal có một lỗi FOCUS còn thiếu |
|---|---:|---:|---:|---:|---:|---:|---:|
| E001–E003 | 58 | 406 | 406 | 58 | 0 | 0 | 0 |
| E004 | 18 | 126 | 81 | 11 | 1 | 6 | 3 |
| E005–E006 | 33 | 231 | 231 | 33 | 0 | 0 | 0 |
| E007 | 18 | 126 | 84 | 12 | 0 | 6 | 7 |
| E008 | 14 | 98 | 0 | 0 | 0 | 14 | 12 |
| E009–E012 | 70 | 490 | 0 | 0 | 0 | 70 | 68 |
| Toàn bộ | 211 | 1.477 | 802 | 114 | 1 | 96 | 90 |

C3-VAL-QUARTET-JOINT-SUPPORT-C1 xác nhận 13 hàng của tệp kỹ thuật `val_tables/coverage.csv` trong `cementtttt/sc203-c3-v34-val-tables-quartet-support-r1` private v1, SHA-256 `afec324ccd86734089f11076bafcc6762dd632a4f3990702743d5e3c5bd3f48f`. Trong 675 biến thể còn cần đo, E004 có 45, E007 có 42, E008 có 98 và E009–E012 có 490. C3-v35-109 (`1c4dc18f81`) đối chiếu theo lỗi trên cùng mã biến thể. Trong 188 biến thể có giọng và một lỗi FOCUS, 98 đã đo đủ và 90 còn thiếu, gồm 12 dark EQ, 42 EQ đa dải, 22 nén dải động và 14 âm lượng. E004 đã đo 7/10 biến thể đơn FOCUS và E007 đã đo 16/23. Tại C3-v35-109, C3 giữ các trị số trên Kaggle theo đăng ký. [Bảng 13 hàng của C3](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-r1/coverage.csv) · [Độ phủ quartet và sàn của bốn lỗi theo 12 lô](../../../outputs/lanes/c3/sonic_eval_v35/quartet_focus_coverage_by_shard.csv)

**C3-v35-116 · Số bài chưa góp biến thể ghép theo lỗi và lô.** Lượt CPU private v1 146985333 trên cementtttt đếm các mã bài trong giao sáu tập biến thể đã đo quartet và sàn. Mỗi ô ghi số bài chưa có biến thể ghép cho lỗi ở đầu cột, rồi đến số biến thể còn thiếu. Cột cuối đếm bài riêng trên hợp bốn lỗi. Một bài có thể thuộc nhiều cột lỗi. [13 hàng độ phủ](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-focus-r1/coverage.csv) · [Nguồn membership, manifest và phiên bản](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-focus-r1/status.json)

| Lô | EQ tối | EQ đa dải | Nén dải động | Âm lượng | Có một lỗi FOCUS |
|---|---:|---:|---:|---:|---:|
| E001–E003 và E005–E006 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| E004 | 0 / 0 | 2 / 2 | 1 / 1 | 0 / 0 | 3 / 3 |
| E007–E008 | 3 / 3 | 7 / 8 | 3 / 4 | 4 / 4 | 13 / 19 |
| E009–E012 | 9 / 9 | 29 / 32 | 15 / 17 | 9 / 10 | 50 / 68 |
| Toàn bộ 12 lô | 12 / 12 | 38 / 42 | 19 / 22 | 13 / 14 | 66 / 90 |

E004 hiện có 12/18 bài và 81/126 biến thể vocal ghép đủ. Một trong 12 bài mới đủ bốn trên bảy biến thể. Trong mẫu đơn FOCUS của lô, 6/9 bài và 7/10 biến thể đã ghép. Nếu đo đủ 45 biến thể còn lại ở cả ba bộ tách, lô này sẽ bổ sung sáu bài vocal và ba bài đơn FOCUS vào hai mẫu gộp, lần lượt đưa độ phủ lên 121 bài/847 biến thể và 75 bài/101 biến thể. Các hiệu C1-233 vẫn dùng mẫu đã đo 115/802 và 72/98. [Độ phủ theo lô](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-focus-r1/coverage.csv) · [Các hiệu đã kiểm](../../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/localisation.csv)

**C3-v35-117 · Lấy cùng mẫu sau khi nối E004.** Khi checkpoint E002–E004 r2 có thêm số đo, C3 ghép ba luồng gồm E001 r1, E002–E004 r2 có kế thừa các hàng đã đo và E005–E008 r1. Tùy chọn `--common-quartet` tạo thêm `common_localisation.csv` và `common_floors.csv`. Để vào hai bảng này, trên cùng mã biến thể, mỗi bộ tách phải có khoảng cách từ z(X), z(C), z(Cv) và z(S) tới z(C) của chính nó, khoảng cách trực tiếp giữa z(S) và z(Cv), cùng giá trị sàn. Bốn SHA-256 của X, C, Cv và S phải khớp giữa ba bộ trên chính biến thể đó. Sau khi lấy giao, bộ xuất tính lại trọng số và CI95 theo bài và nghệ sĩ. Các bảng C1-177 vẫn ghi mẫu riêng của từng bộ tách. [Mã tính bảng chung](../../../src/lanes/c3/sonic_val_tables_v35.py) · [Ba luồng và lệnh cho lần nối](../../lanes/c3/NEXT_ACTIONS.md)

**Độ phủ của các bảng chung sau E004.** Với bảng có `--common-quartet`, C3-v35-119 đối chiếu sáu tập mã biến thể đã góp số liệu, gồm ba bộ tách cho mỗi bảng khoảng cách và sàn. Trong `coverage.csv`, đọc `common_quartet_floor_tracks` và `common_quartet_floor_variants` cho mẫu vocal, `common_focus_single_tracks` và `common_focus_single_variants` cho mẫu có đúng một lỗi FOCUS. Hàng `all` đếm trên toàn bộ các lô. Cột `finite_outside_common_variants` đếm các biến thể có đủ số hữu hạn ở cả ba bộ nhưng nằm ngoài mẫu chung. Các cột theo từng bộ tách vẫn cho biết độ phủ riêng. [Bộ đếm theo thành viên thực dùng](../../../src/lanes/c3/sonic_quartet_coverage_v35.py) · [Phép thử khi SHA-256 của S khác nhau](../../../tests/lanes/c3/test_sonic_val_tables_v35.py)

Bộ thu mặc định lấy trạng thái và độ phủ. C3 giữ danh sách thành viên từng biến thể trên Kaggle và kiểm các bảng chung từ đầu ra gốc trước khi giao hiệu mới. Mốc đã đo của C1-233 là 115 bài/802 biến thể. [Độ phủ hiện có](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-focus-r1/coverage.csv) · [Đối chiếu gốc C1-233](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-c1-233-vocal-k4-r1/check.json)

**C1-219 · Cả 802 biến thể có quartet và sàn chung đều đã đo đủ ba chỉ số bản phối ở 17 phương án.** C3 ghép các mã thành viên quartet gốc với từng hàng bản phối tại C3 `18afa6dd02` và C4 `1189f3f4ce` (v052/v078). Trên 802 biến thể của 115 bài, H-C1 và từng mức blend đều có Audiobox PQ, Mel-SSIM và Multi-Mel-SNR. Mẫu cần ghi công giữ 113 bài/788 biến thể/111 nghệ sĩ. Tại hai pin này, bảy lô E001–E007 có 127 bài/889 biến thể vocal đủ các số đo bản phối. Trong số đó, 802 biến thể cũng đủ phép đo giọng từ bản lỗi, bản sạch, bản sạch qua VAE, bản SonicMaster phục hồi và sàn ở cả ba bộ tách. Các mẫu số đều ở bước trước khi tìm giao PQ. Phép so giọng giữa H-C1 và blend ở E001 có cùng 126/133 biến thể của 19 bài ở ba bộ tách. [Giao hai mẫu theo 12 lô](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-mix-r1/coverage.csv) · [Mốc đo bản phối và nguồn membership](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-mix-r1/status.json) · [Mẫu số riêng của phép so giọng phương pháp](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-vocal-e001-e008-r1/coverage.csv)

**Tái tạo bảng độ phủ từ nhánh tích hợp.** Để đối chiếu mốc lịch sử của C1-219 và bảng CSV đã tích hợp, chạy tại gốc worktree C1 trong môi trường Python của dự án có NumPy. Tại C3-v35-108, bảng CSV bao gồm E008 S và E012 T. Lệnh đọc trạng thái phép đo và các manifest đã tích hợp. Mười hàng kết quả phải khớp bảng theo lô và theo panel.

```sh
PYTHONPATH=scripts/lanes/c3 python - <<'PYTHON'
import csv
from pathlib import Path
import sonic_mixture_coverage_v35 as mixture

_, snapshot = mixture.frozen_vocal_mixture_support(
    "18afa6dd0267f6730ea5934e70927b3fe621d4e4",
    "1189f3f4ce6a588b5f4239015913a60b56464029",
)
assert (snapshot["finite_vocal_tracks"], snapshot["finite_vocal_variants"]) == (175, 1225)
rows, _ = mixture.coverage_with_vocal_rows(mixture.OUT, Path("outputs/lanes/c4/jobs"))
with (mixture.OUT / "mixture_technical_coverage.csv").open(newline="") as source:
    saved = list(csv.DictReader(source))
assert [{key: str(value) for key, value in row.items()} for row in rows] == saved
total = {r["panel"]: (r["mix_ready_17_tracks"], r["mix_ready_17_variants"])
         for r in rows if r["pr5_shards"] == "e001-e012"}
assert total == {"focus_union": (275, 1562), "vocal": (211, 1477)}
print(len(rows), "hàng độ phủ khớp")
PYTHON
```

## C1-185 · Kiểm tra bản thu qua ranh giới TRAIN/VAL

Sáu bài đánh giá có cả tên chuẩn hóa và thời lượng toàn bài trùng với một hoặc nhiều ID ở split TRAIN của tác giả. Đây là các cặp cần kiểm tra bản thu. Phép so PCM trên 303 bài trước đó đối chiếu trong các vai trò VAL. Lần này C1 chỉ đọc metadata gốc, trước khi mở kết quả đánh giá. [Danh sách và định vị từng cặp](recording_candidates.csv) · [Phép kiểm PCM trong VAL](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-clean-overlap-r1/SUMMARY.md)

C1 dùng tên và thời lượng trong sidecar tại revision `04cc0dd51ff748b41373308d9ee152796c840233`. Với mỗi ID, hàng `<source_id>_deg1` định vị bản sạch `gt_flac`. Tên được giải mã thực thể HTML, chuẩn hóa Unicode NFC, gấp chữ hoa/thường và tách từ tại ký tự ngoài chữ hoặc số. Dấu và thứ tự từ được giữ. C1 so 331 bài đã chia vai trò với 23.500 ID TRAIN và 500 ID VAL. Có 39 cặp trùng tên qua ranh giới TRAIN/VAL, gồm ba cặp từ mẫu chọn và 36 cặp từ mẫu đánh giá. Một cặp nữa nằm trong mẫu đánh giá, mang hai tên nghệ sĩ và hai thời lượng khác nhau. Không có cặp trùng tên giữa mẫu chọn và mẫu đánh giá.

Trong 39 cặp qua hai split có 11 cặp khớp cả thời lượng, đều thuộc mẫu đánh giá. Sáu ID VAL này gồm ba bài có giọng (21 biến thể) và hai bài nhạc không lời có biến thể FOCUS (4 biến thể). Bài thứ sáu nằm ngoài FOCUS/vocal. Sáu cặp cùng liên quan tới một bài mang tên *El Dorado*. Chín ID đối ứng thuộc riêng POOL_TRAIN trong hồ sơ dự án. Hai ID còn lại thuộc danh sách bảo vệ v33. Cả 11 ID đối ứng đều vắng trong log 147 nguồn đã lấy mẫu ở lần huấn luyện E3. Nhãn TRAIN mô tả split phát hành của tác giả, còn mức tiếp xúc của checkpoint gốc vẫn cần hồ sơ huấn luyện. [Các nguồn được bảo vệ](../../../outputs/lanes/c3/splits_v33/protected_sources.json) · [Nguồn điều kiện và cách chia vai trò](../SONIC_VAL_DESIGN.md)

C1 đã giao C3 bảy cặp thuộc riêng POOL_TRAIN có hai đoạn sạch chồng nhau 5–29 giây nếu dùng cùng trục thời gian gốc. Chúng liên quan đến bốn bài VAL. Hai cặp POOL_TRAIN khác có hai đoạn rời nhau. Hai ID bảo vệ chỉ được ghi nhận qua metadata. C3 đối chiếu riêng trên Kaggle bằng phần âm thanh chồng nhau có tín hiệu. Vai trò và mẫu số vẫn theo manifest đã khóa trong khi các cặp còn là ứng viên. Nếu xác minh được cùng bản thu, C1 áp quy tắc nhóm bản thu đã đăng ký và ghi rõ tác động lên mẫu số. Các bản khác tên hoặc có chỉnh sửa vẫn có thể lọt qua phép rà tên. [Quy tắc xử lý bản thu trùng](../../../scripts/v34/release_sonic_val.py) · [Chương trình xuất danh sách](../../../scripts/v34/sonic_val_recording_candidates.py)

C1 đã tính trước tác động lớn nhất của riêng bảy cặp đang đối chiếu. Hai ID `1879672` và `1948933` đóng góp mỗi bài bảy biến thể có giọng. Hai ID `1808180` và `2137220` đóng góp mỗi bài hai biến thể FOCUS. Các đối ứng TRAIN cùng trỏ về một ID VAL chỉ làm giảm mẫu số một lần nếu được xác minh. [Manifest đánh giá theo từng biến thể](evaluation.jsonl)

| Điều kiện về danh tính bản thu | Toàn bộ đánh giá (bài / biến thể) | FOCUS hoặc vocal (bài / biến thể) | Vocal (bài / biến thể) |
|---|---:|---:|---:|
| Danh sách C1-171 trước đối chiếu | 307 / 2.149 | 279 / 1.580 | 213 / 1.491 |
| Giả sử cả bốn ID VAL đều có ít nhất một đối ứng TRAIN được xác minh | 303 / 2.121 | 275 / 1.562 | 211 / 1.477 |

Cả bảy cặp đều nằm ngoài mẫu chọn 24 bài. Bảng ghi hai kịch bản đã tính trước khi biết kết quả. Quyết định C1-186 bên dưới dùng các cặp C3 đã xác minh.

Từ gốc worktree, lệnh `python3 scripts/v34/sonic_val_recording_candidates.py --metadata-dir <thu_muc_sidecar>` xuất CSV ra stdout. Định vị Parquet và hai ordinal bắt đầu từ 0. SHA-256 của CSV gửi C3 là `6bb816308dabf0d5ced8b788675980f02f5ab2521d41ccdfb530306dc9701e07`.

## C1-186 · Quần thể đánh giá sau đối chiếu bản thu

C1 loại bốn ID VAL cùng 28 biến thể trước khi xem kết quả đánh giá. C3 đã kiểm đủ bảy cặp trên 11 hàng gốc của C1-185 và tính lại kết quả trên đúng hai đoạn âm thanh đã căn. Bốn ID VAL đều có ít nhất một đối ứng POOL_TRAIN trùng mẫu PCM stereo trên toàn đoạn đã căn. Quy tắc nhóm bản thu của C1-170/171 ưu tiên nguồn lịch sử, rồi mới xét vai trò chọn và đánh giá. [Bằng chứng từng cặp của C3](../../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-train-recording-id7-r1/pairs.csv) · [Quy tắc áp dụng](../../../scripts/v34/release_sonic_val.py)

| ID VAL | ID POOL_TRAIN có liên kết được xác minh | Bằng chứng trên đoạn hoạt động | Lô C1-171 | Số hàng loại FOCUS/vocal · vocal |
|---|---|---|---|---:|
| 1808180 | 1534935 | PCM stereo trùng 29 giây | e007 | 2 · 0 |
| 1879672 | 1907216 và 2035796 | PCM stereo trùng 6 giây với 1907216. Đoạn 28 giây với 2035796 đạt tiêu chí v14. | e008 | 7 · 7 |
| 1948933 | 1948919 | PCM stereo trùng 5 giây | e009 | 7 · 7 |
| 2137220 | 2137323 | PCM stereo trùng 15 giây | e010 | 2 · 0 |

Hai cặp còn lại của 1879672 với 1557846 và 2218177 chưa phân định. Bốn cặp ngoài phạm vi so âm thanh của yêu cầu (hai đoạn rời và hai đối ứng bảo vệ) chỉ có metadata. Các đối ứng TRAIN được xác minh đều vắng trong log 147 nguồn E3 đã lấy mẫu. Mức phơi nhiễm của checkpoint SonicMaster gốc với từng ID vẫn chưa rõ.

| Quần thể C1-186 | Bài / biến thể hợp lệ | Bài / biến thể có tên nghệ sĩ | Tên nghệ sĩ khác nhau |
|---|---:|---:|---:|
| Toàn bộ đánh giá | 303 / 2.121 | 299 / 2.093 | 285 |
| FOCUS hoặc vocal | 275 / 1.562 | 271 / 1.534 | 258 |
| Vocal | 211 / 1.477 | 207 / 1.449 | 196 |

Bốn bài chưa rõ tên nghệ sĩ tiếp tục góp vào ước lượng chính cân đều bài khi đủ các phép đo ghép. C3 lấy giao với manifest C1-186 trước khi ghép X/C/Cv/S, tìm giao PQ của H-C1 với blend, gán trọng số và lấy mẫu lại. Mỗi endpoint tiếp tục có mẫu số thực và lý do thiếu riêng. Các lần render và chấm đã nộp giữ định danh, các lô vẫn theo thứ tự C1-171. E001 còn đủ 141 hàng. [Tên nghệ sĩ theo ID](artist_credits.csv) · [Cấu hình đã khóa](pipeline.json)

Bộ đọc H-C1 của C2, bộ chấm của C3 và chỉ mục blend của C4 cùng chọn đúng 1.562 định danh biến thể FOCUS/vocal từ danh sách chạy có 1.580 hàng. Ở lô E001, C4 đã giao đủ 2.256 khóa blend trên 141 hàng của 24 bài. C2-216 đã giao đủ H-C1 của cùng 141 hàng. Với toàn bộ mẫu hợp lệ, lưới 16 mức có 24.992 khóa. Chi phí thực thi và các locator tiếp tục tính trên lượt chạy thực tế. [Chỉ mục blend](../../../outputs/lanes/c4/requests/v35_val_blend.json) · [Bộ đọc độ phủ H-C1](../../../scripts/lanes/c2/primary_coverage.py)

C1-188 đã kiểm lại bộ xuất ngay trên nhánh tích hợp. Với số giả gắn vào 1.580 hàng kỹ thuật gốc, lọc theo C1-186 ngay trong bộ xuất cho cùng năm tệp CSV như loại hẳn các hàng đó trước khi đọc. Phép kiểm riêng của C1 khớp 55.536 trọng số trên 177 tổ hợp phép so, panel và cách cân. Trong bốn cache X thực, 4.686 trong 4.740 ô READY thuộc danh sách hiệu lực. [Kết quả kiểm bộ xuất và độ phủ cache](../../../outputs/lanes/c3/sonic_eval_v35/c1-186-eligibility-fixture/result.json)

Trong 258 tên nghệ sĩ của quần thể FOCUS/vocal có credit, 247 tên góp một bài, 10 tên góp hai bài và Igor Pumphonia góp bốn bài. Cả bốn bài này đủ điều kiện sau khi loại bản thu 1808180. Tám tên có mặt trong mẫu chọn cũng xuất hiện trên 12 bài FOCUS/vocal đủ điều kiện. Những số đếm này dùng để kiểm trọng số sau khi ghép các phép đo. [Credit theo từng ID](artist_credits.csv)

Manifest [evaluation_c1_186.jsonl](evaluation_c1_186.jsonl) có SHA-256 `34339c5182903b701170f47dd0e2216e2a56cdaad34bab813b2a2552638f1b5d`. Mỗi hàng giữ nguyên byte, thứ tự và định vị của C1-171. Từ gốc worktree, lệnh sau tái tạo danh sách từ metadata đã pin và kết luận độc lập của C3.

```sh
python3 scripts/v34/release_sonic_val.py evaluation \
  --c1-185-pairs outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-train-recording-id7-r1/pairs.csv \
  --output docs/v35/sonic_val/evaluation_c1_186.jsonl
```
