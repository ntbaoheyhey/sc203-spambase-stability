D3-v35 dùng toàn bộ 15 nguồn vocal của cohort mới để áp luật trước run trên panel đủ lớn. Đơn vị suy luận thống kê là nguồn. Bảy bản lỗi của cùng bản nhạc cung cấp bảy phép đo ghép.

**Trước khi thử.** Hai nguồn pilot đều giảm Multi-Mel-SNR vocal sau tách và phục hồi. Kết quả đó chưa trả lời câu hỏi về 15 nguồn còn lại. HTDemucs cung cấp stem tham chiếu ước lượng. Giữ riêng recipe tạo arm và recipe chấm, áp cùng extractor chấm cho C, S và hai arm. Ghi cả CI95 của vocal, CI95 của PQ và quyết định của từng arm trước quyết định chung. [Bài HTDemucs](https://arxiv.org/abs/2211.08553) · [Mã apply_model](https://github.com/facebookresearch/demucs/blob/main/demucs/apply.py) · [Luật D3 gốc](../BASELINE_PLAN_v33.md) · [Panel cố định](../../../../outputs/lanes/c4/inputs/v35/d3_vocal_panel.json)

**Sau khi thử.** C4 sẽ ghi số nguồn, độ phủ, hai hiệu cặp và verdict từ bảng của C3 khi panel hoàn tất.
