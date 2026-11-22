# Bộ tách ở đầu vào H-C1 trên 24 bài SonicMaster

**Trước khi thử.** Câu hỏi là khi chỉ thay bộ tách giọng từ X, chất lượng bản phối sau H-C1 và thời gian nạp, suy luận thay đổi bao nhiêu. C1 dành riêng 24 nguồn vocal với 168 biến thể. C3 chấm PQ, ViSQOL và Mel-SSIM theo hàng ghép. Thứ tự lọc và các dung sai đã khóa trước khi có điểm. [Thiết kế VAL](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e86c43c5171c26214ea84aa6e76497b2f732548b/docs/v35/SONIC_VAL_DESIGN.md)

Dùng các trọng số HTDemucs, SCNet-small và Mel-Band RoFormer KJ đã kiểm trên Kaggle. HTDemucs dùng đúng nhánh của checkpoint chính. Mỗi phương án tách từ toàn X stereo trước khi renderer chia chunk PR5. Cấp cùng X, latent, vector nhãn, decoder và w=0,50 cho cả ba. Kiểm plumbing trên bốn biến thể DEV_FIT, so bản dùng HTDemucs với bản H-C1 đã phát hành và kiểm việc loại source ngoài mẫu chọn. Ghi thời gian và đầu ra từng hàng để C3 tính chất lượng bản phối. [HTDemucs](https://arxiv.org/abs/2211.08553) · [SCNet](https://arxiv.org/abs/2401.13276) · [Mel-Band RoFormer](https://arxiv.org/abs/2310.01809) · [Bản cài đặt và pin C4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e86c43c5171c26214ea84aa6e76497b2f732548b/src/lanes/c4/eval/separator_sources.json)

C3 khóa thứ tự nhãn và prompt của đủ 168 hàng trong `selector24.json` tại 1fc77928ae. Mỗi arm chạy trong tiến trình mới, cùng thứ tự, FP32, batch 1, CUDA:0 trên cấu hình cấp hai T4. Tính cả lần gọi đầu tiên, đồng bộ CUDA trước và sau từng vùng. Đo riêng nạp decoder/bộ tách, đọc X/latent, tách, decode và xuất/đọc lại FLOAT. Mẫu số là 30 giây mỗi hàng thành công duy nhất. Lưu thời gian trực tiếp hậu PR5. C3 cấp chặng PR5 đo trên đúng hàng để dựng tổng nối tiếp nếu hai biên đo tương thích. [Roster của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/1fc77928aeee11f7ab9227d76db22e6bcad6de48/outputs/lanes/c3/sonic_val_v35/selector24.json) · [Quy ước C4-v35-015](../../../../../lane-c4-baselines/docs/lanes/c4/SELECTOR_TIMING_v35.md)

Từ thư mục gốc worktree C2 với Python điều khiển Kaggle:

```sh
python scripts/lanes/c2/package_selector.py --fixture --account doanemily --job-id c2-v35-selector-dev4-r1 --timeout 2400
python scripts/lanes/c2/job_c2.py submit outputs/lanes/c2/jobs/c2-v35-selector-dev4-r1
python scripts/lanes/c2/package_selector.py --manifest "$manifest" --input-ref "$ref_c3" --input-version "$version" --input-path "$path_c3" --account doanemily --job-id "$job_c2"
```

Các kết quả là `selector/manifest.json` theo khóa (row_id, arm), `selector/timing.csv` theo lần đo và `selector/result.json` cho thời gian theo arm và bài, độ phủ ghép, lỗi và GPU-giờ worker. Khi chạy tiếp, `--resume-job` giữ locator và thời gian gốc của waveform đủ pin.

C1-170 đã phát hành Stage 1 cho đúng roster nêu trên. Đầu vào thật dùng `selector_pr5/manifest.json` của C3 với locator X và z_hat theo row_id. Chỉ dựng tổng nối tiếp khi các khóa thành công, số lần chạy, GPU, image, phiên bản Torch/CUDA và biên thời gian của hai chặng khớp. Manifest H-C1 giữ tham chiếu gốc nếu dùng lại một waveform. [Pipeline đã khóa](../../../../../research-v5-panel/docs/v35/sonic_val/pipeline.json)

Native manifest `cementtttt/sc203-c3-v34-val-selector-stage24-r1` v1 đủ 168/168 FLAC X tại cf3bdaa3af. Runner ghép checksum của X trong release PR5 với đúng bản gốc. Thời gian stage vận chuyển đầu vào được ghi riêng. C1-171 mở metadata cho 307 bài giữ riêng tại 3696f8f3b9. Chế độ `--evaluation-manifest` dùng duy nhất H-C1 gốc với HTDemucs trên 1.580 hàng FOCUS/vocal của 279 bài để ghép với blend. Có thể chia theo bài bằng `--source`. Kết quả nằm trong `hc1_val/manifest.json`. Mẫu chọn dùng `--manifest` và ba arm trong `selector/manifest.json`. [Hai roster và quyền theo pha](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/3696f8f3b91fa6f845835fa2fc24acfa289d9786/docs/v35/sonic_val/pipeline.json)

**Kiểm định dạng C4.** Builder e313e2ee87 đã đọc đúng ba arm trong một phép thử metadata tổng hợp ở thư mục tạm, nhận đúng một khóa ghép và tạo 72 hàng bài × arm. Phép thử này xác nhận C4 đọc được manifest, timing CSV và các trường thiết bị. Phép đo thật sẽ đến từ các lượt Kaggle có đầu ra.

C1-180 nhận đủ 168/168 đầu vào chất lượng từ `vanthinhh/sc203-c3-v34-val-selector-pr5-24-r1` v1, đường dẫn `selector_pr5/manifest.json`, SHA-256 `9bfd7570b122376d89734e2a3ffddc77b3cb2e7c3a0bf1681cca46dac0845b74`. PR5 đo 2.227,106 giây trên một T4 cho 5.040 giây âm thanh. Gói `doanemily/sc203-c2-v35-selector-val24-r1` gồm 504 khóa. Khi hai chặng cùng dùng một T4, thời gian nối tiếp chỉ dùng để mô tả. [Gói chất lượng](../../../../outputs/lanes/c2/jobs/c2-v35-selector-val24-r1/manifest.json)

C1-181 dành `doanemily/sc203-c2-v35-selector-val24-timing-r1` cho phép đo. Khi C3 phát hành PR5 thời gian, truyền locator thật và SHA-256 qua `--timing-manifest-sha256`. Worker đo danh sách GPU của driver và CUDA trước khi giới hạn tiến trình con ở cuda:0, rồi so phiên bản Torch/CUDA với PR5. Sai phần cứng hay runtime thì worker ghi 0 hàng đã thử và lưu chi phí kiểm đầu phiên. C4 dùng bảng thời gian của mọi lượt. C3 chấm các bản phối mang `selector_purpose=quality`. [Quyết định C1-181](../../../../../research-v5-panel/docs/v35/sonic_val/README.md)
