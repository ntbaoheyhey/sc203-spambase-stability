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
- Main effects fANOVA/PED + 200 bootstrap + OOF diagnostics. Pairwise ConfigSpace/fANOVA của proposal chưa được triển khai; không coi task đó hoàn thành. Confirmation dùng hai ablation định trước (identity/prompt), không phải OAT được chọn hậu nghiệm theo importance.
- `no_preservation` chỉ bỏ identity/no-op loss. Giữ MRSTFT/attribute loss trong cả hai arm. Clean/no-op prompt là quy ước mới “Keep the audio unchanged.”, không phải ground-truth prompt chính thức.
- Cơ chế ledger mới trong `events/`, cache/audio receipt, training lock, evaluation lock, campaign plan, final lock và TEST_CONSUMPTION. Không sửa registry v4 cũ.
- Envelope GPU92h trong proposal cũ là giả định và không còn là dự báo được xác nhận. Chỉ quyết định chạy dài sau khi đọc calibration/quota thực.

## Dữ liệu và khóa test

Downloader dùng HF cached-assets theo revision; kiểm tra global row index, id, source, official split và prompt với manifest. Kiểm tra PCM của **một cặp train** cho thấy khớp hoàn toàn bản Parquet. Không coi đây là chứng minh equality của mọi hàng. Production chỉ tải các row được chọn; diagnostic Parquet có tải block nén chứa các row khác nhưng chỉ giải mã đúng train row đã chọn, không chấm test.

Chưa tải audio official test có chọn lọc, chưa chạy SonicMaster, head thực, HPO thực hoặc final test. Mẫu audio train đã tải chỉ dùng kiểm tra transport. Toàn bộ scores từ software tests là synthetic.

Final lock ràng buộc code digest, manifest, checkpoint hashes, validation summary, model/VAE/text revision, solver/steps/guidance/seed/precision/no-op và metric config. Receipt tiêu thụ test được fsync trước khi tải audio test. Resume chỉ cùng lock. Script không thay thế việc nhóm giữ đúng quy trình: xóa run/receipt rồi mở test mới vẫn là dùng lại test, không được coi là độc lập.

Tài liệu cũ được giữ làm lịch sử; amendment này, `README.md` và `configs/kaggle/*` là nguồn thực thi hiện hành. Không biến lịch sử test/score cũ thành kết quả mới.
