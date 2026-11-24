# Amendment · official-data Kaggle campaign

## Căn cứ và trạng thái

Ngày 03/11/2026, người dùng xác nhận TA đã đồng ý đề tài, yêu cầu chạy trên data của dự án và đề nghị chuẩn bị cho Kaggle; sau đó xác nhận GPU T4 ×2. Đây là căn cứ thay thế trạng thái “chờ duyệt đề tài” và các giới hạn của phase research-only trước đó. Không cần xin lại duyệt đề tài để chuẩn bị code, manifest hoặc notebook. Chấp nhận điều khoản VAE vẫn phải do tài khoản của nhóm thực hiện.

Không train/adapt trên MUSDB. Kế hoạch hiện hành dùng `amaai-lab/SonicMasterDataset` revision `04cc0dd51ff748b41373308d9ee152796c840233`. Audit toàn bộ 1.894 sidecar: 175.000 row/25.000 source, train 23.500/val 500/test 1.000 source, zero overlap. HF outer split tên `train` không phải split thí nghiệm: phải đọc `meta.split`.

## Thay đổi so với proposal v4

- Thay MUSDB86/14/50 và corruption tự sinh bằng official paired data, đúng official train/val/test. Hai manifest metadata-only 64/16/32 và 128/128/128. Full 505,6 GB không tải.
- Restrict EQ/Dynamics, single degradation, một variant/source, 30 giây, không hidden clipping. Kết luận chỉ áp dụng tập con này; không gắn số toàn benchmark paper làm expected score.
- Head cụ thể width32/depth2, 79.110 tham số; batch2 thay batch8 để phù hợp T4. Backbone pin code/model/metric và freeze. Precision transformer FP16 autocast, text+VAE FP32 là thiết kế triển khai chưa được GPU kiểm chứng.
- Giữ 32 trial/3 seed, per-source inference và các threshold +0,03/+0,02 SSIM, ≥95% restoration benefit. Epsilon denominator 1e-8 được khóa trước score. Khi baseline benefit không dương, không suy diễn tỷ lệ.
- Khóa support waveform ở 1.320.960 samples = 645×2048 do cấu trúc VAE làm tròn xuống; bỏ cùng 2.040 samples cuối của input/target, không thêm zero hoặc copy-input để bù tail. SSIM recipe giữ nguyên nhưng policy waveform support là amendment trước khi có score; không tuyên bố tái lập bit-exact paper. Geometry đã kiểm bằng layer shape trên meta device, chưa chạy pretrained VAE.
- Main effects fANOVA/PED + 200 bootstrap + OOF diagnostics. Bản 03/11 chưa có pairwise; bản bổ sung 04/11 bên dưới dùng estimator xấp xỉ được khai báo riêng, không gọi là exact ConfigSpace/fANOVA. Confirmation dùng hai ablation định trước (identity/prompt), không phải OAT được chọn hậu nghiệm theo importance.
- `no_preservation` chỉ bỏ identity/no-op loss. Giữ MRSTFT/attribute loss trong cả hai arm. Clean/no-op prompt là quy ước mới “Keep the audio unchanged.”, không phải ground-truth prompt chính thức.
- Cơ chế ledger mới trong `events/`, cache/audio receipt, training lock, evaluation lock, campaign plan, final lock và TEST_CONSUMPTION. Không sửa registry v4 cũ.
- Envelope GPU92h trong proposal cũ là giả định và không còn là dự báo được xác nhận. Chỉ quyết định chạy dài sau khi đọc calibration/quota thực.

## Dữ liệu và khóa test

Downloader dùng HF cached-assets theo revision; kiểm tra global row index, id, source, official split và prompt với manifest. Kiểm tra PCM của **một cặp train** cho thấy khớp hoàn toàn bản Parquet. Không coi đây là chứng minh equality của mọi hàng. Production chỉ tải các row được chọn; diagnostic Parquet có tải block nén chứa các row khác nhưng chỉ giải mã đúng train row đã chọn, không chấm test.

Chưa tải audio official test có chọn lọc, chưa chạy SonicMaster, head thực, HPO thực hoặc final test. Mẫu audio train đã tải chỉ dùng kiểm tra transport. Toàn bộ scores từ software tests là synthetic.

Final lock ràng buộc code digest, manifest, checkpoint hashes, validation summary, model/VAE/text revision, solver/steps/guidance/seed/precision/no-op và metric config. Receipt tiêu thụ test được fsync trước khi tải audio test. Resume chỉ cùng lock. Script không thay thế việc nhóm giữ đúng quy trình: xóa run/receipt rồi mở test mới vẫn là dùng lại test, không được coi là độc lập.

Tài liệu cũ được giữ làm lịch sử; amendment này, `README.md` và `configs/kaggle/*` là nguồn thực thi hiện hành. Không biến lịch sử test/score cũ thành kết quả mới.

## Bổ sung 04/11/2026 · trước bất kỳ score GPU nào

Người dùng yêu cầu làm tiếp toàn bộ phần chuẩn bị, để việc Kaggle/tài khoản làm sau. Chưa xem score SonicMaster thực hoặc audio test; chỉ kiểm metadata và synthetic fixtures. Không thay manifest, train/validation/test counts, seed, search space, số trial hoặc threshold để có kết quả thuận lợi.

- Sửa resume campaign khi job receipt còn `running` và chưa có `seconds`; thêm heartbeat ở checkpoint và từng bài evaluation, cộng chi phí mọi job cũ trước retry. Sau SIGKILL, thời gian ledger là lower bound từ heartbeat cuối, không được báo đã đo chính xác toàn quota. Không bảo đảm giữ temp khi Kaggle xóa phiên.
- Giữ nguyên scalar blend đã chọn trên validation trong summary test dù test không đạt constraint. Test lock chỉ nhận đúng 2 starter checkpoint hoặc đầy đủ 9 campaign checkpoint; không cho campaign thiếu seed/control trông như hoàn tất.
- Triển khai tie rule đã có trong preregistration: cách best SSIM ≤0,005 ưu tiên ít parameters, rồi head-only RTF, rồi trial ID. RTF gồm copy thiết bị, không gồm backbone/metrics; contention hai GPU là giới hạn của phép đo. Đây chưa phải benchmark tốc độ độc lập.
- Bổ sung rank-biserial, no-op harm, slices EQ/Dynamics, SD/range giữa seed và quyết định H1–H3. Metric schema tăng version 2; mọi score/lock mới dùng code digest mới. H3 được operationalize bằng delta SSIM dương, CI dương, p Holm<0,05 và giữ restoration constraint.
- Main effects fit riêng từng group, OOF R²/MAE và 200 bootstrap; giữ NA khi biến không được estimator trả về, không thay bằng zero. Group correlation/top-3 overlap là mô tả, chưa có CI riêng cho rank stability.
- Thay phần **exact pairwise fANOVA chưa triển khai** bằng **double-centered partial-dependence variance** trên RF surrogate, 45 cặp. Uniform categorical + 6 log mid-quantiles, 64 background/1.024 variance samples, design seed5203; bootstrap 200 trial resamples seed4203, 64 trees/depth16. Báo variance, fraction, CI/top-3 frequency. Đây là xấp xỉ exploratory, không tương đương exact tree fANOVA, không causal; bootstrap không gồm integration error. Không thêm dependency native fanova vào môi trường Kaggle. Estimator được kiểm với hàm cộng (zero pair interaction) và hàm tích có tương tác biết trước.
- Giữ confirmation là hai semantic ablations ×3 seed như amendment 03/11; **không** đổi thành top-2 OAT theo importance. Không tự nhận đã hoàn thành OAT thích nghi hoặc exact ConfigSpace/fANOVA của proposal cũ.
- Audit metadata mới chỉ mô tả coverage, không đổi sample: starter thiếu 5 attribute ở validation; research có đủ 12. Khuyến nghị research cho nghiên cứu chính nếu calibration/quota cho phép. Starter test là tập con của research test; không mở starter test rồi gọi research test là unseen.
- Bản thảo phương pháp và báo cáo tự sinh chưa phải paper hoàn tất. Chưa có subjective listening, FAD/PQ, spectral failure explanation hoặc quality improvement thật.

## Vận hành API 04/11/2026 · trước score mô hình đầu tiên

Người dùng đã yêu cầu tự động chạy và cung cấp quyền Kaggle/HF. T4 ×2 đã được cấp thành công. Image GPU thực dùng Python 3.13.16 nên thêm môi trường Python 3.11.14, torch/torchaudio 2.8.0, torchvision 0.23.0/cu126 trong venv riêng. Đây là điều chỉnh runtime trước calibration, chưa thay metric/precision/solver/steps/model/data/search space. Thêm input riêng tư chứa model đã tải hợp lệ và kiểm hash, thay thao tác HF Secret trên web; không đưa token vào notebook hoặc input. Run mới dùng code digest mới, profile research và luồng calibration → baseline → validation → search → confirm → final. Giới hạn thời gian mỗi phiên chỉ dừng/export/resume, không nới ngân sách campaign hay thay tiêu chí mở test. Chi tiết `API_RUN.md`.
