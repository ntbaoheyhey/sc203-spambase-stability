# Phạm vi đánh giá EXT

Đã chuẩn bị 40 đoạn MedleyDB cho đánh giá hệ đã khóa. Mỗi đoạn có bản phối sạch và stem giọng gốc. Khi C3 giao danh mục đầu vào, EXT có 0 lượt tạo lỗi, 0 lượt suy luận và 0 lượt chấm. [Tổng hợp đầu vào của C3](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-medley40-inputs-r1/result.json)

## Danh mục 40 đoạn đã chuẩn bị

Trong 100 bài đã chọn, sáu bài quá ngắn để cắt đủ 30 giây. Trong 94 bài đủ thời lượng, sổ quyền theo bài của dự án ghi điều khoản nghiên cứu phi thương mại cho 40 bài MedleyDB. 54 bài DSD còn cần xác nhận riêng. Mỗi hàng trong danh mục mới ghép một `source_id` với hai đường dẫn private trên Kaggle, khung bắt đầu/kết thúc của đoạn cắt đã khóa và nguồn điều khoản. Cả 40 cặp bản phối–stem cung cấp tổng cộng 1.200 giây nhạc đầu vào. Hai tệp của một bài cùng thuộc một đơn vị phân tích. [Danh sách 40 đoạn và stem gốc](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-medley40-inputs-r1/ext_sources.csv) · [Sổ quyền theo bài](../../outputs/lanes/c3/ext_v34/license_retained.csv)

Riêng trong 40 bài này, *Hop Along – Sister Cities* có đính chính của SigSep về nhạc cụ lọt vào stem giọng. Giữ ghi chú bên cạnh kết quả theo bài khi diễn giải khoảng cách đến stem gốc. Ghi chú tương tự cho *Chris Durban – Celebrate* thuộc phần DSD đang chờ điều khoản. [Hồ sơ C3](../lanes/c3/EXT_v34.md)

<a id="c1-161"></a>

## C1-161 · Giọng thu gốc trước và sau vòng codec sạch

**Vòng codec của SonicMaster làm giọng tách từ bản phối gần hay xa stem thu gốc hơn?** C1 ghi phép so này trước khi có điểm EXT. Trên cả 40 đoạn đã chọn, gọi bản phối sạch là `C`, stem giọng gốc là `V` và bản phối qua codec là `Cv = D(E(C))` (arm `C_ORACLE_ROUNDTRIP`). C3 dùng VAE SonicMaster đã đóng băng với mode của posterior và giữ cấu hình đã khóa cho HTDemucs, SCNet-small và Mel-Band RoFormer. Đây là hai phiên bản đầu trong phép khoanh vùng trên nhạc ngoài Jamendo. [Quy ước bản qua codec](PRECISION_AND_EXPORT.md) · [Cấu hình bộ tách và cách đo](../lanes/c3/VOCAL_ENDPOINT_v34.md)

Với từng bộ tách `z`, đo trên cùng 1.320.960 khung stereo đầu ở 44,1 kHz, cùng mốc thời gian và gain gốc. Lấy đúng prefix trước khi tách cả hai bản. Dùng hàm khoảng cách `d` của v29. [Định nghĩa và ngưỡng năng lượng](../../scripts/v29/localisation_metric_helpers.py)

| Đại lượng theo bài và bộ tách | Cách đọc |
|---|---|
| `d(z(C), V)` | Sai lệch của giọng tách từ bản phối sạch so với stem ghi trong bộ dữ liệu. |
| `d(z(Cv), V)` | Sai lệch sau khi bản phối đi qua codec. |
| `d(z(Cv), V) − d(z(C), V)` | Hiệu chính ghép theo bài. Dấu dương nghĩa là giọng tách sau vòng codec xa stem gốc hơn. |
| `d(z(Cv), z(C))` | Mức dịch chuyển khi dùng giọng tách từ phối sạch làm tham chiếu, để đối chiếu với phép khoanh vùng trước đây. |

C3 ghi năng lượng trung bình bình phương của `V` trên cùng prefix cho đủ 40 bài. Đoạn có năng lượng dưới 10⁻¹⁰ được báo riêng. Trên các đoạn còn lại, mỗi bộ tách dùng các bài có đủ hai khoảng cách tới `V`. Báo số bài và lý do thiếu. Hiệu chính là trung bình của các hiệu từng bài. CI95 mô tả lấy percentile từ 10.000 lượt lấy lại bài, seed 20261120, dùng cùng bài cho hai phiên bản trong mỗi lượt. Báo riêng từng bộ tách và áp phép nhạy cân đều tên nghệ sĩ trên đúng các bài ghép được. Bảng theo bài giữ chú thích stem của *Hop Along – Sister Cities*. [Trọng số theo tên ghi công](STATS_PLAN.md#độ-nhạy-của-các-hiệu-ext-theo-tên-nghệ-sĩ-ghi-công)

Kết quả đo tác động của vòng codec sạch lên đầu ra của từng bộ tách trong panel này. Các bài đến từ phần `train` của MUSDB18-HQ. Mức độ từng bộ tách đã thấy các bài này phụ thuộc dữ liệu huấn luyện của nó. Phép so H-C1 với blend sẽ dùng đầu vào lỗi và các hệ đã khóa, độc lập với dấu của hiệu C1-161. Quyết định G1 tiếp tục theo luật trên DEV_GATE. [Căn cứ chọn tham chiếu](../lanes/c1/learn/ext_original_vocal_v35.md) · [Luật G1](G1_RULE.md)

### Độ phủ của stem giọng gốc

C3-v35-049 đo đủ 40 đoạn trên 1.320.960 khung stereo đầu. **38/40 đoạn đạt ngưỡng năng lượng đã đăng ký và đại diện đủ 30 tên nghệ sĩ ghi công.** Stem giọng gốc của *Alexander Ross – Goodbye Bolero* và *Meaxic – You Listen* có công suất bằng 0 trên đoạn đo. *Hop Along – Sister Cities* đạt ngưỡng và mang chú thích có nhạc cụ lọt vào stem. Đây là số đoạn tham chiếu đủ điều kiện. Cả ba bộ tách có đủ 38 cặp để ước lượng hiệu codec tới V. [Năng lượng stem gốc theo bài](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-vocal-energy40-r1/energy.csv) · [Độ phủ do C3 đo từ stem gốc](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-vocal-energy40-r1/result.json)

![Mức tín hiệu của các stem giọng gốc có công suất dương và ngưỡng đã đăng ký](../v34/EXT_VOCAL_ENERGY.png)

Với công suất trung bình bình phương P trên hai kênh, mức tín hiệu trên đồ thị là 10 log₁₀(P) dBFS. Sau bước lọc tham chiếu, Music Delta còn bảy bài và Clara Berry And Wooldog còn ba bài. Mỗi tên trong 28 tên còn lại góp một bài. Nếu một bộ tách có đủ 38 cặp, hai tên lặp chiếm 10/38 khi cân đều bài và 2/30 khi cân đều tên nghệ sĩ. [Mã vẽ từ bảng của C3](../../scripts/v34/plot_ext_vocal_energy.py)

C3-v35-059 kiểm 24 hàng gồm mức tới V, hiệu ghép và khoảng cách giữa hai ước lượng giọng, mỗi đại lượng cân đều bài và cân đều nghệ sĩ. C, Cv và hiệu sau trừ trước đều có 38 bài/30 nghệ sĩ ở cả ba bộ tách. Riêng d(z(Cv), z(C)) của Mel-Band có 37 bài/29 nghệ sĩ vì hai giọng tách của *Aimee Norwich – Child* cùng dưới ngưỡng. V của đoạn đó đạt ngưỡng nên bài vẫn góp vào hai mức tới V. [Mức và CI95 theo bộ tách](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-clean-levels40-r1/reference_levels.csv)

## Thành phần theo tên nghệ sĩ ghi công

40 bài có 30 tên ghi công. Bốn tên lặp lại chiếm 14/40 bài (35%). Riêng Music Delta đóng góp 7/40 bài. Các tên dưới đây dùng đúng nhãn trong danh mục.

| Tên nghệ sĩ ghi công | Số bài | Tỷ trọng khi cân đều 40 bài |
|---|---:|---:|
| Music Delta | 7 | 17,5% |
| Clara Berry And Wooldog | 3 | 7,5% |
| Alexander Ross | 2 | 5% |
| Meaxic | 2 | 5% |
| 26 tên có một bài mỗi tên | 26 | 65% |

C1 ghi trước cách đối chiếu trung bình cân đều bài với trung bình cân đều tên ghi công cho các hiệu scalar có điểm ghép theo bài. Khi đủ cả panel, trọng số tổng của bốn tên lặp lại ở phép đối chiếu thứ hai là 4/30 (13,33%). [Kế hoạch thống kê EXT](STATS_PLAN.md#độ-nhạy-của-các-hiệu-ext-theo-tên-nghệ-sĩ-ghi-công) · [Danh sách 40 đoạn và stem gốc](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-medley40-inputs-r1/ext_sources.csv)

## Đối chiếu metadata với TRAIN

C3 đối chiếu 94 bài EXT với 23.500 tên nguồn TRAIN. Có 85 bài có tên khác sau chuẩn hóa. Chín bài còn lại có 11 cặp trùng tên. C3-v34-082 đã xác định nghệ sĩ cho cả 11/11 cặp. Tên nghệ sĩ khác nhau trong từng cặp. Ứng viên TRAIN 1333793 là On The Line của Slingshot Miracle (Jamendo artist ID 428682), dài 311 giây theo Openverse và bảy bản ghi biến thể TRAIN. Bản EXT của James May dài 256,27 giây. Riêng danh mục 40 bài MedleyDB có bốn bài trùng tên với năm ứng viên TRAIN. Tên nghệ sĩ ghi công khác nhau ở cả năm cặp. Đây là kết quả đối chiếu metadata. Danh tính bản thu và mức phơi nhiễm của mô hình tiền huấn luyện còn mở. [Kết quả theo bài EXT](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-train-overlap-r2/overlap.csv) · [Nghệ sĩ theo 11 cặp ứng viên](../../outputs/lanes/c3/ext_v34/candidate_artists_v34.csv)

## C1-163 · Bốn lỗi đơn trên cùng các bản phối

Bảng C1 đã gán 160 công thức cho đủ 40 bài. C3 dùng cùng X, S và latent cho hai phép so. Phần I đo X/C/Cv/S bằng ba bộ tách với stem gốc. Phần II so H-C1 với blend ở cùng PQ. [Thiết kế và giao diện shard](../v35/C1_163_EXT.md) · [Bảng công thức](../v34/EXT_FOCUS_RECIPES.csv)

Ở lần xuất s001 trước điểm giọng X/S, bảng X/C/Cv/S có 0/5 bài ghép đủ. Cả sáu cột ở mỗi bộ tách và panel dùng chung tập hàng hữu hạn, cùng trọng số và cùng lượt chọn bài. C1-161 vẫn dùng 38 bài cho phép so riêng hai phiên bản sạch trên panel tham chiếu. [Đầu ra bình thường khi X/S còn thiếu](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-loc-s001-before-xs-r1/localisation.csv) · [Lý do theo từng hàng](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-loc-s001-before-xs-r1/per_variant.csv)

C3-v35-067 đã giao điểm X/S của s001. Cả ba bộ tách có đủ bốn phiên bản trên cùng 5 bài/20 biến thể và 5 tên nghệ sĩ. Khi cân đều bài, khoảng cách tới giọng thu gốc tăng từ X sang S lần lượt +0,17545, +0,16911 và +0,22063 theo HTDemucs, SCNet-small và Mel-Band RoFormer. Cả ba CI95 mô tả nằm trên 0. Phần còn lại có 35 bài ở s002–s008. [Khoảng cách, hiệu, CI và mẫu số](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-loc-s001-k4-r1/localisation.csv)

## Phạm vi các hiệu ứng âm học

Căn cứ cho giới hạn về RIR là [hồ sơ asset C3](../lanes/c3/EXT_ASSET_BLOCKERS_v33.md) và [hồ sơ nguồn dữ liệu](../lanes/c3/EXT_LICENSE_v33.md), đã tích hợp từ pin `321b22762c64b2f500a24f77c6920c474d96e889` tại `a85f45b39522bed302c8c6465599e511b068c558`. C3 đã thử trang hiện hành, tìm kiếm được lập chỉ mục và bản lưu trữ. Tám Read Me chính thức xác nhận khác biệt channel/rate nhưng không cung cấp bằng chứng license cần thiết hoặc phép tiền xử lý của SonicMaster.

C3 tiếp tục kiểm danh tính, eligibility, provenance và staging sạch theo quy tắc đã ghi trước. Bộ 20 microphone IR POLIPHONE đã có metadata nguồn và điều khoản riêng; checksum từng member đã kiểm trên Kaggle, nhưng chưa chứng minh byte tương đương asset tác giả hoặc kiểm checksum toàn archive. Không gộp hai mức chứng cứ này.

Các phép tạo lỗi phụ thuộc 12 RIR chưa đủ bằng chứng vẫn chưa thực hiện. Không thay bằng RIR tùy chọn rồi gọi là cùng protocol, không suy license của cả bộ từ một trang chung, và không tuyên bố phủ đủ 19 loại. Nếu sau này có asset hoặc điều khoản chính thức phù hợp, ghi một amendment trước outcome EXT; quyết định đó không được dựa trên metric của EXT.

Không chạy model/metric hoặc dùng EXT để chọn cấu hình trước freeze. Không đưa EXT vào training, không xuất bản audio, và không mở OFFICIAL. C1 chấp nhận giới hạn này trong bản thảo để C3 tiếp tục dữ liệu và đánh giá DEV_FIT đang được cấp ngân sách.
