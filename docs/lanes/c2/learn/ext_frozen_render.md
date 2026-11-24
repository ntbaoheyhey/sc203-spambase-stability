# Suy luận H-C1 trên đầu vào EXT của C3

H-C1 dùng latent dự đoán từ đúng X và đúng prompt của hàng. HTDemucs tách giọng từ toàn bộ X trước khi chia chunk. Trọng số và điểm vận hành đã khóa trên DEV_FIT. Bài báo cần hiệu H-C1 so với blend trên nhạc ngoài ở cùng PQ. Điểm của C3 trên EXT mới trả lời câu hỏi đó. [SonicMaster](https://arxiv.org/abs/2508.03448) · [Mã suy luận Demucs](https://github.com/facebookresearch/demucs/blob/main/demucs/apply.py) · [Quyết định chung](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b869ec0ad0330e5d3a6e713b0846dfc15d08cb41/docs/v35/C1_163_EXT.md)

**Trước khi thử trên DEV_FIT.** Dùng bốn hàng đã có đủ X, prompt, latent PR5 và S_FLOAT, mỗi hàng mang một lỗi FOCUS. Kiểm hai nhánh trên cùng hình học và gain. Với `w=0`, so PCM với bản FLOAT trước lượng tử hóa trên 1.320.960 mẫu đầu, ghi cả sai số cực đại lẫn RMS. Với `w=0,50`, đối chiếu bản H-C1 đã render bằng chính checkpoint này. Thử chạy tiếp từ một hàng hoàn tất và kiểm xem số lần gọi decoder cùng hash waveform có đúng không. Một hàng có pin lệch phải được nhận diện trước khi dùng lại. [Hợp đồng latent](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/a99d3003627b1c4c4ebfed32b5bed1f661c405bc/docs/lanes/c3/LATENT_CONTRACT_v33.md) · [Chunk và crossfade PR5](../../../../src/lanes/c2/iad/vendor/fullsong_chunking.py) · [Độ lệch FLOAT trên DEV_FIT32](../../../../outputs/lanes/c2/jobs/c2-v34-w0-reference32-r1/collected/w0-reference/result.json)

**Chạy lại.** Từ gốc worktree C2, dùng Python của môi trường điều khiển Kaggle. Lệnh đầu dựng gói fixture với bốn lỗi. Cùng entry point nhận manifest đã phát hành của C3, phiên bản và đường dẫn tính từ gốc kernel. Với một shard chạy tiếp, thêm `--resume-job JOB_C2_TRƯỚC`. Mỗi lần save dùng một ref private mới qua lớp đối soát của C2.

```sh
python scripts/lanes/c2/package_ext_hc1.py --fixture --account doanemily --job-id c2-v35-ext-hc1-dev4-r1 --timeout 2400
python scripts/lanes/c2/job_c2.py submit outputs/lanes/c2/jobs/c2-v35-ext-hc1-dev4-r1

python scripts/lanes/c2/package_ext_hc1.py --shard-manifest "$manifest" --input-ref "$ref_c3" --input-version "$version" --input-path "$path_c3" --design-commit b869ec0ad0330e5d3a6e713b0846dfc15d08cb41 --account doanemily --job-id "$job_c2"
python scripts/lanes/c2/job_c2.py submit "outputs/lanes/c2/jobs/$job_c2"
```

C3 nhận `hc1/manifest.json` theo khóa `row_id,arm`, gồm ref, phiên bản và đường dẫn waveform FLOAT cho từng hàng READY. `hc1/result.json` ghi độ phủ, lỗi theo hàng, thời gian chạy và số GPU thực cấp. Mỗi clip giữ đủ 1.323.000 khung stereo 44,1 kHz. C3 chấm 1.320.960 khung đầu ở gain gốc. [Schema C1-163](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b869ec0ad0330e5d3a6e713b0846dfc15d08cb41/docs/v35/C1_163_SHARD.schema.json)

**Sau khi thử trên DEV_FIT.** Lượt private `doanemily/sc203-c2-v35-ext-hc1-dev4-r1` v1 hoàn tất 4/4 hàng của ba bài với bốn lỗi FOCUS. Trên prefix, sai số tuyệt đối lớn nhất của nhánh tắt so với S_FLOAT là 2,4438 × 10⁻⁶. Ở w=0,50, sai số lớn nhất so với bản H-C1 cũ là 4,0531 × 10⁻⁶. Cả tám phép so đều có 0 mẫu vượt 1/32.768. Hàng xband đã tính ở lượt đầu được dùng lại nguyên tệp sau khi mở thư mục đầu ra mới. Worker chạy 203,13 giây trên hai Tesla T4, tương ứng 0,11285 GPU-giờ. Giữ runner này cho các hàng READY của C1-163. Hiệu transfer cần các bản render EXT và điểm ghép với blend do C3 tính. [Kết quả từng hàng](../../../../outputs/lanes/c2/jobs/c2-v35-ext-hc1-dev4-r1/collected/hc1/result.json) · [Manifest waveform private](../../../../outputs/lanes/c2/jobs/c2-v35-ext-hc1-dev4-r1/collected/hc1/manifest.json)

## Bàn giao đủ 40 bài MedleyDB

C2-237 khép bộ 160 bản phối H-C1 của 40 bài. Mỗi bài có đủ bốn hiệu ứng dark, xband, comp và volume. Cả tám manifest dùng checkpoint 5868c197dcaa, HTDemucs trên X và w=0,50. C3 đã nhận các locator WAV và nguồn X/latent riêng từng hàng. Bảng dưới giữ ref sinh waveform gốc.

| Shard | Đầu ra private | Hàng READY | Giây worker |
|---|---|---:|---:|
| [s001](../../../../outputs/lanes/c2/jobs/c2-v35-ext-hc1-s001-r1/collected/hc1/manifest.json) | `doanemily/sc203-c2-v35-ext-hc1-s001-r1` v1 | 20 | 324,197 |
| [s002](../../../../outputs/lanes/c2/jobs/c2-v35-ext-hc1-s002-r1/collected/hc1/manifest.json) | `doanemily/sc203-c2-v35-ext-hc1-s002-r1` v1 | 20 | 353,622 |
| [s003](../../../../outputs/lanes/c2/jobs/c2-v35-ext-hc1-s003-r1/collected/hc1/manifest.json) | `doanemily/sc203-c2-v35-ext-hc1-s003-r1` v1 | 20 | 333,480 |
| [s004](../../../../outputs/lanes/c2/jobs/c2-v35-ext-hc1-s004-r1/collected/hc1/manifest.json) | `doanemily/sc203-c2-v35-ext-hc1-s004-r1` v1 | 20 | 327,101 |
| [s005](../../../../outputs/lanes/c2/jobs/c2-v35-ext-hc1-s005-r1/collected/hc1/manifest.json) | `doanemily/sc203-c2-v35-ext-hc1-s005-r1` v1 | 20 | 339,601 |
| [s006](../../../../outputs/lanes/c2/jobs/c2-v35-ext-hc1-s006-r1/collected/hc1/manifest.json) | `doanemily/sc203-c2-v35-ext-hc1-s006-r1` v1 | 20 | 322,540 |
| [s007](../../../../outputs/lanes/c2/jobs/c2-v35-ext-hc1-s007-r2/collected/hc1/manifest.json) | `doanemily/sc203-c2-v35-ext-hc1-s007-r2` v1 | 20 | 329,200 |
| [s008](../../../../outputs/lanes/c2/jobs/c2-v35-ext-hc1-s008-r1/collected/hc1/manifest.json) | `doanemily/sc203-c2-v35-ext-hc1-s008-r1` v1 | 20 | 311,045 |

Tổng thời gian tám worker sinh bản phối là 2.640,786649 giây trên hai Tesla T4, tương ứng 1,467104 GPU-giờ. Cả 160 khóa có một bản xuất gốc, 0 hàng lỗi trong tám manifest hoàn tất. Lượt s007-r1 trước đó trên sirvesta128 dừng ở bước kiểm thiết bị, 0 CUDA và 0 waveform. S007 dùng 20 đầu ra của r2 trên doanemily. Phép so với blend ở cùng PQ và độ phủ stem giọng hữu hiệu do C3 tính theo C1-163.
