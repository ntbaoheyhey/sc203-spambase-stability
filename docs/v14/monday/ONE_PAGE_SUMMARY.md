# SC203 - Tóm tắt cho TA

**Đề xuất M4 (độ tin cậy đánh giá) làm hướng chính; M3 chỉ tiếp tục sau gate headroom.** Đã hoàn tất phân tích cache và gói báo cáo; tái lập đầy đủ còn bị chặn.

|Chỉ số|Copy-input|SonicMaster|M3 OOF pilot|
|---|---:|---:|---:|
|mel_ssim|0.9242|0.6314|0.8671|
|mr_stft|0.6759|0.8861|0.7047|
|lsd|8.7155|14.5544|9.6649|
|si_sdr|7.4354|2.3346|7.0533|
|pq|7.6885|7.7808|7.8332|
|fad_clap **P13 FAIL**|0.0970|0.3623|0.1324|

Cùng 64 nguồn validation, không phải test độc lập. PQ là predictor; FAD-CLAP vẫn P13 FAIL. F1: 0/48 cấu hình đủ điều kiện; M3: gain PQ thấp hơn ngưỡng 0,10. Chưa có kết quả người nghe hoặc cải thiện Pareto được xác nhận.

**Đã thêm:** M4 bootstrap nguồn; kiểm thống kê độc lập đạt; FAD theo n và MFCC diagnostic; toàn bộ subgroup;32 nguồn tài liệu mới; thiết kế nghe và roadmap. Copy thắng nhiều reference chưa chứng minh nghe tốt hơn. MFCC đổi thứ hạng FAD chưa chứng minh CLAP sai về perception.

**Blocker:** Kaggle s1 lỗi quyền/tạo dataset; s2 thiếu đường input riêng. MPS float64 lỗi; CPU full ước tính 26,937 h > 14 h. Không rerun upload hay chấm test 83. GPU giữ 23,693540/60 T4-h.

**TA1:** audit/registry có, legacy caveat rõ. **TA2:** importance có nhưng chưa ổn định. **TA3:** story/nguồn có, chưa sẵn sàng submission. **TA4:** baseline có, gain thực chưa có.

**Cần quyết định:** giữ M4 chính; giải input private; chọn nguồn/người phụ trách nghe theo protocol trước tuyển. [Báo cáo](BAO_CAO_THU_HAI.md), [slide](SLIDES_OUTLINE.md), [QA](QA_CHECK.json), [roadmap](../PAPER_ROADMAP.md).
