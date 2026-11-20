# Bản thảo D1 về IAD với latent sạch và latent dự đoán

Đây là bản nháp nghiên cứu nội bộ, không phải bản nộp. Dùng nguyên template ISMIR 2026 đã pin; chưa đổi thành template 2027. `make` chạy pdfLaTeX/BibTeX để tạo `main.pdf`.

Sáu trang nội dung dành lần lượt cho luận điểm/prior art, phương pháp, dữ liệu/audit, frontier/G1, ablation/loại lỗi, và confirm/listening/chi phí. References cùng ethics/AI usage ở trang bổ sung. Ngắt trang cố ý giữ phân bổ chỗ của scaffold; sẽ dàn lại khi có số thật.

T0 là protocol có số nguồn đã ACK. Table P báo đủ bốn mức w khác 0 của pilot E2 trên 4 nguồn / 28 cặp, với Mel-SSIM và Multi-Mel-SNR delta so với DFT0 cùng CI95 pointwise. Prose giữ kết quả LSD/raw KL bất lợi và giới hạn tham số không bằng nhau. Bảng 3 báo cả năm mức w của IAD-shuffle trên 32 nguồn dùng latent dự đoán. Hai cột ΔMSE nhân 1.000 để dễ đọc. Hình 1 mô tả phương pháp, Hình 2 vẽ đường E2 và blend trên bốn nguồn. Dấu gạch dài trong các bảng chỉ phép đo còn thiếu.

## Nguồn và phạm vi

- Luận điểm: [G0](../../docs/v33/G0_NOVELTY.md), [claims](../../docs/v33/CLAIMS_MAP.md).
- Method snapshot: [Method draft](../../docs/lanes/c2/METHOD_DRAFT_v33.md), gồm NCT native chunks và sampling theo nguồn. E2 IAD/DFT0 đã hoàn tất 400 bước/64 nguồn với cùng sampled coordinates; E3 huấn luyện adapter 2.000 bước trên 147 nguồn, rồi dùng latent dự đoán để kiểm tra tác động của X. IAD có 229.856 tham số học, DFT0 có 78.122.626. Precision và cách phân biệt `Cv_FLOAT = D(E(X))` với clean oracle theo [quyết định C1](../../docs/v33/PRECISION_AND_EXPORT.md).
- Pilot: [E2_REVIEW](../../docs/v33/E2_REVIEW.md), [binding từ số gốc sang bảng](../../outputs/v33/provenance/paper_e2_table_bindings.json). Paired summary C3 `48f1445cd322bae7a1184728ad45b72eafeb5be6` được tích hợp tại `a85f45b39522bed302c8c6465599e511b068c558`. Chỉ định dạng số đã tính trên Kaggle; không chọn w hoặc suy Pareto/G1/E3.
- Với IAD-shuffle, C3 đã tính lại hệ số chiếu và hai hiệu MSE từ đầu ra gốc ở cả năm mức w. Mỗi mức gồm 224 cặp trên 32 nguồn DEV_FIT32. CI95 theo nguồn đích có điều kiện trên một hoán vị nguồn cho. [Bảng K4 ở commit 7da8ed7a4f3f](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-donor-k4-r1/donor_k4.csv)
- Baseline POST: [BASELINE_REVIEW](../../docs/v33/BASELINE_REVIEW.md), n = 4 nguồn / 28 cặp; Mel-SSIM giảm, LSD/raw KL xấu hơn, MMSNR CI cắt 0. Chưa PQ/FAD hoặc lựa chọn baseline. Bản thảo cũng phản ánh cấu trúc MUSHRA hai bài luyện, 12 nguồn và hai repeat; chưa thực hiện P3.
- Split: C3 `6a6e3847683fc79997ffba6d55fc38b2d407f97d`; [receipt C1](../../outputs/v33/provenance/c3_split_intake_v33.json).
- Số Phase R trong prose: [evidence book](../../docs/v33/EVIDENCE_BOOK.md), [report đã chốt](../../docs/v22/PHASE_R_FINAL.md). Không chạy lại kết quả lịch sử.
- G1/statistics: [G1_RULE](../../docs/v33/G1_RULE.md), [STATS_PLAN](../../docs/v33/STATS_PLAN.md) và [E0 intake](../../docs/v33/E0_INTAKE.md), đều chưa LOCKED; detection power khác joint-GO sensitivity.
- Listening/F8: [MUSHRA](../../docs/v33/MUSHRA_PACKAGE.md), [F8](../../docs/v33/F8_REQUEST_PACKAGE.md), chỉ chuẩn bị.
- Template năm 2026: [provenance](../../outputs/v33/provenance/ismir_template.json); giữ nguyên năm template, không ngụ ý acceptance hoặc publication.

Baseline mạnh, E0/type margins, event panels, G3 criterion và listening power còn cần pin trước những giai đoạn tương ứng. Tín hiệu fidelity E2 là thăm dò; chất lượng cảm nhận, restoration thực và matched-PQ superiority còn mở. [EXT_SCOPE](../../docs/v33/EXT_SCOPE.md) giữ giới hạn asset RIR và EXT chỉ đánh giá sau freeze.

Build và kiểm thị giác bản E2/POST đã PASS: [bản ghi của lần kiểm E2/POST](../../outputs/v33/provenance/paper_e2_post_reviewed.json), 6+1 trang A4, 15 font nhúng, không LaTeX warning/overfull/reference thiếu hoặc hyperlink anchor trùng. Chín thông báo underfull đã kiểm thị giác và không gây lỗi bố cục. Các receipt [Method cũ](../../outputs/v33/provenance/paper_method_reviewed.json) và [scaffold đầu](../../outputs/v33/provenance/paper_scaffold_reviewed.json) giữ nguyên bằng chứng của phiên bản tương ứng. Nếu TeX Basic thiếu Courier/Helvetica, cài hai gói đó vào TeX user tree riêng; Makefile nhận cây tùy chọn `.qa/v33-texmf` và config/var tương ứng. Không cần đổi style gốc. Chế độ submission tự in dòng attribution năm 2026 theo template; đây vẫn là bản thảo nội bộ, chưa gửi nộp.
