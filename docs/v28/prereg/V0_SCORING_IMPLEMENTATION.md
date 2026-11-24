# V0 — đặc tả chấm và gate trước số liệu

V0_DIAGNOSTIC.md giữ nguyên tiêu chí. Tệp này ràng buộc implementation để không đếm C/X, mix/vocal hoặc windows thành nguồn độc lập.

- Key của một score là source_id, branch C/X, space mix/vocal, aligned, region, arm. Trùng key là lỗi; thiếu primary không được bỏ nguồn rồi tính gate trên phần còn lại.
- Gate chỉ lấy raw whole của split_residual−codec_only, với đủ cohort diagnostic. Clean vocal cần ViSQOL ≥0.05 hoặc PQ ≥0.10; degraded vocal cần một primary >0 và cả hai không thấp hơn −0.02/−0.05. Mix ở từng branch phải trong cùng margins. Không dùng aligned hoặc control khác để cứu gate.
- Điểm đầy đủ nhưng không qua gate là KILL_V0_TESTED_ROUTE. Thiếu source/arm/support/hash/primary hoặc nonfinite là INCONCLUSIVE_TECHNICAL. GO_TO_FRESH_PILOT chưa phải WIN.
- CI percentile lấy một paired delta mỗi source; cùng danh sách source theo cohort và seed 20261117, 10000 draws cho mọi contrast. Không pool branches/spaces; FAD là chỉ số cohort riêng.
- Kiểm thử `tests/v28/test_v0_contract.py` kiểm điểm biên, headroom OR, degraded positivity, loss không bù chéo, missingness, source bootstrap, duplicate sources và ghép cặp không phụ thuộc thứ tự. Chỉ chạy trên Kaggle; AST/hash/package trên Mac.
- Scorer tái sử dụng pinned evaluator của K, ViSQOL audio mode, không gain-match và giữ raw/aligned. Common support 1320960 mẫu; vùng mô tả 0–10s, 10–20s và 20s đến cuối support. Primary whole ViSQOL dùng cùng cách chia ba crops của scorer K.

Không thay scope, cohort, separator hoặc ngưỡng sau kết quả. Numeric fixtures chưa được coi là PASS cho đến khi có receipt Kaggle COMPLETE, hash khớp và all_pass=true.
