V15 kiểm toán việc Copy đạt điểm tham chiếu cao hơn các mô hình phục hồi trên cùng 64 nguồn validation tái sử dụng, đồng thời kiểm độ vững của metric và chuẩn bị bằng chứng nghe. Kết quả vẫn là thăm dò; chưa chứng minh sở thích người nghe hoặc hiệu quả ngoài mẫu. Checkpoint hiện tại: b981ac4.

FAD-CLAP CPU v2 hoàn tất cho core và 48 cấu hình F1. P13v2 PASS bằng Transformers độc lập cùng checkpoint; thứ hạng CPU/T4 giữ nguyên. P13 lịch sử vẫn FAIL. Apollo đủ 64/64 nguồn trên T4 và được chấm trên CPU; Copy thắng Apollo ở mel-SSIM 64/64, MR-STFT 64/64, LSD 63/64, SI-SDR 60/64. PQ của Apollo cao hơn Copy nhưng chưa đạt ngưỡng cải thiện thực tiễn. Apollo và Loudness_DSP đều không qua gate Pareto.

Bộ nghe v3 có 24 nguồn chính + 2 nguồn luyện tập, 6 điều kiện, 156 WAV và archive 430 tệp đã kiểm hash. Audio/config/browser và phân tích synthetic PASS; hướng dẫn Việt/Anh, consent, screening, schema và pilot/power sẵn. FixedBlend alpha 0 trùng Copy; DSP gần trùng sau cân loudness và được ghi rõ là control. Chưa có dữ liệu người nghe hoặc N main; chưa liên hệ hay tuyển ai.

R2-alt cả hai shard đã suy luận xong: s1 237/237, wall 2293,21 giây; s2 237/237, wall 2384,12 giây. Có đủ 474 nguồn duy nhất và hash đầu ra đã được kiểm trước khi mở metric. CLAP gốc preflight đạt 11/11 (3 synthetic + 8 validation), max-abs error 0; baseline474 đang được chấm trên CPU. S1 private create lần 2 thành công nhưng đọc lại archive gặp lỗi xử lý HTTP302 nên chưa kiểm remote hash; S2 metadata verify HTTP403 và dừng nhánh. Không có Kaggle R2 submission mới. MPS positional float32 đã đạt 8/8 kiểm tương đương theo tolerance cũ. Đây là DEVICE DEVIATION, không thay Kaggle R2. Chưa có verdict toàn 474 hoặc gate P1-full; chưa có phương pháp mới được chấm trên test83.

Người dùng cho phép chấm riêng Copy/SonicMaster cố định và target trên 474 trước freeze. Bổ sung quyền/metric đã commit trước chạy; không dùng 83 test hoặc 62 consumed để chọn/tune. P1 chỉ 247 train + 82 validation. Phương pháp mới trên test83 vẫn khóa đến FROZEN_SELECTION hợp lệ. Có 8 kiểm phạm vi và 4 kiểm gate/oracle PASS; CLAP gốc phải qua đối chiếu upstream trước chấm cohort. Đã bổ sung verifier riêng đối chiếu trung bình bằng math.fsum, ít nhất 5% chuỗi bootstrap bằng tổng và percentile độc lập, cùng gate P1 trên đúng 329 nguồn; 6 kiểm thử PASS. Verifier sẽ chạy trên kết quả hoàn tất, chưa phải kết quả kiểm số cohort.

Bản thảo nội bộ v2 có 6 trang, đã sửa đoạn R2 thiếu quyền lỗi thời. Kiểm lại 111 mục số liệu và 1 mục trạng thái, cùng bố cục cả 6 trang, đều PASS; bảng khoa học giữ nguyên. Báo cáo R2 và lộ trình paper có bản 2 riêng; bản cũ giữ làm lịch sử. Phụ lục thứ Hai riêng 2 trang/46 mục QA đã lên GitHub trước hạn 08/11/2026 21:00 Việt Nam; đây là snapshot trước các quyền R2 mới. Gói v14 giữ nguyên.

Ledger: aajayagh 22,236672; lquangnhtt 1,798061; tổng 24,034733/60 T4-giờ, gate 58. WS4 dùng 0,341193 T4-giờ, dưới trần 2; không còn reservation. Oracle K4/8/16 trên validation có CI nhưng chỉ là thăm dò dùng target; không thay gate P1-full. Nghiên cứu có 21 nguồn toàn văn mới từ 2024–2026; CFP ISMIR 2027 chưa xác minh.

Kiểm checkpoint: 846 registry pins khớp, script SHA tại launch khớp, 19 tệp gói v14 nguyên vẹn; staged integrity/path/secret audit PASS. GitHub Actions không trả run nào cho checkpoint 0fdd0dd trong cả truy vấn PR và push; không nhận CI xanh từ kết quả rỗng. Bộ kiểm chức năng hiện tại: 336/336 PASS trong hai môi trường sẵn có (331 device + 5 SDK mock); lượt gộp đầu dừng collection vì thiếu kagglesdk và được giữ log. Không sửa môi trường đang chấm metric; không nhận test thành lint/CI PASS. Khoảng trống handoff lịch sử 231 phút được ghi nhận; không tự nhận Z15 đạt từ autosnapshot.

Chưa Final Z: tiếp tục đến 09/11/2026 07:00 Việt Nam hoặc STOP thật. PR giữ draft/open/unmerged; không publish hay thay metric/threshold.

- [Chỉ mục tài liệu hiện hành](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v15/CURRENT_ARTIFACTS.md)
- [Bản thảo PDF v2](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/output/pdf/sc203_paper_v15_draft_v2.pdf)
- [R2 bản 2](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v15/REPRODUCTION_REPORT_v2.md)
- [Bắt đầu pilot](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v15/listening_kit/PILOT_START_HERE.md)
- [Handoff](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v15/HANDOFF_v15.md)

Cập nhật kiểm tự động 08/11: đã sửa push trigger cho research-v5-panel. Run 42458696425 gắn đúng bf27412 được tạo, nhưng GitHub không khởi chạy job do thanh toán/hạn mức chi tiêu của tài khoản. Đây là BLOCKED trước thực thi, không phải test đã chạy rồi thất bại. Lint cục bộ còn 4.770 lỗi kế thừa; không đổi script đã khóa hash để che lỗi. Các kết quả khoa học và việc suy luận R2-alt trên Mac được kiểm bằng receipt riêng.
