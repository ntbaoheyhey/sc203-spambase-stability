# Học cách chuyển chẩn đoán thành phương pháp — v25i, 15/11/2026

Câu hỏi: bằng chứng rẻ nào phân biệt một cơ chế có thể sửa với một tương quan đẹp, trước khi dùng ngân sách training?

Nguồn đã mở trong phiên: [DAC §4.1–4.5](https://arxiv.org/html/2306.06546) tách ablation 250k steps/1 GPU khỏi mô hình cuối; [BigVGAN §4](https://arxiv.org/html/2206.04658v2) so mô hình cùng kích thước và kiểm ngoài phân bố; [Vocos §3–4](https://arxiv.org/html/2306.00814) thay representation phase và giữ baselines cùng dữ liệu; mã thật `scripts/v25/k1_synthesis_worker.py`, `scripts/v25/prepare_a_projection.py`, `src/v25/toolkit/registry.py` cho cách khóa source-bootstrap, timing-only allocation và provenance. Các paper không kể lịch sử thí nghiệm đầu tiên: không được tự gọi ablation công bố là pilot đầu tiên.

Áp dụng: phân biệt insight, can thiệp và bằng chứng; học từ negative ablations; source là đơn vị độc lập; giữ gain/fidelity cạnh chất lượng phân bố. Chia source trước pilot, khóa tolerance và kill rule, không cứu phương pháp bằng chỉnh tham số trên dev đã xem. Một phương pháp nhắm codec phải đối chiếu C/Cv với X/V/S; ablation bỏ gate phải phân biệt chi tiết được phục hồi với degradation được đưa trở lại. FAD trên tập nhỏ chỉ là bằng chứng yếu, không thay paired metrics.

Không áp dụng: đánh đồng 97,9% mất Mel-SSIM với 97,9% mọi lỗi chất lượng; gọi ý tưởng của phiên là mới với literature trước prior-art search; lấy subjective results của paper làm nhãn cho audio SC203. v25i cho phép pilot/training nhỏ; test vẫn description-only. Chưa có method pilot của phiên tại thời điểm ghi note.
