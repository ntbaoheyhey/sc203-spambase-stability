# SonicMaster — reproduction trên 7.000 mẫu test

Thư mục này bổ sung kết quả SonicMaster vào repo SC203 Spambase theo yêu cầu của nhóm; các file Spambase hiện có được giữ nguyên.

## Kết quả

- [Báo cáo tiếng Việt](report/BAO_CAO_REPRODUCE_7000.md) · [PDF](report/BAO_CAO_REPRODUCE_7000.pdf)
- **7.000 mẫu / 1.000 nguồn**: 1.400 mẫu đã chấm trước đó, 14 mẫu benchmark và 5.586 mẫu production mới. Không tái huấn luyện model.
- [Bảng KL/Mel-SSIM từng mẫu](metrics/kl_ssim/per_sample_7000.csv), [bảng 19 thuộc tính từng mẫu](metrics/attributes/per_sample_7000.csv), [PQ từng mẫu](metrics/fad_pq/per_sample_pq_7000.csv), [FAD-CLAP](metrics/fad_pq/fad_clap_7000.json).
- [Danh sách ID và thuộc tính](config/sample_manifest_7000.csv) · [SHA-256 của 28.000 WAV](config/audio_sha256_7000.csv) · [cấu hình model](config/run_lock.json).
- [Dữ liệu CLAP/PQ gốc](raw_fad_pq/) cho phép kiểm lại phép gộp FAD toàn tập. [Mã tính và gộp metric](code/) là bản lưu từ quá trình chạy, có đường dẫn môi trường Kaggle/Windows cụ thể; cần chỉnh đường dẫn để chạy ở máy khác.

## Quy ước và phạm vi

- WAV: stereo PCM16, 44,1 kHz, đoạn khoảng 30 giây. Các file WAV không được đẩy lên Git vì dung lượng lớn; `audio_sha256_7000.csv` lưu hash để đối chiếu với output Kaggle hoặc bản local.
- `clean` là tham chiếu; `input` là bản bị suy giảm; `vae` là input qua VAE; `sonicmaster` là output model.
- FAD-CLAP được tính từ toàn bộ embedding theo nhóm `single`, `double_triple`, `all`, không trung bình kết quả từng shard. `raw_fad_pq/` gồm embedding clean một lần mỗi nguồn và điểm PQ clean một lần mỗi nguồn.
- Mọi bảng metric đã qua kiểm tra đủ 7.000 ID và 1.000 nguồn × 7 biến thể. Các file `completion.json` và `verified.json` ghi trạng thái và hash.
- Reproduction này gồm các hàng Input/VAE/SonicMaster của phần snippet Tables 1–3. Các baseline khác, training, full-song và listening study chưa được tái lập.

## Một số số chính

| Metric All | Paper SonicMaster | Reproduction 7.000 |
|---|---:|---:|
| FAD-CLAP ↓ | 0,073 | 0,072564 |
| KL ×1.000 ↓ | 0,888 | 0,892783 |
| Mel-SSIM ↑ | 0,609 | 0,609067 |
| PQ ↑ | 7,705 | 7,705057 |

Clipping vẫn lệch rõ (0,152606 so với paper 1,506). Báo cáo phân tích giới hạn này và các ứng viên metric cần nghe lại; không coi đó là failure case đã xác nhận.
