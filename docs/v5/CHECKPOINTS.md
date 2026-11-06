# Checkpoint SC203 v5

Trạng thái hiện tại ngày 2026-11-06 là B1 đang triển khai. Người dùng đã yêu cầu làm liên tục và dùng lịch hằng giờ để khôi phục sau gián đoạn. Áp dụng `docs/v5/AMENDMENTS.md`, mục A1, cho các bước chuyển checkpoint tiếp theo. Các mục bên dưới lưu lại diễn tiến tại thời điểm ghi.

## 2026-11-06 — chuẩn bị B0

- Nhánh riêng `research-v5-panel`, base commit `0e376ce`.
- Người dùng đã cho phép chạy Kaggle riêng tư.
- B0 đang chuẩn bị, CP1 chờ đủ bảng noise floor và tham chiếu đã kiểm.
- B1, B2, B3 chờ các checkpoint tương ứng.
- Yêu cầu tạm thời về quy trình nhóm zaic đã được người dùng hủy, hướng dẫn vừa tạo đã được xóa.

## 2026-11-06 — CP1, B0 hoàn tất và đã kiểm chứng

**Trạng thái chờ nhóm trả lời `CP1: OK` trước khi bắt đầu B1.**

### Phạm vi đã chạy

Kaggle private `aajayagh/sc203-v5-b0-noise-floor-20261106-a1` hoàn tất 192 lượt inference trên 32 nguồn validation, gồm 16 Dynamics và 16 EQ. Mỗi nguồn có ba lượt generation seed 0 và ba lượt với seed 203, 1203, 2203. Commit chạy thí nghiệm là `292cc9d0f9dadb2d6ff8ff3cf5429f031d072402`. Cấu hình frozen dùng Euler 10 bước, guidance 1, snippet stereo 30 giây ở 44.1 kHz và chấm common-prefix 1,320,960 sample theo tiền đăng ký.

Run bắt đầu lúc 2026-11-06T03:03:27Z, hoàn tất B0 lúc 03:29:03Z. Kaggle cấp hai Tesla T4, inference dùng `cuda:0`. Tổng inference 1,317.916639 giây, mean RTF 0.228804972. Wall time B0 1,536.200361 giây. Sổ ngân sách tính bảo thủ cả session là 0.939397039 T4-giờ, còn 11.060602961 trong trần 12 T4-giờ. Quota tài khoản đọc lúc 03:44Z còn 17.869063889 GPU-giờ.

### Noise floor trên mean mel-SSIM

| Nhóm | Generation seed | Mean lượt 1 | Mean lượt 2 | Mean lượt 3 | SD mẫu của ba mean |
|---|---|---|---|---|---|
| Lặp cùng seed, nhiễu tính toán CUDA | 0, 0, 0 | 0.633366442923 | 0.633366442923 | 0.633366442923 | 0.0 |
| Đổi generation seed | 203, 1203, 2203 | 0.633366442923 | 0.633366442923 | 0.633366442923 | 0.0 |

32/32 nguồn có output trùng SHA256 ở cả sáu lượt, tương ứng 100% nguồn. SD của mean và ngưỡng 3 SD đều bằng 0 ở độ chính xác đã đo. Một SD theo nguồn do NumPy trả về là 1.359739956e-16 trên ba giá trị bằng nhau, phản ánh làm tròn số học. Phép kiểm độc lập bằng `statistics.stdev` xác nhận hai SD của mean bằng 0.

| Hiệu ứng lịch sử dùng để đối chiếu | SD cùng seed | SD khác seed | Hiệu ứng trừ ngưỡng 3 SD | Tỷ số với SD |
|---|---|---|---|---|
| 0.0000125 | 0.0 | 0.0 | 0.0000125 | N/A, mẫu số bằng 0 |
| 0.0006300 | 0.0 | 0.0 | 0.0006300 | N/A, mẫu số bằng 0 |

Ba lượt mỗi nhóm cho ước lượng sơ bộ trên cấu hình, thiết bị và 32 nguồn đã khảo sát. Sự bất biến theo seed phù hợp với adapter dùng VAE mode và đường inference upstream đã tắt khởi tạo latent ngẫu nhiên. Khả năng tổng quát sang cấu hình hay thiết bị khác cần kiểm riêng. Các hiệu ứng refiner lịch sử vẫn được diễn giải theo ngưỡng đã khóa của phase trước.

### Tham chiếu trên cùng 32 nguồn

| Phương án | Mean mel-SSIM |
|---|---|
| Copy-input | 0.910448523717 |
| Target tự so | 1.000000000000 |
| Frozen baseline mới chạy | 0.633366442923 |
| Blend alpha 0 | 0.910448523717 |
| Blend alpha 0.25 | 0.839886576615 |
| Blend alpha 0.5 | 0.747009192665 |
| Blend alpha 0.75 | 0.664484096223 |
| Blend alpha 1 | 0.633366443020 |
| Blend alpha 1.25 | 0.636332250723 |

Copy-input cao hơn baseline 0.277082080794. Theo quy tắc đã đăng ký, metric này không đo được sự cải thiện của model trên tập đã khảo sát. B1 sẽ cung cấp bảng đa metric để đánh giá các khía cạnh chất lượng khác sau khi CP1 được duyệt.

Blend dùng `input + alpha * (baseline - input)`. Với alpha 1, sai khác khoảng 9.66e-11 so với baseline đến từ phép toán float32. Với alpha 1.25, trung bình 0.436531481% sample vượt biên [-1, 1]. Các alpha còn lại có tỷ lệ 0. Target sanity đạt 1 trên từng nguồn. Mean baseline lịch sử 0.642274890 thuộc tập đã dùng ở phase trước, còn mean ở bảng này dùng 32 nguồn validation được khóa riêng cho B0.

### Kiểm chứng và bằng chứng

Thư mục bằng chứng gốc là `outputs/v5_panel_20261106T025157Z/`. Kết quả Kaggle nằm dưới `download/outputs/v5_panel_20261106T025157Z/` trong thư mục đó.

- Đã tải và kiểm hash 192 waveform, 64 tệp input/target và định danh từng receipt. Đã tính lại 480 giá trị metric trên CPU, sai số tuyệt đối lớn nhất 3.134245341e-8, trong dung sai kiểm chứng chéo nền tảng 1e-7. Receipt nằm ở `verification.json`.
- Ngày 2026-11-06T03:49:00Z, kiểm lại hash toàn bộ 395 tệp bằng chứng đã khóa trong receipt, 14 tệp mã frozen và final lock lịch sử, tất cả đạt. Receipt nằm ở `cp1-recheck.json`.
- Môi trường Kaggle dùng Python 3.11.14, torch 2.8.0+cu126, CUDA 12.6, cuDNN 91002, NumPy 1.26.4, SciPy 1.14.1, librosa 0.11.0, scikit-image 0.25.2, soundfile 0.13.1, diffusers 0.30.0, transformers 4.44.0.
- Bộ kiểm thử Kaggle trước checkpoint đạt 32 test, có một cảnh báo Wilcoxon về cỡ mẫu fixture nhỏ. Log ban đầu ở `tests-pinned.log` và log kiểm lại ở `tests-resumed.log`.
- Script kiểm chứng sắp receipt theo thứ tự run rồi nguồn đã khóa trước khi cộng timing, để tái tạo đúng thứ tự cộng số thực của runner. Bản sửa chỉ phục vụ kiểm chứng kết quả.

| Tệp | SHA256 |
|---|---|
| `docs/v5/PREREG_v5.md` | `d523f6fd15bb4a21b8bb4543fb127654d41e0cc9ae2c9ee7152e488991177151` |
| `input_manifest.json` | `a0c3c86f1b7b6e4a457bc379d16eb33636b489648bad6360c0c0b5d2516a6f4f` |
| `download/outputs/v5_panel_20261106T025157Z/summary.json` | `67496d79678a92cec9d1cf7e7426bf44217457e546354682e264763741b17801` |
| `verification.json` | `e97316b0a308303007afd25f6d223276539f6da449621e05461f6657a4e900bb` |
| Final lock lịch sử | `6daaf44d54f8b66a8c3387ce18cfdc2530362d4bf237b9b5eded1d7889ecb774` |

### Phần chờ checkpoint và chưa kiểm

B1, B2 và B3 chờ các câu duyệt tương ứng. Khả năng offline của toàn bộ metric B1, held-out mới đủ disjoint, sweep 48 điểm, importance và đánh giá held-out đều đang chờ thực hiện. B0 đã bật Internet để bootstrap môi trường. Mã inference dùng assets cục bộ đã kiểm hash, còn khả năng chạy toàn pipeline B1 khi tắt Internet cần được kiểm riêng ở B1. Báo cáo cuối và draft PR thuộc phần bàn giao sau các checkpoint.

## 2026-11-06 — B1 đang chuẩn bị và kiểm offline

- Đã khóa 64 nguồn validation bằng quy tắc đã đăng ký, kiểm hash 128 tệp input/target trước khi đưa vào run B1.
- Đã chọn 128 nguồn held-out từ 845 nguồn official test đủ điều kiện sau khi loại các ID lịch sử. Cả 12 thuộc tính có ít nhất 8 nguồn trong danh sách. Đang tải và kiểm hash audio, chưa tính metric held-out.
- Lượt tải đầu gặp HTTP 429. Đã giảm còn một worker, thêm backoff và tiếp tục từ receipt hợp lệ.
- Kaggle CPU private `aajayagh/sc203-v5-offline-assets-20261106-a1` đang chuẩn bị wheelhouse, Python runtime và checkpoint metric. Lượt GPU B1 sẽ tắt Internet và chạy capability smoke trước khi chấm validation.
- Bộ kiểm thử hiện đạt 35 test, có một cảnh báo Wilcoxon với fixture nhỏ. Bảng metric B1 và dự toán B2 theo thời gian transformer đang chờ run thật.

## 2026-11-06 — held-out đã kiểm và B1 đang chạy offline

Đã kiểm độc lập 256 tệp audio của 128 nguồn held-out mới, đối chiếu ID với danh sách loại lịch sử và đối chiếu hash tệp/PCM với 768 tệp audio lịch sử. Kết quả đạt kiểm tra disjoint. Held-out đang giữ ở trạng thái chưa chấm.

| Thuộc tính | Số nguồn |
|---|---|
| airy | 11 |
| boom | 10 |
| bright | 9 |
| clarity | 10 |
| comp | 15 |
| dark | 13 |
| mic | 12 |
| mud | 11 |
| punch | 8 |
| vocal | 9 |
| warm | 10 |
| xband | 10 |

Danh sách ID và hash nằm ở `outputs/v5_panel_20261106T025157Z/b1/heldout-ids-hashes.json`, SHA256 `ebd641988625df60be689107d248598c53e211007d2c3cee574f44d1ac0d63e4`. Receipt kiểm độc lập nằm ở `outputs/v5_panel_20261106T025157Z/b1/heldout-verification.json`, SHA256 `4533c99592a58abf1a8a1d16e0628a596e77f3144bf7c03fba2367fd9dcb6436`.

B1 private `aajayagh/sc203-v5-b1-panel-20261106-a1` được gửi lúc 04:19:59 UTC, dùng code commit `4f7d569`. Đã đọc lại metadata qua API và xác nhận private, GPU bật, Internet tắt. Wheelhouse CPU chứa 149 tệp với tổng dung lượng 6.535 GB, manifest SHA256 `637582f00974fd9bca1afe5e11928ad92df13b05961e6cb86b7be085cb13664e`.

Khi tiếp tục sau gián đoạn, kiểm kernel và `outputs/v5_panel_20261106T025157Z/b1/active-run.json` trước. Khi kernel kết thúc, tải output, kiểm failure/session/capability, dùng `scripts/v5/verify_b1.py` để tính lại metric paired và kiểm aggregate. Sau đó chạy `scripts/v5/project_budget.py` với ngân sách thực còn lại. Nếu dự toán vượt trần, ghi blocker thiết kế B2 và cần quyết định điều chỉnh từ người dùng.
