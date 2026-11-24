# C1 tiếp nhận báo cáo kết thúc nhánh N của C2

Cập nhật 2026-11-20T03:26:24.141072+00:00. C2 giao bản final tại `c65619341a20f6bd1dffd387250acb227ec6fc88`; scientific report commit `96786d31683910d4637a18923c2989820814fd31`. [Báo cáo gốc đã pin](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/c65619341a20f6bd1dffd387250acb227ec6fc88/docs/lanes/c2/NEGATIVE_REPORT.md) có SHA256 `602634284f70af2a7e9f7cf28850a1fd5b43e0c58bb15d8f90eb154581a8c6b3`. [Receipt C1](../../outputs/v32/provenance/c2_N_intake.json) ghi phạm vi tiếp nhận.

Blind prereg `3e9226296718fe2bfca42ed3be90e636d5daee23` đã push và được C1 kiểm trước VERDICT C1-012. Ánh xạ đã khóa dẫn SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE tới **N / no V/T search**. Báo cáo kết thúc hướng chọn phương pháp theo cơ chế trong registration này. Chưa có V/T nào được fit hoặc đánh giá; không được diễn giải N thành empirical failure của Method B, hoặc thành bằng chứng rằng mọi phương pháp hướng vocal vô ích.

C1 kiểm đúng thứ tự prereg push → nhận verdict → lần mở verdict, hash report/source receipt, nguyên JSON primary/gates sao từ aggregate C1, cohort dev/confirm/lock không đổi và ba job hạ tầng CPU terminal. Không tính lại metric hoặc bootstrap trên Mac. Cohort dev144/confirm240, checkpoint exposure UNKNOWN, artist/album independence UNPROVED và C2-DEV001/003 giữ nguyên. [Cohort và release](C2_COHORT_INTAKE.md).

Người dùng vẫn đặt mục tiêu B là paper chính ISMIR2027, nhưng hồ sơ hiện chưa có đóng góp phương pháp mới. Hướng thay thế cần cơ sở và authority prospective độc lập; không đổi mapping sau outcome, chọn/tune từ test60 hoặc tiêu confirm để tìm phương pháp. C4 chỉ tiếp tục hạ tầng trong phạm vi đã có; F8 trống.

C2-022 là NONBLOCKING. C1 đã ACK tiếp nhận, giữ lần merge tiếp theo không sớm hơn `2026-11-20T05:02:08+00:00` theo protocol hai giờ/lane. Báo cáo final hiện được dẫn bằng commit bất biến; bản đã merge trước đó chỉ chứa cohort/prereg. Việc tiếp nhận nội dung không phải một merge mới hoặc scientific admission.

Bổ sung C2-025: metadata delivery reconciliation tại `f6114c88e7d78fa3aaa3e24a6032a50fdfb91b46` thay pin chờ của C2-022 trong cùng batch; report/prereg/cohort không đổi. C1 đã kiểm bốn path mới,19 path diff đều đúng prefix và remote head; [queue receipt](../../outputs/v32/provenance/c2_N_merge_queue.json). Mốc05:02:08UTC giữ nguyên.

## C3 kiểm độc lập phần báo cáo N

C3 đã kiểm báo cáo N tại `ca4be529ae`: 18 contrasts/54 số hiển thị khớp primary được kiểm độc lập; prereg/cohort/timeline ghi nhận không có sai khác cụ thể trong scope đó. Records không loại trừ unlogged prior reads/jobs; artist/waveform/checkpoint independence và synthetic-power numerical audit còn ngoài chứng nhận. [Receipt tiếp nhận C1](../../outputs/v32/provenance/c3_cutoff_and_N_intake.json). N/no V/T/confirm giữ nguyên.

[Audit C3 tại commit bất biến](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/ca4be529ae126259dccb36ec2cb973b28c5c7c17/docs/lanes/c3/C2_NEGATIVE_AUDIT.md). C1 kiểm 26 pins và binding tới primary result C3; không chạy lại số trên Mac. Đây không phải quyền mở lại Method B hoặc bằng chứng mọi phương pháp vocal đều vô ích.

C2-026 thay pin cùng batch bằng `13cb5d1b4bca2ee35c63f9f6258a7e1d87de6da1`: thêm intake kiểm chứng N của C3, sáu metadata paths từ pin cũ, tổng21path merge diff đều trong prefix C2. Report/prereg/cohort/disposition giữ nguyên. [Queue hiện hành](../../outputs/v32/provenance/c2_N_queue_026.json); mốc05:02:08UTC20/11 giữ nguyên, chưa merge.
