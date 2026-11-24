# Phương án chấm đầy đủ E2

Gói đề xuất chấm đủ 168 waveform bằng hai worker tuần tự trong một session có timeout server 7.200 giây và hai T4, trần 4 GPU-giờ cho cả main lẫn vocal. Chưa có authorization của C2; mọi bản draft bị guard chặn trước save. Phương án một session đáp ứng yêu cầu mới C2-079; hai draft chia session chỉ là phương án trước đó và không được submit đồng thời.

Request C2 tại `2502e7c1e6942f5ac9f5c9b7371bb95fc03ad447`, SHA `e307a4c7c13282a40e82d680d4410adc4107ce4d95163fbff8e33c5c5e50497d`, được copy nguyên bytes vào `outputs/lanes/c3/requests/paired_e2_p001_full_draft_v33.json`. C3 đối chiếu join độc lập: 28 cặp, 4 nguồn, C_ORACLE_ROUNDTRIP, bốn mức IAD và DFT0_ORACLE; C/X/reference cùng pin, đủ 168 output. Renderer provenance theo arm được giữ nguyên. Không bỏ arm hay rút ngắn support để vừa giờ.

| Thành phần | Giới hạn process | Phạm vi |
|---|---:|---|
| Main | 6.000 giây | 168 row, Mel-SSIM/KL/MMSNR/LSD/attribute/PQ/CE/CU/PC/ViSQOL/CLAP embedding |
| Vocal | 900 giây | 168 row, HTDemucs pseudo-reference với recipe đã pin |
| Parent | 6.900 giây từ lúc script bắt đầu | Hai process tuần tự, giữ row và log khi component lỗi |
| Server | 7.200 giây | Bao gồm khởi động trước script; 2 GPU, reservation 4 GPU-giờ |

Main source giữ pin `aa1b21ce3106d75e6d771af9cf671dc9d2008ecc`; vocal giữ `vocal_extractor_v33.json`. Mỗi worker chạy ở cwd/process riêng và chỉ nhận bytes nguồn đã kiểm SHA. Không align, fit gain hoặc đổi waveform. Main không nhận separator trực tiếp; result vẫn giữ nhãn thiếu vocal cho tới bước join có kiểm tra. FAD/matched-PQ/source bootstrap chạy CPU riêng sau khi có dữ liệu phù hợp.

Feasibility chỉ là dự báo tài nguyên: full-reference 84 row mất 2.609,121 giây worker, tương ứng khoảng 5.218,242 giây nếu tỷ lệ tuyến tính cho 168 row. Timer main chưa tính bootstrap trước đó. Vocal 84 row mất 280,824 giây, timer đã gồm prepare_runtime; dự báo tuyến tính là 561,648 giây. Giới hạn process còn khoảng 782 giây main và 338 giây vocal so với dự báo, cộng 300 giây dự phòng server. Startup/quota thực và nạp dữ liệu có thể khác; không cam kết hoàn thành bằng suy rộng này, không coi worker-hours là hóa đơn session.

Trước authorization: CPU audit tập mount hợp nhất, file/PCM consumer trong fast/diagnostics, test process isolation/timeout và pin bytes. Sau đó gửi C2 immutable package/request/source pin và exact timeout; C2 commit reservation rồi gửi authorization_message_id. Gói final chỉ thêm metadata authorization được duyệt, phải kiểm diff và gửi hash final. Trước save vẫn cần quota thật và inventory đầy đủ kể cả QUEUED. Chỉ submit khi đủ toàn bộ 7.200 giây quota theo kế hoạch; không cắt session xuống quota thiếu.

Timeout/failure giữ mọi JSONL đã ghi, kết quả partial không được gọi đầy đủ; không tự mở retry hoặc hoàn ngân sách. Không dùng DEV_GATE, CONFIRM, OFFICIAL hoặc POWER_RESERVE. Tài liệu này chưa cấp quyền submit.

C2-082 đã được sửa: kết quả JSON bị cắt hoặc sai kiểu được ghi failure cùng hash bytes gốc; rows và log được giữ, phần vocal vẫn chạy nếu còn deadline. Parent ghi số GPU vật lý và tên model bằng nvidia-smi trước worker, không khởi tạo torch/CUDA. Sai hardware giữ partial và không chạy model; reservation hai T4 không tự giảm. Sáu test metadata/process, gồm fault injection JSON bị cắt và hardware sai, đều qua.
