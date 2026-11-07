# Báo cáo SC203 v5 Phase C

## Cập nhật hiện hành — v7b/F1 và v8, ngày 07/11/2026

B2 đã hoàn tất và được kiểm đủ 3264/3264 clip. Gói F1 v7b đã khóa: 48 cấu hình, 576 so sánh với baseline/copy-input trên sáu metric, 10.000 bootstrap paired theo nguồn. **0/48 cấu hình đủ điều kiện**; không có điểm nào thắng copy-input ở ít nhất hai metric tham chiếu hoặc cải thiện quá ngưỡng thực tiễn so với baseline. F1 là kết quả validation, không phải kết luận tái lập bài trên test. Bằng chứng: `outputs/v7b_20261107T042646Z/F1_PACKAGE.md`, `f1-lock.json`, `registry-check.json`.

Theo A12, công việc chuyển sang v8-AUTO R1–R4. R1 đã khóa cohort tái lập một phần 474 nguồn/19 thuộc tính, protocol, dung sai và rubric trước kết quả. R2 đang chuẩn bị dữ liệu private sau khi tiếp tục từ lần tạm dừng; chưa có submission GPU hoặc kết luận bảng R2 ở lần cập nhật này. Báo cáo tái lập sẽ chỉ được công nhận sau kiểm waveform, replay CPU và hai công thức FAD. R3 mới có khảo sát và điểm sơ bộ; E/R4 chưa thực hiện, chưa train.

Ngân sách hiện hành: **23.693539570463336/60 T4-giờ**, gate 58 và dự phòng 2; riêng R2 tối đa 7 gồm margin. Không bật driver B3 hoặc lịch cũ. Trạng thái và bằng chứng mới: `docs/v8/HANDOFF.md`, `PREREG_v8.md`, `REPRO_MATRIX.md`, `SCALEUP_OPTIONS.md`, và `outputs/v8_20261107T051659Z/status.json`.

## Snapshot báo cáo v5 trước khi hoàn tất B2 — giữ để truy vết

Cập nhật UTC 2026-11-06T20:50:04.843472+00:00.

## Trạng thái

B0 hoàn tất và đã kiểm chứng. Held-out mới đã kiểm đủ 128 nguồn disjoint. B1 đã chạy offline và qua kiểm chứng.

B2 đã kiểm chứng 2850/3264 clip từ 5 shard. Sweep tiếp tục theo carry đã kiểm và dự toán ngân sách hiện hành. B3 chờ khóa lựa chọn tại CP3. Các checkpoint áp dụng quy trình tiếp tục liên tục được ghi trong `docs/v5/AMENDMENTS.md`, mục A1. Ngưỡng khoa học theo tiền đăng ký. Trần toàn phase hiện hành là 36 T4-giờ, theo ledger và các amendment đã duyệt.

## B0 — noise floor

| Phép đo trên 32 nguồn validation | SD của mean mel-SSIM |
|---|---|
| Ba lượt cùng generation seed 0 | 0 |
| Generation seed 203, 1203, 2203 | 0 |

Có 32/32 nguồn có waveform trùng SHA256 ở cả sáu lượt. SD bằng 0 ở độ chính xác đã đo trên cấu hình và thiết bị này. Ba lượt mỗi nhóm chỉ cho ước lượng sơ bộ. Các hiệu ứng lịch sử 0.0000125 và 0.00063 lớn hơn noise floor đã đo, còn ngưỡng thực tiễn của phase refiner được giữ tại H1 0.03 và H2 0.02.

## B0 — tham chiếu

| Phương án | Mean mel-SSIM |
|---|---|
| Copy-input | 0.910448524 |
| Target tự so | 1 |
| Frozen baseline | 0.633366443 |
| Blend alpha 0 | 0.910448524 |
| Blend alpha 0.25 | 0.839886577 |
| Blend alpha 0.5 | 0.747009193 |
| Blend alpha 0.75 | 0.664484096 |
| Blend alpha 1 | 0.633366443 |
| Blend alpha 1.25 | 0.636332251 |

Copy-input cao hơn baseline trên cohort B0. Theo quy tắc đã đăng ký, mel-SSIM này không đo được sự cải thiện của model trên tập đã khảo sát. Blend dùng `input + alpha * (baseline - input)`, giữ common-prefix 1,320,960 sample.

## B1 — bảng metric validation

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

## Held-out mới

Đã chọn và kiểm 128 nguồn official test tại revision `04cc0dd51ff748b41373308d9ee152796c840233` của `amaai-lab/SonicMasterDataset`. Danh sách loại lấy từ manifest và receipt lịch sử. Đã đối chiếu 256 tệp mới với 768 tệp lịch sử bằng hash tệp và hash PCM. Held-out đang ở trạng thái chưa chấm.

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

Danh sách ID và hash nằm trong `outputs/v5_panel_20261106T025157Z/b1/heldout-ids-hashes.json`.

## B2 — thiết kế, importance và ngân sách

Thiết kế đã khóa gồm 48 điểm duy nhất và 3 lượt baseline lặp, mỗi điểm 64 nguồn. PCG64 seed 7203. Các factor gồm steps, guidance, solver Euler/rk4, prompt và độ dài segment. Danh sách nằm trong `outputs/v5_panel_20261106T025157Z/b1/b2-design.json`.

CLI upstream mặc định Euler 10 bước, guidance 1, chunk 30 giây và overlap 10 giây. Hàm inference_flow mặc định 50 bước, guidance 3, duration 10. Baseline dùng defaults steps/guidance/solver của CLI. DEVIATION gồm snippet đơn, common-prefix, precision FP16/FP32 và TF32 tắt. Segment 10/20 giây dùng quy tắc pad/hard-concat đã đăng ký.

### Dự toán lịch sử tại CP2

Sweep đã đăng ký cần 6,080 lượt segment và 416,640 lần gọi transformer. Ngân sách phase tại CP2 còn 10.422 T4-giờ trong trần cũ 12 giờ.

| Thành phần dự toán | T4-giờ |
|---|---|
| Transformer, timing thấp nhất đã đo | 6.847 |
| Phần còn lại của adapter, timing thấp nhất đã đo | 10.133 |
| Tổng theo timing thấp nhất | 16.980 |
| Tổng theo timing trung bình | 18.262 |

Đây là ngoại suy từ 64 timing B1 với đường adapter frozen. Mỗi segment được pad tới 30 giây. Phần ngoài transformer gồm VAE encode, hai lần decode, text encoding và truyền dữ liệu. Dự toán giả định hai GPU được sử dụng hoàn hảo và guidance tăng batch có chi phí bổ sung bằng 0. Metric, setup, export và B3 đều chưa được cộng. Tối ưu cache hoặc lược tính toán phụ cần kiểm tương đương waveform và đo timing riêng trước khi dùng để lập ngân sách.

Tại CP2, dự toán đường adapter frozen vượt ngân sách cũ. Người dùng sau đó đã duyệt trần 30 T4-giờ tại A3 và preflight cache được triển khai theo A4.

### Preflight đã kiểm chứng

Hai phiên preflight có tổng 12 phép kiểm cấu hình trên hai Tesla T4. Waveform chạy mới, cache RAM và cache đọc lại từ đĩa trùng bit. Baseline khớp B1. Đã kiểm rk4, segment 10/20/30 giây và metric offline cùng nằm trên GPU. Phiên steady kiểm thêm waveform khi model metric đang chiếm bộ nhớ GPU và lặp metric sáu lần mỗi worker.

### Tiến độ sweep và dự toán hiện hành

B2 đã kiểm chứng 2850/3264 clip từ 5 shard. Sweep tiếp tục theo carry đã kiểm và dự toán ngân sách hiện hành.

| Thành phần | T4-giờ |
|---|---|
| Tổng các session đã hạch toán | 21.647 |
| Phần B2 còn lại theo dự toán | 2.064 |
| Dự phòng B3 ban đầu | 3.000 |
| Tổng dự toán toàn phase | 26.711 |
| Trần hiện hành | 36.000 |

Hệ số timing metric dùng trong dự toán là 2.624 giây/clip. Dự toán có floor preflight, margin công việc 25% và chi phí khởi tạo theo shard. Sau mỗi shard, timing được cập nhật theo mean cộng hai standard error cho mỗi cấu hình, tính riêng số clip còn lại của mỗi worker. Guidance lớn hơn 1 tăng batch transformer và được dự toán riêng. Phần B2 còn lại dự kiến cần 1 shard, mỗi shard tối đa hai giờ wall.

Dự phòng B3 ba giờ là phân bổ ban đầu. Chi phí thực phụ thuộc cấu hình chọn tại CP3. Kịch bản chọn hai cấu hình đắt nhất cần khoảng 27.476 T4-giờ riêng cho B3. Cần dự toán lại B3 khi đã khóa lựa chọn validation.

Dự toán B2 cùng dự phòng B3 ban đầu nằm trong trần hiện hành.

### Đối chiếu số học sweep-a5

Replay CPU Linux kiểm lại bốn metric paired trên 667 clip. Có 666 clip đạt dung sai 1e-7. Riêng `config_39/1222343_deg1` có mel-SSIM lệch khoảng 1.97e-7 trên macOS ARM và môi trường CPU Linux. Đã tính lại đúng clip này bằng source và wheelhouse đã khóa trên CPU của host T4, với toàn bộ môi trường offline của sweep. Cả bốn metric khớp chính xác receipt gốc. Bằng chứng tổng hợp dùng 666 clip đạt trên CPU replay và một clip đạt trên host T4. Mọi phép kiểm được công nhận đều đạt dung sai 1e-7. Hash audio, target, source, carry và registry đã được đối chiếu. Intermediate mel/dB ghi nhận sai khác số học giữa các môi trường. Nguyên nhân cấp thư viện hoặc CPU còn chờ phân lập. Các lượt diagnostic được hạch toán trong ledger toàn phase.

Bảng fANOVA, PED-ANOVA, biên độ metric và lựa chọn cấu hình đang chờ sweep đủ dữ liệu. Quy tắc chọn và các ngưỡng thực tiễn theo tiền đăng ký.

## B3 — đánh giá cuối

B3 chờ khóa lựa chọn tại CP3.

B3 chờ cấu hình CP3, ngân sách hợp lệ và đủ bằng chứng kiểm chứng. Bootstrap theo nguồn, Wilcoxon, Holm và phân tích xung đột metric dùng quy tắc đã đăng ký.

## Đã chạy và kiểm

- Đã chạy B0 với 192 lượt inference, noise floor và các tham chiếu.
- Đã chuẩn bị wheelhouse/checkpoint metric trên Kaggle CPU và kiểm hash assets.
- Đã tải, kiểm ID/hash của 128 nguồn held-out mới.
- Đã chạy và kiểm B1 trên 64 nguồn validation.
- Đã kiểm preflight cache, cấu hình, metric residency và timing sau warmup.
- B2 đã kiểm chứng 2850/3264 clip với receipt và metric paired tính lại độc lập.

## Không làm được/chưa kiểm

- Sweep B2 đang thực hiện. Importance, lựa chọn cấu hình và phép chấm B3 chờ đủ sweep.
- Throughput toàn sweep và chi phí B3 theo cấu hình được chọn còn chưa đo.
- Noise floor cho metric ngoài mel-SSIM cần các lượt lặp B2.
- CLAP/PQ đã chạy offline trên Kaggle. Kiểm local dùng hash embedding và aggregate, còn inference lặp độc lập của hai metric học được chưa thực hiện.

Giới hạn gồm subset EQ/Dynamics, ba lượt lặp noise sơ bộ, sample FAD 64 nguồn và phép so tham chiếu theo common-prefix. Quota và trần T4-giờ giới hạn thiết kế sweep. Đánh giá nghe chủ quan nằm ngoài các phép đo của phase này.

## Hash và bằng chứng

| Tệp | SHA256 |
|---|---|
| `docs/v5/PREREG_v5.md` | `d523f6fd15bb4a21b8bb4543fb127654d41e0cc9ae2c9ee7152e488991177151` |
| `outputs/v5_panel_20261106T025157Z/verification.json` | `e97316b0a308303007afd25f6d223276539f6da449621e05461f6657a4e900bb` |
| `outputs/v5_panel_20261106T025157Z/b1/heldout-ids-hashes.json` | `ebd641988625df60be689107d248598c53e211007d2c3cee574f44d1ac0d63e4` |
| `outputs/v5_panel_20261106T025157Z/b1/heldout-verification.json` | `4533c99592a58abf1a8a1d16e0628a596e77f3144bf7c03fba2367fd9dcb6436` |
| `outputs/v5_panel_20261106T025157Z/b1/b2-design.json` | `078bea391b8d9595e6c39256386b6a703950dc6de1239d9d3f3d6fcef5590d15` |
| `outputs/v5_panel_20261106T025157Z/b1/remote-identity-verified.json` | `26b2f059a2a4a701ddee6a15643d7762bb036246d1324fd2fa2f601bbded7326` |
| `outputs/v5_panel_20261106T025157Z/b1/verification.json` | `c3f5d94912a1ccb4a15f7717203352062cc8b8da4b087400696bda2367ac44dd` |
| `outputs/v5_panel_20261106T025157Z/b1/b2-budget-projection.json` | `fb4ffd61a1be74f156675e3ae71bb060c0546584be174e65c2120f9e34e39cbf` |
| `outputs/v5_panel_20261106T025157Z/b2/budget-ledger.json` | `fee3fbac13e534bf95c417527f607b4567f3ac363ab798261c688b80c6d6334e` |
| `outputs/v5_panel_20261106T025157Z/b2/verifications/preflight-a1.json` | `640df57f0c618231ebc806567dc7398a4a32d346ab6c2ca879b0f3a77db8fc71` |
| `outputs/v5_panel_20261106T025157Z/b2/verifications/preflight-steady-a1.json` | `666d5607a48979490033c2bfa0f329ccff9e83a26eb69442183ed4d0b30d7c8f` |
| `outputs/v5_panel_20261106T025157Z/b2/verifications/sweep-a1.json` | `c71e5a0c3198d6dd7e365c23c73b41405cc15c00033e55a1add0513639d97c08` |
| `outputs/v5_panel_20261106T025157Z/b2/verifications/sweep-a2.json` | `ab2f8b4889650624991e79504663fcd78b959d3bb326bd96de81434bdd6199e6` |
| `outputs/v5_panel_20261106T025157Z/b2/verifications/sweep-a3.json` | `790c612491e0b57dffc1e8b01b8f8dcb5f5f9ebf4cc2893aee621f805bb2265d` |
| `outputs/v5_panel_20261106T025157Z/b2/verifications/sweep-a4.json` | `9b1218b6ca0cc690be025369b49cb1b4a8ea6ebd621a0b6d9dee83ab70a2f01d` |
| `outputs/v5_panel_20261106T025157Z/b2/verifications/sweep-a5.json` | `c8c04eaec5bcf078580d712dca995a462cb87eef1bc904c4e0ff2dcdc0822b7c` |
| `outputs/v5_panel_20261106T025157Z/b2/verification-cpu/sweep-a5-gpu-host-a2/composite-verification.json` | `7e6310d2fcc8f3861591faf4b5bd88ef0899c7ef3b39fd4b658a0077e10b54a7` |
| `outputs/v5_panel_20261106T025157Z/b2/verification-cpu/sweep-a5-a1/local-diagnostic.json` | `81094a79cdd8fd8eb835c8200aa1b3afcac145e3177cebea0760396f8bdf0923` |
| `outputs/v5_panel_20261106T025157Z/b2/verification-cpu/sweep-a5-a1/download/outputs/v5_panel_20261106T025157Z/b2/verification-cpu/sweep-a5-a1/result/verification.json` | `28c1d9e908899cac8b2d73ff1ec61b9d4bdc19dc69cd7cbb6a9405dbd0f3ebac` |
| `outputs/v5_panel_20261106T025157Z/b2/verification-cpu/sweep-a5-gpu-host-a2/download/outputs/v5_panel_20261106T025157Z/b2/verification-cpu/sweep-a5-gpu-host-a2/result/verification.json` | `82d0150a626b49e4d71c9c3497da1d248d9409b03aad7785d9ac5d61549c071a` |
| `outputs/v5_panel_20261106T025157Z/b2/verification-cpu/sweep-a5-gpu-host-a2/stage-comparison.json` | `bf78f346285760f950ee0b2ef83d0a85575fdb25dc0dc8273abb5010b50cdf18` |
| `outputs/v5_panel_20261106T025157Z/b2/remaining-budget-after-sweep-a5.json` | `7b2c08b9d875d12d52f5c8cae1a1dcd40b7f8a5327e2381afdbc531654b68d84` |
| `outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel/summary.json` | `11c374c9976f9a24428980871cedd0f08cfde46453a8ad0e07ee936e195d60d7` |
| `outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel/capability.json` | `b65b3cb0d67a53cdd161b8f0bb12a2016f12e2784b434238e7a27f32a6ac6a45` |
| `outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel/session.json` | `9bcce57400cb947a40d57e310b5aec61ab715dae3fb35ed5681588aa231f1571` |
| `outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel/per-source-metrics.jsonl` | `2b62ff9b4c45160dc8e77297311b12d307e8000f0eeb74ab617348dfb7b5c2d8` |

Final lock lịch sử được khóa bằng SHA256 `6daaf44d54f8b66a8c3387ce18cfdc2530362d4bf237b9b5eded1d7889ecb774`.

Ngân sách đã ghi nhận trong ledger hiện hành là 21.6469027 T4-giờ. Ledger gồm B0, B1, preflight, các shard và diagnostic đã thu đủ session receipt và quota API.
