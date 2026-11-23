# Đo thời gian chọn bộ tách đầu vào trên SonicMaster VAL

C2 đo ba lần phục hồi cùng các hàng đã đăng ký, mỗi lần dùng một bộ tách ở đầu vào H-C1. C3 chấm bản phối cuối. C1 dùng thứ tự PQ, ViSQOL, Mel-SSIM rồi mới xét tốc độ trong nhóm đạt dung sai. Mỗi bộ tách có tối đa 24 bài × 7 biến thể = 168 hàng và 5.040 giây âm thanh đầu vào. [Thiết kế C1-165](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e86c43c5171c26214ea84aa6e76497b2f732548b/docs/v35/SONIC_VAL_DESIGN.md)

C4-FOUR-LANE-TIMING-20261123 đã giao C1 bảng đủ điều kiện sau lần tiếp quản ngày 23/11. C4 đối chiếu 504 khóa bộ tách × biến thể, locator X/latent, 5.040 giây âm thanh của từng arm, thời gian nạp và từng đồng hồ theo bài từ tệp gốc của C2 và PR5 của C3. Ba tệp xuất lại khớp SHA đã phát hành. C2 tiếp tục sở hữu lượt đo, còn C4 kiểm thời gian toàn chuỗi khi nhận bản PR5 đủ điều kiện và các lượt phục hồi đọc chính manifest đó. [Bảng dùng cho C1](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv)

## Điều kiện cho ba lượt

- Dùng cùng ảnh Kaggle, loại và số GPU được cấp. Trên cấu hình hai T4 của H-C1, chạy nối tiếp trên `cuda:0`, một biến thể mỗi lần, cùng thứ tự và cách chia shard. Ghi tên GPU thực, số cấp/sử dụng, cấu hình batch/chunk nội bộ của mỗi implementation, phiên bản Torch/CUDA, dtype, TF32 và AMP. Dùng chung FP32, TF32 theo H-C1, gain gốc và checkpoint H-C1 với w=0,50. Ghi riêng mọi ngoại lệ.
- Bắt đầu mỗi lượt với tiến trình/mô hình mới và cùng chính sách cache. Nạp tường minh các model rồi đồng bộ GPU. Không dành lượt warm-up riêng. Chi phí lần gọi đầu, bao gồm khởi tạo trễ nếu có, đi vào hàng đầu. Dùng cùng X stereo 44.100 Hz × 1.323.000 khung, prompt, nhãn và cách tạo latent PR5. Chấm trên [0, 1.320.960). Đếm **30 giây** cho mỗi biến thể thành công, một lần cho mỗi arm, kể cả khi chia thành hai chunk. Ghi locator nguồn và bản xuất.
- Dùng đồng hồ đơn điệu `time.perf_counter_ns()` của worker, đồng bộ mọi thiết bị thực dùng trước và sau mỗi vùng CUDA. Giữ nguyên thứ tự đọc X, tách stem, phục hồi, xuất FLOAT và kiểm tra có thể đọc lại. Ghi riêng thời gian nạp model, đọc/ghi, tách đầu vào, decode H-C1, suy luận mỗi biến thể và tổng thời gian worker. Cộng bảy biến thể trong bài để được thời gian theo bài. Giữ thời gian và lý do của lần lỗi, chỉ một bản thành công cho mỗi khóa. Ghi ref/version của mọi lượt, kể cả lượt thử lại.
- **Đo trực tiếp toàn pipeline** từ ngay trước nạp mô hình tới khi hoàn tất ghi/kiểm bản phối cuối, gồm PR5, bộ tách, H-C1 và I/O. Mẫu số là tổng khung X thực của các khóa hoàn tất duy nhất chia cho 44.100. Tử số là tổng giây worker của các lượt cùng biên đo, gồm tải mô hình, chi phí lỗi và thử lại. Phiên Kaggle xếp hàng, cài package chung và chấm điểm có biên riêng. Cột GPU-giờ dùng thời gian được cấp thực × số GPU được cấp / 3.600 khi biết hai đại lượng.
- **Khi C3 đã tạo sẵn latent**, đo trực tiếp đoạn C2 từ nạp model và đọc X/latent tới bản xuất. Ghi đó là thời gian worker hậu PR5. Để dựng thêm tổng nối tiếp có PR5, C3 cung cấp giây của chặng tạo latent trên **cùng các hàng**, cấu hình, biên I/O và chi phí nạp đã nêu rõ. Chỉ cộng các chặng rời nhau, ghi chi phí trung gian đọc/ghi latent nếu pipeline dùng cache. Giữ hai cột riêng cho tổng trực tiếp và tổng dựng từ hai chặng. Thiếu chặng PR5 thì để trống tổng có PR5, ghi lý do. Các thời gian có thể so giữa arm khi dùng cùng cách tính, cấu hình, shard và tập khóa hoàn tất.
- Bảng cho từng arm ghi số bài hoàn tất đủ bảy biến thể, số hàng thành công duy nhất, giây âm thanh thực, số lỗi/tái dùng/thiếu, giây nạp, thời gian từng bài và giây worker trên giây âm thanh. Kèm danh sách hàng thiếu và nguyên nhân. C3 ghép PQ, ViSQOL và Mel-SSIM của chính đầu ra. Có thể mô tả tốc độ tách riêng trước khi đủ dữ liệu. Quyết định chọn theo toàn bộ 24 bài cùng biến thể và theo luật C1. [Đồng hồ Python](https://docs.python.org/3/library/time.html#time.perf_counter_ns) · [Đồng bộ CUDA trong PyTorch](https://github.com/pytorch/pytorch/blob/v2.5.1/docs/source/notes/cuda.rst#asynchronous-execution)

## Chi phí kiểm thiết bị theo C1-189 và C1-190

Lượt `cementtttt/sc203-c3-v34-val-selector-pr5-24-r2` v1 dừng trước khi nạp PR5. Driver thấy hai Tesla T4, còn tiến trình CUDA thấy một Tesla T4 trước khi chọn `cuda:0`. Worker ghi `ALLOCATION_MISMATCH` với lý do `TWO_T4_REQUIRED_BEFORE_PR5`, `started_pr5=false`, 0/168 hàng và 0 giây âm thanh thành công. Bước kiểm mất 2,14293675 giây, tương ứng 0,001190520417 GPU-giờ theo hai thiết bị vật lý. Thời gian render PR5 và tỷ lệ giây render/giây âm thanh của lượt này chưa xác định. [Quan sát phần cứng của C3 tại ref/version đã phát hành](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/6fced0ae5fd8d542d3211bc81c9527b78f002338/outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-pr5-24-r2/hardware_check.json)

C3-VAL24-TIMING-R3-HARDWARE-C4 xác nhận vanthinhh/sc203-c3-v34-val-selector-pr5-24-r3 v1 cũng dừng trước khi nạp PR5. Driver thấy hai Tesla T4, CUDA thấy một. Lượt r3 hoàn tất 0/168 hàng và 0 giây âm thanh. Kiểm thiết bị mất 2,401118443 giây, tương ứng 0,001333954691 GPU-giờ. Thời gian và tốc độ render của r3 chưa xác định. Trên cả r2 và r3, hai lần kiểm thiết bị dùng tổng cộng 4,544055193 giây và 0,002524475107 GPU-giờ. Bằng chứng r3 ở selector_pr5/hardware_check.json, SHA-256 72c53e5f1375ecbcc9a062ba4f3852aa7fe0ff59d5e6ec11ed8c2e7ec0ab864f. [Kết quả r3 v1 của C3](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-val-selector-pr5-24-r3/output)

C2-221 và C2-229. Lượt `doanemily/sc203-c2-v35-selector-pr5-timing-r1` v1 dừng trước khi nạp PR5. Driver thấy hai Tesla T4, CUDA thấy một. Kiểm thiết bị mất 2,210345251 giây, tương ứng 0,001227969584 GPU-giờ. Manifest PARTIAL đi kèm có 168 hàng PENDING và 0 giây audio. Trường gốc `pr5_worker_wall_s` chứa 4,304 µs. C2 gọi đúng hàm main với thiết bị giả và xác nhận nhánh dừng gọi render 0 lần, giữ nguyên manifest đặt sẵn. Trong hàm render, đồng hồ dừng trước lời gọi ghi JSON. Chưa xác minh được tiến trình tạo trị số 4,304 µs. Bảng giữ số gốc tại `pending_manifest.reported_pr5_worker_wall_s` với `clock_process_attribution=UNVERIFIED`. Thời gian ghi file, khởi tạo PR5, render và tốc độ của nhánh dừng đều chưa xác định. Tổng ba bước kiểm thiết bị là 6,754400444 giây và 0,003752444691 GPU-giờ. [Hai tệp gốc của lượt C2](https://github.com/ntbaoheyhey/sc203-spambase-stability/tree/a36b768c24d5aca8a4e32ed7acd62b4e3f2ff275/outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r1/collected/selector_pr5) · [Bước kiểm thiết bị của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/d29c7498845ebb2dd2f6bf0248e75b7d78c7b972/src/lanes/c3/sonic_selector_timing_v35.py)

`selector_pr5_attempts.json` có một mục cho mỗi cặp ref/version của PR5. Bản có kết quả chứa định danh manifest và các đồng hồ worker. Bản có bước kiểm thiết bị ghi riêng nguồn và chi phí trong `allocation_check`. Nếu cả hai tệp thuộc cùng phiên bản, chúng nằm trong cùng một mục. Các dòng theo bộ tách của `selector_timing.csv` trỏ tới cùng tệp qua `shared_pr5_cost_history` và `shared_pr5_cost_history_sha256`. SHA-256 của lần xuất gồm sáu phiên bản sau C2-246 là `0677a908f959209238513b49c6a3e1ce59514529ddf6e6101e68f3b8a0c6d849`. [Lịch sử chi phí PR5](../../../outputs/lanes/c4/sonic_val_v35/selector_pr5_attempts.json) · [Bảng thời gian từng bộ tách](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv)

C4 dùng `--pr5-manifest` cho các lượt thực sự tạo hoặc thử tạo PR5 của chuỗi đo, kể cả lượt PARTIAL trên cùng đầu vào và cùng cấu hình. Phần thời gian từ lúc bắt đầu nạp mô hình đến xuất cuối được cộng một lần cho mỗi lượt có đóng góp. Mẫu số đếm mỗi row_id hoàn tất một lần. Khi thiếu đồng hồ cần để xác định biên thời gian, tổng tương ứng để trống. Tệp kiểm phần cứng nằm cạnh manifest được đọc tự động. Với lượt dừng riêng, truyền `--pr5-hardware-check` cho từng tệp đã phát hành. Lượt r2 theo C1-189 được đọc mặc định từ pin C3, SHA-256 `0c13e0df9553125eedbd3d44e30155ca0236658de1e4490b8b6ea8a8b7d15f32`. Khi cập nhật lịch sử hiện có, truyền đủ bằng chứng cũ và mới. [Mã tổng hợp và xuất bảng](../../../scripts/lanes/c4/selector_timing_v35.py)

C2-239 giao `doanemily/sc203-c2-v35-selector-pr5-timing-r2` v1. Driver thấy hai Tesla T4, CUDA thấy một. Worker dừng trước nạp PR5, 0/168 hàng và 0 giây âm thanh. Kiểm thiết bị mất 2,221024818 giây, tương ứng 0,001233902677 GPU-giờ. Manifest PARTIAL có trường `pr5_worker_wall_s` bằng 4,988 µs. Nguồn tiến trình của trị số này chưa xác minh. Thời gian ghi tệp, khởi tạo, render và tốc độ của nhánh dừng chưa xác định. Bốn lần kiểm thiết bị dùng tổng 8,975425262 giây và 0,004986347368 GPU-giờ. Bằng chứng phần cứng có SHA-256 `ccdd65fbdb2a3ba56bdd14c50f912659dc4e5c119f62f88bfd1214ac520e0064`, manifest có SHA-256 `9575c7d6069c7f595ad99927ce1337640fb0e0a7f3de61987ea75ced70917863`. [Kết quả private của lượt C2 r2](https://www.kaggle.com/code/doanemily/sc203-c2-v35-selector-pr5-timing-r2/output)

Theo C1-203, `device_probe.cuda_devices` của lượt chất lượng C2-232 ghi hai T4 ở tiến trình cha. Biến `CUDA_VISIBLE_DEVICES` chưa được đặt lúc vào phiên đó. Ở lượt PR5 timing r2 trên doanemily, `cuda_devices` ghi một T4 từ tiến trình Torch con, còn driver ghi hai T4. Tệp r2 thiếu phép đo CUDA của tiến trình cha cùng phiên. [Preflight của lượt chất lượng](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/1a3c9c6dd9515f493e556562e79b5587f6a44ca0/outputs/lanes/c2/jobs/c2-v35-selector-val24-r1/collected/selector/preflight.json) · [Phép đọc CUDA trong tiến trình con](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/37e9911e9aa2392a123731770cd8b7c13aae9548/src/lanes/c3/sonic_selector_timing_v35.py)

C2-246 phát hành `hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r3` v1. Trong `selector_pr5/device_pair.json`, cha PID 9 và con PID 10 đều thấy hai T4 bằng driver và Torch, với Torch 2.11.0+cu130, CUDA 13.0 và `CUDA_VISIBLE_DEVICES` chưa đặt. Sau exec trên PID 9, phép kiểm riêng của PR5 thấy hai T4 ở driver và một qua tiến trình con Torch. Phép kiểm dừng trước khi nạp mô hình. Mã lượt `2549470ebbc74d578831b10b76624759` gắn phép quan sát với `hardware_check.json` đã phát hành. C3 đã đọc lại cả bốn tệp kỹ thuật. Nguyên nhân lần đọc một thiết bị trong tiến trình con của gate còn chưa xác định. [Quan sát cha/con](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/d99eb250aaebcefb28b1a700f8e0e9a96c9a70ff/outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r3/collected/selector_pr5/device_pair.json) · [Phép kiểm PR5 cùng mã lượt](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/d99eb250aaebcefb28b1a700f8e0e9a96c9a70ff/outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r3/collected/selector_pr5/hardware_check.json)

Phép chẩn đoán dùng 13,728376125 giây và 0,007626875625 GPU-giờ. Phép kiểm của PR5 dùng 2,121814128 giây và 0,001178785627 GPU-giờ. C4 ghi mỗi khoản một lần trong lịch sử chung. R3 hoàn tất 0/168 hàng, tương ứng 0 giây âm thanh đủ điều kiện. Manifest PARTIAL đi kèm có `bound=false`. Trị số 4,423 µs trong tệp ấy chưa quy được cho quá trình render. Tính chung cả năm lượt kiểm dừng, riêng chi phí kiểm thiết bị là 11,097239390 giây và 0,006165132994 GPU-giờ. [Đồng hồ và ràng buộc từng tệp](../../../outputs/lanes/c4/sonic_val_v35/selector_pr5_attempts.json)

Lệnh sau tái tạo bảng từ sáu lượt PR5 và 504 bản phục hồi do C2-233 phát hành. Khi bổ sung lượt đo riêng, tiếp tục truyền lượt chất lượng này để giữ nguồn của các bản phối C3 chấm.

~~~sh
r3_check=../lane-c3-verify/outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-pr5-24-r3/hardware_check.json
c2_check=../lane-c2-method-b/outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r1/collected/selector_pr5/hardware_check.json
c2_r2_check=../lane-c2-method-b/outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r2/collected/selector_pr5/hardware_check.json
c2_r3_check=../lane-c2-method-b/outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r3/collected/selector_pr5/hardware_check.json
quality_job=../lane-c2-method-b/outputs/lanes/c2/jobs/c2-v35-selector-val24-r1
quality_pr5=../lane-c3-verify/outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-pr5-24-r1/manifest.json
python3 scripts/lanes/c4/selector_timing_v35.py --quality-c2-job "$quality_job" --quality-pr5-manifest "$quality_pr5" --pr5-hardware-check "$r3_check" --pr5-hardware-check "$c2_check" --pr5-hardware-check "$c2_r2_check" --pr5-hardware-check "$c2_r3_check" --output outputs/lanes/c4/sonic_val_v35
~~~

C1-190 cho phép bộ chạy PR5 đã khóa của C3 chạy trên worker thuộc lease C2. Hai chặng có thể dùng chung một phiên bản kernel. Chặng đầu xuất `selector_pr5/manifest.json` và tính SHA trước khi chặng phục hồi bắt đầu. Chặng phục hồi ghi ref/version/path/SHA đó vào `selector/manifest.json`. C4 cộng thời gian PR5 từ khi nạp mô hình đến xuất latent với thời gian phục hồi từ khi nạp đến xuất bản phối. Hai đồng hồ có biên rời nhau. Mỗi bộ tách đủ 24 bài/168 hàng có mẫu số duy nhất 5.040 giây. C3 kiểm các khóa, X, prompt, nhãn, cấu hình và đoạn chấm. Chuỗi chất lượng giữ PR5 r1 v1 của vanthinhh và những bản phối C2 do C3 chấm.

Mỗi lượt C2, kể cả lượt tái dùng toàn bộ bản phối, ghi SHA-256 của manifest PR5 đã đọc trong `input_manifest.sha256`. Khi thiếu SHA này, C4 báo số hàng và thời gian riêng của C2 và PR5. Các hàng của lượt đó thiếu thời gian suy luận ghép theo bài, và toàn chuỗi thiếu thời gian đủ điều kiện cho bước chọn của C1. [Phép thử với lượt đầu và lượt tái dùng](../../../tests/lanes/c4/test_sonic_val_workflow.py)

## Thời gian phục hồi trên mẫu chọn VAL

C2-233 giao 504/504 bản phối của 24 bài. Mỗi bộ tách phục hồi đủ 168 biến thể, tổng 5.040 giây âm thanh gốc, với 0 lỗi và 0 hàng dùng lại. Lượt `doanemily/sc203-c2-v35-selector-val24-r1` v1 đọc đúng manifest PR5 `vanthinhh/sc203-c3-v34-val-selector-pr5-24-r1` v1. SHA-256 của manifest bản phối là `e608f57f05dd0039d3945697404a7076ffa7fba9ff1fce5a27afbc4038eee4ef`. [Bằng chứng của C2](https://github.com/ntbaoheyhey/sc203-spambase-stability/tree/065606bf23ff33f8d5084695c3f234bbee0967a7/outputs/lanes/c2/jobs/c2-v35-selector-val24-r1/collected/selector)

| Bộ tách | Nạp decoder (s) | Nạp bộ tách (s) | Từ nạp đến xuất sau PR5 (s) | Giây hậu PR5 / giây âm thanh |
|---|---:|---:|---:|---:|
| HTDemucs | 14,441 | 1,075 | 2.026,745 | 0,402132 |
| SCNet-small | 12,555 | 0,252 | 1.936,013 | 0,384130 |
| Mel-Band RoFormer KJ | 12,595 | 4,107 | 4.058,916 | 0,805341 |

Tiến trình cha của C2 thấy hai Tesla T4 ở cả driver và CUDA, mỗi arm dùng một GPU trên `cuda:0`. Cả worker chạy 8.157,397 giây, trong đó thiết lập chung mất 120,791 giây. C2 ghi 4,531887 GPU-giờ trên hai thiết bị. PR5 của chuỗi chất lượng được cấp một T4. Do hai chặng có cấu hình khác nhau, thời gian toàn chuỗi dùng cho quyết định C1 còn thiếu ở cả ba arm. [Bảng theo bộ tách](../../../outputs/lanes/c4/sonic_val_v35/selector_timing.csv)

Bảng từng bài có 72 hàng, gồm 24 bài cho mỗi bộ tách. Mỗi hàng cộng thời gian tách và giải mã của bảy biến thể trên 210 giây âm thanh. Thời gian PR5 theo cùng row_id được giữ riêng. C1 cần điểm ghép PQ, ViSQOL, Mel-SSIM của C3 và thời gian toàn chuỗi đủ điều kiện để áp quy tắc chọn. [Bảng theo bài](../../../outputs/lanes/c4/sonic_val_v35/selector_tracks.csv)

## Đo sau PR5 trên mẫu phát triển DEV_FIT

C2-212 đã giao đủ 12 bản phục hồi trên bốn biến thể thuộc ba bài DEV_FIT, dùng cùng X, latent PR5 và prompt cho cả ba bộ tách. Mỗi bộ tách xử lý 120 giây âm thanh gốc. Worker được cấp hai Tesla T4 và dùng một thiết bị trên `cuda:0` cho mỗi phương án, batch 1, FP32/TF32, AMP tắt và 0 lượt warm-up. [Lượt phát triển private của C2, phiên bản 1](https://www.kaggle.com/code/doanemily/sc203-c2-v35-selector-dev4-r1/output)

| Bộ tách đầu vào | Nạp decoder (s) | Nạp bộ tách (s) | Từ khi nạp đến khi xuất xong sau PR5 (s) | Giây sau PR5 / giây âm thanh |
|---|---:|---:|---:|---:|
| HTDemucs | 15,227 | 1,120 | 64,468 | 0,53724 |
| SCNet-small | 12,960 | 0,266 | 57,027 | 0,47522 |
| Mel-Band RoFormer KJ | 12,914 | 4,400 | 113,422 | 0,94518 |

Thời gian suy luận theo bài cộng thời gian tách và giải mã của các biến thể trong bài, tính bằng giây.

| ID bài | Biến thể | Giây âm thanh | HTDemucs (s) | SCNet-small (s) | Mel-Band RoFormer KJ (s) |
|---|---:|---:|---:|---:|---:|
| 1184762 | 1 | 30 | 15,558 | 11,229 | 23,684 |
| 1492585 | 2 | 60 | 20,605 | 21,122 | 48,399 |
| 1683638 | 1 | 30 | 10,500 | 10,780 | 23,373 |

Toàn worker chạy 391,543 giây, trong đó 139,284 giây dành cho thiết lập chung. Từ thời gian worker và hai GPU được cấp, C2 tính 0,217524 GPU-giờ. Các số trong hai bảng lấy từ `selector/result.json`, SHA-256 `1fcc5d5e70c75da3b59dda7d969ca25a5694d26ca85576313571c5db662c8375`. Bảng từng biến thể nằm ở `selector/timing.csv`. Chi phí tạo latent PR5 và thời gian toàn pipeline của mẫu phát triển chưa được đo cùng các hàng này.

Mẫu DEV_FIT có ba bài. Mẫu chọn VAL có 24 bài riêng đã khóa trước. C1 áp các dung sai chất lượng trên bản phối của mẫu VAL. [Kết quả thời gian của lượt VAL](#thời-gian-phục-hồi-trên-mẫu-chọn-val)
