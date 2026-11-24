# D7 — kiểm độc lập 3 claims, correction1/1

Nhập SHA256 `f7829cfaa92ed9ceaede089c3c71ccc625abbd5d98d58dd1bd328c1069fb7084`; [bản A](imports/D7_MSR_PRIOR_WORK.md). Mẫu1/6/8; mở nguồn gốc19/11/2026.

1. MSR-1: [MSR v1](https://arxiv.org/html/2505.21827v1), abstract/§2.1, xác nhận phục hồi nguồn chưa xử lý từ mixture có degradations. Giữ phạm vi; true-stem task khác pseudo-stem localisation của SC203.
2. MSR-6: [CUPAudioGroup v1](https://arxiv.org/html/2603.16926v1), abstract/§2.1–2.2/§3, xác nhận ensemble separation→BSRNN refinement và tác giả báo hạng2. Code paper nêu BS-RoFormer+MDX23C; không nhận HTDemucs khi đoạn đọc không hỗ trợ. Có percussion bypass sau validation; không copy lựa chọn đó vào test60.
3. MSR-8: không đủ chứng cứ cho mệnh đề phổ quát mọi hệ không dùng SonicMaster data/checkpoint hoặc licence thương mại. Paper CUPAudioGroup còn cite SonicMaster, nhưng citation cũng không chứng minh sử dụng dữ liệu/weights. Đổi thành UNKNOWN theo từng hệ/resource, URL/licence/revision cụ thể; không dùng việc không thấy tên làm bằng chứng phủ định.

Một correction duy nhất, giữ ba mẫu trên. Câu tổng hợp của A không được đặt trong ngoặc kép như verbatim khi không khớp nguồn. D7 chưa là giấy phép tái sử dụng hoặc baseline đã tái lập. Method B tiếp tục phụ thuộc verdict test60.
