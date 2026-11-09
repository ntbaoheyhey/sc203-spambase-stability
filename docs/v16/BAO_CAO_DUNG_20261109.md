SC203 / SONICMASTER / BÁO CÁO TIẾN ĐỘ ĐÃ DỪNG

# Kết quả có thể báo cáo trong cuộc họp

Chốt trạng thái: 20:38:29 ngày 09/11/2026 (UTC+7). Báo cáo riêng theo yêu cầu dừng; không phải báo cáo hoàn tất v16b.

> Đã có kết quả tái lập checkpoint trên 1.400 clip và đã chấm đủ B1 cố định. Chưa có bằng chứng đủ để kết luận B1 vượt SonicMaster; bước thống kê B1 bị lỗi kiểm tra hồ sơ.

## Bản nói ngắn với anh

> “Nhóm đã có kết quả chạy checkpoint SonicMaster trên 1.400 clip, tương ứng 200 nguồn gốc với 7 biến thể mỗi nguồn. KL, mel-SSIM và PQ gần số paper, nhưng FAD chưa khớp. Em đã kiểm tra dữ liệu và triển khai thử nghiệm B1; chấm đủ 1.400 mẫu nhưng thống kê chưa xong do lỗi kiểm tra hồ sơ. Validation có cải thiện độ trung thực, song không đạt chốt giữ thuộc tính nén. Hiện chưa thể nói phương pháp mới tốt hơn paper.”

## 1. So sánh checkpoint với số paper

| Chỉ số All | Paper | run1400 | Khoảng tin cậy 95% |
| --- | --- | --- | --- |
| KL ×1000 (thấp tốt) | 0.888 | 0.8868 | [0.8247; 0.9504] |
| mel-SSIM (cao tốt) | 0.609 | 0.6114 | [0.6028; 0.6202] |
| Audiobox PQ (cao tốt) | 7.705 | 7.6938 | [7.6210; 7.7620] |
| FAD-CLAP (thấp tốt) | 0.073 | 0.109114 | Chưa có CI đã hiệu chỉnh |

Nguồn run1400: teammate chạy checkpoint phát hành sẵn trên Kaggle T4. Phần phân tích của dự án dùng kết quả đó; đã tải và xác minh SHA256 đủ 5.600/5.600 WAV. Số baseline lấy từ bảng gốc và các phân tích đã hoàn tất, không lấy từ B1. [E1-E3]

Ba CI scalar dùng 1.000 lần bootstrap theo 200 nguồn, giữ các biến thể cùng nguồn đi cùng nhau. Các số gần paper chỉ là đối chiếu mô tả, chưa chứng minh tương đương. PQ là dự đoán của mô hình, chưa phải điểm người nghe. FAD còn chênh lệch; phân tích cỡ mẫu chưa giải thích được khoảng cách.

Phạm vi thực hiện là suy luận bằng checkpoint có sẵn. Chưa huấn luyện lại từ đầu, chưa tái lập đủ 7.000 mẫu, toàn bộ baseline hoặc thử nghiệm full-song của paper.


---

KẾT QUẢ ĐÃ CÓ / PHẠM VI KẾT LUẬN

# B1 và validation: đã làm được gì?

## 2. Hướng B1 và bằng chứng dẫn tới thử nghiệm

B1 thử chuyển phần chỉnh sửa của SonicMaster sang âm thanh đầu vào bằng tỉ lệ phổ giữa SonicMaster và tín hiệu đi qua VAE. Có nhánh giữ phase đầu vào (B1-0) và nhánh dùng phổ phức (B1-C). Mục tiêu là giữ chi tiết âm thanh mà vẫn giữ được chỉnh sửa cần thiết.

| Phân rã baseline mel-SSIM | Chênh lệch [CI 95%] |
| --- | --- |
| VAE so với input: V - X | -0.2318 [-0.2407; -0.2235] |
| SonicMaster so với VAE: S - V | +0.0638 [+0.0598; +0.0681] |

Đây là chênh lệch từ baseline gốc, chưa phải hiệu quả của B1 và chưa xác định các tác động nhân quả độc lập. Bảng phân rã đầy đủ theo loại suy giảm đã có. [E4]

## 3. Chấm B1 cố định đã đủ 1.400/1.400 mẫu

Controller ghi nhận hoàn tất lúc 20:32:14 ngày 09/11/2026. Đã kiểm lại số biên nhận và hash của bảng tổng hợp. Tuy nhiên, kiểm tra hồ sơ ở bước phân tích S2 thất bại, nên chưa có kết luận được xác minh theo bảy tiêu chí thắng, chưa biết B1 có vượt đối chứng residual λ=1 hay không. [E5-E6]

## 4. Validation có cải thiện nhưng không đạt mọi chốt

Đã giải quyết 150 lượt thử ban đầu: 148 hoàn tất, 2 lỗi giữ nguyên; đủ 5 fold đánh giá ngoài. Tập này có 72 mẫu/64 nguồn official-val. Đã tính fANOVA và PED-ANOVA từ các lượt hoàn tất; đây là phân tích bổ sung, chưa thay thế đầu ra chọn cấu hình cuối. [E7]

| Kết quả gộp ngoài fold | Giá trị đã đo |
| --- | --- |
| Δmel-SSIM so với SonicMaster | +0.207969 |
| ΔPQ so với SonicMaster | +0.016005 |
| Chốt giữ thuộc tính compression | 0.084533 > 0.05: KHÔNG ĐẠT |
| Fold đạt mọi điều kiện | 3/5 |

Đây là kết quả của quy trình chọn với 5 cấu hình khác nhau theo fold, không phải một phương pháp cố định trên test. Chưa công bố CI cho các chênh lệch gộp này; độ lệch chuẩn giữa fold không phải CI. Validation chỉ bao phủ 12 nhãn EQ/Dynamics, thiếu 7 nhãn; gồm 64 mẫu T4 và 8 biến thể MPS, đã dùng trong pilot trước.

Vòng so sánh cuối dừng ở 124/150 chỉ mục kết quả cấu hình. Đây là giai đoạn sau 150 lượt thử ở trên. Chưa có cấu hình được chọn, chưa có FROZEN_SELECTION, chưa có selected-test; cũng chưa thể khẳng định NO_NONTRIVIAL_SELECTION. [E8]


---

DỪNG THEO YÊU CẦU / BÀN GIAO TRUNG THỰC

# Trạng thái đã dừng và phần còn thiếu

## 5. S2 là gì? Có chạy lại 1.400 clip không?

S2 là bước kiểm tra hồ sơ và tổng hợp thống kê trên điểm số/embedding đã lưu: 23 nhóm, bootstrap theo nguồn, hiệu chỉnh Holm, các chốt thuộc tính, FAD và phân nhóm lag. Nó không chạy lại suy luận SonicMaster hay gọi lại mô hình chấm điểm trên 1.400 clip.

Log xác nhận S2 được khởi chạy lúc 20:34:44 và dừng lỗi lúc 20:34:58; biên nhận đo 12.15 giây. Lỗi: “Metric invocation association or completion differs”. Số model/metric call mới đều bằng 0. Đây là thời gian của lần thất bại, không phải thời gian hoàn tất dự kiến. Chưa xác minh nguyên nhân gốc và không thử lại sau yêu cầu dừng. [E6]

| Bước | Trạng thái tại lúc dừng |
| --- | --- |
| S1 - chấm B1 cố định | Đủ 1.400/1.400; có biên nhận hoàn tất |
| S2 - thống kê và rà soát | FAIL tại kiểm tra hồ sơ; chưa có verdict B1 |
| S3 - chọn trên validation | Trial/outer-fold xong; so sánh cuối 124/150 |
| S4 - freeze và selected-test | Chưa thực hiện; chưa có cấu hình cuối |
| S5 - báo cáo hoàn tất | Chưa đủ điều kiện; xuất báo cáo tiến độ này |

Cờ STOP được ghi lúc 20:36:52. Watcher, controller validation, worker validation và S2 đã được xác nhận không còn chạy. Validation tự thoát với thông báo “STOP requested; retain all partial files”; biên nhận kỹ thuật ghi FAIL do cách truyền lỗi của worker. Không nhầm việc dừng theo yêu cầu này với một kết luận khoa học thất bại. Không xóa thêm dữ liệu khi dừng. [E8]

## 6. Các sản phẩm khác và giới hạn giữ nguyên

Đã có R2-alt trên Mac cho 474 nguồn; kiểm đối chiếu 98 cặp trùng; audit clipping/FAD; tài liệu tổng quan 15 nguồn toàn văn mới; thiết kế phương pháp, phần viết paper và bộ nghe thử. Chưa có đánh giá người nghe. B1-learned/B2 chưa huấn luyện; chưa có đóng góp mới được xác lập. [E9]

139 sai khác KL, 4 sai khác PQ và 387 cờ lag của kiểm tra gốc vẫn được công khai. Bản sửa protocol đã được người dùng duyệt cho phép chấm cùng môi trường, không biến các kiểm tra gốc thành PASS. Bảy tiêu chí thắng giữ nguyên và chưa có verdict B1 từ S2 hoàn chỉnh.

Ledger dự án đã ghi nhận: 35.495520 T4-giờ (gồm dự phòng/reservation, không phải hóa đơn chính xác hay quota hiện tại). Lượt dừng và xuất báo cáo này không khởi chạy thí nghiệm hay GPU mới.

## Tra cứu bằng chứng

E1: TA_ADDENDUM_DIRECTION_B.md (nguồn run1400 và số paper). E2: biên nhận tải 5.600 WAV. E3: scalar_bootstrap.csv, fad_cache_parity.json. E4: fidelity_budget.json. E5: fixed attempt 0003. E6: S2 attempt 0000. E7: completed-validation-analysis và bản rà soát. E8: stop-verification.json và biên nhận STOP validation. E9: REPORT_v16.md, REPRODUCTION_REPORT_v3.md. Đường dẫn đầy đủ theo repo và SHA256 nằm trong bản Markdown cùng gói bằng chứng của báo cáo.

Chỉ khi người dùng yêu cầu tiếp tục: kiểm tra nguyên nhân lỗi S2, bảo toàn các lượt metric không rõ trạng thái; sau đó mới hoàn tất phân tích/chọn cấu hình theo protocol. Hiện không tự chạy tiếp.


## Bằng chứng và giới hạn phiên bản

E1 và E9 là tài liệu tại các mốc cũ: chỉ dùng cho xuất xứ/kết quả đã hoàn tất, không dùng tiến độ cũ làm trạng thái hiện tại. Tiến độ hiện tại lấy từ E5-E8. Không sửa các báo cáo cutoff trước đó.

### E1

- `docs/v16/TA_ADDENDUM_DIRECTION_B.md`; SHA256 `5e707c75d4335399130877f4508107e8f53e49cf196c8c0f2eec274583645fac`

### E2

- `outputs/v16_20261108T162135Z/run1400_download_parallel_receipt.json`; SHA256 `772e9ef146d8db46656df18a5c31798758aac802bc93982a49fbd6f8b3fac7cf`

### E3

- `outputs/v16_20261108T162135Z/baseline-analysis/scalar_bootstrap.csv`; SHA256 `9f663725640873df7bf6631ab73670b99ad9fb70a726368c5b07a389bd3a276a`
- `outputs/v16_20261108T162135Z/baseline-analysis/fad_cache_parity.json`; SHA256 `05e18543c958b30cf630e55c5e8230a1ec3d2bee9f1facca4ddb988f099c6d7f`

### E4

- `outputs/v16_20261108T162135Z/baseline-reports/fidelity_budget.json`; SHA256 `c61fcae16ec810cae191d242d60711f470c37946f3b69f7fcca4b4538d2a7947`

### E5

- `outputs/v16_20261108T162135Z/b1-official-fixed/attempts/0003/result.json`; SHA256 `5aae35f1e26aa1c50a450a99b30b7f3a07aa776251c30ae68f21cc90f2f94ed2`

### E6

- `outputs/v16_20261108T162135Z/watch/s2-dispatch.json`; SHA256 `20cf415a0fe3e780211764e275ecc18f06f3089fb0018a65fe6bd48d526ba829`
- `outputs/v16_20261108T162135Z/b1-official-analysis/attempts/0000/result.json`; SHA256 `e701b1b715520c06ccc13d540741f7c656a123f8797f31505d0d94e14fc52299`

### E7

- `outputs/v16_20261108T162135Z/completed-validation-analysis/result.json`; SHA256 `d3e5a435bc4c7bfa66ad5aacd62fe3e8808a3e4c0c70007461deb0760def7f08`
- `outputs/v16_20261108T162135Z/completed-validation-analysis/outer-procedure.json`; SHA256 `f4a1d03b51e22b058619a045e64c1697164245a15dbd4e1fa5c41cc0d5ca8be3`
- `outputs/v16_20261108T162135Z/completed-validation-report/review.json`; SHA256 `fc2c0c2d44dd9345b84e07a84065a3d196cae6ec4561335bef21ac3ce5f45584`

### E8

- `outputs/v16_20261108T162135Z/user-stop-report-20261109/stop-verification.json`; SHA256 `7b702a3a42f8cb75cdcb2ae1828595f484b2cd2ee34320c182fbca945fc93a13`
- `outputs/v16_20261108T162135Z/validation-final-availability-continuation/result.json`; SHA256 `a12daf55ac5094fc254f1c4394f0f9cfe00c435485e485803120f5e77108efb2`

### E9

- `docs/v16/REPORT_v16.md`; SHA256 `69ac7790f9f259067becfa4243a3473818027579530b85484084f1b6de63fdf1`
- `docs/v15/REPRODUCTION_REPORT_v3.md`; SHA256 `fb5f22db116aed2a2b0b5e1fd2cfaca83891a7e7912a0d19717944d73d91c350`
- `registry/v16-gpu-ledger.jsonl`; SHA256 `46ccb785d2c8e50898fbd3e3ad53d74a1ae67e3652bb58c30172f51cc4823abc`
