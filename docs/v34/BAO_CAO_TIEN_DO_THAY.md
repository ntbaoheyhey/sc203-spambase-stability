# Báo cáo tiến độ cho thầy Triết và anh Minh Quân

Trên 115 bài SonicMasterDataset đã đo (802 biến thể), cả ba bộ tách cho thấy giọng thay đổi nhiều hơn từ bản sạch qua VAE (Cv) đến bản phục hồi (S) so với từ bản sạch (C) đến Cv. Khi chỉ xét 98 biến thể có đúng một lỗi FOCUS, chiều chênh lệch đảo lại. Với EQ tối, phục hồi làm giọng tách xa mốc sạch hơn. Với nén dải động và âm lượng, giọng tách gần mốc sạch hơn. [Khoảng cách ghép và CI95 của C3](../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/localisation.csv)

Cập nhật ngày 24/11/2026 (giờ Việt Nam). SonicMasterDataset là dữ liệu chính cho cả phép khoanh vùng và phép thử H-C1. P1 dùng 32 bài phát triển. MedleyDB cung cấp phép kiểm bổ sung với giọng thu gốc. C3 đã tính lại các hiệu thực nghiệm được trích từ điểm gốc. CI95 chính của hiệu thực nghiệm lấy bài nhạc làm đơn vị độc lập. Phép kiểm độ nhạy trên MedleyDB lấy lại nghệ sĩ. CI95 của power lượng hóa sai số Monte Carlo khi lấy lại bài theo phân bố DEV_FIT. Các số DEV_FIT là thăm dò trên nhạc thuộc danh mục huấn luyện của SonicMaster.

## Phần I · Theo định hướng của thầy Triết và anh Minh Quân

**Giọng thay đổi bao nhiêu khi đi từ C sang Cv, rồi từ Cv sang S?** Với từng bộ tách z, nhóm đo cùng đoạn của X, C, Cv và S. Mốc là giọng z(C) của chính bộ đó. A đo khoảng cách giữa z(Cv) và z(C). B đo trực tiếp khoảng cách giữa z(S) và z(Cv). Ở C, khoảng cách tới chính nó bằng 0. Sàn F lấy giá trị lớn nhất giữa mức hiệu chuẩn trên TRAIN và hai khoảng cách tới giọng do hai bộ tách còn lại tách từ C. Mỗi bài góp một trung bình của các biến thể đã đo. CI95 lấy lại bài 10.000 lượt.

| SonicMaster VAL · 115 bài / 802 biến thể | HTDemucs [CI95] | SCNet-small [CI95] | Mel-Band RoFormer KJ [CI95] |
|---|---:|---:|---:|
| Bản lỗi X đến mốc sạch | 1,031 [1,006 đến 1,056] | 1,027 [1,002 đến 1,052] | 1,017 [0,991 đến 1,043] |
| Bản sạch C đến mốc sạch | 0,000 [0,000 đến 0,000] | 0,000 [0,000 đến 0,000] | 0,000 [0,000 đến 0,000] |
| Bản qua VAE Cv đến mốc sạch (A) | 0,735 [0,691 đến 0,782] | 0,733 [0,694 đến 0,774] | 0,747 [0,704 đến 0,793] |
| Bản phục hồi S đến mốc sạch | 1,017 [0,986 đến 1,049] | 1,010 [0,983 đến 1,038] | 1,021 [0,991 đến 1,050] |
| Sàn F | 0,384 [0,330 đến 0,445] | 0,376 [0,321 đến 0,437] | 0,380 [0,327 đến 0,440] |
| Từ Cv đến S (B) | 0,857 [0,823 đến 0,891] | 0,840 [0,812 đến 0,869] | 0,859 [0,826 đến 0,893] |
| A − B | −0,121 [−0,163 đến −0,079] | −0,107 [−0,145 đến −0,069] | −0,112 [−0,148 đến −0,076] |
| Khoảng cách tới mốc sạch ở S trừ ở X | −0,014 [−0,044 đến 0,015] | −0,017 [−0,045 đến 0,011] | 0,004 [−0,027 đến 0,034] |

Trước khi mở điểm, nhóm chọn 0,05 làm độ lớn chênh lệch cần phân biệt trên thang khoảng cách giọng và 0,025 làm đích nửa rộng CI95. Trên 115 bài đã đo, ngay cả cận trên của cả ba khoảng A − B cũng dưới −0,05. Nửa rộng theo thứ tự các bộ tách trong bảng là 0,0418, 0,0379 và 0,0357. Cả ba khoảng còn rộng hơn đích. [Thiết kế trước khi mở điểm](../v35/SONIC_VAL_DESIGN.md) · [Đối chiếu các cận chưa làm tròn](../v35/sonic_val/README.md#độ-chính-xác-quan-sát-trên-val)

Khi cân đều 111 nghệ sĩ trên 113 bài/788 biến thể có ghi công, A − B vẫn âm ở cả ba bộ tách. Theo thứ tự các cột trên, các hiệu là −0,120 [−0,162 đến −0,079], −0,106 [−0,144 đến −0,068], −0,113 [−0,149 đến −0,076]. Trên toàn mẫu đã đo, cả ba CI95 của S − X chứa 0 ở cả hai cách cân. [Bốn mức và các hiệu ghép](../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/localisation.csv) · [Sàn của từng bộ tách](../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/floors.csv)

**Chiều thay đổi phụ thuộc loại lỗi.** Trong 98 biến thể có đúng một lỗi FOCUS của 72 bài, A − B đổi sang dương ở cả ba bộ tách. Khi cân đều bài, các hiệu là 0,130 [0,060 đến 0,195], 0,149 [0,095 đến 0,200], 0,168 [0,113 đến 0,223]. Khi cân đều 70 nghệ sĩ (71 bài/97 biến thể), các hiệu là 0,132 [0,061 đến 0,199], 0,150 [0,096 đến 0,203], 0,167 [0,110 đến 0,223]. Bảng dưới đo S − X. Giá trị dương nghĩa là giọng sau phục hồi xa z(C) hơn giọng tách từ bản lỗi.

| Lỗi và đơn vị cân | Bài / biến thể | Nghệ sĩ có ghi công | HTDemucs [CI95] | SCNet-small [CI95] | Mel-Band RoFormer KJ [CI95] |
|---|---:|---:|---:|---:|---:|
| Một lỗi FOCUS · bài | 72 / 98 | 70 | −0,104 [−0,182 đến −0,021] | −0,138 [−0,202 đến −0,071] | −0,104 [−0,177 đến −0,029] |
| Một lỗi FOCUS · nghệ sĩ | 71 / 97 | 70 | −0,104 [−0,185 đến −0,019] | −0,139 [−0,206 đến −0,070] | −0,104 [−0,179 đến −0,026] |
| EQ tối · bài | 23 / 26 | 22 | 0,193 [0,054 đến 0,352] | 0,113 [0,012 đến 0,222] | 0,171 [0,062 đến 0,292] |
| EQ tối · nghệ sĩ | 22 / 25 | 22 | 0,207 [0,066 đến 0,368] | 0,122 [0,014 đến 0,236] | 0,185 [0,073 đến 0,308] |
| EQ đa dải · bài | 25 / 30 | 25 | 0,006 [−0,074 đến 0,081] | 0,010 [−0,069 đến 0,085] | 0,025 [−0,055 đến 0,102] |
| EQ đa dải · nghệ sĩ | 25 / 30 | 25 | 0,006 [−0,074 đến 0,080] | 0,010 [−0,069 đến 0,084] | 0,025 [−0,055 đến 0,101] |
| Nén · bài | 25 / 26 | 25 | −0,302 [−0,404 đến −0,190] | −0,305 [−0,397 đến −0,202] | −0,285 [−0,392 đến −0,163] |
| Nén · nghệ sĩ | 25 / 26 | 25 | −0,302 [−0,404 đến −0,187] | −0,305 [−0,399 đến −0,201] | −0,285 [−0,393 đến −0,163] |
| Âm lượng · bài | 15 / 16 | 15 | −0,430 [−0,548 đến −0,293] | −0,463 [−0,547 đến −0,374] | −0,434 [−0,542 đến −0,309] |
| Âm lượng · nghệ sĩ | 15 / 16 | 15 | −0,430 [−0,548 đến −0,293] | −0,463 [−0,547 đến −0,374] | −0,434 [−0,541 đến −0,309] |

Cả ba bộ tách đo được giọng ở S xa mốc sạch hơn X với EQ tối và gần hơn với nén hoặc âm lượng. Ở EQ đa dải, các CI95 đều chứa 0. Các panel lỗi có thể trùng bài. MedleyDB ở phần sau dùng stem giọng thu thực tế V và cung cấp một phép kiểm với tham chiếu khác. [Đủ 432 hàng theo panel, bộ tách và cách cân](../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/localisation.csv) · [Đối chiếu đầu ra gốc của C3](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-c1-233-vocal-k4-r1/check.json)

**Cả hai chặng đều có khoảng cách giọng trung bình vượt sàn của từng bộ tách.** Trên toàn mẫu đã đo, chặng Cv đến S vượt sàn nhiều hơn chặng C đến Cv ở cả ba bộ. Trong các biến thể có đúng một lỗi FOCUS, chặng C đến Cv vượt sàn nhiều hơn. Cả 24 CI95 mô tả của A − F và B − F đều nằm trên 0. Nhóm đặt phép so bổ sung này sau khi đã xem các ước lượng riêng của A, B và F.

C3 trừ F trên từng biến thể rồi lấy trung bình trong bài. Mẫu vocal có 115 bài/802 biến thể khi cân bài và 113 bài/788 biến thể của 111 nghệ sĩ khi cân nghệ sĩ. Mẫu một lỗi FOCUS có 72 bài/98 biến thể khi cân bài và 71 bài/97 biến thể của 70 nghệ sĩ khi cân nghệ sĩ. Các khoảng dưới đây dùng 10.000 lượt lấy lại bài hoặc nghệ sĩ, giữ A, B và F đi cùng nhau. [Các hiệu ghép trên thang v29](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-c1-236-stage-floor-r1/stage_minus_floor.csv) · [Mẫu và phép kiểm độc lập](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-c1-236-stage-floor-r1/status.json)

| Mẫu | Bộ tách | A − F, cân bài [CI95] | B − F, cân bài [CI95] | A − F, cân nghệ sĩ [CI95] | B − F, cân nghệ sĩ [CI95] |
|---|---|---:|---:|---:|---:|
| Vocal | HTDemucs | 0,3510 [0,3027 đến 0,3922] | 0,4721 [0,4240 đến 0,5151] | 0,3516 [0,3022 đến 0,3955] | 0,4713 [0,4233 đến 0,5170] |
| Vocal | SCNet-small | 0,3573 [0,3100 đến 0,3991] | 0,4645 [0,4117 đến 0,5124] | 0,3567 [0,3098 đến 0,4020] | 0,4628 [0,4105 đến 0,5132] |
| Vocal | Mel-Band RoFormer KJ | 0,3668 [0,3193 đến 0,4094] | 0,4788 [0,4332 đến 0,5203] | 0,3664 [0,3183 đến 0,4114] | 0,4789 [0,4342 đến 0,5215] |
| Một lỗi FOCUS | HTDemucs | 0,3574 [0,2893 đến 0,4161] | 0,2269 [0,1706 đến 0,2813] | 0,3599 [0,2908 đến 0,4192] | 0,2277 [0,1714 đến 0,2837] |
| Một lỗi FOCUS | SCNet-small | 0,3647 [0,3020 đến 0,4215] | 0,2161 [0,1468 đến 0,2806] | 0,3667 [0,3019 đến 0,4264] | 0,2163 [0,1445 đến 0,2836] |
| Một lỗi FOCUS | Mel-Band RoFormer KJ | 0,3738 [0,3077 đến 0,4326] | 0,2058 [0,1364 đến 0,2685] | 0,3749 [0,3070 đến 0,4349] | 0,2082 [0,1373 đến 0,2739] |

**Đối chiếu với panel lịch sử test60.** Nhóm dùng HTDemucs, SCNet-small và Mel-Band RoFormer để tách giọng từ cùng đoạn của bốn phiên bản gồm bản lỗi X, bản sạch C, bản sạch đi một vòng qua VAE (Cv) và bản SonicMaster phục hồi (S). Trên panel khoanh vùng lịch sử test60, 48 nguồn có giọng tạo thành nhóm chính. A đo khoảng cách giọng giữa Cv và C, B đo khoảng cách giữa S và Cv, F là sàn của phép đo theo bộ tách. [Thiết kế và kết luận đã khóa](../v32/LOCALISATION_INTERPRETATION.md)

| Bộ tách · 48 nguồn có giọng, đã qua cổng khoanh vùng | A · vòng VAE sạch so với bản sạch | B · bản SonicMaster phục hồi so với vòng VAE sạch | F · sàn bộ tách | A − B [CI95 ghép theo nguồn] |
|---|---:|---:|---:|---:|
| HTDemucs | 0,705 | 0,698 | 0,262 | +0,007 [−0,058 đến +0,072] |
| SCNet-small | 0,703 | 0,707 | 0,250 | −0,004 [−0,074 đến +0,064] |
| Mel-Band RoFormer | 0,723 | 0,701 | 0,266 | +0,022 [−0,043 đến +0,086] |

Với cả ba bộ tách, cả A lẫn B đều vượt sàn F. Các CI95 của A − B đều chứa 0. Phép đo cho thấy giọng thay đổi ở cả hai công đoạn và chưa xác định được công đoạn nào trội hơn. Kết luận này lấy từ phân tích lịch sử đã khóa và được C3 kiểm độc lập. [Kiểm chứng của C3](../v32/C3_TEST60_INTAKE.md)

**SonicMasterDataset còn 303 bài đủ điều kiện đánh giá.** Trong 500 bài VAL, nhóm tách 169 bài theo hồ sơ lịch sử và dành 24 bài có giọng để so ba bộ tách đầu vào. Từ 307 bài đăng ký đánh giá ban đầu, nhóm loại thêm bốn bài sau khi xác minh bản thu với POOL_TRAIN. Danh sách hiện có 275 bài / 1.562 biến thể cho phép so phương pháp và 211 bài / 1.477 biến thể có giọng cho phép khoanh vùng. Trong các lỗi đơn dark, xband, compression và volume, số bài có giọng tương ứng là 35, 63, 44 và 28. [Thiết kế cỡ mẫu](../v35/SONIC_VAL_DESIGN.md) · [Manifest đánh giá có định vị từng hàng](../v35/sonic_val/evaluation_c1_186.jsonl)

Ở lần kiểm đầu, 24 bài chọn và 279 bài đánh giá FOCUS/vocal ban đầu đều có mã băm PCM sạch khác nhau trong VAL trên cả đoạn 30 giây lẫn phần dùng để chấm. C3 sau đó đối chiếu bảy cặp qua ranh giới TRAIN/VAL. Bốn bài VAL có PCM stereo trùng với bản TRAIN trên đoạn hoạt động dài 5, 6, 15 hoặc 29 giây. Một trong bốn bài còn khớp một bản TRAIN khác theo tiêu chí v14 trên 28 giây. Nhóm áp quy tắc nhóm bản thu và loại toàn bộ bảy biến thể của mỗi bài trước khi xem điểm đánh giá. Hai cặp ngắn còn chưa phân định. Lịch sử tiếp xúc của checkpoint SonicMaster gốc với từng ID vẫn chưa rõ. [Kiểm PCM trong VAL](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-clean-overlap-r1/SUMMARY.md) · [Bằng chứng đối chiếu TRAIN/VAL](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-train-recording-id7-r1/pairs.csv)

C3 đã phát hành bốn phiên bản cho 275 bài đánh giá FOCUS hoặc vocal. Riêng 211 bài có giọng, C3 đã đối chiếu từng định danh và xác nhận cả 1.477 biến thể đều có đủ bản phối lỗi, bản phối sạch, bản sạch qua VAE và bản phục hồi trên cùng đoạn. Trong mẫu đầu vào này, 207 bài/1.449 biến thể có 196 tên nghệ sĩ ghi công. C3 đã đo cả đầu vào lỗi X và bản phục hồi S trên đủ 1.562 biến thể. Trên mỗi phiên bản, Audiobox dự đoán chất lượng từ chính bản phối đó. Mel-SSIM và Multi-Mel-SNR so sánh bản phối với bản sạch C của cùng đoạn. C3 đã thu đủ cả 9.372 phép đo. [Đầu vào của 12 lô](../v35/sonic_val/pr5_releases.json) · [Độ phủ X/S và nguồn phép đo](../v35/sonic_val/README.md#c1-198--đầu-vào-xccvs-trên-đủ-12-shard)

**Ba bộ tách có phép đo trên cùng 802 biến thể của 115 bài.** C3 đối chiếu mã biến thể cho cả phép khoanh vùng lẫn phép đo sàn ở HTDemucs, SCNet-small và Mel-Band RoFormer. Mỗi hàng ghép dùng giọng tách từ bản phối lỗi X, bản phối sạch C, bản sạch qua VAE Cv và bản SonicMaster phục hồi S trên cùng đoạn. Mỗi bộ tách dùng ước lượng giọng từ C của chính nó làm mốc. Có 114 bài đủ bảy biến thể. Bài còn lại ở lô E004 góp trung bình của bốn biến thể đã đo khi cân đều bài. Trong 211 bài có giọng, 96 bài đã có bốn đầu vào và chưa có biến thể nào đủ phép đo. [Mẫu giọng chung theo lô](../v35/sonic_val/README.md#mẫu-giọng-chung-của-ba-bộ-tách)

| Panel giọng · bản phối lỗi, bản sạch, bản sạch qua VAE và bản SonicMaster phục hồi | Đủ điều kiện, bài / biến thể | Ghép đủ khi cân theo bài, bài / biến thể | Bài chưa góp biến thể nào / biến thể còn thiếu | Ghép đủ trên phần có ghi công, bài / biến thể | Nghệ sĩ có phép đo / đủ điều kiện có ghi công |
|---|---:|---:|---:|---:|---:|
| Toàn bộ nhóm có giọng | 211 / 1.477 | 115 / 802 | 96 / 675 | 113 / 788 | 111 / 196 |
| Dark EQ | 35 / 38 | 23 / 26 | 12 / 12 | 22 / 25 | 22 / 33 |
| EQ đa dải (xband) | 63 / 72 | 25 / 30 | 38 / 42 | 25 / 30 | 25 / 62 |
| Nén dải động | 44 / 48 | 25 / 26 | 19 / 22 | 25 / 26 | 25 / 44 |
| Âm lượng | 28 / 30 | 15 / 16 | 13 / 14 | 15 / 16 | 15 / 28 |
| Có một lỗi FOCUS | 138 / 188 | 72 / 98 | 66 / 90 | 71 / 97 | 70 / 131 |

Mẫu số ở cột cuối là số tên nghệ sĩ khác nhau trong từng panel. Mỗi nghệ sĩ có ít nhất một biến thể đủ phép đo góp một trung bình khi cân đều theo nghệ sĩ. Hai bài với 14 biến thể thiếu tên nghệ sĩ vẫn góp vào phép cân theo bài. Một bài có thể xuất hiện ở nhiều hàng lỗi. Cột thứ tư đếm riêng những bài chưa có biến thể ghép trong chính panel đó. EQ đa dải có 38/63 bài chưa góp biến thể nào và còn thiếu 42/72 biến thể. Tính trên hợp bốn lỗi đơn, 66/138 bài chưa góp hàng. Còn 675 biến thể cần đo giọng và sàn ở cả ba bộ tách. Trong đó, 90 biến thể có đúng một lỗi FOCUS. E004 còn 45 biến thể vocal (3 thuộc bốn lỗi đơn), E007 còn 42 (7), E008 còn 98 (12) và E009–E012 còn 490 (68). Cả 675 đã có đủ ba chỉ số bản phối trên H-C1 và 16 mức blend ở đúng đoạn nhạc. C3 ưu tiên 135 phép đo còn lại ở E004 (45 biến thể × ba bộ tách). [Độ phủ theo lỗi, bộ tách và cách cân](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-vocal-e001-e008-r1/coverage.csv) · [Số đo bản phối trên toàn bộ mẫu có giọng](../../outputs/lanes/c3/sonic_eval_v35/mixture_technical_coverage.csv) · [Số biến thể còn thiếu theo lô và lỗi](../../outputs/lanes/c3/sonic_eval_v35/quartet_focus_coverage_by_shard.csv)

Ở E004, hai bài EQ đa dải và một bài nén chưa có biến thể ghép cho chính lỗi đó. Nếu C3 ghép đủ cả ba bộ tách và sàn trên toàn bộ 45 biến thể còn lại của E004, mẫu vocal sẽ tăng từ 115 bài/802 biến thể lên 121/847, và mẫu vocal đơn FOCUS từ 72 bài/98 biến thể lên 75/101. [Độ phủ theo bài và biến thể trong từng lô](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-focus-r1/coverage.csv)

Với 211 bài có giọng, độ chính xác của phép khoanh vùng phụ thuộc vào mức dao động giữa các bài. Nhóm đặt đích nửa rộng CI95 là 0,025 cho hiệu A − B. Đại lượng A đo độ dịch giọng qua codec sạch, còn B đo độ dịch tiếp từ bản codec sang bản phục hồi. Nếu SD ghép theo bài là 0,15 thì cần 141 bài và nửa rộng dự kiến trên 211 bài là 0,02036. Nếu SD là 0,25 thì cần 387 bài. Với 211 bài, kịch bản này có 82,43% khả năng phát hiện hiệu thật 0,05 ở mức kiểm hai phía 5%, nhưng nửa rộng dự kiến là 0,03393. Trên 138 bài vocal có ít nhất một lỗi đơn FOCUS, khả năng phát hiện còn 64,54%. Ngay ở SD 0,15, các nhóm riêng theo lỗi có 28–63 bài, với nửa rộng dự kiến từ 0,03778 đến 0,05816, đều vượt đích 0,025. C3 đã tính và kiểm độc lập các kịch bản trước khi mở điểm VAL. [Cỡ mẫu, power và nửa rộng theo nhóm](../v35/SONIC_VAL_DESIGN.md#c1-187--độ-chính-xác-ở-cỡ-mẫu-hiệu-lực)

**Trên MedleyDB, vòng codec sạch làm giọng tách xa stem thu gốc ở cả ba bộ tách.** C3 đo giọng tách từ bản sạch C và bản sạch sau vòng codec Cv, cùng so với stem giọng thu gốc V. Trong 40 bài, 38 bài có V đạt ngưỡng trên đoạn chấm, thuộc 30 tên nghệ sĩ. Mỗi bài đóng góp một cặp C/Cv. Hiệu Cv − C là thay đổi khoảng cách tới V trong cùng bài. Dấu dương nghĩa là giọng tách sau codec xa bản thu hơn. [Khoảng cách và độ phủ từng bài](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-codec-original-k4-r1/distances_k4.csv)

**Phép so riêng C/Cv.** Hai mức tuyệt đối và hiệu ghép dưới đây chỉ cần C, Cv và V. Bảng dùng đủ 38 bài có V hoạt động, trong cả hai cách cân. Các giá trị trong ngoặc là CI95.

| Bộ tách · trọng số | Bài / nghệ sĩ | Bản phối sạch so với giọng thu (C) | Bản sạch qua VAE so với giọng thu (Cv) | Qua VAE trừ bản sạch (Cv − C) |
|---|---:|---:|---:|---:|
| HTDemucs · bài | 38 / 30 | 0,42919 [0,33401 đến 0,54127] | 0,76383 [0,67775 đến 0,86042] | +0,33464 [+0,29500 đến +0,37199] |
| HTDemucs · nghệ sĩ | 38 / 30 | 0,47501 [0,36000 đến 0,61069] | 0,81642 [0,71346 đến 0,93155] | +0,34141 [+0,29311 đến +0,38756] |
| SCNet-small · bài | 38 / 30 | 0,37658 [0,28065 đến 0,49124] | 0,73360 [0,64477 đến 0,83181] | +0,35702 [+0,31333 đến +0,39769] |
| SCNet-small · nghệ sĩ | 38 / 30 | 0,42201 [0,30486 đến 0,56242] | 0,78860 [0,68346 đến 0,90724] | +0,36659 [+0,31285 đến +0,41761] |
| Mel-Band RoFormer · bài | 38 / 30 | 0,37506 [0,26434 đến 0,50600] | 0,78223 [0,68773 đến 0,88714] | +0,40717 [+0,34606 đến +0,47049] |
| Mel-Band RoFormer · nghệ sĩ | 38 / 30 | 0,42993 [0,29190 đến 0,59200] | 0,84510 [0,73441 đến 0,96681] | +0,41517 [+0,33755 đến +0,49286] |

CI95 dùng 10.000 lượt lấy lại bài hoặc tên nghệ sĩ. C3 đã đối chiếu các phân phối bootstrap từ bảng GPU với các phân phối tính từ bản đọc lại độc lập của stem FLOAT, đủ 24/24 hàng. Hai stem thu gốc có công suất bằng 0 trên đoạn chấm. Stem của *Hop Along – Sister Cities* có lẫn tiếng nhạc cụ. Mức ảnh hưởng khi nghe còn cần đánh giá ở P3. [Mức tuyệt đối, hiệu ghép và CI95 của C3](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-clean-levels40-r1/reference_levels.csv)

**Bản thân giọng tách thay đổi bao nhiêu?** Khoảng cách d(z(Cv), z(C)) so trực tiếp hai ước lượng giọng. Trên đoạn *Child* của Aimee Norwich, cả hai ước lượng của Mel-Band RoFormer đều dưới ngưỡng năng lượng của phép đo. Phép so trực tiếp vì thế dùng 37 bài của 29 nghệ sĩ. Stem V của *Child* đạt ngưỡng, nên bài này vẫn góp vào cả hai mức tới V và hiệu Cv − C trong bảng trên.

| Bộ tách | Bài / nghệ sĩ | Khoảng cách giữa giọng từ bản sạch qua VAE và giọng từ bản sạch, cân đều bài [CI95] | Cân đều nghệ sĩ [CI95] |
|---|---:|---:|---:|
| HTDemucs | 38 / 30 | 0,70607 [0,61847 đến 0,80434] | 0,75689 [0,65147 đến 0,87656] |
| SCNet-small | 38 / 30 | 0,68849 [0,60195 đến 0,78524] | 0,74020 [0,63720 đến 0,85774] |
| Mel-Band RoFormer | 37 / 29 | 0,69268 [0,60982 đến 0,78155] | 0,73927 [0,64277 đến 0,84684] |

Các đoạn thuộc phần huấn luyện của MUSDB18-HQ. Nhà phát hành HTDemucs và SCNet-small đều ghi đã dùng MUSDB khi huấn luyện. Dữ liệu huấn luyện của checkpoint Mel-Band RoFormer còn chưa xác minh. Vì vậy, sai lệch tuyệt đối của bộ tách được diễn giải trên chính panel này. Phép so trước và sau codec dùng cùng bài và cùng bộ tách. [Đối chiếu nguồn cho ba checkpoint](../lanes/c1/learn/ext_original_vocal_v35.md#dữ-liệu-huấn-luyện-của-ba-bộ-tách-đã-khóa)

**Trên 38 bài MedleyDB có stem giọng hoạt động, cả ba bộ tách đều cho thấy bản phục hồi S xa stem thu gốc hơn đầu vào X khi gộp bốn lỗi.** Trong 40 bài đã đăng ký, hai bài có stem giọng dưới ngưỡng trên đoạn chấm. Bảng dùng cùng 38 bài, 30 nghệ sĩ và 152 biến thể cho từng bộ tách và cho cả sáu cột. Mỗi bài đóng góp bốn lỗi với trọng số bằng nhau và một cặp đo sạch C/Cv. C3 đã tính lại khoảng cách và các lượt bootstrap từ hai lô điểm giọng X/S cùng phép đo sạch đã kiểm. [Bốn phiên bản và hai hiệu ghép](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-loc-s001-s008-k4-r1/localisation.csv) · [Thành viên từng cặp](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-loc-s001-s008-k4-r1/per_variant.csv)

| Bộ tách · cân đều bài (38 bài/152 biến thể) | Bản phối lỗi X [CI95] | Bản phối sạch C [CI95] | Bản sạch qua VAE Cv [CI95] | Bản SonicMaster phục hồi từ X, S [CI95] | Cv − C [CI95] | S − X [CI95] |
|---|---:|---:|---:|---:|---:|---:|
| HTDemucs | 0,94020 [0,88909 đến 0,99793] | 0,42919 [0,33401 đến 0,54127] | 0,76383 [0,67775 đến 0,86042] | 1,04365 [0,98616 đến 1,10463] | +0,33464 [+0,29500 đến +0,37199] | +0,10345 [+0,05571 đến +0,15037] |
| SCNet-small | 0,92044 [0,86796 đến 0,97929] | 0,37658 [0,28065 đến 0,49124] | 0,73360 [0,64477 đến 0,83181] | 1,01921 [0,96210 đến 1,08052] | +0,35702 [+0,31333 đến +0,39769] | +0,09877 [+0,04918 đến +0,14572] |
| Mel-Band RoFormer | 0,92315 [0,86544 đến 0,98925] | 0,37506 [0,26434 đến 0,50600] | 0,78223 [0,68773 đến 0,88714] | 1,04185 [0,98005 đến 1,10746] | +0,40717 [+0,34606 đến +0,47049] | +0,11870 [+0,06493 đến +0,17092] |

Khi cân đều 30 nghệ sĩ, hiệu S − X vẫn dương ở cả ba bộ tách. Mỗi CI95 theo nghệ sĩ dùng 10.000 lượt lấy lại tên ghi công, giữ các bài của cùng nghệ sĩ đi cùng nhau. Các mức C và Cv cùng hiệu Cv − C khớp phép so sạch đã kiểm ở trên.

| Bộ tách · 30 tên ghi công | Bản sạch qua VAE trừ bản sạch (Cv − C) [CI95] | Bản SonicMaster phục hồi trừ bản phối lỗi (S − X) [CI95] |
|---|---:|---:|
| HTDemucs | +0,34141 [+0,29311 đến +0,38756] | +0,14024 [+0,09592 đến +0,18660] |
| SCNet-small | +0,36659 [+0,31285 đến +0,41761] | +0,13727 [+0,09265 đến +0,18214] |
| Mel-Band RoFormer | +0,41517 [+0,33755 đến +0,49286] | +0,15805 [+0,10806 đến +0,21089] |

**Khoảng cách trung bình tới giọng thu gốc giảm sau phục hồi ở lỗi âm lượng và tăng ở hai lỗi EQ cùng lỗi nén dải động.** Chiều của cả 12 hiệu ghép giữ nguyên khi chuyển từ cân đều 38 bài sang cân đều 30 nghệ sĩ. Mỗi lỗi có một biến thể trên mỗi bài. Mỗi ô ghi hiệu khoảng cách và CI95 riêng cho bộ tách và lỗi đó, từ 10.000 lượt lấy lại bài hoặc nghệ sĩ. Khi lấy lại một nghệ sĩ, C3 giữ các bài của nghệ sĩ đó đi cùng nhau. [Hiệu ghép theo lỗi và đơn vị cân](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-loc-s001-s008-k4-r1/localisation.csv)

| Bản SonicMaster phục hồi trừ bản phối lỗi (S − X), cùng so với giọng thu gốc | Đơn vị cân | HTDemucs [CI95] | SCNet-small [CI95] | Mel-Band RoFormer [CI95] |
|---|---|---:|---:|---:|
| Dark EQ | Bài | +0,30469 [+0,23337 đến +0,36878] | +0,30435 [+0,23149 đến +0,37141] | +0,32685 [+0,24767 đến +0,40159] |
| Dark EQ | Nghệ sĩ | +0,33387 [+0,27045 đến +0,39848] | +0,33619 [+0,26738 đến +0,40587] | +0,35496 [+0,27631 đến +0,43341] |
| EQ đa dải | Bài | +0,16638 [+0,09905 đến +0,23256] | +0,15079 [+0,08529 đến +0,21597] | +0,17341 [+0,10142 đến +0,24555] |
| EQ đa dải | Nghệ sĩ | +0,20879 [+0,14249 đến +0,27937] | +0,19229 [+0,12900 đến +0,25967] | +0,21871 [+0,14661 đến +0,29611] |
| Nén dải động | Bài | +0,32794 [+0,21899 đến +0,43273] | +0,34419 [+0,23173 đến +0,45209] | +0,35555 [+0,24079 đến +0,46387] |
| Nén dải động | Nghệ sĩ | +0,36215 [+0,24694 đến +0,47241] | +0,38126 [+0,26574 đến +0,49241] | +0,39271 [+0,27684 đến +0,50775] |
| Âm lượng | Bài | −0,38522 [−0,45287 đến −0,31426] | −0,40425 [−0,47445 đến −0,33413] | −0,38100 [−0,45309 đến −0,30763] |
| Âm lượng | Nghệ sĩ | −0,34383 [−0,41920 đến −0,26328] | −0,36067 [−0,43435 đến −0,28243] | −0,33418 [−0,41002 đến −0,25479] |

Khoảng cách được đo ở mức âm gốc, nên hiệu S − X cũng phản ánh thay đổi mức âm. Dấu của hiệu cho biết chiều thay đổi khoảng cách tới giọng thu. Cảm nhận giọng robot hoặc rè cần phép nghe ở P3. Hai stem dưới ngưỡng thuộc *Goodbye Bolero* và *You Listen*. Chúng tạo 24 hàng biến thể × bộ tách bị loại, tương ứng 48 thành phần X/S. [Các thành phần dưới ngưỡng](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-loc-s001-s008-k4-r1/missing.csv) · [Nguồn điểm và phạm vi](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-loc-s001-s008-k4-r1/result.json) · [Định nghĩa khoảng cách](../../scripts/v29/localisation_metric_helpers.py)

**Ba bộ tách có đồng thuận về chiều thay đổi trên từng bài?** Nhóm đặt phép kiểm mô tả này sau khi biết 12 hiệu trung bình theo lỗi ở bảng trên. Với mỗi bài và mỗi lỗi, C3 so khoảng cách từ giọng tách của bản SonicMaster phục hồi S tới giọng thu gốc V với khoảng cách từ giọng tách của bản lỗi X tới cùng V. Cả 38 bài có stem hoạt động đều có đủ ba hiệu hữu hạn trên từng lỗi. Hiệu dương ở cả ba bộ tách nghĩa là giọng sau phục hồi xa V hơn theo cả ba phép đo. Hiệu âm ở cả ba nghĩa là gần hơn. [Quyết định C1-225](../v33/DECISIONS.md) · [Số bài, tỷ lệ và CI95 do C3 kiểm](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-vocal-signs-40-k4-r1/vocal_agreement.csv)

| Lỗi ở bản phối đầu vào | Cả ba cùng xa giọng thu hơn sau phục hồi | Cả ba cùng gần hơn | Có dấu trái nhau | Có hiệu bằng 0 |
|---|---:|---:|---:|---:|
| EQ tối | 35 | 2 | 1 | 0 |
| EQ đa dải | 25 | 7 | 6 | 0 |
| Nén dải động | 29 | 6 | 3 | 0 |
| Âm lượng | 3 | 33 | 2 | 0 |

EQ đa dải có nhiều bài trái dấu nhất trong bốn lỗi. Trên sáu bài này, ít nhất một bộ tách cho thấy giọng gần V hơn sau phục hồi và một bộ khác cho thấy giọng xa V hơn. Bảng dưới cân đều 38 bài hoặc tính tỷ lệ trong từng nghệ sĩ rồi cân đều 30 nghệ sĩ. Mỗi CI95 dùng 10.000 lượt lấy lại theo đơn vị tương ứng, giữ ba bộ tách và bốn lỗi đi cùng nhau.

| Lỗi ở bản phối đầu vào | Đơn vị cân | Cả ba cùng xa giọng thu hơn, % [CI95] | Cả ba cùng gần hơn, % [CI95] |
|---|---|---:|---:|
| EQ tối | Bài | 92,11 [81,58 đến 100,00] | 5,26 [0,00 đến 13,16] |
| EQ tối | Nghệ sĩ | 95,71 [88,10 đến 100,00] | 0,95 [0,00 đến 2,86] |
| EQ đa dải | Bài | 65,79 [50,00 đến 78,95] | 18,42 [7,89 đến 31,58] |
| EQ đa dải | Nghệ sĩ | 74,76 [59,52 đến 90,00] | 10,32 [1,43 đến 21,11] |
| Nén dải động | Bài | 76,32 [63,16 đến 89,47] | 15,79 [5,26 đến 28,95] |
| Nén dải động | Nghệ sĩ | 78,57 [63,33 đến 91,90] | 11,43 [1,43 đến 23,33] |
| Âm lượng | Bài | 7,89 [0,00 đến 18,42] | 86,84 [76,32 đến 97,37] |
| Âm lượng | Nghệ sĩ | 10,00 [0,00 đến 23,33] | 83,33 [70,00 đến 96,67] |

**Tách rồi phục hồi có giúp giọng hát không?** Nhánh N của Method B đã đóng theo luật khoanh vùng. Trong D3, hai cách phối dùng chung giọng mà SonicMaster đã phục hồi từ đầu vào lỗi X. SEP_SM ghép giọng đó với phần nhạc nền của X cũng đã qua phục hồi. SEP_SM_V ghép với phần nền còn lại khi lấy bản phối S trừ đi giọng tách từ S. [Cách tạo hai bản phối](../../src/lanes/c4/baselines/v33_transforms.py)

HTDemucs tách lại giọng từ từng bản phối cuối. Nhóm đo Multi-Mel-SNR so với giọng HTDemucs tách từ bản sạch C. Vì bộ tách nhận cả bản phối, thay phần nền có thể làm đổi điểm giọng dù hai cách phối dùng chung tín hiệu giọng đã phục hồi. Audiobox PQ chấm toàn bản phối. Hai hiệu đều so với S trên cùng biến thể lỗi. Để đi tiếp, hiệu PQ trung bình phải đạt ít nhất −0,05 và cận dưới CI95 của hiệu Multi-Mel-SNR giọng phải lớn hơn 0 dB. [Phép tách và chấm giọng](../../src/lanes/c3/eval/vocal_worker_v33.py)

**C4 đóng D3 theo luật đã định (KILL).** Nhóm áp luật trên 15 bài có giọng đã khóa trước, bảy biến thể mỗi bài (105 cặp), sau một lượt render cho hai cách phối. C3 tính lại cả bốn hiệu từ điểm gốc bằng 10.000 lượt lấy lại bài. Hai nguồn đã dùng cho pilot nằm ngoài panel này.

| Cách phối trừ S · 15 bài / 105 cặp | ΔMulti-Mel-SNR giọng HTDemucs, dB [CI95] | ΔAudiobox PQ bản phối [CI95] | Kết quả theo luật |
|---|---:|---:|---|
| SEP_SM | +0,09050 [−0,39986 đến +0,52712] | −0,05907 [−0,20245 đến +0,05894] | Trượt cả điều kiện giọng và ngưỡng PQ |
| SEP_SM_V | −0,17638 [−0,96296 đến +0,43253] | −0,02858 [−0,08429 đến +0,02615] | Đạt ngưỡng PQ, trượt điều kiện giọng |

Ở SEP_SM, ước lượng điểm của giọng dương, song khoảng tin cậy còn bao gồm cả suy giảm. Ở SEP_SM_V, giữ phần nền của S giúp trung bình PQ nằm trong ngưỡng đã định, song cận dưới của hiệu giọng cũng thấp hơn 0 dB. Vì vậy cả hai cách phối đều thiếu bằng chứng cải thiện giọng theo tiêu chí của thử nghiệm. [Bốn hiệu D3 được C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-joint15-k4-r1/d3_k4.csv) · [Quyết định của C4](../lanes/c4/D3_VERDICT_v34.md)

Pilot trước đó cho các hiệu dưới đây. Hai bài này được báo riêng để giữ rõ cơ sở chọn phép đo và cỡ mẫu của quyết định cuối.

| D3 trừ S · thăm dò, 2 nguồn có giọng / 14 cặp | Δ Multi-Mel-SNR giọng HTDemucs, dB [CI95] | Δ Audiobox PQ bản phối [CI95] |
|---|---:|---:|
| SEP_SM | −1,375 [−2,212 đến −0,537] | +0,043 [−0,074 đến +0,160] |
| SEP_SM_V | −1,679 [−3,122 đến −0,237] | +0,135 [+0,019 đến +0,252] |

Cả hai trung bình PQ qua ngưỡng trên pilot. [Bốn hiệu pilot đã kiểm](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-k4-r1/d3_k4.csv)

**Khoanh vùng loại lỗi.** Theo đề nghị của thầy, nhóm khóa bốn loại trước khi xem kết quả IAD theo loại. Dark và xband kiểm biến dạng âm sắc, compression kiểm thay đổi dải động, volume kiểm thay đổi mức âm. Nhóm lấy hợp các biến thể đơn thuộc bốn loại với panel có giọng, bỏ các hàng trùng và cân đều theo nguồn. Hợp DEV_FIT có 28 nguồn/140 cặp. [Tiêu chí và thành phần FOCUS đã khóa](FOCUS_v34.md)

## Phần II · Mở rộng của nhóm

**Trên 275 bài FOCUS hoặc có giọng, H-C1 gốc vượt đường blend ở cả Mel-SSIM và Multi-Mel-SNR khi ghép đúng Audiobox PQ của bản phối.** Hai hệ dùng cùng 1.562 biến thể. H-C1 giữ HTDemucs ở đầu vào và w=0,50. Cân đều bài cho PQ đích 7,5512 và giao ở α=0,2372. H-C1 trừ blend là +0,0907 Mel-SSIM [CI95 +0,0843 đến +0,0975] và +0,2458 dB Multi-Mel-SNR [+0,1607 đến +0,3312]. Khi cân đều 258 nghệ sĩ trên 271 bài/1.534 biến thể có ghi công, các hiệu là +0,0897 [+0,0831 đến +0,0965] và +0,2353 dB [+0,1504 đến +0,3237]. Cả 10.000 lượt của mỗi cách cân đều có giao.

Ở cả hai cách cân, toàn bộ CI95 của mức tăng Mel-SSIM nằm trên +0,03, mức nhóm dùng để thiết kế nghiên cứu. Với Multi-Mel-SNR, toàn bộ CI95 nằm giữa 0 và mức thiết kế +0,50 dB. Cả hai chỉ số đều đạt độ chính xác đã đặt trước. Nửa rộng CI95 khi cân bài và cân nghệ sĩ lần lượt là 0,0066 và 0,0067 cho Mel-SSIM (đích 0,015), 0,0853 và 0,0866 dB cho Multi-Mel-SNR (đích 0,25 dB). [Mức hiệu và đích độ chính xác](../v35/SONIC_VAL_DESIGN.md#câu-hỏi-phương-pháp-của-nhóm) · [Kết quả bản phối R11](../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/mixture_matched_r11.csv)

Trong từng panel, nhóm tính trung bình trong bài trước khi cân bài hoặc cân nghệ sĩ. Nhóm tìm mọi nghiệm trên lưới 16 mức ở PQ của H-C1 và chọn mức blend tốt nhất cho từng chỉ số trong các nghiệm. Cột CI95 chỉ dùng các lượt có giao. Cột cuối đếm các lượt vừa có giao vừa thuận H-C1 trên toàn bộ 10.000 lượt. [Bảng R11 đã được C3 tái lập từ 56 luồng gốc](../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/mixture_matched_r11.csv) · [Kiểm chứng độc lập của R11](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-c1-233-r11-k4-r1/check.json)

| Panel và cách cân | Bài / biến thể / nghệ sĩ có ghi công | PQ đích · α tại giao trung bình | Lượt có / thiếu giao | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Lượt thắng Mel / SNR trong 10.000 |
|---|---:|---:|---:|---:|---:|---:|
| FOCUS hoặc vocal · bài | 275 / 1.562 / 258 | 7,5512 · 0,2372 | 10.000 / 0 | 0,0907 [0,0843 đến 0,0975] | 0,2458 [0,1607 đến 0,3312] | 10.000 / 10.000 |
| FOCUS hoặc vocal · nghệ sĩ | 271 / 1.534 / 258 | 7,5494 · 0,2374 | 10.000 / 0 | 0,0897 [0,0831 đến 0,0965] | 0,2353 [0,1504 đến 0,3237] | 10.000 / 10.000 |
| EQ tối · bài | 50 / 55 / 48 | 7,8291 · 0,4621 | 10.000 / 0 | 0,0262 [0,0012 đến 0,0551] | −2,2658 [−3,1968 đến −1,3330] | 9.816 / 0 |
| EQ tối · nghệ sĩ | 48 / 53 / 48 | 7,8158 · 0,4650 | 10.000 / 0 | 0,0246 [−0,0001 đến 0,0536] | −2,3423 [−3,2765 đến −1,3984] | 9.746 / 0 |
| EQ đa dải · bài | 102 / 114 / 99 | 7,7565 · 0,0049, 0,3037 | 6.765 / 3.235 | 0,1055 [0,0592 đến 0,1275] | 0,1530 [−0,1233 đến 0,3753] | 6.765 / 5.324 |
| EQ đa dải · nghệ sĩ | 101 / 113 / 99 | 7,7451 · 0,0111, 0,2970 | 6.633 / 3.367 | 0,1073 [0,0576 đến 0,1278] | 0,1569 [−0,1209 đến 0,3657] | 6.633 / 5.339 |
| Nén · bài | 59 / 64 / 59 | 7,8448 · thiếu giao | 117 / 9.883 | Chưa có giao [−0,1092 đến 0,0106] | Chưa có giao [0,4540 đến 4,2163] | 7 / 117 |
| Nén · nghệ sĩ | 59 / 64 / 59 | 7,8448 · thiếu giao | 101 / 9.899 | Chưa có giao [−0,1083 đến 0,0076] | Chưa có giao [0,4128 đến 4,0557] | 5 / 101 |
| Âm lượng · bài | 37 / 40 / 37 | 7,6857 · 0,0141, 0,8767 | 9.944 / 56 | 0,0062 [−0,1232 đến 0,0232] | −0,3086 [−22,8917 đến 0,4537] | 5.684 / 3.050 |
| Âm lượng · nghệ sĩ | 37 / 40 / 37 | 7,6857 · 0,0141, 0,8767 | 9.937 / 63 | 0,0062 [−0,1191 đến 0,0232] | −0,3086 [−22,1834 đến 0,4638] | 5.678 / 3.025 |

Trên EQ tối, Multi-Mel-SNR của H-C1 thấp hơn blend 2,2658 dB khi cân bài và 2,3423 dB khi cân nghệ sĩ. Với nén, PQ trung bình thiếu giao ở cả hai cách cân. Chỉ 117 lượt theo bài và 101 lượt theo nghệ sĩ có giao, nên chỉ có thể báo khoảng có điều kiện cho các lượt đó. EQ đa dải và âm lượng đều có hai nghiệm ở trung bình. [Điểm của H-C1, nghiệm α và các hiệu theo lỗi](../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/mixture_matched_r11.csv)

R11 bao phủ 79.662 phép đo bản phối, gồm ba chỉ số trên H-C1 và 16 mức blend, với đủ 1.477 biến thể của 211 bài có giọng. Trong nhóm có giọng, 207 bài/1.449 biến thể thuộc 196 nghệ sĩ có ghi công. Bảng r10 trước đó có 269 bài/1.526 biến thể. Hai lượt E012 S và T bổ sung lần lượt 15 và 21 biến thể vào r11. [Độ phủ r11](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-e012-r11/coverage.csv) · [Độ phủ r10](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-e012-r10/coverage.csv)

**Trên đúng 802 biến thể đã đo giọng từ bốn phiên bản, H-C1 và cả 16 mức blend đều đã có ba chỉ số bản phối.** C3 đối chiếu trực tiếp mã biến thể và mã bài của hai phép đo trên Kaggle. Cả 115 bài đều góp vào mẫu chung, gồm 113 bài/788 biến thể của 111 nghệ sĩ nếu cần ghi công. Đây là số hàng có thể đưa vào bước tìm giao PQ. [Mẫu chung của phép đo giọng và phép đo bản phối](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-mix-r1/coverage.csv)

Ở E001, cả ba bộ tách có phép đo giọng của H-C1 và 16 mức blend trên cùng 126/133 biến thể của 19 bài trước ghép PQ. Có 19 trong tổng số 196 nghệ sĩ được ghi công ở nhóm đánh giá có giọng góp vào phép so này. Trong đó 17 bài đủ bảy biến thể, một bài có bốn và một bài có ba. C3 xác nhận cả chín biến thể E001 có giọng và đúng một lỗi FOCUS thuộc bảy bài của bảy nghệ sĩ. Trên đúng chín biến thể đó, nhóm đã đo giọng ở bốn phiên bản X/C/Cv/S, khoảng cách giọng của H-C1 và 16 mức blend, cùng ba chỉ số bản phối. Bốn lỗi đóng góp một biến thể dark EQ, hai EQ đa dải, ba nén dải động và ba âm lượng. Bảy biến thể còn thiếu phép đo giọng thuộc phần còn lại của nhóm vocal E001. Còn 304 thành phần đo trên bảy biến thể đó. C3 tìm giao trên đường PQ trung bình của từng panel và tính lại giao trong mỗi lượt lấy mẫu theo bài hoặc nghệ sĩ. [Mẫu ghép khoảng cách giọng](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-vocal-e001-e008-r1/coverage.csv)

**Trên 19 bài E001 đã ghép, cả ba bộ tách đều đo giọng của H-C1 gốc gần z(C) hơn blend ở cùng PQ bản phối.** Có 126 biến thể của 19 nghệ sĩ, PQ đích 7,3808 và nghiệm α=0,1834 trên đường trung bình của cả hai cách cân. Hiệu trong bảng là khoảng cách giọng của blend trừ khoảng cách của H-C1. CI95 dùng các lượt có giao, gồm 9.973/10.000 lượt theo bài (27 lượt thiếu giao) và 9.975/10.000 theo nghệ sĩ (25 lượt thiếu giao).

| Bộ tách dùng để đo giọng | Cân theo bài [CI95 có giao] | Cân theo nghệ sĩ [CI95 có giao] |
|---|---:|---:|
| HTDemucs | 0,0456 [0,0177 đến 0,0763] | 0,0456 [0,0179 đến 0,0762] |
| SCNet-small | 0,0378 [0,0103 đến 0,0697] | 0,0378 [0,0108 đến 0,0696] |
| Mel-Band RoFormer KJ | 0,0489 [0,0196 đến 0,0813] | 0,0489 [0,0205 đến 0,0813] |

Trong 19 bài E001 đã đo, cả ba khoảng theo bài đều chứa mức lợi ích thiết kế +0,05. Nửa rộng lần lượt là 0,0293, 0,0297 và 0,0309, đều vượt đích 0,025. Các khoảng này dựa trên 9.973 lượt có giao ở mẫu E001. [Đích của phép so giọng](../v35/SONIC_VAL_DESIGN.md#câu-hỏi-phương-pháp-của-nhóm) · [Khoảng ước lượng và số lượt có giao](../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/method_vocal_matched_e001.csv)

Riêng chín biến thể đơn FOCUS của bảy bài/bảy nghệ sĩ có PQ đích 7,5202 và thiếu giao trên đường trung bình. Trong 10.000 lượt, 142 lượt theo bài và 130 theo nghệ sĩ có giao. Các khoảng dưới đây mô tả riêng những lượt đó. Hiệu tại PQ trung bình của panel này chưa ước lượng được.

| CI95 trên lượt đơn FOCUS có giao | HTDemucs | SCNet-small | Mel-Band RoFormer KJ |
|---|---:|---:|---:|
| Cân theo bài | [0,124 đến 0,507] | [0,105 đến 0,476] | [0,136 đến 0,501] |
| Cân theo nghệ sĩ | [0,094 đến 0,532] | [0,023 đến 0,494] | [0,118 đến 0,523] |

Trong bốn lỗi riêng của E001, chỉ dark EQ có giao ở trung bình, trên một bài và một biến thể. Mẫu E001 hiện mới bao phủ 19/211 bài có giọng đủ điều kiện trên toàn VAL. [Đủ 54 hàng về điểm ghép, CI có điều kiện, số lượt có và thiếu giao](../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/method_vocal_matched_e001.csv)

Bốn lỗi đơn đều có đủ phép đo trên mọi biến thể đã đăng ký ở r11. Một bài có thể góp biến thể vào nhiều hàng. Khi cân theo nghệ sĩ, dark EQ còn 53/55 biến thể và EQ đa dải còn 113/114 biến thể có ghi công. [Mẫu theo lỗi và cách cân](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-e012-r11/coverage.csv)

| Lỗi đơn | Đủ ba chỉ số ở r10, bài / biến thể | Đủ ba chỉ số ở r11, bài / biến thể | Mẫu r11 có ghi công, bài / biến thể / nghệ sĩ |
|---|---:|---:|---:|
| Dark EQ | 49 / 54 | 50 / 55 | 48 / 53 / 48 |
| EQ đa dải | 100 / 112 | 102 / 114 | 101 / 113 / 99 |
| Nén dải động | 57 / 62 | 59 / 64 | 59 / 64 / 59 |
| Âm lượng | 36 / 39 | 37 / 40 | 37 / 40 / 37 |

Trong riêng lô E008, 23 bài/110 biến thể đủ điều kiện đã có cả 17 bản phối. Nhóm có giọng gồm 14 bài/98 biến thể đã đủ bốn phiên bản X/C/Cv/S. C3 còn cần đo giọng và sàn cho từng bộ tách trên 98 biến thể này. [Đầu vào và phép đo của E008](../v35/sonic_val/README.md#đầu-vào-và-phép-đo-trên-đủ-12-lô)

**SCNet-small có thời gian ngắn nhất trong ba bộ tách đầu vào đạt ngưỡng chất lượng trên 24 bài chọn riêng.** Nhóm dùng 24 bài có giọng dành riêng để chọn bộ tách. Trên cùng 168 biến thể, mỗi bộ tách lấy giọng đầu vào từ đúng bản phối lỗi X. H-C1 giữ nguyên checkpoint, latent và w=0,50. Ba cột chất lượng lấy từ 504 bản phối cuối. ViSQOL và Mel-SSIM dùng bản phối sạch C làm tham chiếu. Mỗi bài có cùng trọng số, CI95 lấy lại bài 10.000 lượt.

| Bộ tách đầu vào · 24 bài / 168 biến thể mỗi phương án | Audiobox PQ [CI95] | ViSQOL, MOS-LQO [CI95] | Mel-SSIM [CI95] | Hai chặng, giây / giây âm thanh |
|---|---:|---:|---:|---:|
| HTDemucs | 7,4231 [7,1977 đến 7,6288] | 3,9753 [3,9067 đến 4,0401] | 0,7211 [0,7024 đến 0,7403] | 0,842695136 |
| SCNet-small | 7,4265 [7,1994 đến 7,6327] | 3,9789 [3,9098 đến 4,0437] | 0,7219 [0,7032 đến 0,7412] | **0,822990481** |
| Mel-Band RoFormer KJ | 7,4301 [7,2066 đến 7,6338] | 3,9763 [3,9086 đến 4,0403] | 0,7205 [0,7020 đến 0,7396] | 1,261241687 |

Chênh lớn nhất giữa các trung bình chưa làm tròn là 0,007030 PQ, 0,003676 ViSQOL và 0,001437 Mel-SSIM, trong các biên đã đăng ký lần lượt là 0,05, 0,02 và 0,015. Một lượt đo thời gian riêng tạo mới 504 bản phục hồi. Mỗi phương án chạy trên một trong hai T4 được cấp. C3 đối chiếu đồng hồ từ nạp mô hình đến xuất cuối của từng chặng. Cột cuối cộng 2.195,921471298 giây PR5 chung đúng một lần vào thời gian phục hồi của mỗi phương án, rồi chia cho 5.040 giây âm thanh. Mỗi tổng là một lần đo trên toàn lô. [Chín ước lượng chất lượng](../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-scores-24-r2/paired.csv) · [Thời gian từng chặng và theo bộ tách](../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv) · [Đối chiếu độc lập của C3](../../outputs/lanes/c3/sonic_val_v35/selector_timing_independent/r8_downstream_r1/verification.json)

Nhóm ghi quyết định C1-233 trước khi mở kết quả đánh giá. Biến thể dùng giọng đầu vào từ SCNet-small mang mã `IAD_PLABELS_VSTEM_SONIC_w0500__INPUT_SCNET_SMALL`. Phép so với 16 mức blend trên 275 bài đánh giá dùng H-C1 gốc ở w=0,50 với HTDemucs tách giọng đầu vào. [Quyết định trên 24 bài](../v35/sonic_val/selector_decision.json) · [Thiết kế phép so chính](../v35/SONIC_VAL_DESIGN.md)

**Với 275 bài FOCUS/vocal, độ chính xác dự kiến của Mel-SSIM phụ thuộc đáng kể vào các bài dùng làm pilot.** C3 mô phỏng phép so H-C1 với blend ở cùng PQ từ 28 bài DEV_FIT cho bản phối và 17 bài DEV_FIT cho giọng. Bảng ghi nửa rộng CI95 dự kiến trên các lượt tìm được giao PQ.

| Thước đo | Bài pilot / bài thiết kế | Nửa rộng với pilot cố định | Phân vị 2,5–97,5% khi lấy lại pilot |
|---|---:|---:|---:|
| Mel-SSIM bản phối | 28 / 275 | 0,00629 | 0,00410–0,03232 |
| Multi-Mel-SNR bản phối (dB) | 28 / 275 | 0,10275 | 0,05694–0,20821 |
| Giọng theo HTDemucs | 17 / 211 | 0,00481 | 0,00311–0,01328 |
| Giọng theo SCNet-small | 17 / 211 | 0,00559 | 0,00325–0,01324 |
| Giọng theo Mel-Band RoFormer | 17 / 211 | 0,00460 | 0,00270–0,01178 |

Cả 10.000 lượt của pilot cố định đều có giao PQ trên mỗi panel. Khi lấy lại pilot 200 lần, 198 pilot bản phối và cả 200 pilot giọng có đủ lượt giao để ước lượng nửa rộng. Trong 500 lượt mỗi pilot bản phối, số lượt giao trải từ 0 đến 500. Cận phân vị trên của Mel-SSIM là 0,03232, vượt đích 0,015. Hiệu thực tế trên VAL cần các bản H-C1 và blend ghép đủ ở từng endpoint. [Năm ước lượng và nguồn tính của C3](../v35/SONIC_VAL_DESIGN.md#câu-hỏi-phương-pháp-của-nhóm)

**Trên đủ 40 bài MedleyDB, PQ trung bình của H-C1 vượt toàn bộ đường blend.** C3 tính lại từ 14 nguồn điểm gốc trên 30 nghệ sĩ và 160 biến thể, mỗi bài có bốn lỗi. Khi cân đều bài, H-C1 đạt 7,43115 PQ, còn 16 mức blend trải từ 7,20998 đến 7,38771. Khi cân đều nghệ sĩ, PQ đích là 7,30751 và đường trung bình cũng thiếu giao. Trong 10.000 lượt lấy mẫu, chỉ 131 lượt theo bài và 362 lượt theo nghệ sĩ cho phép so tại cùng PQ. Cả hai chỉ số fidelity đều có 0 lượt vừa có giao vừa có hiệu dương ở mỗi cách cân. [Tọa độ H-C1 và các mức blend](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-matched-s001-s008-k4-r1/arm_coordinates.csv) · [Phạm vi K4 và nguồn điểm](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-matched-s001-s008-k4-r1/result.json)

Mỗi hiệu dưới đây lấy H-C1 trừ blend có fidelity cao nhất ở cùng PQ của panel. Hàng gộp dùng 40 bài/160 biến thể. Mỗi loại lỗi dùng 40 bài/40 biến thể. Dấu gạch ngang biểu thị thiếu giao trên đường trung bình. CI95 chỉ dùng các lượt có giao.

| Panel | Cân đều | PQ đích | α tại giao | ΔMel-SSIM [CI95 có giao] | ΔMulti-Mel-SNR, dB [CI95 có giao] | Lượt có giao / thiếu giao |
|---|---|---:|---:|---:|---:|---:|
| Gộp | Bài | 7,43115 | — | — [−0,13917 đến −0,07834] | — [−3,85600 đến −1,74069] | 131 / 9.869 |
| Gộp | Nghệ sĩ | 7,30751 | — | — [−0,15434 đến −0,08239] | — [−5,23709 đến −1,56009] | 362 / 9.638 |
| Dark | Bài | 7,47632 | 0,23689 | −0,01256 [−0,17279 đến +0,02120] | −0,75606 [−10,45617 đến −0,16959] | 10.000 / 0 |
| Dark | Nghệ sĩ | 7,35940 | 0,21114 | −0,00062 [−0,18196 đến +0,04219] | −0,54399 [−11,67070 đến +0,07816] | 10.000 / 0 |
| Xband | Bài | 7,35724 | — | — [+0,10091 đến +0,13424] | — [+0,14410 đến +0,59668] | 73 / 9.927 |
| Xband | Nghệ sĩ | 7,22492 | — | — [+0,08746 đến +0,12962] | — [+0,03337 đến +0,58028] | 121 / 9.879 |
| Compression | Bài | 7,38327 | — | — [−0,19688 đến −0,08362] | — [−3,37114 đến +0,28598] | 773 / 9.227 |
| Compression | Nghệ sĩ | 7,25157 | — | — [−0,20337 đến −0,05069] | — [−2,71125 đến +0,32317] | 1.708 / 8.292 |
| Volume | Bài | 7,50780 | — | — [+0,00570 đến +0,01484] | — [−0,65857 đến +0,35028] | 22 / 9.978 |
| Volume | Nghệ sĩ | 7,39417 | — | — [−0,03592 đến +0,01520] | — [−7,70690 đến +0,32924] | 134 / 9.866 |

Ở dark EQ, cả 10.000 lượt có giao theo mỗi cách cân. H-C1 trừ blend đạt −0,75606 dB Multi-Mel-SNR [CI95 −10,45617 đến −0,16959] khi cân bài và −0,54399 dB [−11,67070 đến +0,07816] khi cân nghệ sĩ. Khoảng theo nghệ sĩ cho phép hiệu dương nhỏ. Cả hai khoảng Mel-SSIM chứa 0. [Các hiệu và khoảng có điều kiện](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-matched-s001-s008-k4-r1/matched.csv)

**Ở dark EQ, H-C1 có LSD cao hơn blend 12,69 dB ở cùng PQ.** Khi cân đều bài, LSD của H-C1 là 19,51590 dB và blend ở α=0,23689 đạt 6,82194 dB. Bảng phổ dùng sai số của blend trừ sai số của H-C1, nên hiệu âm khi H-C1 có sai số lớn hơn. Các khoảng của raw KL ở dark chứa 0 dưới cả hai cách cân.

| Panel · bài / biến thể | Thước đo | Hiệu [CI95 có giao] theo bài | Hiệu [CI95 có giao] theo nghệ sĩ | Lượt có giao theo bài / theo nghệ sĩ |
|---|---|---:|---:|---:|
| Gộp · 40 / 160 | LSD (dB) | — [−12,12815 đến −10,15220] | — [−12,94980 đến −10,26068] | 131 / 362 |
| Gộp · 40 / 160 | Raw KL | — [−0,0001811 đến +0,0003189] | — [−0,0002152 đến +0,0004331] | 131 / 362 |
| Dark · 40 / 40 | LSD (dB) | −12,69395 [−13,87336 đến −11,40826] | −12,91982 [−14,20149 đến −11,46517] | 10.000 / 10.000 |
| Dark · 40 / 40 | Raw KL | +0,0001133 [−0,0000745 đến +0,0003318] | +0,0001620 [−0,0000460 đến +0,0004116] | 10.000 / 10.000 |
| Dark · 40 / 40 | Sai số tuyệt đối của dark | −0,001618 [−0,002865 đến −0,000702] | −0,001171 [−0,002216 đến −0,000326] | 10.000 / 10.000 |
| Xband · 40 / 40 | Sai số cosine | — [−0,008371 đến +0,003700] | — [−0,006503 đến +0,008238] | 73 / 121 |
| Xband · 40 / 40 | Sai số Euclid | — [−0,023011 đến +0,002051] | — [−0,018328 đến +0,008565] | 73 / 121 |
| Compression · 40 / 40 | Sai số tuyệt đối của compression | — [−0,014644 đến −0,003942] | — [−0,017185 đến −0,002759] | 773 / 1.708 |
| Volume · 40 / 40 | Sai số tuyệt đối của volume | — [−0,115643 đến −0,060311] | — [−0,119357 đến −0,026629] | 22 / 134 |

Các hàng compression và volume có khoảng lấy mẫu theo bài dựa trên 773 và 22 lượt có giao. C3 kiểm các ước lượng theo bài từ tọa độ 17 phương án và đối chiếu mẫu số của cả 90 hàng. ViSQOL đã đo đủ 40 bài. Khoảng cách giọng tới stem thu gốc ở cùng PQ hiện có 5 bài. Phép khoanh vùng X/C/Cv/S trong Phần I dùng 38 bài có stem giọng hoạt động. [Trạng thái từng thành phần](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-matched-s001-s008-k4-r1/missing.csv) · [Kết quả đủ tám lô](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-matched-s001-s008-k4-r1/matched.csv)

**Trên 40 bài MedleyDB bị dark EQ, H-C1 đạt 3,44753 MOS-LQO và blend ở cùng PQ đạt 4,29197 khi cân đều bài.** C3 đã kiểm 2.720/2.720 giá trị ViSQOL của 17 phương án trên 160 biến thể, thuộc 30 nghệ sĩ. Mỗi lỗi có một biến thể trên mỗi bài. Bảng báo hiệu H-C1 trừ blend, lấy blend có ViSQOL cao nhất trong các nghiệm ở cùng Audiobox PQ. Dấu âm nghĩa là H-C1 có ViSQOL thấp hơn. Dấu gạch chỉ trường hợp đường trung bình thiếu giao. [Tọa độ của 17 phương án](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-visqol-s001-s008-k4-r1/arm_coordinates.csv)

| Panel · 40 bài / 30 nghệ sĩ | Biến thể | ΔViSQOL theo bài, MOS-LQO [CI95 khi có giao] | Theo nghệ sĩ [CI95 khi có giao] | Lượt có giao trên 10.000, bài / nghệ sĩ |
|---|---:|---:|---:|---:|
| Gộp | 160 | — [−0,61677 đến −0,47167] | — [−0,64601 đến −0,46047] | 131 / 362 |
| Dark EQ | 40 | −0,84443 [−0,97920 đến −0,69509] | −0,83013 [−0,96087 đến −0,64315] | 10.000 / 10.000 |
| Xband | 40 | — [+0,03264 đến +0,10885] | — [−0,02300 đến +0,09173] | 73 / 121 |
| Compression | 40 | — [−1,19202 đến −0,78571] | — [−1,24313 đến −0,73164] | 773 / 1.708 |
| Volume | 40 | — [+0,05939 đến +0,09508] | — [+0,04565 đến +0,11850] | 22 / 134 |

Khi gộp bốn lỗi, PQ của H-C1 là 7,43115 khi cân theo bài, vượt miền 7,20998–7,38771 của blend. Có 9.869 lượt theo bài và 9.638 lượt theo nghệ sĩ thiếu giao. Trong các lượt có giao, cả hai cách cân đều ghi nhận 0 lượt có ViSQOL cao hơn ở H-C1. Ở volume, khoảng có điều kiện dương dựa trên 22 lượt theo bài và 134 lượt theo nghệ sĩ. Phép so FAD-CLAP ở các nút thực đo cũng đã có đủ 40 bài. [Mười hàng ViSQOL và số lượt có giao](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-visqol-s001-s008-k4-r1/matched.csv) · [Nguồn điểm gốc](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-visqol-s001-s008-k4-r1/result.json)

**Trên năm bài MedleyDB đầu tiên, lưới blend chưa đạt PQ trung bình của H-C1.** C3 đã kiểm độc lập 740 thành phần điểm bản phối của lô s001, gồm 5/40 bài và 20/160 biến thể theo thiết kế. Ở w=0,50, Audiobox PQ trung bình của H-C1 là 6,90722. Trên 16 mức blend, PQ trung bình trải từ 6,65511 ở X đến 6,77744 ở α=0,50. Vì vậy, phép nội suy đã khóa chưa cho ước lượng điểm H-C1 trừ blend ở cùng PQ trên đường trung bình của lô này. [Tọa độ của H-C1 và 16 nút blend](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-pq-mix-s001-k4-r1/arm_coordinates.csv)

Trong 10.000 lượt lấy lại bài, 865 lượt có giao PQ và 9.135 lượt thiếu giao. Các khoảng dưới đây mô tả riêng các lượt có giao. Cả hai chỉ số bản phối đều có 17 lượt hiệu dương trên tổng số 10.000. Năm bài thuộc năm tên nghệ sĩ khác nhau, nên hai cách cân cho cùng tọa độ trung bình. Khi lấy lại tên nghệ sĩ, có 832 lượt giao và 9.168 lượt thiếu. Chênh lệch số lượt phát sinh từ thứ tự lấy mẫu Monte Carlo theo tên và theo ID bài. [Kết quả và nghiệm PQ theo từng cách cân](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-pq-mix-s001-k4-r1/matched.csv)

| Chỉ số trên s001 | Bài / biến thể đủ cặp | PQ đích | Hiệu trên đường trung bình | Khoảng 95% khi có giao · cân đều bài | Khoảng 95% khi có giao · cân đều nghệ sĩ |
|---|---:|---:|---|---|---|
| Mel-SSIM bản phối | 5 / 20 | 6,90722 | Chưa có giao | [−0,21658 đến −0,01044] | [−0,21658 đến −0,01886] |
| Multi-Mel-SNR bản phối (dB) | 5 / 20 | 6,90722 | Chưa có giao | [−14,28242 đến −0,08208] | [−14,28242 đến −0,48292] |
| ViSQOL bản phối (MOS-LQO) | 5 / 20 | 6,90722 | Chưa có giao | [−0,50244 đến −0,19860] | [−0,50244 đến −0,14644] |
| Giọng theo HTDemucs | 5 / 20 | 6,90722 | Chưa có giao | [−0,14979 đến −0,00632] | [−0,14979 đến −0,00632] |
| Giọng theo SCNet-small | 5 / 20 | 6,90722 | Chưa có giao | [−0,18533 đến −0,00488] | [−0,18533 đến −0,00488] |
| Giọng theo Mel-Band RoFormer | 5 / 20 | 6,90722 | Chưa có giao | [−0,13142 đến −0,02393] | [−0,13142 đến −0,02885] |

C3 đã tính lại 2.400 thành phần từ năm lượt chấm trên s001. Với H-C1 là phiên bản thứ năm, khoảng cách trung bình đến stem thu gốc V là 0,95466 theo HTDemucs, 0,93533 theo SCNet-small và 0,92099 theo Mel-Band RoFormer. Với mỗi bộ tách, 17/10.000 lượt lấy lại bài vừa có giao PQ vừa cho giọng H-C1 gần V hơn blend. Ba khoảng gộp trong bảng chỉ mô tả 865 lượt có giao. [Phép ghép bản phối và giọng được C3 kiểm từ năm lượt chấm gốc](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-matched-s001-all-k4-r1/matched.csv)

C3 đã thu 320 giá trị ViSQOL của blend và 340 thành phần CLAP, gồm 20 tham chiếu C. Bảng chất lượng ở cùng PQ tái lập cả 20 hàng fidelity chính của lần kiểm trước. Riêng ViSQOL cũng có 17 lượt dương trên 10.000 khi cân đều bài. [90 ô kiểm tra chất lượng cùng miền PQ](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-quality-matched-s001-r1/matched.csv)

Khi ghép riêng từng lỗi ở PQ của chính lỗi đó, chỉ dark có giao trên đường trung bình (α=0,23441). Mỗi hàng dưới đây gồm năm bài và một biến thể mỗi bài. Dấu gạch ngang ở ước lượng điểm nghĩa là PQ trung bình nằm ngoài lưới. Dải trong ngoặc lấy từ các lượt có giao của chính hàng đó.

| Lỗi · 5 bài / 5 biến thể mỗi hàng | PQ đích | ΔMel-SSIM, điểm [khoảng 95% có giao] | ΔMulti-Mel-SNR (dB), điểm [khoảng 95% có giao] | ΔViSQOL (MOS-LQO), điểm [khoảng 95% có giao] | Có giao / thiếu giao, cân đều bài |
|---|---:|---:|---:|---:|---:|
| Dark | 6,85768 | +0,00493 [−0,17625 đến +0,05466] | −0,26115 [−10,82434 đến +0,73385] | −0,92227 [−1,03161 đến −0,60670] | 9.127 / 873 |
| Xband | 6,71732 | — [−0,00677 đến +0,15758] | — [−1,25076 đến +0,69599] | — [−0,06408 đến +0,18150] | 3.244 / 6.756 |
| Compression | 6,89998 | — [−0,18857 đến +0,11128] | — [−0,53191 đến +1,04229] | — [−1,27664 đến −0,15016] | 2.695 / 7.305 |
| Volume | 7,15392 | — [−0,27043 đến +0,03136] | — [−48,56210 đến +0,27454] | — [−0,05907 đến +0,20012] | 894 / 9.106 |

Trong riêng lô s001, ViSQOL của H-C1 ở dark EQ thấp hơn blend tại cùng PQ trên năm bài. Hai CI95 của Mel-SSIM và Multi-Mel-SNR ở hàng này đều chứa 0. [Điểm và khoảng có điều kiện của từng lỗi](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-quality-matched-s001-r1/matched.csv)

**Giọng H-C1 so với blend theo từng lỗi.** Mỗi hàng gồm năm bài và năm biến thể. Hiệu là khoảng cách của blend tới V trừ khoảng cách của H-C1 tới V tại cùng PQ bản phối. Giá trị dương thuận cho H-C1. Ở dark, cả ba ước lượng điểm đều dương và cả ba CI95 đều chứa 0.

| Lỗi | HTDemucs, hiệu [CI95 có giao] | SCNet-small, hiệu [CI95 có giao] | Mel-Band RoFormer, hiệu [CI95 có giao] | Có giao / tổng lượt theo bài |
|---|---:|---:|---:|---:|
| Dark | +0,03815 [−0,20082 đến +0,06989] | +0,06489 [−0,26951 đến +0,09158] | +0,11884 [−0,18398 đến +0,21309] | 9.127 / 10.000 |
| Xband | — [−0,08794 đến +0,18899] | — [−0,10717 đến +0,14520] | — [−0,08877 đến +0,38945] | 3.244 / 10.000 |
| Compression | — [−0,47506 đến +0,11081] | — [−0,52481 đến +0,08114] | — [−0,46528 đến +0,22666] | 2.695 / 10.000 |
| Volume | — [+0,01157 đến +0,47312] | — [+0,01624 đến +0,47021] | — [+0,01576 đến +0,46841] | 894 / 10.000 |

Với volume, ba khoảng dương chỉ dựa trên 894 lượt có giao. Các đường trung bình riêng của volume, xband và compression đều thiếu giao PQ. Bảng của C3 ghi các khoảng và số lượt thiếu giao cho từng cách cân theo bài và theo nghệ sĩ. [Phép ghép bản phối và giọng được C3 kiểm từ năm lượt chấm gốc](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-matched-s001-all-k4-r1/matched.csv)

**Trên 40 bài/30 nghệ sĩ/160 biến thể MedleyDB, phân bố embedding của H-C1 gần bản phối sạch hơn bản SonicMaster phục hồi S, nhưng xa bản sạch hơn đầu vào lỗi X.** FAD-CLAP càng thấp thì phân bố embedding càng gần phân bố bản sạch C. C3 kiểm độc lập 170 điểm ở 17 phương án, năm panel và hai cách cân, dùng mười nguồn điểm gốc. Mỗi hiệu dưới đây so hai phương án đã đo ở nút cố định trên cùng 10.000 lượt lấy lại bài hoặc nghệ sĩ. Phép so này dùng cả 160 biến thể, kể cả khi PQ của hai phương án khác nhau.

| Cân đều | Phương án | FAD tới bản sạch C [CI95 phân vị] | FAD phương án trừ FAD H-C1 [CI95 ghép] |
|---|---|---:|---:|
| Bài | H-C1 | 0,19381 [0,19572 đến 0,24543] | Mốc so sánh |
| Bài | Bản SonicMaster phục hồi S | 0,21916 [0,21895 đến 0,27947] | +0,02535 [+0,01852 đến +0,03881] |
| Bài | Bản phối lỗi X | 0,14955 [0,15103 đến 0,19245] | −0,04426 [−0,07616 đến −0,01936] |
| Nghệ sĩ | H-C1 | 0,20722 [0,20371 đến 0,26380] | Mốc so sánh |
| Nghệ sĩ | Bản SonicMaster phục hồi S | 0,23736 [0,23105 đến 0,30244] | +0,03014 [+0,02295 đến +0,04436] |
| Nghệ sĩ | Bản phối lỗi X | 0,14925 [0,15156 đến 0,19086] | −0,05797 [−0,09199 đến −0,03211] |

Khi cân theo bài, FAD tuyệt đối của H-C1 là 0,19381. Cận dưới phân vị bootstrap là 0,19572. Bảng giữ cả điểm toàn mẫu và khoảng phân vị do C3 kiểm từ tệp gốc. [FAD của 17 phương án và các hiệu ghép](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-fad-s001-s008-k4-r1/fad.csv) · [Nguồn điểm và phạm vi](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-fad-s001-s008-k4-r1/result.json)

**Đầu vào lỗi còn chứa chi tiết mà bộ giải mã có thể lấy lại.** Kết quả khoanh vùng và Phase R dẫn đến một phép thử trong đó nhóm giữ SonicMaster và VAE đóng băng, cho một adapter nhỏ trong decoder đọc đặc trưng của X. Hệ số w điều chỉnh sức ảnh hưởng của adapter. Đối chứng thực dụng đơn giản nhất là bản trộn (1 − α)S + αX. Nhóm so hai hệ ở cùng Audiobox PQ và lấy mức fidelity cao nhất của blend tại mọi nghiệm α cho từng thước đo. [Phase R](../v22/PHASE_R_FINAL.md) · [Phương pháp và các đối chứng](../v33/STATS_PLAN.md)

**Chất lượng toàn bản phối.** C2 đã khóa điểm E3 vòng một tại w=0,25. Trên lưới blend 16 mức do C4 khóa, các hiệu dưới đây lấy E3 trừ blend. CI95 dùng các lượt lấy lại nguồn có ít nhất một nghiệm PQ. Theo luật cổng, mỗi lượt thiếu nghiệm vẫn được tính vào tổng số lượt và đóng góp 0 vào số lượt thành công.

| E3 trừ blend · thăm dò | Nguồn / cặp | PQ đích | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Lượt có giao / tổng |
|---|---:|---:|---:|---:|---:|
| DEV_FIT32 | 32 / 224 | 7,61925 | +0,03849 [+0,02957 đến +0,04832] | +0,24981 [+0,09602 đến +0,45670] | 9.307/10.000 |
| FOCUS/vocal | 28 / 140 | 7,57027 | +0,03422 [−0,00446 đến +0,04403] | +0,26265 [−0,03767 đến +0,53758] | 8.422/10.000 |

Trên 32 nguồn, cả hai CI95 có điều kiện đều dương. Trên FOCUS/vocal, hai ước lượng điểm cùng dương nhưng vẫn tương thích với hiệu bằng 0. Trước DFT0 cố định ở w=1, cũng trên 28/140, E3 tăng +0,03796 Mel-SSIM [CI95 +0,03013 đến +0,04562] và +1,22691 dB [+1,04095 đến +1,41909]. Hiệu PQ tương ứng là +0,08773 [−0,02695 đến +0,18534]. [K4 trên lưới 16](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend16-w025-k4-r1/e3_blend_k4.csv) · [K4 của DFT0](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-k4-r1/dft0_k4.csv)

**Chất lượng của hai hệ cơ sở.** Trên 32 bài DEV_FIT/224 cặp, bộ hậu lọc POST tăng nhẹ điểm chất lượng dự đoán Audiobox PQ so với SonicMaster (S). Điểm tương đồng ViSQOL giảm và phân bố embedding theo FAD-CLAP xa bản sạch hơn. DFT0 ở w=1 bất lợi so với S ở cả ba thước đo. C3 đã tính lại độc lập sáu hiệu trong bảng.

| Phương án trừ S, 32 bài / 224 cặp | ΔAudiobox PQ [CI95] | ΔViSQOL [CI95] | ΔFAD-CLAP [CI95] |
|---|---:|---:|---:|
| POST | +0,02107 [+0,01165 đến +0,03276] | −0,15143 [−0,18335 đến −0,12049] | +0,16941 [+0,13096 đến +0,20603] |
| DFT0 w=1 | −0,10065 [−0,17731 đến −0,01723] | −0,12199 [−0,16731 đến −0,08125] | +0,29646 [+0,23107 đến +0,36808] |

Mỗi bài đóng góp bảy biến thể. Với PQ và ViSQOL, C3 lấy trung bình hiệu trong từng bài rồi lấy lại bài theo cặp. Với FAD-CLAP, C3 tính lại khoảng cách của mỗi hệ đến tập bản sạch từ các embedding trên cùng lượt. Cả sáu CI95 dùng 10.000 lượt. P1 cũng có M1, DeepAFx-ST và lưới blend. [Sáu hiệu chất lượng được C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-baseline-quality32-k4-r1/baseline_quality_k4.csv) · [P1 và các hệ cơ sở](P1_PARETO.md#chất-lượng-post-và-dft0-trên-các-panel-đủ-điểm)

Bốn bài ban đầu (28 cặp) nằm trong nhóm 32 bài trên. Ở tập con này, POST trừ S tăng +0,01317 PQ [CI95 +0,00137 đến +0,02424] và giảm −0,20421 ViSQOL [−0,27424 đến −0,12168]. [Kết quả pilot đã kiểm](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-post4-k4-r1/post_k4.csv)

**Đối chứng thông tin trong X.** IAD-S đọc đặc trưng mã hóa lại từ S. IAD-shuffle đọc X của một bài khác theo hoán vị cố định. Ở PQ của E3 w=0,25 trên FOCUS/vocal 28/140, mức lợi nhỏ hơn trước hai đối chứng là +0,03294 Mel-SSIM [CI95 +0,02672 đến +0,04167], +0,56102 dB Multi-Mel-SNR [+0,37912 đến +0,74322] và +0,05096 ViSQOL MOS-LQO [+0,02883 đến +0,08143]. Các khoảng dùng 6.462/10.000 lượt cùng đạt PQ. ViSQOL dương trong cả 6.462 lượt. Trên 32/224, mức lợi ViSQOL là +0,03652 [+0,01587 đến +0,06484], dương ở 8.169/8.171 lượt khớp chung. [K4 của hai fidelity](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-conditioning-k4-r1/conditioning_k4.csv) · [K4 ViSQOL](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-visqol-controls-k4-r1/conditioning_visqol_k4.csv)

Nhìn X cũng có thể truyền lỗi của đầu vào. Ví dụ, trên 8 nguồn/9 biến thể xband đơn, ở w=1 sai số cosin E3 cao hơn S +0,01442 [CI95 +0,00451 đến +0,02921]. G1 giữ phép kiểm sai số theo từng loại FOCUS cùng các điều kiện chất lượng. [Sai số thuộc tính C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar-k4-r1/scalar_k4.csv)

**Giọng hát trong bản E3 thực dụng.** R đo phần khoảng cách từ giọng của S đến stem sạch vượt sàn separator mà E3 lấy lại. Nhóm bình quân các biến thể trong mỗi bài rồi lấy tỷ lệ giữa hai trung bình nguồn. Ở w=0,25 trên 17 nguồn có giọng/119 cặp, PQ đích của cả bản phối là 7,23186, blend đạt cùng PQ tại α=0,11227.

| Bộ tách · thăm dò, 17 nguồn / 119 cặp | R của E3 so với S, % [CI95] | E3 trừ blend cùng PQ, điểm phần trăm [CI95 có điều kiện] |
|---|---:|---:|
| HTDemucs | 9,34 [6,97 đến 11,77] | +4,65 [+2,17 đến +7,33] |
| SCNet-small | 10,24 [7,82 đến 12,99] | +4,84 [+2,36 đến +7,77] |
| Mel-Band RoFormer | 11,02 [7,98 đến 14,37] | +5,22 [+2,72 đến +8,34] |

Cả ba bộ tách cho stem E3 gần stem sạch hơn blend trong 9.242/9.282 lượt có giao trên 10.000 lượt lấy lại nguồn. Các khoảng so với S dùng cả 10.000 lượt. Kết quả đo khoảng cách giữa các stem tách bằng mô hình. Đánh giá bằng người nghe thuộc giai đoạn sau khi khóa hệ thống. [K4 của R trước S](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-practical-vocal-k4-r1/practical_vocal_k4.csv) · [K4 của R trước blend](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-blend-k4-r1/vocal_blend_k4.csv)

**Khi bản phối tốt hơn, giọng có cải thiện cùng lúc?** Trên cùng 17 nguồn/119 cặp DEV_FIT ở E3 w=0,25, C3 ghép hai phép đo theo từng lượt lấy lại nguồn. Bản phối đạt khi cả Mel-SSIM và Multi-Mel-SNR đều cao hơn cả blend cùng PQ và DFT0. Giọng đạt khi stem E3 gần stem tách từ bản sạch hơn blend theo cả ba bộ tách. **Có 8.812/10.000 lượt đạt đồng thời cả hai điều kiện.** Hai lượt chỉ đạt điều kiện bản phối, 430 lượt chỉ đạt điều kiện giọng và 756 lượt trượt cả hai. Trong 756 lượt ấy, 718 lượt thiếu giao PQ. C3 tính lại từ điểm bản phối và khoảng cách stem gốc, hai cách tính cho cùng kết quả ở từng lượt. Đây là kết quả thăm dò trên nhạc thuộc danh mục huấn luyện của SonicMaster. [Kiểm chứng đồng thời của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-mix-vocal-joint17-k4-r1/mix_vocal_joint_k4.csv)

**Ứng viên vòng hai so với blend ở cùng chất lượng dự đoán.** C2 khóa H-C1 (prompt-vocal) ở w=0,50 theo quy tắc đã ghi trước khi chấm. Trên 28 bài FOCUS/140 cặp, CI95 của mức tăng Mel-SSIM nằm trên 0, còn CI95 của Multi-Mel-SNR chứa 0. Trên toàn bộ 32 bài, cả hai khoảng đều nằm trên 0.

| Panel DEV_FIT | Bài/cặp | PQ của H-C1 | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Lượt giao / 10.000 |
|---|---:|---:|---:|---:|---:|
| FOCUS/vocal | 28/140 | 7,53381 | +0,07014 [+0,03734 đến +0,08959] | +0,26838 [−0,02743 đến +0,62657] | 9.768 |
| Toàn DEV_FIT32 | 32/224 | 7,56636 | +0,07319 [+0,05860 đến +0,08702] | +0,27507 [+0,07712 đến +0,48919] | 9.973 |
| Bản phối có giọng | 17/119 | 7,16587 | +0,07510 [+0,05013 đến +0,09064] | +0,19013 [−0,08535 đến +0,54400] | 9.950 |

Mỗi hàng dùng các bản phối của panel đó để xác định PQ và nội suy blend trên lưới 16 mức. Các panel dùng chung một số bài. CI95 theo bài chỉ dùng lượt có giao. Trên FOCUS, H-C1 vượt cả blend và DFT0 ở cả hai chỉ số fidelity trong 9.363/10.000 lượt lấy lại nguồn. [Các hiệu ghép, số lượt và CI95 do C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv)

**Các chỉ số bảo vệ ở điểm khóa.** Nhóm đã đo đủ tám chỉ số. Sáu ước lượng điểm nằm trong biên đã định. Sai số xband trừ S là +0,009662 [CI95 +0,001560 đến +0,025574] trên 8 nguồn/9 cặp, với biên trên +0,005076. KL trừ S là +0,000278 [CI95 +0,000184 đến +0,000382] trên 28 nguồn/140 cặp, với biên trên +0,000274. Cả hai CI95 đều chứa biên. C3 đã tính lại các số này từ điểm gốc. Trên FOCUS 28/140, so với S, ViSQOL tăng +0,13156 MOS-LQO [CI95 +0,09398 đến +0,16919] và FAD-CLAP thay đổi −0,03703 [−0,08114 đến +0,00178]. Cận dưới của ViSQOL vượt −0,02 và cận trên của FAD-CLAP thấp hơn +0,02. [K4 của sáu chỉ số bảo vệ](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_guard_k4.csv) · [ViSQOL và FAD-CLAP so với S](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/frozen_quality_k4.csv)

**Giọng của ứng viên vòng hai so với blend.** Trên 17 bài DEV_FIT có giọng (119 cặp), H-C1 ở w=0,50 đạt PQ bản phối 7,16587. Đường blend 16 mức khớp ở α=0,24284. Bảng cho biết mỗi hệ thu hẹp được bao nhiêu phần khoảng cách từ giọng của S đến giọng tách từ bản sạch sau khi trừ sàn của bộ tách. C3 tính trực tiếp hiệu giữa hai hệ trên cùng lượt lấy lại bài.

| Bộ tách | R của H-C1, % [CI95] | R của blend, % [CI95 có điều kiện] | H-C1 phục hồi thêm, điểm phần trăm [CI95 có điều kiện] |
|---|---:|---:|---:|
| HTDemucs | 19,51 [13,94 đến 27,11] | 7,84 [1,96 đến 13,70] | +11,67 [+8,79 đến +16,25] |
| SCNet-small | 19,09 [13,95 đến 25,20] | 9,29 [3,37 đến 15,86] | +9,80 [+6,62 đến +13,58] |
| Mel-Band RoFormer | 21,93 [15,85 đến 29,69] | 9,74 [3,79 đến 16,58] | +12,19 [+9,82 đến +15,44] |

CI95 của H-C1 dùng đủ 10.000 lượt. Hai cột có blend dùng 9.950 lượt giao PQ. Trong cả 9.950 lượt, stem H-C1 gần stem tách từ bản sạch hơn blend theo cả ba bộ tách. **Có 8.880/10.000 lượt đồng thời đạt điều kiện bản phối và giọng.** Không có lượt nào chỉ đạt điều kiện bản phối, 1.070 lượt chỉ đạt điều kiện giọng và 50 lượt thiếu giao trượt cả hai. C3 đã kiểm từng lượt. Các phép đo này mô tả giọng do bộ tách ước lượng trên nhạc thuộc danh mục huấn luyện. [Khoảng cách và tỷ lệ của H-C1](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/frozen_vocal_paired.csv) · [Đối chứng blend](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-vocal-blend-control17-r1/frozen_vocal_controls.csv) · [Số lượt đạt từng điều kiện](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/frozen_mix_vocal_joint.csv)

**Ứng viên vòng hai có cải thiện so với E3?** Trên 28 bài FOCUS và 140 cặp, prompt-vocal w=0,50 đạt PQ bản phối 7,53381. E3 đạt cùng PQ ở w=0,50198. Hiệu prompt-vocal trừ E3 là +0,00278 Mel-SSIM [CI95 −0,02953 đến +0,01377] và +0,01947 dB Multi-Mel-SNR [−0,02590 đến +0,09652]. Cả hai khoảng đều chứa 0. C3 tính khoảng trên 9.990/10.000 lượt lấy lại bài có giao PQ. Có 6.480/10.000 lượt cùng tăng hai chỉ số. [C3 tính lại H-C1 so với E3 tại cùng PQ](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-e3-reference-k4-r1/frozen_e3_reference_k4.csv)

Ở cùng PQ 7,53381 trên FOCUS, H-C1 tăng ViSQOL so với blend +0,09088 MOS-LQO [CI95 +0,04828 đến +0,12767]. So với E3, hiệu là −0,00178 [−0,01227 đến +0,01182]. Hai khoảng lần lượt dùng 9.768 và 9.990 lượt có giao trong cùng 10.000 lượt lấy lại bài. [Hiệu theo từng panel do C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/matched_lsd_visqol.csv)

**Trên giọng tách ra, H-C1 phục hồi thêm bao nhiêu so với E3?** Trên 17 bài có giọng/119 biến thể, PQ bản phối của H-C1 ở w=0,50 là 7,16587. E3 đạt cùng PQ ở w=0,48858 trên đường trung bình. Hai hàng so sánh toàn bộ hai hệ.

| Cách so E3 | HTDemucs | SCNet-small | Mel-Band RoFormer | Lượt so được / 10.000 | Lượt cả ba stem gần bản sạch hơn / 10.000 |
|---|---:|---:|---:|---:|---:|
| Cùng PQ bản phối | +3,41 [+1,01 đến +5,75] | +2,78 [+1,36 đến +4,18] | +2,50 [−0,79 đến +3,93] | 9.993 | 9.621 |
| Cùng w=0,50 | +3,09 [+1,36 đến +5,76] | +2,49 [+1,41 đến +3,91] | +2,10 [+1,16 đến +3,39] | 10.000 | 10.000 |

Mỗi ô là số điểm phần trăm phục hồi thêm so với E3 và CI95 theo bài. Ở cùng PQ, khoảng của HTDemucs và SCNet-small nằm trên 0, còn khoảng của Mel-Band RoFormer chứa 0. Bảy lượt thiếu giao đóng góp 0 lần thắng. C3 đã tính lại cả sáu hiệu từ khoảng cách stem và PQ gốc. [Kết quả độc lập C1-153](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-e3-stems17-k4-r1/frozen_e3_stems_k4.csv)

![Mức phục hồi giọng khi thêm stem hoặc nhãn ở cùng PQ bản phối trên 17 bài](P1_VOCAL_ABLATIONS.png)

**Đầu vào nào giúp phục hồi giọng?** Khi giữ nhãn và thêm stem, cả ba bộ tách cho thấy giọng gần bản sạch hơn ở cùng PQ bản phối. Khi giữ stem và thêm nhãn, cả ba khoảng tin cậy chứa 0. Đích PQ là 7,16587 của H-C1 ở w=0,50 trên 17 bài có giọng/119 biến thể. Đường trung bình của hệ bỏ stem đạt đích ở w=0,40423, còn hệ bỏ nhãn ở w=0,52385.

Cả ba hệ dùng cùng biểu diễn latent mà SonicMaster sinh từ bản phối bị lỗi và câu hướng dẫn của từng biến thể. Ở bản bỏ nhãn, bộ giải mã nhận vector nhãn lỗi bằng 0 và vẫn đọc giọng do HTDemucs tách từ bản phối. Ở bản bỏ stem, bộ giải mã vẫn đọc bản phối và nhãn lỗi. Vì vậy phép so khi thêm nhãn đo phần lợi ích của việc đưa nhãn trực tiếp vào bộ giải mã sau khi SonicMaster đã dùng câu hướng dẫn. [Mô tả hai đường đưa thông tin vào hệ](../lanes/c2/METHOD_DRAFT_v33.md)

| Đối chứng tại cùng PQ | HTDemucs | SCNet-small | Mel-Band RoFormer | Lượt có giao / 10.000 | Lượt cả ba giảm khoảng cách / 10.000 |
|---|---:|---:|---:|---:|---:|
| Bỏ stem, giữ nhãn | +5,15 [+2,81 đến +9,27] | +3,92 [+2,43 đến +6,73] | +4,75 [+3,02 đến +8,23] | 9.751 | 9.738 |
| Bỏ nhãn, giữ stem | −0,11 [−0,99 đến +0,20] | +0,04 [−0,33 đến +0,34] | −0,09 [−1,66 đến +0,33] | 10.000 | 1.972 |
| Đối chứng mạnh hơn ở từng lượt và từng bộ tách | −0,11 [−0,73 đến +0,20] | +0,04 [−0,27 đến +0,33] | −0,09 [−1,15 đến +0,33] | 9.751 | 1.968 |

Hiệu là số điểm phần trăm phục hồi thêm của hệ đầy đủ, với CI95 có điều kiện trên các lượt có giao. Có 249 lượt chỉ ghép được hệ bỏ nhãn. Hàng cuối dùng cùng lượt lấy lại bài cho cả hai đối chứng và chọn khoảng cách stem thấp hơn trước khi tính hiệu. Các phép so này tách được đóng góp của mỗi thành phần khi thành phần kia có mặt. [C3 kiểm độc lập 12 hiệu ở cùng PQ và cùng w](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-stems17-k4-r1/frozen_ablation_stems_k4.csv) · [Ba hiệu trên lượt có cả hai đối chứng](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-stems17-k4-r1/frozen_ablation_stems_joint_k4.csv)

**Bao nhiêu bài cải thiện cả bản phối lẫn giọng?** Ở PQ bản phối 7,16587 trên 17 bài/119 biến thể, một bài đạt khi Mel-SSIM và Multi-Mel-SNR cùng tăng và khoảng cách tới giọng sạch cùng giảm theo cả ba bộ tách. Khi thêm stem và giữ nhãn, có **14/17 bài** đạt (82,4%, CI95 có điều kiện 58,8% đến 94,1%). Khi thêm nhãn và giữ stem, có **3/17 bài** đạt (17,6%, 0,0% đến 41,2%). Có **2/17 bài** cải thiện đủ năm chỉ số trước cả hai hệ bỏ đầu vào (11,8%, 0,0% đến 41,2%). Ba khoảng dùng lần lượt 9.751, 10.000 và 9.751 lượt có giao trong 10.000 lượt lấy lại bài. C3 đã kiểm lại cờ của từng bài, nghiệm theo chỉ số và cả ba tỷ lệ. [Bảng kiểm độc lập theo bài](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-mix-sources17-k4-r1/frozen_vocal_mix_source_counts_k4.csv)

**Thành phần nào giúp bản phối trên FOCUS?** Khi giữ nhãn lỗi, cấu hình đầy đủ có Mel-SSIM và Multi-Mel-SNR cao hơn hệ bỏ stem ở cùng PQ. Khi giữ stem, cả hai khoảng tin cậy của phần lợi ích do thêm nhãn đều chứa 0. Hai phép so dùng cùng 28 bài/140 cặp và đích PQ 7,53381 của H-C1. Đây là tác dụng của từng thành phần trong cấu hình có thành phần kia.

| Đối chứng | w đối chứng ở PQ khớp | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | ΔViSQOL, MOS-LQO [CI95] | Có giao / 10.000 | Cả Mel-SSIM và Multi-Mel-SNR dương / 10.000 |
|---|---:|---:|---:|---:|---:|---:|
| Bỏ stem, giữ nhãn | 0,39662 | +0,02523 [+0,01511 đến +0,05184] | +0,10974 [+0,03850 đến +0,25929] | +0,03635 [+0,02380 đến +0,06000] | 9.537 | 9.515 |
| Bỏ nhãn, giữ stem | 0,52448 | −0,00042 [−0,01849 đến +0,00260] | +0,00608 [−0,00670 đến +0,03222] | +0,00349 [+0,00114 đến +0,00673] | 10.000 | 4.405 |

Các hiệu lấy bản đầy đủ trừ đối chứng. CI95 fidelity chỉ dùng các lượt có giao. Nếu cố định cả hai hệ ở w=0,50, hiệu PQ trước hệ bỏ stem là +0,01983 [CI95 +0,01032 đến +0,02991], trước hệ bỏ nhãn là −0,00445 [−0,00944 đến −0,00056]. C3 đã tính lại các hiệu PQ, Mel-SSIM và Multi-Mel-SNR từ điểm gốc. [Sáu hiệu được kiểm độc lập](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablations-k4-r1/frozen_ablation_k4.csv)

ViSQOL đo trên bản phối. Trên FOCUS, hiệu dương ở cả 9.537 lượt khớp PQ trước bản bỏ stem và 9.913/10.000 lượt trước bản bỏ nhãn. Trên 17 bài có giọng/119 cặp, tại PQ bản phối 7,16587, thêm stem cho +0,03987 MOS-LQO [CI95 +0,02900 đến +0,05688] trên 9.751 lượt có giao. Thêm nhãn cho +0,00456 [+0,00205 đến +0,00833] trên 10.000 lượt có giao. C3 đã đối chiếu độc lập cả sáu hiệu trên ba panel DEV_FIT. [Sáu hiệu ViSQOL ở cùng PQ do C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-visqol32-r1/matched_lsd_visqol.csv)

**Ghép PQ làm tăng lợi thế ViSQOL của H-C1 trước bản bỏ stem trên FOCUS.** Trên 28 bài/140 biến thể DEV_FIT, H-C1 giữ w=0,50. Ở cùng mức này, hiệu H-C1 trừ bản bỏ stem là +0,02020 MOS-LQO [CI95 +0,01338 đến +0,02828]. Đưa bản bỏ stem về w=0,39662 để khớp PQ 7,53381 làm lợi thế tăng lên +0,03635, tức tăng thêm +0,01615 [CI95 +0,00711 đến +0,03668]. Trước bản bỏ nhãn, lợi thế ở cùng w là +0,00319 [+0,00064 đến +0,00570] và tăng lên +0,00349 khi bản bỏ nhãn khớp PQ ở w=0,52448. Phần thay đổi +0,00031 có CI95 từ −0,00234 đến +0,00384. C3 tính phần thay đổi từ các hiệu chưa làm tròn trong cùng lượt lấy lại bài. Hai CI95 của phần thay đổi dùng lần lượt 9.537/10.000 và 10.000/10.000 lượt khớp PQ. [Hai phép so ViSQOL do C3 tính lại từ điểm gốc](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-visqol-pq-adjust-focus-k4-r1/frozen_visqol_pq_adjust_k4.csv)

**Phân bố âm thanh thay đổi thế nào khi thêm stem hoặc nhãn?** Ở cùng w=0,50 trên FOCUS, cả hai CI95 của hiệu FAD-CLAP chứa 0. Trên toàn bộ 32 bài, thêm stem khi giữ nhãn làm FAD-CLAP tăng. Theo chỉ số này, phân bố embedding của bản phối đầy đủ xa phân bố bản sạch hơn bản bỏ stem.

| Panel DEV_FIT | Bài/cặp | ΔFAD-CLAP khi thêm stem, giữ nhãn [CI95] | ΔFAD-CLAP khi thêm nhãn, giữ stem [CI95] |
|---|---:|---:|---:|
| FOCUS | 28/140 | +0,00592 [−0,00025 đến +0,01178] | −0,00195 [−0,00551 đến +0,00058] |
| Toàn bộ DEV_FIT32 | 32/224 | +0,00593 [+0,00215 đến +0,01037] | −0,00094 [−0,00277 đến +0,00076] |
| Bản phối có giọng | 17/119 | +0,00376 [−0,00287 đến +0,01143] | −0,00260 [−0,00551 đến +0,00038] |

Hiệu lấy H-C1 trừ đối chứng. Giá trị âm nghĩa là phân bố embedding gần bản sạch hơn. C3 tính lại cả hai khoảng cách tới bản sạch trên cùng 10.000 lượt lấy lại bài, từ vector CLAP gốc. Mỗi panel cho một hiệu phân bố và các panel có bài trùng nhau. Biên bảo vệ FAD của G1 dùng S làm mốc. [Sáu hiệu FAD-CLAP và CI95 được C3 kiểm độc lập](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-quality-paired32-r1/frozen_ablation_fad_k4.csv)

**Stem có giúp như nhau ở từng loại lỗi?** Trên các biến thể đơn lỗi, thêm stem khi giữ nhãn làm Mel-SSIM giảm ở nhóm dark và tăng nhẹ ở nhóm volume. Khi giữ stem và thêm nhãn, Mel-SSIM giảm ở nhóm volume. Mỗi nhóm dùng PQ riêng của bản đầy đủ. Các nhóm có chung một số bài.

| Lỗi (bài/cặp) | Thành phần được thêm | PQ đích của nhóm | ΔMel-SSIM [CI95 có điều kiện] | Lượt có giao / 10.000 |
|---|---|---:|---:|---:|
| Dark (8/8) | Stem khi giữ nhãn | 7,92003 | −0,05253 [−0,06248 đến −0,00619] | 8.784 |
| Volume (17/18) | Stem khi giữ nhãn | 7,76187 | +0,00325 [+0,00006 đến +0,01355] | 8.413 |
| Volume (17/18) | Nhãn khi giữ stem | 7,76187 | −0,00489 [−0,02963 đến −0,00041] | 9.996 |

Trên 5 bài/7 biến thể nén động (comp), cả bốn khoảng tin cậy chứa 0. Cả sáu khoảng của ΔMulti-Mel-SNR trên ba nhóm đều chứa 0. Các khoảng trên ước lượng từng hiệu riêng trong DEV_FIT. C3 đã tính lại đủ 12 hiệu, khoảng tin cậy và nghiệm đối chứng từ điểm gốc. [Kiểm độc lập theo từng loại lỗi](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-matched-types-k4-r1/frozen_ablation_types_k4.csv)

**Bao nhiêu bài thực sự cải thiện ở điểm khớp PQ?** Khi giữ nhãn và thêm stem, 22/28 bài FOCUS tăng đồng thời Mel-SSIM và Multi-Mel-SNR, còn cả 28/28 bài giảm khoảng cách phổ LSD. Khi giữ stem và thêm nhãn, các số đếm tương ứng là 8/28 và 1/28. Mỗi bài được chấm ở nghiệm của cả panel 28 bài/140 cặp cho từng chỉ số. Trong phép bootstrap ở bảng trên, mỗi lượt lấy lại bài, tìm lại nghiệm rồi đánh giá hiệu trung bình. C3 đã tính lại bốn số đếm và đối chiếu dấu của từng bài. [Kiểm độc lập theo bài của C1-151](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-source-counts-k4-r1/frozen_ablation_source_counts.csv)

**Thêm đầu vào có làm tăng sai số của lỗi cần sửa?** Ở cùng w=0,50 và cùng stem, thêm nhãn làm tăng sai số cosin xband thêm +0,00049014 [CI95 +0,00009226 đến +0,00117209] trên 8 bài/9 biến thể đơn. Sai số nén động tăng +0,00049036 [+0,00035442 đến +0,00063738] trên 5 bài/7 biến thể đơn. Ba khoảng còn lại khi thêm nhãn và cả năm khoảng khi thêm stem đều chứa 0. Bốn sai số dùng các biến thể đơn dark, xband, comp và volume. KL dùng 28 bài FOCUS/140 cặp. C3 đã tính lại đủ 10 hiệu cùng hai cận từ điểm gốc. Các khoảng là CI95 riêng từng chỉ số. [Bảng kiểm độc lập C1-150](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-attribute-ablations-k4-r1/frozen_ablation_attributes_k4.csv)

Khi chia các bài FOCUS thành bài có giọng và bài nhạc cụ, phân tích mô tả của C3 cho thấy cả hai nhóm đều góp vào phần tăng fidelity của bản phối khi thêm stem. Hai nhóm cũng khác về cơ cấu lỗi vì FOCUS lấy đủ bảy biến thể ở bài có giọng và chỉ giữ các biến thể đơn đã chọn ở bài nhạc cụ. Bảng P1 ghi cả đóng góp vào hiệu toàn FOCUS và hiệu trung bình trong từng nhóm. [Phân rã bản phối theo bài của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-vocal-strata-r1/ablation_vocal_strata.csv)

**Phổ của bản phối có gần bản sạch hơn ở cùng PQ?** Trên cùng 28 bài FOCUS/140 cặp, khoảng cách phổ logarit (LSD) của prompt-vocal thấp hơn blend 2,54535 dB. Hiệu ứng viên trừ blend là −2,54535 dB [CI95 −3,40535 đến −1,54606]. Cả 9.768 lượt có giao trong 10.000 lượt lấy lại bài đều cho LSD thấp hơn. So với E3 ở cùng PQ, hiệu là −0,02332 dB [−0,27530 đến +0,65172], với 5.977 lượt thuận và 9.990 lượt có giao. Khoảng thứ hai cho phép cả hai chiều chênh lệch. Các phép đo này dùng toàn bộ bản phối. [Sáu hiệu LSD và số lượt có giao do C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-pq-profile-r1/matched_lsd_visqol.csv)

**Ghép PQ làm thay đổi kết luận về phần phổ như thế nào?** Trên 28 bài FOCUS/140 biến thể, giữ H-C1 ở w=0,50 và đưa bản bỏ stem về cùng PQ 7,53381 làm khoảng cách phổ logarit của H-C1 giảm thêm so với đối chứng, đồng thời làm raw KL tăng thêm. Cả hai chỉ số đều thuận lợi khi thấp hơn. Bản bỏ stem khớp PQ ở w=0,39662, bản bỏ nhãn ở w=0,52448 trên đường trung bình.

| Đối chứng | Chỉ số | H-C1 trừ đối chứng ở cùng w [CI95] | H-C1 trừ đối chứng ở cùng PQ [CI95] | Thay đổi do ghép PQ [CI95] |
|---|---|---:|---:|---:|
| Bỏ stem | LSD, dB | −0,02505 [−0,05831 đến +0,01091] | −0,58431 [−1,23462 đến −0,34629] | −0,55926 [−1,20783 đến −0,32324] |
| Bỏ stem | Raw KL, 10⁻⁶ | +7,24 [−16,24 đến +32,51] | +82,97 [+39,24 đến +199,37] | +75,73 [+38,59 đến +191,82] |
| Bỏ nhãn | LSD, dB | −0,01578 [−0,02986 đến −0,00237] | +0,04986 [−0,01220 đến +0,42087] | +0,06563 [+0,00830 đến +0,43911] |
| Bỏ nhãn | Raw KL, 10⁻⁶ | +6,34 [−11,50 đến +19,52] | −18,74 [−84,61 đến +223,90] | −25,08 [−87,63 đến +221,84] |

Mỗi lượt lấy lại bài dùng cùng các nguồn để tính hai hiệu và chênh lệch giữa chúng. Khoảng ở cùng w dùng đủ 10.000 lượt. Khoảng ở cùng PQ và khoảng của phần thay đổi dùng 9.537 lượt có giao trước bản bỏ stem và đủ 10.000 lượt trước bản bỏ nhãn. Trước bản bỏ nhãn, khoảng của phần thay đổi raw KL chứa 0. C3 đã tính lại độc lập bốn hàng từ điểm gốc. [Bốn phép so đã kiểm trên FOCUS](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-spectral-pq-adjust-focus-k4-r1/frozen_spectral_pq_adjust_k4.csv)

**Quyết định trước cổng.** Power của toàn bộ 12 phép kiểm cao nhất ở n=256, đạt **22,91% [CI95 Monte Carlo 22,10% đến 23,74%]**. Mô phỏng lấy lại 28 bài FOCUS/140 cặp, giả định H-C1 tăng +0,03 Mel-SSIM và +0,5 dB trước mỗi đối chứng, còn các hiệu chất lượng và sai số thuộc tính thật bằng 0. Tại n=64, 90, 128, 192 và 256, lần lượt có 9, 47, 277, 1.055 và 2.291 trong 10.000 lượt qua cả 12 phép kiểm. Ở n=256, 9.991 lượt qua bốn phép so fidelity và 3.404 lượt qua mười phép kiểm. Chính cận trên 34,04% [33,12% đến 34,97%] từ mười phép kiểm là căn cứ ban đầu để C1-143 giữ G1 đóng ngày 21/11. C3 đã tính lại cả năm hàng của toàn luật. Mọi cỡ mẫu đều dưới mục tiêu 80% theo phân bố FIT. [Năm cỡ mẫu và khoảng Wilson](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-full-design-k4-r1/frozen_full_design_k4.csv) · [Quyết định C1-143 và toàn luật](../v33/G1_RULE.md#power-đủ-mười-hai-điều-kiện-của-h-c1)

**Cơ cấu nhãn ảnh hưởng thế nào đến điều kiện PQ?** Khi cân đều 28 bài FOCUS/140 cặp trên DEV_FIT, prompt-vocal trừ DFT0 đạt +0,05127 PQ [CI95 −0,08226 đến +0,17339]. Cân lại các bài này theo nhãn của 231/256 bài GATE có đại diện cho +0,12736 [CI95 có điều kiện +0,00244 đến +0,25055]. Khoảng này giữ cố định tâm ở bảy tổ hợp chỉ có một bài FIT, đại diện cho 123 bài đích. Theo giả định thiết kế hai hệ có PQ bằng nhau và độ lệch chuẩn của các ô đơn bằng độ lệch chuẩn gộp, xác suất vượt riêng phép kiểm PQ ở n=231 là 21,79%. Còn 25 bài GATE thuộc các tổ hợp vắng ở FIT. [Các giả định và 24 kịch bản đã kiểm](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-pq-profile-r1/dft0_pq_power.csv)

DEV_GATE vẫn có 0 lần mở. Chỉ một quyết định KILL trên DEV_GATE mới chuyển nghiên cứu sang D2. OFFICIAL cần chữ ký F8. Sau khi khóa hệ thống, các thành viên nhóm sẽ nghe và chấm nội bộ tại P3. Bản thảo báo số người thực sự tham gia và ghi rõ phạm vi đánh giá này. [Kế hoạch xác nhận](../v33/G1_RULE.md) · [Kế hoạch nghe nội bộ](../v33/MUSHRA_ANALYSIS_PLAN.md)

Nhóm theo hướng Khoa học máy tính và chọn hội nghị có hạng CORE/ICORE chính thức. ACM Multimedia có hạng A* theo ICORE2026 và đang được xem xét. Nhóm sẽ đối chiếu kết quả thực nghiệm với phạm vi CFP của kỳ nộp trước khi chốt venue. [Hồ sơ venue](../v33/VENUES.md) · [Xếp hạng chính thức](https://portal.core.edu.au/conf-ranks/37/)
