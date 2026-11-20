# Khung paper D1

Đây là bản nháp nghiên cứu nội bộ, không phải bản nộp. Dùng nguyên template ISMIR 2026 đã pin; chưa đổi thành template 2027. `make` chạy pdfLaTeX/BibTeX để tạo `main.pdf`.

Sáu trang nội dung dành lần lượt cho luận điểm/prior art, phương pháp, dữ liệu/audit, frontier/G1, ablation/loại lỗi, và confirm/listening/chi phí. References cùng ethics/AI usage ở trang bổ sung. Ngắt trang cố ý giữ phân bổ chỗ của scaffold; sẽ dàn lại khi có số thật.

T0 là protocol có số nguồn đã ACK; T1–T5 là bảng kết quả trống. Dấu gạch dài nghĩa là chưa đo/điền, không phải số 0. F1 là sơ đồ phương pháp; F2/F3 chỉ giữ chỗ, không có đường cong giả. Không lấy số lịch sử điền vào ô treatment effect của D1.

## Nguồn và phạm vi

- Luận điểm: [G0](../../docs/v33/G0_NOVELTY.md), [claims](../../docs/v33/CLAIMS_MAP.md).
- Method snapshot: C2 `64b52d928084b892e15b1712248c77f76a496af5`, [Method draft](../../docs/lanes/c2/METHOD_DRAFT_v33.md), gồm NCT native chunks và sampling theo nguồn. Precision và cách phân biệt `Cv_FLOAT = D(E(X))` với clean oracle theo [quyết định C1](../../docs/v33/PRECISION_AND_EXPORT.md). Gói này có mechanics/consumer evidence, chưa có DEV_FIT quality.
- Split: C3 `6a6e3847683fc79997ffba6d55fc38b2d407f97d`; [receipt C1](../../outputs/v33/provenance/c3_split_intake_v33.json).
- Số Phase R trong prose: [evidence book](../../docs/v33/EVIDENCE_BOOK.md), [report đã chốt](../../docs/v22/PHASE_R_FINAL.md). Không chạy lại kết quả lịch sử.
- G1/statistics: [G1_RULE](../../docs/v33/G1_RULE.md), [STATS_PLAN](../../docs/v33/STATS_PLAN.md) và [E0 intake](../../docs/v33/E0_INTAKE.md), đều chưa LOCKED; detection power khác joint-GO sensitivity.
- Listening/F8: [MUSHRA](../../docs/v33/MUSHRA_PACKAGE.md), [F8](../../docs/v33/F8_REQUEST_PACKAGE.md), chỉ chuẩn bị.
- Template năm 2026: [provenance](../../outputs/v33/provenance/ismir_template.json); giữ nguyên năm template, không ngụ ý acceptance hoặc publication.

Full training budget, baseline mạnh, E0/type margins, event panels, G3 criterion và listening power còn cần pin trước những giai đoạn tương ứng. Mọi kết luận về hiệu quả IAD còn mở.

Build và kiểm thị giác Method mới đã PASS: [receipt hiện tại](../../outputs/v33/provenance/paper_method_reviewed.json), 6+1 trang A4, 14 font nhúng, không LaTeX warning/overfull/reference thiếu. Bảy thông báo underfull đã kiểm thị giác và không gây lỗi bố cục. [Receipt scaffold đầu](../../outputs/v33/provenance/paper_scaffold_reviewed.json) giữ nguyên bằng chứng của phiên bản cũ. Nếu TeX Basic thiếu Courier/Helvetica, cài hai gói đó vào TeX user tree riêng; Makefile nhận cây tùy chọn `.qa/v33-texmf` và config/var tương ứng. Không cần đổi style gốc. Chế độ submission tự in dòng attribution năm 2026 theo template; đây vẫn là scaffold nội bộ, chưa gửi nộp.
