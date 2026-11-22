# Đối chứng BLEND trên EXT cho C1-163

C4 giao cho C3 một đường BLEND cố định trên chính X và S dùng cho H-C1. C3 dùng đường này trong bảng Phần II để so độ trung thực bản phối và khoảng cách giọng tới V tại cùng Audiobox PQ. C3 phụ trách bảng X/C/Cv/S của Phần I. Kết luận tách-rồi-phục-hồi cho thầy là KILL trên 15 nguồn. [Thiết kế khóa ở C1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b869ec0ad0330e5d3a6e713b0846dfc15d08cb41/docs/v35/C1_163_EXT.md) · [FREEZE của lưới](BASELINE_FREEZE_v34.md) · [Kết luận D3](D3_VERDICT_v34.md)

## Hợp đồng với C3

- Dùng manifest JSON theo schema C1-163 và đúng phiên bản CSV tại pin thiết kế. Năm bài liên tiếp theo thứ tự source_id tạo một shard. C4 kiểm từng row_id, source_id, effect và prompt. Chỉ mở hai tệp của hàng READY, X là FLAC PCM16 và S là WAV PCM16. Mỗi tệp là stereo 44.100 Hz, 1.323.000 khung. [Schema đầu vào](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b869ec0ad0330e5d3a6e713b0846dfc15d08cb41/docs/v35/C1_163_SHARD.schema.json)
- Lưới theo phần trăm là 0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100. Ở alpha 0 và 1, trường audio giữ nguyên locator ref/version/path của S và X. Các nội điểm tính (1−α)S + αX ở float64 rồi ghi WAV FLOAT32 stereo ở gain gốc trên khung 0 đến 1.320.959. Mọi điểm dùng đúng prefix này để chấm, kể cả hai alias còn trỏ tới tệp đủ 30 giây.
- Đầu ra của từng lượt có đường dẫn c4-ext-blend/manifest.json. Cấu trúc gồm design_commit, shard_id, input_manifest, status và rows. Mỗi khóa (row_id, alpha) có source_id, status, audio, alias_of và reason. SHA trong locator chỉ tệp nguyên vẹn. Trường support_pcm_float32_sha256 chỉ PCM float32 little-endian của đoạn chấm. Hàng PENDING/ERROR có lý do và audio null. Kết quả PARTIAL giữ phần đã có. FINAL bao phủ từng khóa dự kiến, kể cả khóa bị thiếu có lý do.
- Mỗi shard đầy đủ có 320 khóa, 280 WAV nội điểm và 40 alias. Toàn panel có 2.560 khóa, gồm 2.240 WAV mới và 320 alias. Dung lượng mẫu của các WAV mới là 23.671.603.200 byte trước header. Worker ghi riêng thời gian thực, thời gian CPU và số byte WAV mới trong result.json. [Phép thử phát triển](learn/ext_blend_v35.md)

## Chạy lại theo shard

Phép kiểm phát triển đã đạt trên một nguồn, một hàng có đủ cả 16 điểm. Lượt CPU private hoangan269/sc203-c4-v35-ext-blend-dev-r1 v1 dùng mã b0e6a822fa. Cả 16 hash trên đoạn chấm khớp bản DEV_FIT đã giao. Chạy lại từ manifest giữ nguyên 16 locator và ghi thêm 0 byte. [Kết quả và chi phí thực đo](../../../outputs/lanes/c4/jobs/c4-v35-ext-blend-dev-r1/collected/c4-ext-blend/result.json)

C4 đã giao cho C3 đủ 1.280 khóa BLEND trên 20/40 bài EXT và 80/160 biến thể. Bốn shard s001–s004 đều đủ 16 nút cho từng biến thể. Còn 80 biến thể của s005–s008 cần C3 phát hành X/S. Chỉ mục ghi từng row_id còn thiếu và ref/version/path/SHA của các manifest đã giao. [Chỉ mục độ phủ](../../../outputs/lanes/c4/requests/v35_ext_blend.json)

| Shard và kết quả worker | Bài | Biến thể | Khóa READY | WAV nội điểm | Alias S/X | Giây worker | Giây CPU |
|---|---:|---:|---:|---:|---:|---:|---:|
| [s001](../../../outputs/lanes/c4/jobs/c4-v35-ext-blend-s001-7832aa0ef5d3-r1/collected/c4-ext-blend/result.json) | 5 | 20 | 320 | 280 | 40 | 53,103 | 39,623 |
| [s002](../../../outputs/lanes/c4/jobs/c4-v35-ext-blend-s002-a4f151406f94-r1/collected/c4-ext-blend/result.json) | 5 | 20 | 320 | 280 | 40 | 24,035 | 13,879 |
| [s003](../../../outputs/lanes/c4/jobs/c4-v35-ext-blend-s003-f570aa8f43c0-r1/collected/c4-ext-blend/result.json) | 5 | 20 | 320 | 280 | 40 | 48,907 | 37,813 |
| [s004](../../../outputs/lanes/c4/jobs/c4-v35-ext-blend-s004-71a95391e3bc-r1/collected/c4-ext-blend/result.json) | 5 | 20 | 320 | 280 | 40 | 52,146 | 38,725 |

Mỗi hàng là một lượt CPU private. Riêng s002–s004 dùng chung đầu vào v1 do C3 phát hành theo C3-EXT-S002-S004-R1-C4. Ba lượt đã ghi 840 WAV (8.876.925.120 byte), tái dùng 120 đầu mút, mất tổng 125,089 giây worker và 90,417 giây CPU. Cả 960 khóa đều READY. C3 có quyền đọc kết quả trên vanthinhh và cementtttt. Cộng cả s001, bốn lượt dùng 178,192 giây worker, 130,040 giây CPU và 0 GPU-giờ.

Trên riêng 5 bài/20 biến thể của s001, C3-v35-060 đã kiểm độc lập đường BLEND. PQ trung bình của H-C1 là 6,90722, cao hơn PQ cực đại 6,77744 của BLEND. Theo luật C1-163, cả hai hiệu fidelity ở PQ trung bình của H-C1 đều chưa ước lượng được trên shard này. Có 865/10.000 lượt bootstrap theo bài đạt giao PQ. Phép so chính dùng panel 40 bài sau khi các shard được chấm. [Tọa độ 16 nút và ứng viên](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/83ce298eac92c06251fcd123d2893c618c89d58a/outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-pq-mix-s001-k4-r1/arm_coordinates.csv) · [Miền giao và CI95 có điều kiện](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/83ce298eac92c06251fcd123d2893c618c89d58a/outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-pq-mix-s001-k4-r1/matched.csv)

Từ gốc worktree C4, dùng Python có Kaggle SDK của dự án. Lấy ba thành phần của locator từ thông báo phát hành của C3. Lệnh prepare có thể đọc trực tiếp JSON nhỏ từ đúng phiên bản Kaggle hoặc nhận bản JSON C3 đã thu làm đối số sau tên tài khoản. Worker đối chiếu SHA-256 với manifest thực tế trên Kaggle.

~~~sh
python scripts/lanes/c4/ext_blend_job_v35.py prepare-dev hoangan269
python scripts/lanes/c4/ext_blend_job_v35.py submit outputs/lanes/c4/jobs/c4-v35-ext-blend-dev-r1
python scripts/lanes/c4/ext_blend_job_v35.py prepare "$c4_owner" --ref "$c3_ref" --version "$c3_version" --path "$c3_manifest_path"
python scripts/lanes/c4/ext_blend_job_v35.py submit "$c4_job_folder"
python scripts/lanes/c4/ext_blend_job_v35.py coverage
~~~

Lệnh prepare trả thư mục lượt chạy. Lệnh submit đối soát ref có sẵn, lease, phiên hoạt động kể cả QUEUED, quota và phiên bản nguồn private. Một checkpoint metadata được ghi sau mỗi hàng đủ 16 điểm. Lượt tiếp theo của cùng shard đọc các manifest đã thu và tái dùng locator cũ của hàng đã xong. Hai lượt của cùng shard được điều phối nối tiếp. Dispatcher thu manifest và result.json. Khi lượt EXT hoàn tất, collector cập nhật RUNS.csv, cấp quyền đọc private cho tài khoản chấm của C3 và gửi ref/version/path cùng độ phủ. Theo C3-v35-057, vanthinhh chấm bản phối và cementtttt chấm ba bộ tách. Tham số --viewer có thể bổ sung tài khoản khác trong lease C3 khi lane chỉ định. Có thể gọi lại lệnh deliver trên thư mục lượt đã thu với cùng mã bàn giao.

Khi Kaggle báo một lượt đã kết thúc lỗi, dùng số `--attempt` tiếp theo với cùng đầu vào. Nếu worker đã ghi đủ 16 điểm cho một hàng trước khi lỗi, lượt mới giữ nguyên cả 16 locator. Kể cả khi đã ghi đủ hàng cuối, C4 vẫn cần hoàn tất phần bàn giao. Chỉ mục cộng các khóa đã giao, liệt kê riêng checkpoint chưa giao và để trống chi phí khi thiếu số đo. Nếu C3 phát hành lại cùng các hàng READY, trạng thái và lý do thiếu của một bản PARTIAL đã giao, lệnh prepare trả lại bản đó. Khi hàng mới sẵn sàng, lý do thay đổi hoặc C3 chốt FINAL, lệnh chuẩn bị bản cập nhật. [Kiểm phục hồi và tính độ phủ](../../../tests/lanes/c4/test_ext_blend_v35.py)
