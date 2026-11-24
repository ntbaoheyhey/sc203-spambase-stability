# C1-165 · Cỡ mẫu trên SonicMasterDataset

Sau khi tách mẫu chọn và đối chiếu bản thu với POOL_TRAIN, SonicMaster VAL có 303 bài đủ điều kiện đánh giá nội bộ. Bảng đầu trình bày lần đăng ký C1-171 theo ID nguồn. Hai câu hỏi có quần thể và yêu cầu độ chính xác khác nhau. C1 ghi các đích dưới đây trước khi mở điểm VAL. MedleyDB bổ sung phép đo tới giọng thu gốc. G1 tiếp tục có 0 lần mở DEV_GATE. [Định hướng của nhóm](DINH_HUONG_NGHIEN_CUU.md) · [Luật G1](../v33/G1_RULE.md)

## Nguồn nào có thể dùng

Ở revision `04cc0dd51ff748b41373308d9ee152796c840233`, cột `meta.split` ghi 500 bài VAL, mỗi bài có bảy biến thể. C3 kiểm 1.894 sidecar, danh sách bảo vệ v33, hai manifest Kaggle và lịch sử của chúng, các phân vùng v33 và ID trong tên tệp kết quả. Hợp đã ghi nhận 169 bài VAL. C1 đối chiếu thêm 64 ID trong manifest VAL64 đã render, cả 64 đều thuộc hợp này. Trên 331 bài còn lại, C1 dành 24 bài có nhãn vocal để chọn bộ tách. Xếp tăng theo SHA-256 của chuỗi UTF-8 `SC203-VAL-SELECT-v1|<source_id>`, hòa thì xếp theo ID. Mọi biến thể, cửa sổ và stem của một bài đi cùng nhau. [Manifest VAL64](../../outputs/v16_20261108T162135Z/official-execution-preflight-v2/val_manifest.json) · [Kiểm kê nguồn đã bảo vệ](../../outputs/lanes/c3/splits_v33/protected_sources.json)

| Quần thể | Bài / biến thể ngoài lịch sử đã rà | Bài / biến thể chọn bộ tách | Bài / biến thể đăng ký ở C1-171 | Bài có giọng ở C1-171 |
|---|---:|---:|---:|---:|
| Tất cả | 331 / 2.317 | 24 / 168 | 307 / 2.149 | 213 |
| Có nhãn vocal | 237 / 1.659 | 24 / 168 | 213 / 1.491 | 213 |
| Hợp FOCUS và vocal | 303 / 1.748 | 24 / 168 | 279 / 1.580 | 213 |
| Dark đơn | 53 / 58 | 2 / 2 | 51 / 56 | 36 |
| Xband đơn | 114 / 129 | 11 / 14 | 103 / 115 | 63 |
| Compression đơn | 65 / 71 | 4 / 5 | 61 / 66 | 45 |
| Volume đơn | 42 / 45 | 3 / 3 | 39 / 42 | 28 |

Một bài có thể xuất hiện ở nhiều hàng. FOCUS dùng hàng đơn lỗi đã khóa, loại clipping ẩn và lấy thêm bảy biến thể của bài mang nhãn vocal. C3 ghi lý do mất từng cặp khi có lỗi xử lý. [Số bài và biến thể theo vai trò](../../outputs/lanes/c3/sonic_val_v35/panel_counts.csv) · [Vai trò từng ID](../../outputs/lanes/c3/sonic_val_v35/source_history.csv)

Các con số trên là cận trên theo ID nguồn đã đối chiếu. Nhiều bản thu cùng nghệ sĩ hoặc một bản thu có nhiều ID có thể làm giảm lượng thông tin độc lập. Gộp các bản thu trùng đã xác định trước khi khóa manifest đánh giá và báo độ nhạy theo nghệ sĩ khi có tên ghi công đáng tin cậy. Việc các nguồn tách biệt với dữ liệu nhóm dùng để học adapter và chọn bộ tách khác với việc trọng số tác giả từng tiếp xúc với nguồn. Mã tác giả đọc tệp validation riêng và so val loss khi chọn checkpoint. Mức phơi nhiễm của đúng trọng số phát hành còn cần chứng cứ. Phạm vi kết luận là **VAL giữ riêng của nhóm**. [Khóa FOCUS](../v34/FOCUS_v34.md) · [Bản phát hành dữ liệu](https://huggingface.co/datasets/amaai-lab/SonicMasterDataset/tree/04cc0dd51ff748b41373308d9ee152796c840233) · [Đường chọn checkpoint của tác giả](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/train_ptload_inference.py#L757)

SHA-256 của checkpoint SonicMaster mà PR5 nạp là `d6af20753f79824321b62a797780ff04ff277590804793f56bd83a2f3b7a5ed4`, khớp định danh LFS của `model.safetensors` tại revision mô hình `93c7fa73c4dd446c9e656af34524b5f6a416afda`. Bài của tác giả mô tả cách lấy các trích đoạn Jamendo và huấn luyện mô hình. Cấu hình trỏ tới hai tệp cục bộ `trainset_pt.jsonl` và `valset_pt.jsonl`. Danh sách tệp ở revision mã và revision mô hình đã đối chiếu không chứa hai manifest này. Đã xác định được bộ trọng số dùng để phục hồi, còn việc một ID VAL cụ thể có tham gia học hoặc chọn bộ trọng số đó vẫn chưa xác định. [Pin tài sản của C3](../../src/lanes/c3/latent/sonicmaster_pins.json) · [Checkpoint của tác giả](https://huggingface.co/amaai-lab/SonicMaster/tree/93c7fa73c4dd446c9e656af34524b5f6a416afda) · [Cấu hình huấn luyện](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/configs/tangoflux_config.yaml#L4-L7) · [Bài báo của tác giả](https://proceedings.mlr.press/v306/melechovsky26a.html)

C1-186 áp quy tắc nhóm bản thu sau khi C3 xác minh năm liên kết TRAIN/VAL trên bốn bài, trước khi C1 xem điểm đánh giá. Quần thể còn 303 bài / 2.121 biến thể, gồm 275 / 1.562 FOCUS/vocal và 211 / 1.477 vocal. Trong các lỗi đơn, dark còn 50 bài / 55 biến thể (35 bài vocal), xband 102 / 114 (63), compression 59 / 64 (44) và volume 37 / 40 (28). Đây là mức đủ điều kiện theo định danh trước khi ghép đủ điểm cho từng endpoint. Mẫu chọn có 24 bài / 168 biến thể. [Các bản thu đã kiểm](sonic_val/README.md#c1-186--quần-thể-đánh-giá-sau-đối-chiếu-bản-thu) · [Danh sách đánh giá](sonic_val/evaluation_c1_186.jsonl)

## Tách mẫu chọn bộ tách khỏi phép đo

Trên 24 bài chọn, thay duy nhất bộ tách ở **đầu vào** của cùng pipeline, với cùng prompt, gain, checkpoint và đoạn chấm. So PQ, ViSQOL, Mel-SSIM của bản phối **sau phục hồi** và số giây worker trên mỗi giây âm thanh trên cùng cấu hình Kaggle. Ghi cả thời gian nạp, số lỗi và n cặp hoàn tất. Nếu phải chọn một cấu hình, trước hết chỉ xét các bộ tách hoàn tất 24 bài trên cùng biến thể. Giữ các ứng viên cách PQ cao nhất tối đa 0,05. Trong số còn lại giữ các ứng viên cách ViSQOL cao nhất tối đa 0,02, rồi cách Mel-SSIM cao nhất tối đa 0,015 trong nhóm vừa giữ. Chọn bộ nhanh nhất trong tập cuối. Ba dung sai là quy ước chọn thực dụng, khóa trước kết quả. Khi bằng thời gian theo độ phân giải đo, dùng thứ tự đã định HTDemucs, SCNet-small, Mel-Band RoFormer. Nếu thiếu dữ liệu của một hệ, ghi phạm vi so được và lý do trước khi giải thích. Kết luận về một thay đổi bộ tách đầu vào mang tên cấu hình riêng. Câu hỏi phương pháp dùng H-C1 nguyên trạng ở w=0,50.

Trên mẫu đánh giá, cả ba bộ tách được dùng như ba dụng cụ đo trên **cùng các waveform**. Cân đều biến thể hợp lệ trong bài rồi cân đều bài. Ghi kết quả từng bộ tách trên cùng tập cặp và báo n thực cạnh từng CI. Việc một bộ tách cho điểm thuận lợi hơn trên mẫu này không tham gia quyết định chọn đầu vào.

## Câu hỏi khoanh vùng theo hướng của thầy

Trên tối đa 211 bài có giọng theo C1-186, với từng bộ tách z, tính A = d(z(Cv), z(C)) và B = d(z(S), z(Cv)) rồi lấy hiệu ghép A − B trong bài. Báo kèm khoảng cách của z(X), z(Cv) và z(S) tới z(C), chênh giữa S và X, cùng sàn của bộ tách theo định nghĩa đã khóa. Cv là vòng codec của bản sạch C. Giọng trên SonicMaster được tham chiếu bằng z(C). Phép thử bổ sung trên MedleyDB dùng stem giọng thu gốc V. Các khoảng cách mô tả thay đổi giữa phiên bản. Khoảng chứa 0 vẫn có thể bao gồm chênh lệch đáng kể theo cả hai chiều.

C1 chọn 0,05 đơn vị khoảng cách v29 làm hiệu đáng phân biệt trong thiết kế và đặt nửa độ rộng CI95 là 0,025. Đây là thang kỹ thuật, chưa hiệu chuẩn theo thính giác. Báo từng CI95 mô tả theo bộ tách. Nếu cần một kết luận kiểm định cho nhiều bộ tách hoặc nhiều loại, đăng ký trước họ phép kiểm và hiệu chỉnh tương ứng. Dùng kịch bản SD của hiệu ghép theo bài vì chưa có pilot phù hợp để ước lượng A − B cho đủ ba bộ tách trên quần thể mới.

### C1-187 · Độ chính xác ở cỡ mẫu hiệu lực

C3 tính lại độ chính xác theo danh sách C1-186 trước khi mở điểm VAL. Đối với hiệu ghép A − B gần chuẩn trên các bài độc lập, nửa rộng CI95 dự kiến bằng phân vị 97,5% của phân phối t với n−1 bậc tự do × SD / √n. Bảng dùng 211 bài vocal, hiệu thật giả định 0,05 và phép kiểm hai phía ở mức 5%. C3 kiểm độc lập phép tính power bằng tích phân theo biến chi bình phương. [Ba mươi kịch bản trên sáu nhóm vocal](#tệp-nguồn-c1-187)

| SD giả định của A − B theo bài | Số bài cần để nửa rộng ≤ 0,025 | Nửa rộng ở 211 bài | Power phát hiện 0,05 ở 211 bài |
|---:|---:|---:|---:|
| 0,05 | 18 | 0,00679 | >99,99% |
| 0,10 | 64 | 0,01357 | >99,99% |
| 0,15 | 141 | 0,02036 | 99,79% |
| 0,25 | 387 | 0,03393 | 82,43% |
| 0,40 | 986 | 0,05428 | 43,95% |

Với SD giả định 0,15, 138 bài vocal có ít nhất một lỗi đơn FOCUS (188 biến thể) cho nửa rộng 0,02525, sát phía trên đích 0,025. Riêng dark, xband, compression và volume có 35/38, 63/72, 44/48 và 28/30 bài/biến thể vocal. Nửa rộng lần lượt là 0,05153, 0,03778, 0,04560 và 0,05816. Cả bốn khoảng theo loại đều rộng hơn đích. Ở SD 0,25, power phát hiện hiệu 0,05 giảm từ 82,43% trên 211 bài xuống 64,54% trên 138 bài.

## Câu hỏi phương pháp của nhóm

Trên tối đa 275 bài thuộc hợp FOCUS/vocal theo C1-186, so H-C1 đã khóa với blend 16 mức tại Audiobox PQ của toàn bản phối. Đích thiết kế là 0,03 Mel-SSIM và 0,50 dB Multi-Mel-SNR, với nửa rộng CI95 tương ứng 0,015 và 0,25 dB. Trên tối đa 211 bài vocal, lợi ích là d(z(blend), z(C)) − d(z(H-C1), z(C)). Đích 0,05 với nửa rộng 0,025, báo riêng từng bộ tách. Đây là các đích thiết kế của nghiên cứu VAL. [Hệ và đối chứng đã khóa](C1_163_EXT.md)

Mỗi lượt lấy lại bài giữ toàn bộ đầu ra ghép và tìm lại mọi đoạn giao của lưới với PQ đích ngay trong lượt đó. Với nhiều nghiệm, chọn blend mạnh nhất ở từng endpoint. CI của hiệu được tính trên lượt có giao. Báo cả số lượt thiếu giao, tỷ lệ thắng trên **tất cả** lượt và phạm vi hàng ghép thực tế. Nếu điểm trung bình không cho giao, ghi hiệu tại PQ đó là chưa ước lượng được. Không nội suy ra ngoài lưới. Sai số chuẩn của trung bình trên từng biến thể sẽ đánh giá thấp độ bất định giữa bài.

C1-187 dùng các hồ sơ DEV_FIT đã khóa của 28 bài FOCUS cho bản phối và 17 bài có giọng cho stem. C3 lấy lại bài, giữ PQ và mọi endpoint của từng arm đi cùng nhau, rồi tìm lại giao PQ ở mỗi lượt. C3 đã kiểm độc lập 60 hàng trên lưới cỡ mẫu và phép lấy mẫu lồng nhau cho năm hàng dưới đây. Bản thiết kế r2 lưu kết quả ở n=279/213 trước khi đối chiếu bản thu. Ở 55 hàng có cùng endpoint và cỡ mẫu giữa r2 và r3, nửa rộng và số lượt giao khớp khi dùng cùng pilot và seed. [Kết quả C1-187 đã kiểm](#tệp-nguồn-c1-187) · [Tính toán r2 ban đầu](../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-sonic-val-precision-r2/matched_precision.csv)

| Endpoint | Bài pilot / bài thiết kế | Nửa rộng mục tiêu | Nửa rộng CI95 có giao, pilot cố định | Phân vị 2,5–97,5% của nửa rộng khi lấy lại pilot |
|---|---:|---:|---:|---:|
| Mel-SSIM bản phối | 28 / 275 | 0,015 | 0,00629 | 0,00410–0,03232 |
| Multi-Mel-SNR bản phối (dB) | 28 / 275 | 0,25 | 0,10275 | 0,05694–0,20821 |
| Giọng theo HTDemucs | 17 / 211 | 0,025 | 0,00481 | 0,00311–0,01328 |
| Giọng theo SCNet-small | 17 / 211 | 0,025 | 0,00559 | 0,00325–0,01324 |
| Giọng theo Mel-Band RoFormer | 17 / 211 | 0,025 | 0,00460 | 0,00270–0,01178 |

Ở 275 và 211 bài, cả 10.000 lượt theo pilot cố định đều có giao PQ. Khi lấy lại pilot 200 lần, mỗi lần chạy 500 lượt ở cỡ mẫu đích, 198/200 pilot bản phối và 200/200 pilot vocal có ít nhất hai lượt giao để ước lượng nửa rộng. Số lượt giao trải từ 0 đến 500 cho bản phối và 162 đến 500 cho giọng. Các phân vị 2,5–97,5% của tỷ lệ có giao tính trên đủ 200 pilot, lần lượt là 60,1–100% và 99,1–100%. Cận trên nửa rộng Mel-SSIM khi đổi pilot vượt đích 0,015. Với Multi-Mel-SNR, cận phân vị 97,5% là 0,20821 dB nhưng nửa rộng lớn nhất đạt 3,83828 dB. Kết quả thực trên VAL sẽ dùng các bài ghép đủ và báo tỷ lệ thiếu giao riêng.

Trên lưới đã mô phỏng với pilot cố định, n=64 là cỡ nhỏ nhất đã thử đạt cả hai đích bản phối, với 24/10.000 lượt thiếu giao. Ở n=17, ba endpoint giọng cùng đạt đích, với 63/10.000 lượt thiếu giao. Các phép tính này hỗ trợ lập kế hoạch theo bài. Năm endpoint dùng nguồn ghép chung. [Toàn bộ lưới cỡ mẫu](#tệp-nguồn-c1-187) · [Nguồn đầu vào và phép kiểm độc lập](#tệp-nguồn-c1-187)

### Tệp nguồn C1-187

Bản gốc ở lượt CPU riêng `vanthinhh/sc203-c3-v34-sonic-val-precision-r3` v1. Thư mục `val_design/` chứa bốn tệp dưới đây. Lượt này dùng seed 20261120 và manifest C1-186 có SHA-256 `34339c5182903b701170f47dd0e2216e2a56cdaad34bab813b2a2552638f1b5d`. [Lượt r3 trên Kaggle](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-sonic-val-precision-r3)

| Tệp trong `val_design/` | Nội dung |
|---|---|
| [localisation_scenarios.csv](../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-sonic-val-precision-r3/localisation_scenarios.csv) | 30 kịch bản cho hiệu A − B trên sáu nhóm vocal. |
| [primary_precision_k4.csv](../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-sonic-val-precision-r3/primary_precision_k4.csv) | Năm endpoint ở n=275/211, gồm phân vị, min–max và số pilot có đủ lượt giao. |
| [matched_precision.csv](../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-sonic-val-precision-r3/matched_precision.csv) | 60 hàng trên toàn bộ lưới cỡ mẫu của C1-165. |
| [result.json](../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-sonic-val-precision-r3/result.json) | Số bài và biến thể, định danh pilot và mã r2, kết quả đối chiếu độc lập. |

## Diễn giải khi cỡ mẫu thiếu

Nếu độ rộng vượt đích, báo hiệu, khoảng và n thực, nêu những độ lớn vẫn phù hợp dữ liệu. Nếu thiếu giao PQ, phân biệt bằng chứng về miền PQ có thể so với bằng chứng về hiệu trên miền đó. Các kết quả theo lỗi có ít bài vocal là mô tả. Khi diễn giải ưu thế theo một lỗi, phải tìm giao tại PQ của chính panel đó và báo hỗ trợ cùng CI của nó. Ước lượng gộp mô tả các bài thực sự ghép đủ trong 275 bài FOCUS/vocal hợp lệ. Kiểm định toàn bộ G1 theo 12 điều kiện có mô phỏng và quyết định riêng. OFFICIAL cần F8 có chữ ký và hồ sơ các nguồn test đã xuất hiện trong lịch sử. [Kế hoạch OFFICIAL](../v33/F8_REQUEST_PACKAGE.md)

Các phát hành theo vai trò, cách tái tạo từng định vị và phạm vi kiểm bản thu được ghi trong [sổ phát hành SonicMaster VAL](sonic_val/README.md).
