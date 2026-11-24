# BLEND 16 mức trên SonicMaster VAL

C4 dựng BLEND trên cùng X và S của H-C1 theo 84 lô C1-171. Lưới thực thi gồm 279 bài/1.580 biến thể FOCUS hoặc vocal, tối đa 25.280 khóa. Mẫu phân tích C1-186 gồm 275 bài/1.562 biến thể, tối đa 24.992 khóa. Trong đó có 211 bài/1.477 biến thể vocal. C1-170 dùng 24 bài khác với 168 biến thể để chọn bộ tách đầu vào. [Lưới thực thi C1-171](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/3696f8f3b91fa6f845835fa2fc24acfa289d9786/docs/v35/sonic_val/README.md) · [Quần thể phân tích C1-186](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/541cd94dc9a4ac648ef8da477e4a5c164ccd1180/docs/v35/sonic_val/evaluation_c1_186.jsonl)

Runner lấy hàng có `focus_union=true` trực tiếp từ manifest C1, SHA-256 `62b453c08515a07e2335814fbb8b957de8bcc230275d43e95a6ddaafe4413c37`. C4 đóng gói theo thứ tự source_id, tối đa 21 biến thể mỗi lượt CPU và giữ trọn mỗi bài trong một lượt. 84 lô `v001…v084` có thể nhận dữ liệu từ bất kỳ shard nào của C3. Tên lô của C4 chỉ xác định cách lưu đầu ra. [Mã chia lô từ manifest gốc](../../../scripts/lanes/c4/sonic_val_roster_v35.py)

C3 đã nhận đủ 12/12 shard. Trên 275 bài/1.562 biến thể hợp lệ, H-C1 và cả 16 mức BLEND dùng cùng đầu vào. [Bàn giao cuối và chi phí](#bàn-giao-e012-và-toàn-bộ-val)

## Quần thể phân tích C1-186

C1 áp dụng ưu tiên nhóm bản thu trước khi mở điểm VAL, sau khi C3 xác minh năm liên kết với POOL_TRAIN trên bốn bài. C1 loại cả bảy biến thể của mỗi bài khỏi mẫu phân tích. Toàn mẫu đánh giá chuyển từ 307 bài/2.149 biến thể sang 303 bài/2.121 biến thể. Trong lưới FOCUS/vocal, 18 biến thể thuộc bốn bài này chiếm 288 khóa. C3 dùng cùng row_id gốc cho bảng X/C/Cv/S và phép so H-C1 với BLEND tại PQ khớp. Danh sách nằm trong manifest `docs/v35/sonic_val/evaluation_c1_186.jsonl` tại commit `541cd94dc9a4ac648ef8da477e4a5c164ccd1180`, SHA-256 `34339c5182903b701170f47dd0e2216e2a56cdaad34bab813b2a2552638f1b5d`. Mỗi endpoint còn phụ thuộc vào các hàng có đủ đo lường ghép cặp. [Quyết định và bằng chứng bản thu](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/541cd94dc9a4ac648ef8da477e4a5c164ccd1180/docs/v35/sonic_val/README.md#c1-186--quần-thể-đánh-giá-sau-đối-chiếu-bản-thu)

| ID bài | Lô PR5 của C3 | Lô BLEND của C4 | Biến thể FOCUS/vocal loại | Khóa loại |
|---|---|---|---:|---:|
| 1808180 | e007 | v051 | 2 | 32 |
| 1879672 | e008 | v057 | 7 | 112 |
| 1948933 | e009 | v061 | 7 | 112 |
| 2137220 | e010 | v068 | 2 | 32 |

Trong chỉ mục, các trường `expected_keys`, `ready_keys` và chi phí ở cấp gốc theo lưới thực thi `execution_roster`. Phần `analysis_eligibility` tính từ giao của row_id đủ điều kiện và các hàng đã bàn giao, có số bài, biến thể, khóa, mẫu vocal và SHA của manifest phân tích. Mỗi lô ghi riêng các row_id bị loại và các row_id hợp lệ còn thiếu. Lý do thiếu nằm ở `missing_reasons` theo cùng row_id. Sổ RUNS.csv và `summed_reported_cost` ghi toàn bộ chi phí thực của các lượt chạy. Các locator, lô, lần chạy, số đo và chi phí đã phát hành được tái dùng theo đúng định danh gốc. Các lần bàn giao mới cho C3 ghi cả hai mẫu số. [Chỉ mục hai quần thể](../../../outputs/lanes/c4/requests/v35_val_blend.json)

V061 là lô đầu đã giao có hàng ngoài mẫu phân tích. C3 nhận 336/336 khóa trên ba bài, 21 biến thể. Bảy biến thể của bài 1948933 chiếm 112 khóa, nên C1-186 giữ 224/224 khóa trên hai bài và 14 biến thể. Sổ thực thi tính đủ 65,519 giây worker, 51,750 giây CPU và 0 GPU-giờ cho cả lô. [Kết quả worker v061](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v061-5b346ac4ab2c-r1/collected/c4-val-blend/result.json) · [Chỉ mục theo hai quần thể](../../../outputs/lanes/c4/requests/v35_val_blend.json)

Trong v068, hai biến thể `2137220_deg2` và `2137220_deg4` chiếm 32 khóa ngoài C1-186. C3 nhận 288 khóa thực thi trên bốn bài/18 biến thể, trong đó có 256 khóa hợp lệ trên ba bài/16 biến thể. [Kết quả v068](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v068-5b346ac4ab2c-r1/collected/c4-val-blend/result.json)

C3 nhận v055 và v081 trên sáu bài vocal của e008 và e012. Mỗi lượt private v1 bổ sung 336 khóa cho 21 biến thể, gồm 294 WAV nội điểm và 42 alias. Tổng thời gian worker của hai lượt là 107,571 giây, CPU 79,358 giây và GPU 0 giờ. Sau hai lô, C3 có đủ 17 đầu vào trên 260 bài/1.479 biến thể C1-186. Phần còn lại gồm 26 biến thể hợp lệ ở e008 và 57 ở e012. [Kết quả v055](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v055-f09cc5c23dcb-r1/collected/c4-val-blend/result.json) · [Kết quả v081](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v081-5b346ac4ab2c-r1/collected/c4-val-blend/result.json)

### Độ phủ đầu vào theo tên nghệ sĩ

Đến v054, lưới BLEND và H-C1 có đủ đầu vào cho 251 bài/1.416 biến thể C1-186. Khi phân tích cần tên nghệ sĩ, mẫu đầu vào giữ 247 bài/1.388 biến thể với 237 tên ghi công. Trong panel vocal, các con số tương ứng là 191 bài/1.337 biến thể đủ đầu vào và 187 bài/1.309 biến thể có tên nghệ sĩ, gồm 178 tên. Bốn bài chưa xác minh được tên có mặt trong mẫu cân đều theo bài. C4 dùng đúng chuỗi tên trong danh sách C1-178, lọc theo vai trò đánh giá và các `row_id` C1-186 đã có đủ 16 khóa. [Danh sách ghi công C1-178](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/3071e92aef64bd68f770500e9b8f0cb7c04cd16e/docs/v35/sonic_val/artist_credits.csv)

C3-v35-101 ghép số đo theo waveform và bản sạch ở cùng mốc v054/v079. Trong 251 bài/1.416 biến thể có đủ 17 đầu vào, 241 bài/1.358 biến thể đã đo đủ PQ, Mel-SSIM và Multi-Mel-SNR trước giao PQ. Khi cần credit, số đo còn 237 bài/1.330 biến thể với 228 tên. Riêng vocal có 183 bài/1.281 biến thể đủ số đo bản phối, hoặc 179 bài/1.253 biến thể với 171 tên khi cần credit. [Độ phủ kỹ thuật](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/45331a0fe4ff6c70611c3c9bdbe0941acbdcde01/outputs/lanes/c3/sonic_eval_v35/mixture_technical_coverage.csv) · [Mẫu có ghi công của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/45331a0fe4ff6c70611c3c9bdbe0941acbdcde01/docs/lanes/c3/STATE_C3.md)

Cả 24 bài/146 biến thể còn thiếu nội điểm ở mốc này đều có tên nghệ sĩ. E008 còn chín bài/47 biến thể với chín tên, e012 còn 15 bài/99 biến thể với 14 tên. Trong 23 tên của các bài còn lại, hai tên đã xuất hiện ở những bài được bàn giao. Vì vậy tổng quần thể có thông tin nghệ sĩ là 271 bài/1.534 biến thể với 258 tên. C3 xác định mẫu thực sự có đủ số đo và giao PQ khi tính kết quả theo nghệ sĩ. [Kết quả lô v054](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v054-f09cc5c23dcb-r1/collected/c4-val-blend/result.json)

Đến v082, cả 17 phương án có đầu vào trên 266 bài/1.515 biến thể C1-186. Khi cần tên nghệ sĩ, mẫu này còn 262 bài/1.487 biến thể với 250 tên. Riêng e012 đã nhận đủ lưới trên chín bài vocal/63 biến thể với tám tên. Sáu bài còn lại của e012 có 36 biến thể và cần 504 WAV nội điểm. Các số này tính trên những hàng đã đối chiếu X/S với bản gốc C3 và X/latent với H-C1. [Kết quả v082](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v082-5b346ac4ab2c-r1/collected/c4-val-blend/result.json) · [Danh sách ghi công C1-178](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/3071e92aef64bd68f770500e9b8f0cb7c04cd16e/docs/v35/sonic_val/artist_credits.csv)

### Đầu vào trên bốn panel đơn lỗi

Đến v075, C4 đã đối chiếu X/S và X của H-C1 theo từng `row_id`. Trường `analysis_eligibility.focus_faults` đếm các bài và biến thể có đủ mức BLEND trên mẫu C1-186. Cả 17 phương án đã có đầu vào trên các hàng này. Số bên phải dấu gạch là tổng đã đăng ký cho từng panel. C3 kiểm độ phủ điểm và giao PQ ở bước chấm. [Chỉ mục VAL](../../../outputs/lanes/c4/requests/v35_val_blend.json)

| Lỗi đơn | Bài có đủ đầu vào | Biến thể có đủ đầu vào | Bài vocal có đủ đầu vào | Biến thể vocal có đủ đầu vào |
|---|---:|---:|---:|---:|
| dark | 41/50 | 45/55 | 30/35 | 33/38 |
| xband | 79/102 | 89/114 | 48/63 | 55/72 |
| comp | 48/59 | 51/64 | 35/44 | 37/48 |
| volume | 31/37 | 33/40 | 23/28 | 24/30 |

Các panel dùng trường `focus_fault` trong danh sách C1-186. Có 17 biến thể vocal trên 16 bài mang nhãn `types=["comp"]` đồng thời có cờ clipping. Chúng thuộc panel vocal chung và được loại khi tính panel nén đơn lỗi. Nhiều biến thể của cùng một bài giữ các `row_id` riêng. [Quy tắc gán lỗi đơn của C1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/541cd94dc9a4ac648ef8da477e4a5c164ccd1180/scripts/v34/release_sonic_val.py#L142)

C3-v35-102 đã phát hành 15 hàng của bảng bản phối r7 trên đúng mốc đầu vào v052/v078. C4 ghép các biến thể có đủ lưới ở pin `1189f3f4ce` với trường `focus_fault` của C1-186 và tên nghệ sĩ của C1-178. Mẫu số khớp cả 15 hàng của C3 cho năm panel và ba cách cân. Trong mẫu cân đều bài, cả 241 bài/1.358 biến thể đều đã có ba số đo bản phối trên 17 phương án trước giao PQ. Bốn lỗi dark, xband, comp và volume lần lượt có 45 bài/49 biến thể, 90/101, 54/59 và 34/37. Hai cách cân cần tên nghệ sĩ giữ cùng 237 bài/1.330 biến thể với 228 tên trên mẫu FOCUS hoặc vocal. [Bảng bản phối r7 của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b54ae81ad70f38f1f61b9af1e1fae64304198235/outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-e012-r7/coverage.csv) · [Chỉ mục đầu vào tại v052/v078](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/1189f3f4ce6a588b5f4239015913a60b56464029/outputs/lanes/c4/requests/v35_val_blend.json)

## Bàn giao e001

C3 đã nhận đủ 2.256 khóa BLEND của 141 biến thể trên 24 bài trong lần phát hành e001. Đầu vào là `vanthinhh/sc203-c3-v34-val-eval-pr5-e001-r1` v1, tệp `val_eval_pr5/manifest.json`, SHA-256 `2682ef44c8e113bccf707c39eebc7be8334fc6f9c712053f75f9b695d07eb197`. Có 19 bài với 133 biến thể vocal. Cả 141 hàng đều thuộc mẫu phân tích C1-186. C1-170 dùng 24 bài khác để chọn bộ tách.

Mỗi biến thể có đúng 16 mức trên cùng đoạn chấm. 141 đầu mút α = 0 trỏ về S và 141 đầu mút α = 1 trỏ về X của C3. Tám manifest private ghi 1.974 WAV nội điểm mới, tổng cộng 20.860.774.032 byte. Các worker dùng tổng cộng 375,637 giây chạy, 293,135 giây CPU và 0 GPU-giờ. [Chỉ mục và chi phí từng lô](../../../outputs/lanes/c4/requests/v35_val_blend.json) · [Sổ chạy](../../../outputs/lanes/c4/RUNS.csv)

V001–v007 đã đủ hàng của từng lô. V008 giao 112 khóa của bảy biến thể thuộc e001. 224 khóa PENDING của v008 thuộc 14 biến thể sẽ nhận X/S ở lần phát hành sau. C4 đã giao ref, version, path và SHA từng manifest cho C3 qua các mục từ `C4-VAL-v001-00bdca14cff9-r1` đến `C4-VAL-v008-00bdca14cff9-r1`. Hai tài khoản chấm là vanthinhh và cementtttt. Chỉ mục thực thi lúc bàn giao e001 ở commit `60b990e3fb` có SHA-256 `3bc485b3b9a76a1194fae103d3c47dcd0de75f81732e740c962bb76502251b0f`.

Theo C3-VAL-E001-BLEND-B-COVERAGE-R1, lượt B đã đo PQ, Mel-SSIM và Multi-Mel-SNR trên 392 nội điểm của bốn bài/28 biến thể, gồm 294 nội điểm ở v005 và 98 ở v008. Cả 1.176/1.176 ô đo trên đoạn [0, 1.320.960) đều READY, với 0 lỗi và 0 ô tái dùng. Lúc 19:20 UTC ngày 22/11, lượt A còn chạy trên 1.582 nội điểm khác. C3 giữ giá trị đo trong kho riêng theo C1-183. [Độ phủ lượt B](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/bd07b9ac7b44dd93768cd719c2f99a88e12ae1f5/outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-assess-mix-e001-blend-b-r1/coverage.csv)

C3-VAL-E001-BLEND-COVERAGE-R1-C4 đã chốt đủ **6.768/6.768 ô READY** trên 24 bài, 141 biến thể, 16 nút và ba chỉ số PQ, Mel-SSIM, Multi-Mel-SNR. Lượt A có 4.746 ô, lượt B có 1.176 ô. Hai đầu mút X và S có 423 ô mỗi bên. Cả 2.256 khóa của e001 đủ điều kiện C1-186, gồm 1.974 nội điểm và 282 alias. C3 lưu riêng các giá trị đánh giá cho đến quyết định selector. [Độ phủ kỹ thuật lượt A của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/6fced0ae5fd8d542d3211bc81c9527b78f002338/outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-assess-mix-e001-blend-a-r1/coverage.csv)

C2-216 đã giao đủ 141/141 bản H-C1 trên đúng 24 bài và 141 biến thể của e001, gồm 133 biến thể vocal trên 19 bài. C3 có cả bản H-C1 và đủ 16 mức BLEND cho từng biến thể. Manifest H-C1 là `hc1_val/manifest.json` của `doanemily/sc203-c2-v35-val-hc1-e001-r1` v1, SHA-256 `d4b93309f498a4e8f0f2c0caa8b76347d4e8cdbf122bbb0d86df96533b0363f2`. C3 xác định số hàng có điểm ghép và số lượt giao PQ cho từng phép so. [Độ phủ hai nhánh ở C1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/81a1a5091956092cd4e66ef960ebe5260f82b932/docs/v35/sonic_val/README.md)

Theo C3-VAL-E001-VOCAL-COMMON-126-C1, cả ba bộ tách có đủ số đo giọng cho H-C1 và lưới BLEND trên cùng 126/133 biến thể vocal của e001 trước khi ghép PQ. Trong 19 bài có 17 bài đủ bảy biến thể, một bài có bốn và một bài có ba. C3 đã chuẩn bị chấm tiếp 304 thành phần trên bảy biến thể bằng các waveform đã giao. Bảng này phục vụ so sánh phương pháp ở cùng PQ. [Độ phủ phần H-C1 và BLEND A](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/8eb4f7a72a0410050613d2ad3eac70db144bb4fe/outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-assess-vocal-e001-hc1-blend-a-r1/coverage.csv) · [Độ phủ phần BLEND B](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/8eb4f7a72a0410050613d2ad3eac70db144bb4fe/outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-assess-vocal-e001-blend-b-r1/coverage.csv)

## Các lô C4 ứng với từng nhóm nguồn VAL

Đối chiếu 1.580 row_id trong bốn manifest X/C của C3 với danh sách C1-171 cho biết lô C4 nào sẽ có việc khi nhận S. Các nhóm có 279 bài riêng biệt. Hai cột khóa là số tối đa nếu toàn bộ hàng của nhóm có X/S READY. Ở mốc e001, số đã giao thực tế là 2.256 khóa. [Bốn manifest X/C tại commit C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/tree/1785fe18895203497b3801f3f81c4a90eca61b52/outputs/lanes/c3/sonic_eval_v35) · [Chỉ mục bàn giao](../../../outputs/lanes/c4/requests/v35_val_blend.json)

| Nhóm C3 | Lô C4 | Bài/biến thể C1-171 | Khóa thực thi | Bài/biến thể C1-186 | Khóa đủ điều kiện |
|---|---|---:|---:|---:|---:|
| e001 | v001–v008 | 24/141 | 2.256 | 24/141 | 2.256 |
| e002–e004 | v008–v030 | 72/418 | 6.688 | 72/418 | 6.688 |
| e005–e008 | v030–v057 | 96/504 | 8.064 | 94/495 | 7.920 |
| e009–e012 | v058–v084 | 87/517 | 8.272 | 85/508 | 8.128 |

Có hai lô nhận hàng từ hai nhóm. Với v008, e001 đã giao bảy biến thể (112 khóa), còn e002–e004 có 14 biến thể (224 khóa). Với v030, e002–e004 có chín biến thể (144 khóa) và e005–e008 có 11 biến thể (176 khóa). Khi cả hai nhóm phát hành sát nhau, thu lượt v030 đầu tiên rồi đưa các locator đã giao vào lượt bổ sung. Các lô khác có thể xử lý ngay theo những hàng READY của mình.

Đến v047 lúc 07:31:51 UTC ngày 23/11, 64 phiên bản đã giao 18.432 khóa thực thi trên 206 bài/1.152 biến thể. Sổ worker ghi 16.128 WAV nội điểm mới (170.436.962.304 byte) và 2.304 đầu mút dùng lại X/S. Tổng thời gian theo từng worker là 2.962,229 giây, tổng CPU là 2.223,057 giây và GPU là 0 giờ. Hai lượt bổ sung v008 và v030 giữ lần lượt bảy và chín biến thể của bản phát hành trước. Tổng số WAV mới khớp 14 nội điểm cho từng biến thể thực thi duy nhất. [Chi phí và locator từng phiên bản](../../../outputs/lanes/c4/requests/v35_val_blend.json) · [Kết quả v047](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v047-f09cc5c23dcb-r1/collected/c4-val-blend/result.json)

### Khép từng shard đầu vào cho C3

C3 chia các bài FOCUS hoặc vocal trong C1-171 theo thứ tự `source_id`, mỗi shard tối đa 24 bài. C4 giữ trọn từng bài khi chia lô xuất tối đa 21 biến thể. Vì vậy một lô C4 tại ranh giới có thể hoàn tất shard trước và bắt đầu shard kế tiếp. Bảng dùng cùng `row_id` và đúng bốn manifest X/S trong C1-198. [Cách C3 chia shard](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/39bb992a809120a85702e1dd85fb6fca2ed43fcc/scripts/lanes/c3/run_sonic_eval_v35.py) · [Cách C4 chia lô](../../../scripts/lanes/c4/sonic_val_roster_v35.py)

| Shard C3 | Lô C4 có đầu ra của shard | Bài / biến thể C1-171 | Bài / biến thể C1-186 | Khóa BLEND hợp lệ khi đủ |
|---|---|---:|---:|---:|
| e005 | v030–v037 | 24 / 135 | 24 / 135 | 2.160 |
| e006 | v037–v044 | 24 / 115 | 24 / 115 | 1.840 |
| e007 | v044–v051 | 24 / 137 | 23 / 135 | 2.160 |
| e008 | v051–v057 | 24 / 117 | 23 / 110 | 1.760 |
| e009 | v058–v065 | 24 / 140 | 23 / 133 | 2.128 |
| e010 | v065–v071 | 24 / 110 | 23 / 108 | 1.728 |
| e011 | v072–v079 | 24 / 168 | 24 / 168 | 2.688 |
| e012 | v080–v084 | 15 / 99 | 15 / 99 | 1.584 |

### Bàn giao e006

C3 đã nhận đủ 1.840 khóa BLEND của e006 trên 24 bài/115 biến thể lúc 06:12:54 UTC ngày 23/11. Cả 115 biến thể thuộc C1-186 và có H-C1 dùng đúng X, trong đó có 15 bài/105 biến thể vocal. E006 có 1.610 WAV nội điểm cùng 115 alias X và 115 alias S. Tám manifest v037–v044 chứa đủ lưới trên cùng đoạn chấm. [Chỉ mục và SHA-256 của từng manifest](../../../outputs/lanes/c4/requests/v35_val_blend.json)

V037 và v044 mỗi lô đóng góp 112 khóa cho e006. Sáu lô v038–v043 lần lượt đóng góp 240, 240, 336, 240, 256 và 304 khóa. Lần giao v037 giữ ID trong OUTBOX_C1. Trong v044, bảy biến thể của bài `1708338` khép e006. Mười bốn biến thể còn lại thuộc hai bài đầu của e007. C3 nhận v044 qua `C4-VAL-v044-f09cc5c23dcb-r1`, private v1, SHA-256 của manifest là `9aabd4de98356b7c56c3f212729473945b885f545b0c6c89817dbab47889272f`. [Đầu ra v044](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v044-f09cc5c23dcb-r1/collected/c4-val-blend/result.json)

Sau v044, sáu shard e001–e006 có đủ đầu vào H-C1 và BLEND trên 144 bài/809 biến thể hợp lệ. E009 cũng đã đủ trên 23 bài/133 biến thể. Trên toàn mẫu C1-186, C3 có 16.352/24.992 khóa BLEND trên 186 bài/1.022 biến thể, trong đó 137 bài/959 biến thể vocal. Tại mốc này, e010 có 1.056/1.728 khóa trên 17 bài/66 biến thể. V070 và v071 chứa sáu bài/42 biến thể còn lại của e010. [Độ phủ theo lô và theo quần thể phân tích](../../../outputs/lanes/c4/requests/v35_val_blend.json)

V070 đến C3 lúc 06:26:15 UTC và bổ sung 336 khóa hợp lệ của ba bài/21 biến thể cho e010. E010 đã có 1.392/1.728 khóa trên 20 bài/87 biến thể. Ba bài/21 biến thể cuối thuộc v071. [Kết quả v070](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v070-5b346ac4ab2c-r1/collected/c4-val-blend/result.json)

Tại mốc C3-v35-094, e001–e005 đã có PQ, Mel-SSIM và Multi-Mel-SNR trên cả 17 phương án cho 120 bài/694 biến thể. E006 có số đo trên một bài/bảy biến thể ở mốc đó. Trên toàn mẫu, bảng kỹ thuật C3 ghi 139 bài/803 biến thể đủ ba chỉ số trước khi xét giao PQ. Bản r2 C3 đóng gói trước đó có 136 bài/782 biến thể khi cân đều bài. [Độ phủ kỹ thuật C3-v35-094](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/f15e43035cf07e0105f13f310a202823035a5e1c/outputs/lanes/c3/sonic_eval_v35/mixture_technical_coverage.csv) · [Ảnh chụp bảng bản phối r2](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/f15e43035cf07e0105f13f310a202823035a5e1c/outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-e012-r2/coverage.csv)

Ở C3-v35-096, e006 đã đủ PQ, Mel-SSIM và Multi-Mel-SNR trên cả 17 phương án cho 24 bài/115 biến thể. Trên toàn mẫu C1-186, bảng kỹ thuật C3 dùng các đầu vào đến v046 và v072. Trong 201 bài/1.122 biến thể có đủ đầu vào, 183 bài/1.007 biến thể đã đủ ba số đo trên cả 17 phương án, trước khi xét giao PQ. Riêng vocal có 151 bài/1.057 biến thể đủ đầu vào và 135 bài/945 biến thể đủ số đo bản phối. Bảng r3 được đóng gói trước đó giữ 168 bài/920 biến thể khi cân đều bài, hoặc 167 bài/913 biến thể với 160 tên ghi công khi yêu cầu credit. [Độ phủ đo lường C3-v35-096](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/dcd37b28b70ecd2e576c5f87ce12462e2ef5029e/outputs/lanes/c3/sonic_eval_v35/mixture_technical_coverage.csv) · [Bảng độ phủ r3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/dcd37b28b70ecd2e576c5f87ce12462e2ef5029e/outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-e012-r3/coverage.csv)

Ở C3-v35-093, mỗi bộ tách có đủ X/C/Cv/S trên 115 bài/802 biến thể vocal. Phép so H-C1 với BLEND trên giọng có số đo trên 19 bài/126 biến thể trước khi xét giao PQ. [Độ phủ giọng tại mốc C3-v35-093](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/2ebf1983d5c3f0d40fda50250d57001300b14b45/outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-vocal-e001-e008-r1/coverage.csv)

### Mẫu vocal chung của ba bộ tách

C3-VAL-QUARTET-JOINT-SUPPORT-C1 xác nhận HTDemucs, SCNet-small và Mel-Band RoFormer KJ có đủ X/C/Cv/S cùng sàn hữu hạn trên **cùng 115 bài/802 biến thể vocal**. Có 114 bài đủ bảy biến thể và một bài e004 có bốn. Khi cần thông tin nghệ sĩ, mẫu còn 113 bài/788 biến thể với 111 tên ghi công. Số biến thể chung ở e001–e007 lần lượt là 133, 133, 140, 81, 126, 105 và 84. C3 đã phát hành bảng độ phủ tổng hợp, SHA-256 `afec324ccd86734089f11076bafcc6762dd632a4f3990702743d5e3c5bd3f48f`. [Bảng độ phủ 13 hàng của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/18afa6dd0267f6730ea5934e70927b3fe621d4e4/outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-r1/coverage.csv)

Trên SonicMaster VAL, tham chiếu cho khoảng cách tới bản sạch là z(C), phần giọng do chính bộ tách z lấy từ bản phối sạch C. Phép so trên MedleyDB dùng stem giọng thu gốc V. [Thiết kế phép đo VAL](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/8572c90507d91cb6ebd2757af1fb4cb87d7098b8/docs/v35/SONIC_VAL_DESIGN.md#L35)

Cả 802 hàng đều thuộc các shard e001–e007. H-C1 và lưới BLEND hiện có đủ đầu vào cho toàn bộ 889 hàng vocal C1-186 trong bảy shard này. Từ hai mẫu số đó, cả 802 hàng đã đo X/C/Cv/S đều có một bản H-C1 và đủ 16 mức BLEND trên cùng X/S, tổng cộng 802 bản H-C1 và 12.832 khóa BLEND. Trong phép so phương pháp, C3 xác định riêng số hàng đã đo đủ giọng và giao được PQ. [Độ phủ đầu vào theo shard](../../../outputs/lanes/c4/requests/v35_val_blend.json)

Theo C1-219, C3 đã lấy giao trực tiếp trên Kaggle giữa các `row_id` có quartet và sàn với các hàng có đủ ba số đo bản phối ở cả 17 phương án. Kết quả giữ đủ 802/802 biến thể của 115 bài trước giao PQ, gồm 788 biến thể/113 bài/111 tên khi cần credit. Bảng 13 hàng có SHA-256 `6a5c57150006f59f965423ddc2a5944623a6d5665dc70a46476db32df7df597f`. [Giao đã xác minh của C3-v35-101](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/45331a0fe4ff6c70611c3c9bdbe0941acbdcde01/outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-mix-r1/coverage.csv)

### Bàn giao e007

C3 đã nhận đủ 16 mức BLEND của e007 lúc 09:18:01 UTC ngày 23/11. Lưới thực thi có 2.192 khóa trên 24 bài/137 biến thể. Trong mẫu C1-186, cả 23 bài/135 biến thể có đủ H-C1 và BLEND trên cùng X. Đối chứng có 2.160 khóa, gồm 1.890 WAV nội điểm, 135 alias X và 135 alias S. Panel vocal giữ 18 bài/126 biến thể. C4 đối chiếu X/S theo bốn trường ref, phiên bản, đường dẫn và SHA-256. H-C1 dùng đúng X và latent của bản PR5 gốc. [Đầu vào H-C1 của C2](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/26061b923c73785596782f9df8ff707a0f0d88e0/outputs/lanes/c2/jobs/c2-v35-val-hc1-e005-e008-r1/collected/hc1_val/manifest.json)

Các lô v044–v051 đóng góp lần lượt 224, 256, 336, 336, 240, 272, 336 và 160 khóa hợp lệ cho e007. Trong v051, hai hàng `1808180_deg2` và `1808180_deg4` thêm 32 khóa chỉ thuộc lưới thực thi. Lô này đồng thời giao 144 khóa hợp lệ đầu của e008 trên ba bài/chín biến thể. Toàn bộ v051 có 336 khóa thực thi trên sáu bài/21 biến thể, trong đó 304 khóa hợp lệ trên năm bài/19 biến thể. Manifest private v1 có SHA-256 `a25b56e2f1d028adb577b8214e9948fa78ee6018620f6d65f35a71da5bd257ed`. [Manifest v051](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v051-f09cc5c23dcb-r1/collected/c4-val-blend/manifest.json)

Trước v051, C3-VAL-REMAINING-V076-C4 ghi 104 biến thể e007 đã đo đủ ba chỉ số bản phối trên 17 phương án, 21 đang chấm và 10 còn thiếu nội điểm. V051 đã giao đủ 10 biến thể này. Ở cùng mốc v076 trên toàn VAL, C3 ghi 1.217 biến thể đã đo đủ, 63 đang chấm và 282 cần waveform. Bảng sau tính số waveform còn cần bàn giao sau v051. Chỉ mục `input_releases.by_shard` dùng thứ tự bài của C1-171 để giữ đúng ranh giới shard C3, sau đó lọc các hàng C1-186. Mỗi hàng hợp lệ còn thiếu cần 14 nội điểm. [Chỉ mục theo shard C3](../../../outputs/lanes/c4/requests/v35_val_blend.json)

| Shard còn thiếu | Biến thể đã nhận / đăng ký | Nội điểm còn cần bàn giao |
|---|---:|---:|
| e008 | 9 / 110 | 1.414 |
| e011 | 105 / 168 | 882 |
| e012 | 0 / 99 | 1.386 |
| Tổng ba shard | 114 / 377 | 3.682 |

### Bàn giao e008

C3 nhận đủ e008 lúc 12:06:17 UTC ngày 23/11. Cả 24 bài/117 biến thể C1-171 có 1.872 khóa BLEND. C1-186 giữ 23 bài/110 biến thể với 1.760 khóa, gồm 1.540 WAV nội điểm và 220 alias. Cả 23 bài có tên nghệ sĩ, với 22 tên khác nhau. Trong panel vocal có 14 bài/98 biến thể. C4 đã ghép đúng X/S của C3 và X/latent của H-C1 trên toàn bộ 117 hàng thực thi. [Chỉ mục theo shard](../../../outputs/lanes/c4/requests/v35_val_blend.json) · [Danh sách phân tích C1-186](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/541cd94dc9a4ac648ef8da477e4a5c164ccd1180/docs/v35/sonic_val/evaluation_c1_186.jsonl)

| Lô C4 | Khóa thực thi thuộc e008 | Khóa C1-186 thuộc e008 |
|---|---:|---:|
| v051 | 144 | 144 |
| v052 | 272 | 272 |
| v053 | 336 | 336 |
| v054 | 256 | 256 |
| v055 | 336 | 336 |
| v056 | 240 | 240 |
| v057 | 288 | 176 |
| Tổng | 1.872 | 1.760 |

V057 bổ sung 11 biến thể hợp lệ của ba bài. Bảy biến thể của bài `1879672` có 112 khóa chỉ tính vào thực thi. Worker dùng 47,835 giây thực, 34,512 giây CPU và 0 GPU-giờ cho 252 WAV nội điểm mới. C4-VAL-E008-BLOCK-R1 giao bảy locator, phiên bản và SHA-256 cho C1 và C3. Sau mốc này, toàn bộ 288 khóa nằm ngoài quần thể phân tích đã có đầu vào. Phần còn thiếu là 576 khóa trên sáu bài/36 biến thể e012. [Kết quả v057](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v057-f09cc5c23dcb-r1/collected/c4-val-blend/result.json) · [Manifest v057](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v057-f09cc5c23dcb-r1/collected/c4-val-blend/manifest.json)

### Bàn giao e010

C3 đã nhận đủ 1.760/1.760 khóa BLEND trên 24 bài/110 biến thể của e010 lúc 06:50:45 UTC ngày 23/11. Sau khi áp C1-186, còn 1.728/1.728 khóa trên 23 bài/108 biến thể. Cả 108 biến thể đều có H-C1 dùng cùng X. Panel vocal của e010 gồm 14 bài/98 biến thể. Bản ghi C3 dùng để chấm gồm 1.512 WAV nội điểm, 108 alias X và 108 alias S. [Chỉ mục và SHA-256 từng manifest](../../../outputs/lanes/c4/requests/v35_val_blend.json)

Bảy manifest private v1 từ v065 đến v071 đóng góp lần lượt 16, 272, 272, 256, 240, 336 và 336 khóa hợp lệ của e010. V065 có một biến thể thuộc e010. V068 có 288 khóa thực thi và loại 32 khóa của `2137220_deg2`, `2137220_deg4` khỏi mẫu phân tích. V071 bổ sung ba bài/21 biến thể cuối, gồm 294 WAV và 42 alias. SHA-256 của manifest v071 là `de9a7507d28cacb2fa6c2c10d6a48ac5bae6bdff9efeb1df8dbec4e635e8897d`. [Kết quả v071](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v071-5b346ac4ab2c-r1/collected/c4-val-blend/result.json)

Tại mốc này, e001–e006 và e009–e010 đều đủ H-C1 và 16 mức BLEND trên tổng cộng 190 bài/1.050 biến thể hợp lệ. E007 đã có thêm năm bài/30 biến thể. Chỉ mục C4 có 195 bài/1.080 biến thể hợp lệ. Độ phủ PQ, Mel-SSIM và Multi-Mel-SNR trên cả 17 phương án ở mốc độc lập C3-v35-095 là 139 bài/803 biến thể trước ghép PQ. [Bảng đo của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/ef09176ae318650f5a579e63906d1151b93f2aa3/outputs/lanes/c3/sonic_eval_v35/mixture_technical_coverage.csv)

C3-VAL-E010-MIX-COVERAGE-C4 xác nhận e010 đã đủ ba chỉ số bản phối cho cả H-C1 và 16 mức BLEND trên 23 bài/108 biến thể hợp lệ, gồm 22 tên ghi công. Mỗi chỉ số PQ, Mel-SSIM và Multi-Mel-SNR có 1.836 ô READY, tổng cộng 5.508 ô trước khi xét giao PQ. Riêng 14 bài vocal/98 biến thể có 13 tên ghi công và 1.666 ô của từng chỉ số bản phối. Trước lô F/G đã có 51 biến thể đủ số đo. F bổ sung 36 biến thể, G bổ sung 21 biến thể khác. Hai bảng `val_method_scores/coverage.csv` v1 có SHA-256 lần lượt là `a8046cf4a9ff3d651740ad38927545908255ab2e59535de46abd10d8f19011cf` và `fb17a39a80fc236d6f875aaebfb5f3ca308e739ba8f29e563da05560fb7f677d`. [Độ phủ lô F của C3](https://www.kaggle.com/code/cementtttt/sc203-c3-v34-val-assess-mix-e009-e012-blend-f-r1/output) · [Độ phủ lô G của C3](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-val-assess-mix-e009-e012-blend-g-r1/output)

C3-v35-097 ghi 195 bài/1.085 biến thể đã có PQ, Mel-SSIM và Multi-Mel-SNR trên cả 17 phương án, trong 210 bài/1.179 biến thể đã có đủ đầu vào ở mốc đó. Riêng vocal có 146 bài/1.022 biến thể đủ ba số đo bản phối. Bảng r4 được đóng gói trước đó giữ 192 bài/1.064 biến thể khi cân đều bài. Khi cần credit, bảng giữ 190 bài/1.050 biến thể và 183 tên ghi công. Đây là độ phủ trước giao PQ. [Độ phủ kỹ thuật C3-v35-097](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/8eb4f7a72a0410050613d2ad3eac70db144bb4fe/outputs/lanes/c3/sonic_eval_v35/mixture_technical_coverage.csv) · [Bảng r4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/8eb4f7a72a0410050613d2ad3eac70db144bb4fe/outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-e012-r4/coverage.csv)

C3-v35-098 cập nhật đến v049/v075. Trong 220 bài/1.238 biến thể có đủ 17 đầu vào, C3 đã đo đủ PQ, Mel-SSIM và Multi-Mel-SNR trên 210 bài/1.179 biến thể trước giao PQ. Khi cần thông tin nghệ sĩ, số đo còn 207 bài/1.158 biến thể với 199 tên ghi công. Riêng vocal có 159 bài/1.113 biến thể đủ ba số đo bản phối. V050 bổ sung 21 biến thể vocal e007 sau mốc chấm này. [Độ phủ kỹ thuật C3-v35-098](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/838d15bc6090a0008349303feb53a038f645f5b7/outputs/lanes/c3/sonic_eval_v35/mixture_technical_coverage.csv)

Ở pin C3 `18afa6dd02`, các lô đến v052/v078 cung cấp đủ H-C1 và 16 mức BLEND trên 241 bài/1.358 biến thể. C3 đã đo đủ PQ, Mel-SSIM và Multi-Mel-SNR trước giao PQ trên 231 bài/1.299 biến thể. Trong panel vocal, 183 bài/1.281 biến thể có đủ đầu vào và 175 bài/1.225 biến thể đã có đủ ba chỉ số bản phối. V053 bổ sung 21 biến thể vocal e008 sau mốc này. [Độ phủ điểm bản phối của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/18afa6dd0267f6730ea5934e70927b3fe621d4e4/outputs/lanes/c3/sonic_eval_v35/mixture_technical_coverage.csv)

### Bàn giao e011

C3 đã nhận đủ BLEND trên 24 bài vocal/168 biến thể e011 lúc 10:26:51 UTC ngày 23/11. Cả 168 biến thể thuộc lưới thực thi C1-171 và mẫu phân tích C1-186. Mỗi lô từ v072 đến v079 đóng góp 336 khóa. Tổng 2.688 khóa gồm 2.352 WAV nội điểm, 168 alias X và 168 alias S. Theo danh sách C1-178, 22 bài/154 biến thể có tên nghệ sĩ, với 22 tên khác nhau. Hai bài còn lại vẫn góp vào mẫu cân đều theo bài. [Danh sách ghi công đã khóa](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/3071e92aef64bd68f770500e9b8f0cb7c04cd16e/docs/v35/sonic_val/artist_credits.csv)

C4 đối chiếu X/S của từng hàng với manifest PR5 e009–e012 của C3, SHA-256 `737d3deba03658d695e4fbffbfd71720709050dd76db22bc515130a461355889`. H-C1 dùng cùng X và latent trên đủ 168 hàng. SHA-256 của manifest H-C1 là `5ed6552571ff8d63050afb0f744bc79369d9f3b1fa72759e075fba422ea10a62`. C3 nhận ba bài/21 biến thể cuối qua `C4-VAL-v079-5b346ac4ab2c-r1`, private v1, kernel ID 146858531. SHA-256 của manifest là `d3b22ecf63b39f792763061e69dcf359ced41439c8f5c93cbf0b1c3bde1bb68f`. [Manifest v079](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v079-5b346ac4ab2c-r1/collected/c4-val-blend/manifest.json) · [Đầu vào H-C1 của C2](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/26061b923c73785596782f9df8ff707a0f0d88e0/outputs/lanes/c2/jobs/c2-v35-val-hc1-e009-e012-r1/collected/hc1_val/manifest.json)

C3-VAL-REMAINING-V078-C4 ghi 204 hàng còn cần nội điểm ở mốc v052/v078. V053 giao 21 hàng e008 và v079 giao 21 hàng e011. Sau v079, mười trong 12 shard VAL có đủ toàn bộ đầu vào BLEND và H-C1. E008 còn 63 biến thể cần 882 nội điểm và e012 còn 99 biến thể cần 1.386 nội điểm. [Chỉ mục theo shard C3](../../../outputs/lanes/c4/requests/v35_val_blend.json)

V080 là lô đầu của e012. C3 nhận đủ 336 khóa trên ba bài vocal/21 biến thể lúc 10:55:36 UTC. Cả 12 shard đã có đầu vào H-C1 và BLEND, trong đó mười shard đã đủ toàn bộ. E008 còn 47 biến thể hợp lệ và e012 còn 78, tổng cộng cần 1.750 nội điểm. [Manifest v080](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v080-5b346ac4ab2c-r1/collected/c4-val-blend/manifest.json)

### Bàn giao e012 và toàn bộ VAL

C3 nhận đủ năm manifest e012 lúc 12:36:57 UTC ngày 23/11. Tất cả 99 biến thể của 15 bài có đủ H-C1 và 16 mức BLEND trên cùng X/S và latent PR5. C1-171 và C1-186 đều có 1.584 khóa, gồm 1.386 WAV nội điểm và 198 alias. Cả 15 bài có credit, với 14 tên nghệ sĩ. Panel vocal gồm 14 bài/98 biến thể. Hai lượt cuối đáp ứng yêu cầu C3-VAL-E001-E011-INPUTS-C4. [Chỉ mục VAL](../../../outputs/lanes/c4/requests/v35_val_blend.json)

| Lô C4 | Bài | Biến thể | Khóa | Kernel private v1 | SHA-256 manifest |
|---|---:|---:|---:|---:|---|
| [v080](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v080-5b346ac4ab2c-r1/collected/c4-val-blend/result.json) | 3 | 21 | 336 | 146863598 | `fd22ae72aa5b3327b3c07ebc95bd70340733a432597837e5cac23e9008891c56` |
| [v081](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v081-5b346ac4ab2c-r1/collected/c4-val-blend/result.json) | 3 | 21 | 336 | 146868469 | `7e617f41ddd4067865716c364cd72288dba3847b4dbca8227dc5383627c0e19b` |
| [v082](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v082-5b346ac4ab2c-r1/collected/c4-val-blend/result.json) | 3 | 21 | 336 | 146873678 | `f763f248750a6f164fd524eb703bf409deb2e21dd918ee7b09286bba1b7dfe23` |
| [v083](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v083-5b346ac4ab2c-r1/collected/c4-val-blend/result.json) | 3 | 15 | 240 | 146878908 | `e3c2106a141710b3d724c8bc419c796ba758a40ec0e18267a5b548df68c3680c` |
| [v084](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v084-5b346ac4ab2c-r1/collected/c4-val-blend/result.json) | 3 | 21 | 336 | 146881555 | `37a1dd9e0476b710b37b2189e1481cf02cb2669ff429598aeefb29d3e1f92659` |

Đủ 84 lô đã khóa trong 86 gói private v1. V008 và v030 giữ lại lần lượt 112 và 144 khóa đã phát hành. Lưới thực thi có 25.280 khóa trên 279 bài/1.580 biến thể. Mẫu phân tích giữ 24.992 khóa trên 275 bài/1.562 biến thể, gồm 21.868 WAV nội điểm và 3.124 alias. Panel vocal có 211 bài/1.477 biến thể. Các mẫu cần credit lần lượt giữ 271 bài/1.534 biến thể/258 tên trên toàn panel và 207 bài/1.449 biến thể/196 tên trên panel vocal. Cả 24 bài chọn separator nằm ngoài bộ 279 bài thực thi. [Danh sách C1-186](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/541cd94dc9a4ac648ef8da477e4a5c164ccd1180/docs/v35/sonic_val/evaluation_c1_186.jsonl) · [Danh sách C1-178](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/3071e92aef64bd68f770500e9b8f0cb7c04cd16e/docs/v35/sonic_val/artist_credits.csv)

Tổng từ 86 kết quả worker là 22.120 WAV nội điểm mới, 233.759.028.160 byte WAV, 4.028,837 giây thực cộng theo từng worker, 3.009,176 giây CPU và 0 GPU-giờ. Có 3.160 đầu mút lấy từ X/S gốc. Chỉ mục cuối có SHA-256 `86eb06711b18f53769be884aaac9d89bdf1cee524175bb93c5619024eec9f182`. C3 phụ trách chấm điểm và xác định số bài có giao PQ. [Sổ chạy](../../../outputs/lanes/c4/RUNS.csv) · [Kết quả v084](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v084-5b346ac4ab2c-r1/collected/c4-val-blend/result.json)

## Bản phát hành e002–e004

C4 đã hoàn tất e002–e004 sau khi nhận lại quyền vận hành. V028 và v029 được giao trực tiếp cho C3 dưới ID C4-VAL-v028-962c0e92b6db-r1 và C4-VAL-v029-962c0e92b6db-r1. Mỗi manifest private v1 có 336 khóa trên ba bài và 21 biến thể. Toàn nhóm đã có 6.688/6.688 khóa trên 72 bài/418 biến thể ở cả hai quần thể. Cả 418 biến thể đều có bản H-C1 cùng SHA của X để C3 chấm. [Chỉ mục nguồn và độ phủ](../../../outputs/lanes/c4/requests/v35_val_blend.json) · [Kết quả v029](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v029-962c0e92b6db-r1/collected/c4-val-blend/result.json)

Trong 23 lượt Kaggle đọc manifest e002–e004, C4 tạo 5.852 WAV nội điểm (61.842.578.336 byte). Cùng 836 đầu mút X/S, các WAV này tạo đủ 6.688 khóa của nhóm. V008 còn giữ 112 khóa đã giao từ e001. Cộng đồng hồ của từng worker cho 1.074,584 giây chạy, 812,112 giây CPU và 0 GPU-giờ. Mỗi lượt đóng góp chi phí một lần theo ref và version. [Chi phí đo trên từng lượt](../../../outputs/lanes/c4/requests/v35_val_blend.json)

Tại C3-v35-092, cả 72 bài/418 biến thể của e002–e004 đã có H-C1 và 16 đầu vào BLEND. C3 đo đủ PQ, Mel-SSIM và Multi-Mel-SNR cho cả 16 mức trên 55 bài/316 biến thể trong nhóm này. Số biến thể của nhóm đã có đủ ba chỉ số trên cả 17 phương án tại mốc đó là 0. Trên cả bốn nhóm C1-186, C3 ghi nhận 148 bài/850 biến thể đủ đầu vào, 113/644 đủ điểm trên đường BLEND và 58/328 đủ điểm cả 17 phương án trước khi xét giao PQ. [Độ phủ kỹ thuật do C3 phát hành](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/39bb992a809120a85702e1dd85fb6fca2ed43fcc/outputs/lanes/c3/sonic_eval_v35/mixture_technical_coverage.csv)

C3 đã giao 418/418 cặp X/S trên 72 bài, trong đó có 399 biến thể vocal trên 57 bài. Tất cả 418 hàng thuộc mẫu C1-186. Manifest đầu vào là `val_eval_pr5/manifest.json` của `cementtttt/sc203-c3-v34-val-eval-pr5-e002-e004-r1` v1, SHA-256 `bad696280eb3c00ba83b7a4b500f8079ca35663d8a67dfc60060e4d1f6ef7bc4`. Lưới mới có 6.688 khóa dự kiến trên các lô v008–v030. C4 giao từng manifest qua outbox khi có đầu ra thực. [Chỉ mục các lô đã giao](../../../outputs/lanes/c4/requests/v35_val_blend.json)

Trong lượt v008, C4 đã tạo 196 WAV nội điểm cho 14 biến thể mới và tái dùng 112 khóa e001 của bảy biến thể. C3 nhận manifest v1 FINAL với 336 khóa trên 21 biến thể qua C4-VAL-v008-962c0e92b6db-r1. Mức tăng của chỉ mục là 224 khóa. [Kết quả worker v008](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v008-962c0e92b6db-r1/collected/c4-val-blend/result.json)

V030 đã giao 144/320 khóa cho C3 trên ba bài/chín biến thể của e002–e004. Có 126 WAV nội điểm và 18 alias. 176 khóa còn lại thuộc 11 biến thể e005–e008. Khi các hàng đó được phát hành, worker dùng lại chín hàng đã hoàn tất từ manifest v1 có SHA-256 `9b5d9a6eac62cf06420c29704e00dc1015e6d07be7f2345d0c6c1631211b2cd2`. [Kết quả worker v030](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v030-962c0e92b6db-r1/collected/c4-val-blend/result.json)

## Đầu vào e005–e012 và chỉ mục C1-198

C3 đã phát hành X/S cho toàn bộ 279 bài và 1.580 biến thể của C1-171. Mẫu phân tích C1-186 có đủ 275 bài và 1.562 biến thể, trong đó có 211 bài và 1.477 biến thể vocal. Chỉ mục C1-198 ghi locator native, PR5 và codec của bốn nhóm, SHA-256 `2eb27b343d5e0a98bbbc152e4326483dedcf4b7eb4e94e4ec6e14304ecbf1df0`. [Chỉ mục đầu vào do C1 khóa](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e283c4a1e182827f13a827f401718ec752c1ad5e/docs/v35/sonic_val/pr5_releases.json)

Trong chỉ mục BLEND, `input_releases.groups` ghép từng `row_id` đã giao với manifest X/S gốc của C3. Với mỗi nhóm, `input_ready_rows` đếm biến thể đã có X/S và `awaiting_output_rows` đếm biến thể còn thiếu lưới BLEND đã bàn giao. Hai trường `delivered_keys` và `analysis_delivered_keys` đếm khóa theo C1-171 và C1-186. Mỗi hàng của v008 và v030 chỉ tính một lần trong nhóm đầu vào gốc. Khi worker báo lỗi hoặc mới lưu checkpoint, lý do cụ thể nằm trong `missing_reasons` của lô. [Độ phủ và locator theo nhóm](../../../outputs/lanes/c4/requests/v35_val_blend.json)

Lúc 01:45 UTC ngày 23/11, hai nhóm e001 và e002–e004 có cả H-C1 và đủ 16 mức BLEND trên 81 bài, 465 biến thể. E001 đóng góp 141 biến thể của 24 bài, e002–e004 đóng góp 324 biến thể của 57 bài sau khi C3 nhận v024. Cả 465 hàng khớp SHA-256 của X theo `row_id`, cho 7.440 khóa BLEND có bản H-C1 để C3 chấm. C3 xác định số hàng có điểm và số lượt giao ở cùng PQ. [H-C1 e001](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/f4c7b31919c38871e16b19e6d6440543091bfb28/outputs/lanes/c2/jobs/c2-v35-val-hc1-e001-r1/collected/hc1_val/manifest.json) · [H-C1 e002–e004](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/f4c7b31919c38871e16b19e6d6440543091bfb28/outputs/lanes/c2/jobs/c2-v35-val-hc1-e002-e004-r1/collected/hc1_val/manifest.json)

C3-v35-083 đã chấm đủ hai đầu mút X và S theo PQ, Mel-SSIM và Multi-Mel-SNR trên cả 12 shard. Có 9.480 ô trên 279 bài/1.580 biến thể thực thi và 9.372 ô trên 275 bài/1.562 biến thể phân tích. Ở mốc C3 chốt, cả hai alias khớp với 494 biến thể BLEND đã bàn giao. Khi nhận nội điểm tiếp theo, C3 dùng lại điểm X/S theo cùng `row_id` và SHA của waveform. [Độ phủ C3 tại lần phát hành](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/37e9911e9aa2392a123731770cd8b7c13aae9548/docs/lanes/c3/HANDOFF_C3.md)

| Nhóm | Ref Kaggle v1 | SHA-256 của val_eval_pr5/manifest.json | Bài / hàng thực thi | Bài / hàng phân tích | Khóa BLEND dự kiến, thực thi / phân tích |
|---|---|---|---:|---:|---:|
| e005–e008 | `vanthinhh/sc203-c3-v34-val-eval-pr5-e005-e008-r1` | `11da8a5ce40c4720270def12b206e58184ca0fe88323600c9a2d86f892f92da9` | 96 / 504 | 94 / 495 | 8.064 / 7.920 |
| e009–e012 | `cementtttt/sc203-c3-v34-val-eval-pr5-e009-e012-r1` | `737d3deba03658d695e4fbffbfd71720709050dd76db22bc515130a461355889` | 87 / 517 | 85 / 508 | 8.272 / 8.128 |

E005–e008 có 65 bài/455 biến thể vocal hợp lệ. E009–e012 có 70 bài/490 biến thể vocal hợp lệ. C4 giữ từng row_id trong lô thực thi gốc, kể cả 18 hàng nằm ngoài mẫu phân tích. Hai nhóm cuối đã đóng gói theo v030–v057 và v058–v084. V030 bổ sung 11 hàng và tái dùng chín hàng đã giao. Chỉ mục đầu ra ghi riêng số khóa C3 thực sự nhận ở mỗi lô. [Chỉ mục bàn giao BLEND](../../../outputs/lanes/c4/requests/v35_val_blend.json)

Lượt bổ sung v030 đã giao đủ 320/320 khóa. C4 giữ nguyên 144 bản ghi row_id/alpha từ e002–e004 và thêm 176 khóa từ 11 hàng mới, gồm 154 WAV và 22 alias. Manifest FINAL có SHA-256 `cd1a7cdf151f7c7e02b4fb6d0c84175dc79b9174f240ee3c8474012ff9184a2b`. [Kết quả bổ sung v030](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v030-f09cc5c23dcb-r1/collected/c4-val-blend/result.json)

C3 đã nhận lô đầu của e009–e012 qua C4-VAL-v058-5b346ac4ab2c-r1. V058 giao đủ 336/336 khóa trên ba bài/21 biến thể, gồm 294 WAV và 42 alias, dùng 0 GPU-giờ. [Kết quả v058](../../../outputs/lanes/c4/jobs/c4-v35-val-blend-v058-5b346ac4ab2c-r1/collected/c4-val-blend/result.json)

## Sử dụng runner với bản phát hành kế tiếp

**Dữ liệu giao từ C3.** C4 cần locator private có ref, version và path của JSON chứa đúng X và S dùng cho H-C1. Runner đọc `design_commit=e86c43c5171c26214ea84aa6e76497b2f732548b`, `revision=04cc0dd51ff748b41373308d9ee152796c840233`, `role=held_out_for_design`, `status` và `rows`. Mỗi hàng mang row_id, source_id, prompt, mảng types theo đúng thứ tự, status, reason, x và s. Với hàng READY, hai locator phải có phiên bản. C4 cũng nhận pin phát hành C1-171 ở design_commit và digest roster C1-171 thay cho trường revision. Worker đối chiếu digest của chính JSON trên Kaggle. Chỉ mở FLAC X gốc và WAV S PCM16 đọc lại. Mọi nút dùng cùng gain và đoạn [0, 1.320.960) của 1.323.000 khung stereo 44,1 kHz. Hai đầu mút trỏ về tệp gốc. 14 nội điểm dùng cùng hàm float64 và WAV FLOAT32 của FREEZE. [Runner](../../../scripts/lanes/c4/ext_blend_v35.py) · [Bằng chứng 16 nút trên DEV_FIT](EXT_BLEND_v35.md)

Các lệnh sau chạy từ gốc worktree C4, với JSON C3 đã thu và locator trong thông báo phát hành. Lệnh đầu liệt kê số hàng READY giao với từng lô. Lệnh prepare in thư mục cần submit hoặc trả lại lượt đã hoàn tất khi mọi đầu vào khớp.

~~~sh
python scripts/lanes/c4/sonic_val_roster_v35.py --release "$c3_json"
python scripts/lanes/c4/ext_blend_job_v35.py prepare-val hoangan269 "$c3_json" --shard "$batch" --ref "$c3_ref" --version "$c3_version" --path "$c3_path"
python scripts/lanes/c4/ext_blend_job_v35.py submit "$job_folder"
python scripts/lanes/c4/ext_blend_job_v35.py coverage --val --save
~~~

Trong `c4-val-blend/manifest.json`, từng khóa ghi nguồn waveform hoặc alias, tình trạng và nguyên nhân thiếu. Lượt bổ sung giữ các locator đã phát hành. Collector cấp quyền đọc cho các tài khoản chấm của C3, lưu chi phí và độ phủ, rồi ghi tin vào OUTBOX_C4 và con trỏ vào INBOX_C3 theo cùng ID. Chỉ mục VAL được ghi khi có kết quả. C3 dựng đường BLEND tại PQ của bản phối, báo số bài và biến thể ghép được cùng tỷ lệ giao, bao gồm các lượt thiếu giao trong mẫu số. [Hợp đồng về hai câu hỏi nghiên cứu](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/3696f8f3b91fa6f845835fa2fc24acfa289d9786/docs/v35/sonic_val/pipeline.json)

Bộ nộp, lệnh kiểm trạng thái và bộ thu lần lượt giữ cùng một khóa cho từng job BLEND. Nếu lần ghi sau khi Kaggle nhận job bị gián đoạn, bộ thu lấy lại ID và phiên bản từ ref private, đối chiếu SHA-256 mã chạy rồi đọc hai tệp JSON theo số phiên bản. Lệnh `deliver` cũng dùng quy trình thu này với job COMPLETE còn thiếu thông tin bàn giao. Trên v005, cả manifest và kết quả đọc theo v1 đều khớp bản đã giao cho C3. [Bộ thu](../../../scripts/lanes/c4/job_c4.py) · [Phép thử nộp và đọc trạng thái đồng thời](../../../tests/lanes/c4/test_dispatch_read_recovery.py)

Ở v077, Kaggle trả HTTP 429 cùng `Retry-After: 10` khi đọc trạng thái. Bộ thu lấy lại đúng private v1, kernel 146848513, và giao cho C3 lúc 09:33:00 UTC. Trong cùng một lệnh đọc, hàm kiểm trạng thái và hàm kiểm số phiên nay chọn khoảng dài hơn giữa thời gian chờ sẵn có và giá trị `Retry-After` do máy chủ trả về. Hai hàm nhận cả số giây lẫn mốc giờ HTTP. [Kiểm trạng thái](../../../scripts/lanes/c4/dispatch_io.py) · [Kiểm số phiên](../../../scripts/lanes/c4/live_capacity_c4.py)

**Bảng timing cho mẫu chọn.** C2 đo thời gian worker và từng biến thể khi phục hồi. C3 đo chặng PR5 trên cùng hàng. Trình tổng hợp nhận các thư mục job C2 bằng `--c2-job` và từng manifest PR5 bằng `--pr5-manifest`, kể cả các lượt đã dùng để resume. Nó ghép ref, version và digest, kiểm tập khóa, cấu hình thiết bị và tính một lần cho mỗi giây đầu vào đã hoàn tất. Bảng theo bài giữ từng ID còn thiếu và nguyên nhân. Cột tổng nối tiếp chỉ có số khi hai chặng cùng phạm vi. [Quy ước thời gian C4-v35-015](SELECTOR_TIMING_v35.md) · [Mã tổng hợp](../../../scripts/lanes/c4/selector_timing_v35.py) · [Bảng theo bộ tách](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv) · [Bảng theo bài](../../../outputs/lanes/c4/sonic_val_v35/selector_tracks.csv)

Ở bàn giao C3-VAL24-NATIVE-R1-C4 ngày 22/11, C3 đã đưa đủ X/C của 168/168 biến thể lên Kaggle. Worker stage dùng 703,1594 giây cho vận chuyển và kiểm 24 bài. Chi phí stage này được ghi riêng ở các cột shared_native. [Bản phát hành X/C riêng tư](https://www.kaggle.com/code/cementtttt/sc203-c3-v34-val-selector-stage24-r1/output)

~~~sh
r3_check=../lane-c3-verify/outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-pr5-24-r3/hardware_check.json
c2_check=../lane-c2-method-b/outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r1/collected/selector_pr5/hardware_check.json
c2_r2_check=../lane-c2-method-b/outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r2/collected/selector_pr5/hardware_check.json
c2_r3_check=../lane-c2-method-b/outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r3/collected/selector_pr5/hardware_check.json
c2_r4_check=../lane-c2-method-b/outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r4/collected/selector_pr5/hardware_check.json
c2_r5_check=../lane-c2-method-b/outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r5/collected/selector_pr5/hardware_check.json
c2_r6_check=../lane-c2-method-b/outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r6/collected/selector_pr5/hardware_check.json
python3 scripts/lanes/c4/selector_timing_v35.py --c2-job "$c2_job" --pr5-manifest "$pr5_json" --pr5-hardware-check "$r3_check" --pr5-hardware-check "$c2_check" --pr5-hardware-check "$c2_r2_check" --pr5-hardware-check "$c2_r3_check" --pr5-hardware-check "$c2_r4_check" --pr5-hardware-check "$c2_r5_check" --pr5-hardware-check "$c2_r6_check" --output outputs/lanes/c4/sonic_val_v35
~~~

Truyền từng lượt bổ sung bằng cách lặp lại đối số tương ứng. Cột `post_pr5_wall_s` gồm nạp mô hình và I/O của C2. Cột `full_staged_s` cộng thời gian này với `pr5_worker_wall_s − setup_s` của lượt PR5 thực tế, gồm nạp PR5, dựng S và xuất latent trung gian. Hai chặng có biên đo rời nhau, kể cả khi cùng một phiên bản kernel chạy cả hai theo C1-190. Lần đo trọn pipeline bằng một đồng hồ có cột riêng. Mỗi bảng theo dõi số hàng so được và ref/version gốc. [Phép thử công thức, resume và dữ liệu thiếu](learn/sonic_val_timing_v35.md)

Cột `shared_native_transport_wall_s` lấy trực tiếp từ bản phát hành X/C của C3. Tử số 703,159403298 giây và mẫu số 5.040 giây đầu vào dùng chung cho ba arm. Các cột `shared_native_*` lặp cùng giá trị để đọc từng hàng riêng. Tổng phục hồi bắt đầu ở thời điểm nạp mô hình PR5. [Manifest staging C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/cf3bdaa3af1fe3a742aa8d8eb45ce6cd9516f4cd/outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-stage24-r1/manifest.json)

Trong bảng từng bài, `inference_s` cộng thời gian bộ tách và decoder của C2. Cột `paired_pr5_inference_s` cộng thời gian PR5 cho đúng các hàng đã ghép theo ref/version của manifest C2 sử dụng. Cột `paired_staged_inference_s` cộng phần PR5 với hai bước suy luận C2 trên cùng các hàng và phần cứng. Số hàng, giây đầu vào, ref đo gốc và ID thiếu PR5 nằm cạnh các thời gian này. Khi một lượt PR5 bị gián đoạn rồi hoàn tất ở lượt sau, bảng tổng cộng chi phí từ nạp mô hình của mỗi worker đúng một lần. Giây âm thanh vẫn tính theo khóa thành công duy nhất. [Định dạng thời gian C2](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/44627317b0278a26392c5582625286408354215d/scripts/lanes/c2/selector_worker.py) · [Kiểm phép ghép qua hai lượt PR5](../../../tests/lanes/c4/test_sonic_val_workflow.py)

## C1-180 và số đo PR5 của mẫu chọn

C3-VAL24-PR5-R1-C4 giao đủ 168/168 hàng của 24 bài, gồm X/S/latent, thời gian từng hàng và thông tin thiết bị. Manifest v1 ở `selector_pr5/manifest.json`, SHA-256 `9bfd7570b122376d89734e2a3ffddc77b3cb2e7c3a0bf1681cca46dac0845b74`. Worker dùng một Tesla T4 trên cuda:0, batch 1, FP32/TF32, AMP tắt và 0 lượt warm-up. Một lần thực thi chung cho 5.040 giây đầu vào dùng 2.227,106 giây worker, gồm 62,915 giây setup và 31,685 giây nạp mô hình. Từ lúc bắt đầu nạp đến khi xuất xong là 2.164,191 giây, tương đương 0,42940 giây worker trên giây đầu vào. Riêng suy luận PR5 theo đồng hồ từng biến thể cộng lại là 2.094,036 giây. [Lượt PR5 private v1](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-val-selector-pr5-24-r1/output)

Bảng theo arm giữ lần đo thật trong các cột `shared_pr5_*`, kể cả khi chưa có đầu ra C2. `shared_pr5_attempts` ghi ref/version/path, digest, biên đo và thiết bị của từng lượt. Bảng theo bài cộng đồng hồ suy luận PR5 gốc, tính một lần cho mỗi cặp biến thể và lượt đo. Các trường `paired_*` điền khi có hàng C2 ghép được. Bộ tạo bảng mặc định đọc bản phát hành PR5 v1 đã khóa. Khi đánh giá một chuỗi khác, truyền rõ từng manifest PR5 và từng thư mục job C2 thực sự đóng góp.

C1-180 giữ đầu vào v1 cho ba arm chất lượng. Cờ `shared_pr5_matches_registered_hardware` bằng false vì worker v1 được cấp một T4. Nếu C2 cũng được cấp một T4 và các điều kiện khác khớp, tổng nối tiếp có thể báo mô tả. Nếu C2 được cấp hai T4, bảng để trống tổng ghép giữa hai cấu hình. Đường đo theo đăng ký cần hai T4 thực cấp ở cả hai chặng, chạy trên cuda:0 và cùng 168 hàng. C4-v35-024 yêu cầu xác nhận số thiết bị trước lượt đo C3 và C2, rồi gắn ref/version của đúng hai lượt với mẫu số. Chỉ ref thật sau khi phát hành được dùng để tính thời gian. [Điều kiện đo](SELECTOR_TIMING_v35.md) · [Bảng thời gian](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv)

C1-181 đăng ký chuỗi PR5 và phục hồi có định danh riêng. C1-189 ghi nhận lượt PR5 timing r2 của cementtttt dừng trước nạp mô hình ở 0/168 hàng. Trong bảng hiện hành, các cột `quality_chain` và `measured_chain` chứa ref, version, path và SHA của PR5 một T4 cùng lượt chất lượng C2-233 dùng chính PR5 đó. C4 dùng đồng hồ riêng từng chặng. Tổng thời gian đủ điều kiện vẫn thiếu vì hai worker được cấp số T4 khác nhau. Các lượt kiểm timing và chẩn đoán có đồng hồ trong lịch sử chung. [Bảng hiện hành](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv)

Khi có các lần chạy riêng, lệnh dưới đây giữ bảng điểm gắn với bộ render chất lượng và cộng thời gian từ các worker đo thực. Lặp lại đối số tương ứng cho từng lần thử có đóng góp. Nếu cùng một lần chạy phục vụ hai mục đích, có thể dùng cùng bằng chứng cho cả hai.

~~~sh
python scripts/lanes/c4/selector_timing_v35.py --quality-pr5-manifest "$quality_pr5_json" --quality-c2-job "$quality_job" --pr5-manifest "$measured_pr5_json" --c2-job "$measured_job" --pr5-hardware-check "$r3_check" --pr5-hardware-check "$c2_check" --pr5-hardware-check "$c2_r2_check" --pr5-hardware-check "$c2_r3_check" --pr5-hardware-check "$c2_r4_check" --pr5-hardware-check "$c2_r5_check" --pr5-hardware-check "$c2_r6_check" --output outputs/lanes/c4/sonic_val_v35
~~~

Lượt chất lượng đã phát hành là `doanemily/sc203-c2-v35-selector-val24-r1` v1, dùng đầu vào từ `vanthinhh/sc203-c3-v34-val-selector-pr5-24-r1` v1. Tên `doanemily/sc203-c2-v35-selector-val24-timing-r1` được C2-207 dành trước cho chặng phục hồi đo riêng. C4 ghi ref/version/path/SHA thật khi chặng đó chạy và giữ các lần thử lại có đóng góp chi phí. C3 chấm bản phối của lượt chất lượng.

C3-VAL24-TIMING-ISSUED-R2-C4 ghi nhận cementtttt/sc203-c3-v34-val-selector-pr5-24-r2 v1 được nộp lúc 18:40 UTC. Theo C1-189, driver thấy hai T4 và CUDA thấy một. R2 dừng trước PR5, đã dùng 2,14293675 giây kiểm thiết bị và tạo 0/168 hàng. C4 ghi chi phí này một lần. Downstream đo thời gian của C2 cần manifest PR5 thực tế hoàn tất đủ 168 hàng theo cấu hình đăng ký. [Lịch sử các lần thử](../../../outputs/lanes/c4/sonic_val_v35/selector_pr5_attempts.json) · [Chi phí r2 và r3 theo C1-189/190](SELECTOR_TIMING_v35.md#chi-phí-kiểm-thiết-bị-theo-c1-189-và-c1-190)

C2-233 đã giao đủ 504 bản phối selector trên 168 biến thể và 24 bài. C4 dùng đồng hồ nguyên gốc của từng arm để lập 72 hàng theo bài. PR5 chất lượng dùng một T4, C2 dùng một thiết bị trong hai T4 được cấp. Cột thời gian toàn chuỗi so sánh được còn thiếu. [Bảng thời gian VAL theo C4-v35-015](SELECTOR_TIMING_v35.md#thời-gian-phục-hồi-trên-mẫu-chọn-val)

## Dựng lại chỉ mục từ bản lưu Git

Để dựng chỉ mục của một mốc, dùng `RUNS.csv` và các cặp `collected/c4-val-blend/{manifest,result}.json` tại cùng commit. Lệnh `python3 scripts/lanes/c4/ext_blend_job_v35.py coverage --val` xuất JSON ra stdout. Sổ chạy giữ thứ tự phát hành khi bản lưu chỉ có hai JSON đã thu. V008 giữ 112 khóa từ đợt đầu và v030 giữ 144 khóa. [Sổ chạy](../../../outputs/lanes/c4/RUNS.csv) · [Phép thử với bản phát hành từng phần và lần chạy lại](../../../tests/lanes/c4/test_ext_blend_v35.py)

C4 đã dựng lại mốc `aebe267f71` từ 158 JSON và mốc `0b3374479d` từ 162 JSON. Mỗi mốc cho cùng số byte và SHA-256 với bản đã giao khi đặt thời gian sửa tệp theo thứ tự phát hành, đảo ngược hoặc đặt bằng nhau. Hai SHA-256 lần lượt là `3af44c47c893f4d467da220ed216fd0ae2dd20301cd011053836399a023afd4a` và `1ff944efc0037dbbf6addeaa6b4d07382d9ec3cc8a69a4f7b99b4c9ad4fe85af`. [Chỉ mục ở v054/v080](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/aebe267f711b4339df9485a64a6318037d1090a0/outputs/lanes/c4/requests/v35_val_blend.json) · [Chỉ mục ở v055/v081](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/0b3374479daab70124f17b492d6091df3abf6c78/outputs/lanes/c4/requests/v35_val_blend.json)

Khi một bản PARTIAL đã nằm trong Git và lần chạy từ đầu vào mới kết thúc lỗi, chỉ mục giữ lý do thiếu từ checkpoint mới ngay cả khi số hàng READY đứng yên. Với các lần thử trên cùng đầu vào, số lần thử trong tên gói giữ checkpoint lỗi trước lần chạy lại đã phát hành. [Hai trường hợp khôi phục](../../../tests/lanes/c4/test_ext_blend_v35.py)

## Lịch sử bàn giao khi C1 vận hành hai lane

Đã giao 11.712/25.280 khóa chạy trên 128 bài/732 biến thể. C1-186 giữ 11.600/24.992 khóa trên 127 bài/725 biến thể. Có 112 khóa thuộc các hàng đã loại. Bản phát hành mới giữ ref, phiên bản và ID lô. Trong giai đoạn hai lane, C1 đã ghi toàn văn vào OUTBOX_C1 và con trỏ cùng ID vào INBOX_C3. Chín ID được chuyển theo đường này vẫn thuộc bản phát hành gốc của C1. Từ bàn giao C1-FOUR-LANE-TRANSFER-20261123, C4 gửi lô mới trực tiếp từ OUTBOX_C4 tới INBOX_C3. [Chỉ mục lưới](../../../outputs/lanes/c4/requests/v35_val_blend.json)
