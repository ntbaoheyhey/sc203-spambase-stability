# Kiểm tra thật và phạm vi

- 12 test gốc được giữ, chạy trong bộ tổng 29 test CPU. Mọi src đều tính coverage; tests integration dùng mô hình giả, không phải benchmark neural.
- Môi trường venv mới, không dùng system site packages, cài environment.lock và editable package. Log results/v2/verification/clean-test.log.
- make test gồm pytest, coverage ngưỡng 80%, lint E9/F và kiểm hash/số liệu pilot.
- make reproduce tạo lại 84 hàng thống kê thăm dò, 80 cặp chênh lệch, thời gian nhánh và audit demo. So CSV với ngưỡng 1e-6, so hash ba PNG; không suy luận mạng mới.
- Phổ Welch của ca duy nhất full−base <−3 dB lấy từ WAV gốc; source hashes trong results/v2/failure-audit/provenance.json.
- Đã kiểm 668 file gốc không đổi; 47 file data/checkpoint có manifest hash mới. Kết quả gốc vẫn giữ nguyên.
- Metadata HF kiểm tra qua HTTP và central directory ZIP; không dùng score mới để chọn dữ liệu.
- Tài liệu tham khảo: 12 arXiv/Crossref xác minh bằng requests; Holm đối chiếu mục lục JSTOR qua web connector, vì registry lookup không thành công.
- Không chạy: confirmatory test mới, train/fine-tune, gate fitting, power với bài độc lập, thứ tự đảo, ba demo mới, GPU notebook, nghiên cứu nghe.

Đọc scripts/final_check.sh để kiểm đủ rubric, không chỉ số test. Thiếu bằng chứng là FAIL. Báo cáo kết quả local tách khỏi CI; trạng thái CI cuối nằm trong mô tả PR/GitHub Checks, không suy từ việc YAML hợp lệ.

Notebook đã kiểm AST 6 cell Python; bỏ lệnh tự chạy test và lượt cuối cũ, chưa thực thi GPU.

Lượt tiếp tục: thêm test wiring thứ tự phục hồi, tổng30 test CPU. Báo cáo
validation mới ở ORDER_VALIDATION.md; không dùng hash để suy song ID.
