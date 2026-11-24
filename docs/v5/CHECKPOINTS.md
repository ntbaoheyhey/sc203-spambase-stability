# Checkpoint SC203 v5

Công việc PAUSED theo yêu cầu người dùng ngày 07/11 khoảng 06 giờ 40 Việt Nam và A10. CP2 đã hoàn tất và kiểm chứng. B2 đã kiểm đủ 2850/3264 clip qua năm shard. Carry a6 ghi đủ 3264 clip, 414 clip cuối chờ thu hồi và kiểm trước CP3. Trần toàn phase là 36 T4-giờ, đã hạch toán 21.646902677, chi phí a6 chờ collector chốt. Chỉ tiếp tục khi người dùng yêu cầu. Các mục dưới lưu diễn tiến theo thời điểm ghi.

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

## 2026-11-06 — CP2 hoàn tất, B2 gặp giới hạn ngân sách

Kiểm chứng hoàn tất lúc 2026-11-06T04:44:44.201818+00:00. Chuyển bước theo A1, đồng thời áp dụng hard cap 12 T4-giờ đã khóa.

B1 private `aajayagh/sc203-v5-b1-panel-20261106-a1` hoàn tất với Internet tắt. Đã tải 654 artifact và kiểm hash toàn bộ bằng chứng. Có 64 baseline, 192 receipt metric theo nguồn và ba bộ tham chiếu baseline/copy-input/target. Cả 32 baseline trùng cohort B0 có SHA256 giống B0.

Bảng dùng 64 nguồn validation, gồm 32 Dynamics và 32 EQ.

| Metric | Baseline | Copy-input | Target | Khoảng cách baseline tới target |
|---|---|---|---|---|
| mel-SSIM ↑ | 0.631432691 | 0.924205453 | 1 | 0.368567309 |
| MR-STFT ↓ | 0.886065776 | 0.675901347 | 0 | 0.886065776 |
| LSD dB ↓ | 14.5544482 | 8.71546856 | 0 | 14.5544482 |
| SI-SDR dB ↑ | 2.33459651 | 7.4353978 | 100 | 97.6654035 |
| FAD-CLAP ↓ | 0.362258566 | 0.0970279599 | 1.30104261e-18 | 0.362258566 |
| Audiobox PQ ↑ | 7.78075708 | 7.68846089 | 7.88310961 | 0.102352537 |

SI-SDR của target tự so có trạng thái +infinity và dùng cap 100 dB theo tiền đăng ký. Khoảng cách hiển thị cho SI-SDR dùng cap này. PQ(target) là tham chiếu nội bộ, trần chất lượng của PQ đang chưa xác định.

Đã tính lại 768 giá trị metric paired trên CPU, đối chiếu 32 baseline trùng B0 theo SHA256, kiểm hash embedding và tính lại aggregate FAD/PQ. Inference của CLAP/PQ được thực hiện trong phiên Kaggle offline. Capability và phiên bản package nằm trong receipt của run.

Trên validation, copy-input tốt hơn baseline ở mel-SSIM, MR-STFT, LSD, SI-SDR và FAD-CLAP. PQ của baseline cao hơn copy-input 0.0922961831 điểm. Các metric đo độ giống target và metric thẩm mỹ học được cho hướng so sánh khác nhau.

### Capability offline và phiên bản

Capability `offline_smoke_passed`, CLAP 512 chiều, Audiobox PQ đã chạy FP32.

| Package | Phiên bản |
|---|---|
| audiobox-aesthetics | 0.0.4 |
| laion-clap | 1.1.7 |
| librosa | 0.11.0 |
| numpy | 1.26.4 |
| safetensors | 0.5.3 |
| scikit-image | 0.25.2 |
| scipy | 1.14.1 |
| torch | 2.8.0+cu126 |
| torchaudio | 2.8.0+cu126 |
| transformers | 4.44.0 |

| Model | Revision | SHA256 checkpoint |
|---|---|---|
| lukewys/laion_clap | `b3708341862f581175dba5c356a4ebf74a9b6651` | `fae3e9c087f2909c28a09dc31c8dfcdacbc42ba44c70e972b58c1bd1caf6dedd` |
| facebook/audiobox-aesthetics | `9b1dd8e5df9af7216e836a98974fe3b82c56ded6` | `a4931a7a01c3e6733352e9d85371835f03bf9135f8b31e1583c23538811d4a32` |


Held-out mới đã khóa 128 nguồn disjoint, đủ 12 thuộc tính với ít nhất 8 nguồn mỗi thuộc tính. Danh sách ID/hash có SHA256 `ebd641988625df60be689107d248598c53e211007d2c3cee574f44d1ac0d63e4`. Trạng thái held-out là chưa chấm.

### Quyết định ngân sách trước B2

Tổng B0 và B1 đã hạch toán 1.577687185 T4-giờ, còn 10.422312815 T4-giờ trong trần phase. Quota tài khoản sau B1 là 17.260859167 GPU-giờ. Session B1 được tính bảo thủ 0.638290146 T4-giờ, so với delta API 0.608195264.

Thiết kế khóa có 51 lượt cấu hình trên 64 nguồn, tương ứng 6,080 lượt segment và 416,640 lần gọi transformer. Ngoại suy từ 64 timing thực cho đường adapter frozen cho tổng 16.980271962 T4-giờ theo các timing thấp nhất và 18.261625380 T4-giờ theo timing trung bình. Riêng transformer chiếm 6.847069934 T4-giờ trong phương án timing thấp nhất. Phần ngoài transformer thêm 10.133202029 T4-giờ.

Dự toán giả định hai GPU được sử dụng hoàn hảo, chi phí tăng batch do guidance bằng 0, mỗi segment pad tới 30 giây và giữ công việc adapter đã đo. Metric, setup, export và B3 chưa được cộng. Khả năng tiết kiệm bằng cache hoặc lược tính toán phụ cần được đo và kiểm tương đương output riêng.

Theo mục ngân sách của tiền đăng ký, giữ B2 ở trạng thái `blocked_by_registered_budget`. Sweep B2, smoke segment/solver, importance, lựa chọn cấu hình và B3 còn chờ quyết định điều chỉnh thiết kế hoặc ngân sách. Đã thêm phép kiểm hồi quy để dự toán sweep tính cả phần ngoài transformer trước khi cho phép chạy.

### Hash bằng chứng CP2

| Tệp | SHA256 |
|---|---|
| `outputs/v5_panel_20261106T025157Z/b1/verification.json` | `c3f5d94912a1ccb4a15f7717203352062cc8b8da4b087400696bda2367ac44dd` |
| `outputs/v5_panel_20261106T025157Z/b1/heldout-ids-hashes.json` | `ebd641988625df60be689107d248598c53e211007d2c3cee574f44d1ac0d63e4` |
| `outputs/v5_panel_20261106T025157Z/b1/heldout-verification.json` | `4533c99592a58abf1a8a1d16e0628a596e77f3144bf7c03fba2367fd9dcb6436` |
| `outputs/v5_panel_20261106T025157Z/b1/b2-design.json` | `078bea391b8d9595e6c39256386b6a703950dc6de1239d9d3f3d6fcef5590d15` |
| `outputs/v5_panel_20261106T025157Z/b1/b2-budget-projection.json` | `fb4ffd61a1be74f156675e3ae71bb060c0546584be174e65c2120f9e34e39cbf` |
| `outputs/v5_panel_20261106T025157Z/b1/budget-ledger.json` | `3f283d3e869fe7cfded07fd41e70f895e65414f9bd6270e02504de1f706c50db` |
| `outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel/summary.json` | `11c374c9976f9a24428980871cedd0f08cfde46453a8ad0e07ee936e195d60d7` |
| `outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel/capability.json` | `b65b3cb0d67a53cdd161b8f0bb12a2016f12e2784b434238e7a27f32a6ac6a45` |
| `outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel/per-source-metrics.jsonl` | `2b62ff9b4c45160dc8e77297311b12d307e8000f0eeb74ab617348dfb7b5c2d8` |

## 2026-11-06 — tiếp tục B2 theo trần mới

Người dùng đã phê duyệt trần toàn phase 30 T4-giờ, giữ 48 điểm × 64 nguồn. Đã ghi A3 và A4 trước preflight. Ngân sách còn 28.422312815 T4-giờ sau B0/B1, reserve B3 ban đầu 3 T4-giờ. Kiểm runtime, tương đương cache và timing trước shard sweep đầu tiên.

## 2026-11-06 — preflight B2 hoàn tất, dự toán sau warmup

Hai phiên preflight riêng tư với Internet tắt đều đã hoàn tất và được tải, kiểm hash. Phiên đầu có tám phép kiểm cấu hình trên hai Tesla T4. Phiên steady có bốn phép kiểm bổ sung, sáu lượt metric mỗi worker và kiểm waveform khi model metric cùng nằm trên GPU. Waveform chạy mới, cache RAM và cache đọc lại từ đĩa đều trùng bit. Baseline khớp B1.

Các phép kiểm bao phủ Euler/rk4, guidance 1/2/3/5, prompt gốc/rút gọn/rỗng và segment 10/20/30 giây. Giới hạn của preflight là hai nguồn validation. Sweep đầy đủ vẫn cần 48 cấu hình duy nhất, ba lượt lặp baseline và 64 nguồn.

Metric sau warmup mất tối đa 2.05794783 giây/clip. Transformer mất tối đa 0.06852347 giây/lần gọi khi guidance 1 và 0.12194064 khi guidance lớn hơn 1, trong phép đo model metric cùng nằm trên GPU. Peak CUDA được đo khoảng 9.09 GB ở đường cấu hình có metric residency.

| Thành phần | T4-giờ |
|---|---|
| Đã hạch toán B0, B1 và hai preflight | 2.333165972 |
| Còn lại trong trần phase 30 giờ | 27.666834028 |
| Dự toán B2, gồm margin 25% và setup theo shard | 26.712186973 |
| Dự phòng B3 ban đầu | 3.000000000 |
| Tổng toàn phase theo dự toán hiện tại | 32.045352945 |

Dự phòng B3 ba giờ là phân bổ ban đầu, cần tính lại bằng cấu hình được chọn tại CP3. Kịch bản chọn hai cấu hình đắt nhất cần khoảng 26.387594577 T4-giờ riêng cho B3. Tính khả thi của B3 cần được xác nhận sau lựa chọn validation.

Theo quy tắc ngân sách của tiền đăng ký, sweep giữ ở trạng thái `blocked_by_registered_budget`. Đã gửi câu hỏi về ngoại lệ chạy một shard B2 tối đa hai giờ để đo throughput thực trong trần 30 giờ, hoặc nâng trần. Câu hỏi đang chờ trả lời. Các lựa chọn chưa được coi là phê duyệt.

Đã hoàn thiện mã phân tích validation, quy tắc chọn đã khóa, fANOVA/PED-ANOVA, CV năm fold, bootstrap importance 1000 lượt và sensitivity baseline. Kiểm smoke dùng dữ liệu tổng hợp và bộ test Kaggle 40 test đạt. Importance thực nghiệm và CP3 vẫn chờ sweep đủ dữ liệu.

Bộ test toàn repo đạt 198 test và có một lỗi fixture cũ ở `tests/test_study.py::test_wpe_and_synthetic_observation_graphs`. Fixture tạo Backend bằng `object.__new__`, thiếu `audio_config`. Đã đối chiếu cả fixture và mã `study_audio.py` với base `0e376ce`, hai tệp trùng base. Log đã loại đường dẫn local và lưu ở `outputs/v5_panel_20261106T025157Z/b2/tests-complete.log`.

| Tệp | SHA256 |
|---|---|
| `outputs/v5_panel_20261106T025157Z/b2/verifications/preflight-a1.json` | `640df57f0c618231ebc806567dc7398a4a32d346ab6c2ca879b0f3a77db8fc71` |
| `outputs/v5_panel_20261106T025157Z/b2/verifications/preflight-steady-a1.json` | `666d5607a48979490033c2bfa0f329ccff9e83a26eb69442183ed4d0b30d7c8f` |
| `outputs/v5_panel_20261106T025157Z/b2/steady-budget-projection.json` | `3ce101af8ef3ef7735ba2538a7cd020869b08c1b511f002f5e877171eeed30dc` |
| `outputs/v5_panel_20261106T025157Z/b2/budget-ledger.json` | `52b8954c560c7da5bf77262d3fd064b95137a9aa5b9ac5a00fb2e70e7f1a95b1` |

## 2026-11-06 — tiếp tục sweep theo trần 36 T4-giờ

Người dùng đã duyệt A5, nâng trần toàn phase lên 36 T4-giờ và yêu cầu tính lại B3 sau khi chọn cấu hình. Sau 2.333165972 T4-giờ đã hạch toán, còn 33.666834028 T4-giờ. Dự toán B2 26.712186973 T4-giờ cộng dự phòng B3 ban đầu ba giờ nằm trong số còn lại. Tiếp tục shard đầu tiên tối đa hai giờ wall trên hai T4, private và Internet tắt. Sau mỗi shard, tải và kiểm carry/metric, hạch toán session và cập nhật dự toán trước shard kế tiếp.

Dự toán theo trần mới lưu riêng ở `outputs/v5_panel_20261106T025157Z/b2/steady-budget-projection-a5.json`. Dự toán trước A5 và ledger trước A5 được lưu làm bằng chứng lịch sử. Quota tài khoản đọc lúc 07:55 UTC còn 14.641940278 GPU-giờ, reset lúc 00:00 UTC ngày 7/11. Lịch reset thuộc quota tài khoản, còn 36 T4-giờ là trần toàn phase.


## 2026-11-06 — lưu handoff và tạm dừng

Người dùng yêu cầu “lưu handoff và tạm dừng” khoảng 08:20 UTC. Lịch khôi phục hằng giờ được đặt PAUSED. Handoff ở `docs/v5/HANDOFF.md` ghi kernel, collector, ledger, code đã chuẩn bị và thứ tự resume. Shard `sweep-a1` đã gửi lúc 07:56:53 UTC được giữ tới timeout hai giờ để bảo toàn bằng chứng. Log 08:19 UTC có 98/3264 clip, kiểm chứng local đang chờ output. Collector PID 67286 chỉ thu hồi bằng chứng và hạch toán ngân sách.

Đã chuẩn bị mã B3 với khóa CP3 và kiểm local. FAD sample-subspace giữ hai tolerance trị riêng của recipe gốc, đối chiếu 20 mẫu bootstrap validation B1 đạt sai số tối đa 2.55351295663786e-15. B3 GPU, CP3 lock writer và report cuối còn chờ. Bộ Kaggle liên quan đạt 45 test ở lần kiểm trước handoff, log cuối `outputs/v5_panel_20261106T025157Z/b2/tests-pause-handoff.log`.


## 2026-11-06 — shard B2 đầu tiên đã kiểm chứng

Sau chỉ dẫn tiếp tục ở A8, shard `sweep-a1` hoàn tất với 774/3264 clip. Đã tải 3283 artifact, tổng 8.275 GB, và kiểm hash toàn bộ output. Kiểm chứng local hoàn tất lúc 10:14 UTC. Đã tính lại 3096 giá trị paired, sai số tuyệt đối lớn nhất của mel-SSIM là 7.392858420e-8, MR-STFT 3.947953076e-13, LSD 1.243449788e-13 và SI-SDR 1.762190394e-11. Tất cả đạt dung sai 1e-7. Hash embedding và score CLAP/PQ đã được đối chiếu với receipt.

Session kéo dài 6779.972742 giây trên hai T4, được hạch toán 3.766651523 T4-giờ. Tổng đã dùng 6.099817495 T4-giờ, còn 29.900182505 trong trần 36 giờ. Quota tài khoản sau phiên còn 10.957012193 GPU-giờ, reserve bằng 0 và reset dự kiến 2026-11-07 00:00 UTC.

Dự toán theo carry đã kiểm còn 2490 clip, cần 22.000157776 T4-giờ cho B2 và dự phòng B3 ba giờ. Tổng dự toán toàn phase là 31.099975271 T4-giờ. Quyết định `within_cap_conditional_b3` cho phép shard tiếp theo tối đa hai giờ. B3 sẽ được dự toán lại theo cấu hình tại CP3.

Đã bổ sung `scripts/v5/lock_cp3.py` để kiểm lại registry, artifact, aggregate validation, lựa chọn, 1000 bootstrap cho từng metric, held-out manifest và timing projection trước khi ghi lock immutable. Bộ Kaggle liên quan đạt 47 test. Khóa CP3 thực nghiệm chờ đủ sweep và phân tích.

| Tệp | SHA256 |
|---|---|
| `outputs/v5_panel_20261106T025157Z/b2/verifications/sweep-a1.json` | `c71e5a0c3198d6dd7e365c23c73b41405cc15c00033e55a1add0513639d97c08` |
| `outputs/v5_panel_20261106T025157Z/b2/remaining-budget-after-sweep-a1.json` | `054a3db9995e9d20ba42e8b6a97000b0562f058be63f46d8e26f64b0b5bef30f` |
| `outputs/v5_panel_20261106T025157Z/b2/budget-ledger.json` | `a9382dc9bae270b8a13e967bd82038fbe7880d75f100b434ce933491d7f14ca6` |


## 2026-11-06 — shard B2 thứ hai đang chạy

Kernel private `aajayagh/sc203-v5-b2-sweep-20261106-a2` đã được gửi lúc 10:16:32 UTC từ commit `308e69e`, timeout 7200 giây, Internet tắt và resume carry 774 clip đã kiểm. API trả enum QUEUED bằng giá trị mặc định nên `.to_dict()` thiếu trường status ngay sau submit. Đã đối chiếu submission version 1, SHA256 mã remote và cấu hình private/offline, rồi xác nhận RUNNING. Mã điều khiển dùng `.status.name` để xử lý trạng thái này, bộ Kaggle đạt 48 test. Collector PID 9806 tiếp tục thu hồi và hạch toán sau phiên.


## 2026-11-06 — chuẩn bị báo cáo cuối trong lúc shard thứ hai chạy

Lúc 11:30 UTC, shard `sweep-a2` tiếp tục chạy từ 774 clip đã kiểm. Đã mở rộng bộ sinh báo cáo để trình bày importance, bootstrap CI, sensitivity baseline, lựa chọn CP3 và kết quả B3 từ receipt đã khóa. Đã thêm đường kiểm `analyze_heldout.py --verify`, rehash evidence và tính lại mọi thống kê trước khi khóa receipt cuối. Bộ Kaggle đạt 53 test bằng dữ liệu fixture và các kiểm hiện có. Báo cáo thực nghiệm CP3 và B3 còn chờ sweep đầy đủ. Receipt mã và log nằm ở `outputs/v5_panel_20261106T025157Z/b2/final-report-code-verification.json` và `b2/tests-final-report-preparation.log`.


## 2026-11-06 — shard B2 thứ hai đã kiểm chứng

Kiểm chứng local hoàn tất khoảng 12:31 UTC. Kernel `aajayagh/sc203-v5-b2-sweep-20261106-a2` hoàn tất với carry 1240/3264 clip, trong đó 466 clip mới. Đã tải 2360 artifact, tổng 5.026 GB, kiểm hash và tính lại 1864 giá trị paired. Sai số tối đa mel-SSIM 4.00630166e-08, MR-STFT 3.6548542e-13, LSD 8.8817842e-14, SI-SDR 1.89537275e-11. Tất cả đạt dung sai 1e-7.

Session dùng 3.751246700 T4-giờ, tổng hạch toán 9.851064195, còn 26.148935805 trong trần 36. Dự toán B2 còn 17.391738653 giờ cộng dự phòng B3 ba giờ, tổng toàn phase 30.242802848. Quyết định `within_cap_conditional_b3` cho phép shard tiếp theo tối đa hai giờ wall. Quota sau thu hồi còn 8.567084167 GPU-giờ, reset 2026-11-07 00:00 UTC.

| Tệp | SHA256 |
|---|---|
| `outputs/v5_panel_20261106T025157Z/b2/verifications/sweep-a2.json` | `ab2f8b4889650624991e79504663fcd78b959d3bb326bd96de81434bdd6199e6` |
| `outputs/v5_panel_20261106T025157Z/b2/remaining-budget-after-sweep-a2.json` | `913bd953481c67a699117e2d9e50018451a3b297a5559c9d39fddb8e861fb348` |
| `outputs/v5_panel_20261106T025157Z/b2/budget-ledger.json` | `9d4a5d39abac1fb4b163afe9450c6aa84a06a9404129f70f5f00185c94736db5` |


## 2026-11-06 — shard B2 thứ ba đang chạy

Kernel private `aajayagh/sc203-v5-b2-sweep-20261106-a3` đã được gửi lúc 12:31:49 UTC, code commit `86ccd37`, Internet tắt và timeout 7200 giây. Đã đọc lại mã remote và metadata, xác nhận identity và trạng thái RUNNING. Resume từ carry 1240 clip đã kiểm của `sweep-a2`. Collector PID 37080 thu hồi output, log `b2/collect-sweep-a3.log`.


## 2026-11-06 — shard B2 thứ ba đã kiểm, shard thứ tư đang chạy

Thu hồi và kiểm chứng local hoàn tất khoảng 14:51 UTC. `sweep-a3` có 412 clip mới, carry 1652/3264 clip. Đã tải đủ 2198 artifact, tổng 4.465 GB, kiểm hash và tính lại 1648 giá trị paired. Sai số tối đa mel-SSIM 3.59401796e-08, MR-STFT 2.25375274e-13, LSD 1.0658141e-13, SI-SDR 1.25499611e-11; đều trong dung sai 1e-7.

Shard dùng 3.780767654 T4-giờ. Tổng phase đã hạch toán 13.631831849, còn 22.368168151 trong trần 36. Dự toán B2 còn 12.267275400 T4-giờ, cộng reserve B3 ba giờ; tổng dự toán toàn phase 28.899107249. Quyết định `within_cap_conditional_b3`. B3 tiếp tục phải dự toán lại tại CP3. Quota tài khoản chính sau a3 còn 6.674411389 GPU-giờ.

Shard private `aajayagh/sc203-v5-b2-sweep-20261106-a4` đã gửi lúc 2026-11-06T14:51:03.065429+00:00, code commit `178894c`, Internet tắt, timeout 7200 giây, resume đúng carry đã kiểm. API xác nhận RUNNING, code remote và source references trùng bản gửi. Collector tiếp tục thu hồi bằng chứng sau phiên.

Theo A9, tài khoản bổ sung `lquangnhtt` đã xác thực lại và còn 30 GPU-giờ trước inference. Đang tạo bản asset private bằng API; chưa có inference trên tài khoản này. Credential nằm ngoài repo, không cấp quyền chia sẻ hoặc dùng group. Mã transport/account đạt 55 test Kaggle và thêm 10 kiểm liên quan sau mở rộng held-out; remote archive path của tài khoản mới còn chờ kiểm thực tế.

| Tệp | SHA256 |
|---|---|
| `b2/verifications/sweep-a3.json` | `790c612491e0b57dffc1e8b01b8f8dcb5f5f9ebf4cc2893aee621f805bb2265d` |
| `b2/remaining-budget-after-sweep-a3.json` | `eaf010c07e358d1f51ff2774c83d07f8ad71cd13cdbd0e1a9ceea51f11e18656` |
| Carry a3 | `8948b7ab9ec38fca8be595f873b1c5f58581aa4ce3fb6bc140cfd5afee9f5262` |

Đường dẫn bằng chứng trong bảng tính từ `outputs/v5_panel_20261106T025157Z/`.

## 2026-11-06 — tài khoản cá nhân bổ sung đã qua kiểm CPU

Lúc 15:57 UTC, kernel private `lquangnhtt/sc203-v5-personal-asset-checks-20261106` hoàn tất với GPU tắt và Internet tắt. Đã kiểm SHA256 trên remote cho 13 tệp model frozen, archive development và toàn bộ 149 tệp wheelhouse/checkpoint offline. Kết quả trùng các hash đã khóa. Đã tải receipt, đối chiếu lại hash output và source, owner, quyền private cùng nguồn dataset. Bước này không tốn GPU; chưa có inference thật trên tài khoản mới.

Kaggle trả slug notebook khác slug yêu cầu vì title khác; đã reconcile theo ref trả về và kiểm mã remote, không gửi notebook trùng. Ba dataset thuộc tài khoản cá nhân, không chia sẻ và không dùng group, đúng A9.

- Mapping: `accounts/lquangnhtt/asset-map.json`, SHA256 `8e81c70a1d7bba6d27864541a67e8ac04e1749f7f256a628072344cea0e36f3e`.
- CPU verification: `accounts/lquangnhtt/remote-smoke-verification.json`, SHA256 `c4d30d8abeb5d19476b3bd05254f6e2b6f223e2a9cbcd49a01cc602de59ba41e`.
- Kiểm lại độc lập: `accounts/lquangnhtt/remote-smoke-recheck.json`.

B2 vẫn đang chạy shard 4 từ carry 1652/3264 đã kiểm. Ngân sách toàn phase đã hạch toán 13.631831849/36 T4-giờ trước a4. Quota API lúc 15:55 UTC: tài khoản chính còn 5.604383568 GPU-giờ, tài khoản bổ sung còn 30; đây là quota tài khoản, tách riêng khỏi ledger toàn phase.


## 2026-11-07 giờ Việt Nam - shard B2 thứ tư đã kiểm

Cập nhật khoảng 00:15 Việt Nam. Đã tải đủ 2647 artifact của `sweep-a4`, kiểm hash và tính lại 2124 giá trị paired. Carry đạt 2183/3264 clip, gồm 531 clip mới. Sai số tối đa mel-SSIM 6.83235445e-08, các metric paired đều trong dung sai 1e-7.

Tổng hạch toán 17.391215980/36 T4-giờ, còn 18.608784020. Dự toán B2 còn 6.873270601 T4-giờ và reserve B3 ba giờ, quyết định `within_cap_conditional_b3`. B3 chờ dự toán lại sau CP3. Quota tài khoản chính sau a4 còn 4.792410278 GPU-giờ.

Shard private `aajayagh/sc203-v5-b2-sweep-20261106-a5` được gửi lúc 2026-11-06T17:07:28.407855+00:00, Internet tắt, hai T4, timeout 7200 giây, resume carry a4 đã kiểm. Remote identity đã kiểm và trạng thái RUNNING. Collector và helper nối bước hiện có đang sở hữu lượt chạy.

| Bằng chứng | SHA256 |
|---|---|
| `b2/verifications/sweep-a4.json` | `9b1218b6ca0cc690be025369b49cb1b4a8ea6ebd621a0b6d9dee83ab70a2f01d` |
| Carry a4 | `52426010b9c12029e4c60f1afc40bbd3213d24bf31bc1e2f8c52bcfb01b77504` |
| `b2/remaining-budget-after-sweep-a4.json` | `dc27ec4f2c49ad3225aca4e569ca7e58bfceaee27064c77656e7edba37192727` |

Đường dẫn bằng chứng tính từ `outputs/v5_panel_20261106T025157Z/`.


## 2026-11-07 khoảng 03 giờ 15 Việt Nam - CPU replay a5 còn một sai lệch

Replay CPU private/offline trên Linux đã hoàn tất và tính lại bốn metric paired cho đủ 667 clip mới. Một giá trị mel-SSIM ở `config_39/1222343_deg1` lệch 1.969478035102057e-7, vượt dung sai kiểm chứng 1e-7. 666 clip còn lại đạt dung sai này. Sai số tối đa MR-STFT là 4.440892098500626e-15, LSD 1.4210854715202004e-14 và SI-SDR 9.523493105234593e-13. Audio, target, source metric và wheelhouse đã đối chiếu hash. Nguyên nhân số học còn đang điều tra. Receipt replay được giữ nguyên với trạng thái `mismatch`, SHA256 `28c1d9e908899cac8b2d73ff1ec61b9d4bdc19dc69cd7cbb6a9405dbd0f3ebac`.

B2 đã chạy ra carry 2850 clip, số đã công nhận vẫn là 2183/3264. Tổng đã hạch toán 21.149603764/36 T4-giờ, còn 14.850396236. Driver B2 vẫn chờ kiểm chứng a5. Shard a6 và CP3/B3 còn chờ.

Đã gửi diagnostic CPU private/offline `aajayagh/sc203-v5-cpu-backends-a5-20261107`, giữ nguyên source metric và thử các kernel OpenBLAS được CPU hỗ trợ trên đúng clip sai lệch. Source, owner và private/offline/CPU đã kiểm. Bằng chứng dưới `b2/verification-cpu/sweep-a5-backends-a1/`. Đây là kiểm số học, GPU tắt. Tiền đăng ký và dung sai kiểm chứng hiện hành vẫn được dùng làm gate.


## 2026-11-07 khoảng 03 giờ 50 Việt Nam - shard B2 thứ năm đã kiểm

Đã kiểm hash toàn bộ bằng chứng a5 và đối chiếu registry, carry, audio, target, source metric. Carry đạt 2850/3264 clip, gồm 667 clip mới. Replay CPU Linux có 666 clip đạt dung sai 1e-7. Clip `config_39/1222343_deg1` được tính lại trên CPU của host T4 với môi trường offline đầy đủ của sweep, cả bốn metric khớp chính xác receipt gốc. Bằng chứng tổng hợp đạt dung sai 1e-7, sai số mel-SSIM lớn nhất 8.812180862793895e-8. Receipt CPU có trạng thái mismatch tiếp tục được lưu để truy vết. Intermediate mel/dB ghi nhận sai khác số học giữa môi trường, nguyên nhân cấp thư viện hoặc CPU còn chờ phân lập.

Hai phiên diagnostic T4 đã được hạch toán 0.497298913 T4-giờ, gồm một phiên lỗi bootstrap tokenizer và phiên retry thành công. Tổng phase 21.646902677/36 T4-giờ, còn 14.353097323. B3 chờ dự toán lại sau CP3.

- Receipt a5 `b2/verifications/sweep-a5.json`, SHA256 `c8c04eaec5bcf078580d712dca995a462cb87eef1bc904c4e0ff2dcdc0822b7c`.
- Carry a5 SHA256 `41d002bec3b6fcd95b0ab8baf523b8a6a6e5a385147c8dc04643705917ea393e`.
- Composite replay `b2/verification-cpu/sweep-a5-gpu-host-a2/composite-verification.json`, SHA256 `7e6310d2fcc8f3861591faf4b5bd88ef0899c7ef3b39fd4b658a0077e10b54a7`.
- Recheck độc lập `b2/verification-cpu/sweep-a5-gpu-host-a2/agent-recheck.json`. Năm test reporting đạt.

Đường dẫn trên tính từ `outputs/v5_panel_20261106T025157Z/`. Hạn bàn giao PDF trước 07 giờ ngày 07/11 Việt Nam. Báo cáo dùng kết quả đã kiểm tại thời điểm xuất, tiến trình thực nghiệm tiếp tục theo A1/A8.


### Nối shard a6 lúc 03 giờ 49 Việt Nam

Dự toán sau carry a5 còn 414 clip, 2.064092799 T4-giờ cho B2 và reserve B3 ba giờ. Tổng dự toán còn lại 5.064092799 trong 14.353097323 T4-giờ thực còn lại, gate đạt. A6 đã gửi trên tài khoản cá nhân bổ sung bằng bản asset private theo A9. Kernel `lquangnhtt/sc203-v5-b2-sweep-20261106-a6` RUNNING, source/owner/private/offline đã kiểm, hard timeout 7200 giây. Driver hiện có tiếp tục thu hồi và kiểm chứng trước CP3.
# F1 v7b — đang hoàn thiện gói, chưa xin duyệt

Ngày 07/11/2026. Theo A11, F1 phải hoàn tất và tự kiểm rồi dừng chờ “F1: OK”. A6 đã thu hồi/kiểm: đủ 3264/3264 clip B2. Chi phí a6 `1.456868022821111` T4-giờ, tổng trước blend `23.10377069990778/36`. Ngân sách 36 do người dùng phê duyệt trong chat, nguyên văn và định danh mục hỏi tại A11.

Phân tích validation bổ sung nằm trong `outputs/v7b_20261107T042646Z/`. So sánh 48 điểm với baseline/copy-input có 10.000 bootstrap theo nguồn: 0/48 thắng copy-input ở ít nhất hai metric tham chiếu; thực tế 48 điểm đều có số metric tham chiếu thắng bằng 0. Selection provisional theo quy tắc cũ không có cấu hình đủ điều kiện. Importance và chấm blend đang thực hiện; chưa công bố F1 hoàn tất. Held-out chưa chấm.


## F1 v7b hoàn tất — dừng chờ “F1: OK”

Khóa lúc 2026-11-07T04:56:40.115147+00:00. Đã hoàn tất và tự kiểm F1 theo yêu cầu v7b mục 2.7/A11. **Không có cấu hình đủ điều kiện.** Chưa chọn nhánh, chưa thực hiện F2, chưa chấm held-out/B3 hoặc chuẩn bị gói nghe thử. Driver tự chuyển B3 và lịch hằng giờ tiếp tục tắt/PAUSED. Những chỉ dẫn tự nối bước trong lịch sử v5 đã được A11 thay thế.

- B2 đủ **3264/3264** clip, gồm 48 điểm duy nhất và ba baseline repeat trên 64 nguồn validation. A6: 414 clip mới, 1656 giá trị paired tính lại, mel-SSIM sai số tối đa 3.131421810742552e-8; chi phí 1.456868022821111 T4-giờ.
- So sánh đủ 576 dòng (48 × 2 tham chiếu × 6 metric), 10.000 bootstrap paired theo nguồn. **0/48** điểm thắng copy-input ở ít nhất hai metric tham chiếu; tất cả có số metric tham chiếu thắng bằng 0. Không điểm nào cải thiện quá ngưỡng thực tiễn so với baseline.
- Importance đủ sáu metric, 1000 bootstrap trial/metric. Tất cả 6000 bootstrap giữ nguyên hash sau adapter JSON-only cho numpy.bool_. fANOVA/PED-ANOVA trùng top-1 **1/6** metric, Spearman importance 0.10–0.60. Biên độ đều vượt ngưỡng nhưng chủ yếu do cấu hình làm xấu metric; không chứng minh có cải thiện. Segment 10/20 s lẫn padding lên 30 s và hard-concat.
- Blend đủ 384 waveform/1536 paired values. Sai số tối đa mel-SSIM 3.6724476459859545e-8, các metric paired đều trong 1e-7. Learned metric dùng source/model pinned, hash receipt/embedding và aggregate đã kiểm; chưa replay learned model độc lập trên thiết bị khác. Alpha chung tốt nhất theo mel-SSIM/FAD là 0. Oracle mel-SSIM theo nguồn: 60 nguồn chọn alpha 0, bốn nguồn chọn 0.25; mean mel-SSIM 0.9268, chỉ là cận trên validation dùng target.
- EQ, Dynamics và ba mức suy giảm không có thắng thực tiễn trên bốn metric tham chiếu. Nhóm hẹp punch có PQ thắng (n=8), mud có SI-SDR thắng (n=4), chỉ là thăm dò. Spearman FAD theo nguồn là N/A; PQ/mel-SSIM có delta trái dấu ở 36/64 nguồn.
- Sai khác a5: macOS ARM 1.9691020003431703e-7; Linux CPU 1.969478035102057e-7; CPU trên host T4 với môi trường đầy đủ khớp cả bốn metric (sai số 0). Receipt mismatch giữ nguyên, dung sai không đổi, chưa phân lập nguyên nhân cấp thư viện/lệnh CPU.
- Blend charge thêm 0.5897688705555555 T4-giờ. Tổng **23.693539570463336/36**, còn **12.306460429536664** T4-giờ. Ledger đã cộng đúng một lần và projection B2 cập nhật sau blend. Dự toán B3 mới thuộc F2, chưa thực hiện; các con số reserve/ba seed trong projection v5 là lịch sử, không phải thiết kế B3 v7b.
- 27 kiểm thử statistics/selection/final-analysis/reporting/download/transport đạt. Core audit tính lại lựa chọn, kiểm hash toàn bằng chứng sáu shard, registry 3264 dòng khớp carry; registry bổ sung 384 dòng sạch. PDF bảy trang đã xem đủ, tám tệp nhúng khớp byte với nguồn.

Output: `outputs/v7b_20261107T042646Z`. Gói đầy đủ `F1_PACKAGE.md`, PDF `SC203_v7b_F1.pdf`, bảng `comparisons.csv/json`, các phân tích `importance-consistency.json`, `blends.json`, `subgroups.json`, `correlations.json`, `numerical-a5.json`. Khóa F1 liên kết 271 tệp bổ sung cùng hash các bootstrap/receipt gốc. Ngân sách do người dùng phê duyệt, nguyên văn và định danh câu hỏi ở A11.

| Bằng chứng | SHA256 |
| --- | --- |
| F1 lock | 54a6920d0bc34a29d6e7a9631bfe874046a2ddf382f7a6114cd710c6666fdb9e |
| Manifest bổ sung | dd7fe5ab3d469cfadf8f654bc62075be80f112b56a86814097ae2621af8700ef |
| PDF F1 | 70911c27ae92c0dc23d014f27adbeeda7598f9a8aa1033a70baf68e93e4fb60b |
| Registry check F1 | 9f0d8967603ca45f6327908abb4b14177853a23c74973c8d44bf5773cbea57ea |
| Importance summary | f3efeb7c12b4bda3a503c0e14dd6cce768b3a18077a175e9c52970e8890e885f |

**Điểm dừng bắt buộc:** đợi nhóm trả lời “F1: OK”. Chỉ sau đó lập `docs/v5/GATE.md` và dự toán F2; B3 vẫn cần “F2: OK — chạy B3”. Không khởi động lại collector, inference, driver cũ hoặc lịch tự nối.
