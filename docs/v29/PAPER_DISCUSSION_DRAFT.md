# Bản nháp thảo luận — điều nhận dạng được từ audit SonicMaster

Bản nội bộ ngày 19/11/2026 giờ Việt Nam, nối [tóm tắt](PAPER_ABSTRACT_DRAFT.md), [phương pháp](PAPER_METHODS_DRAFT.md) và [kết quả](../v28/PAPER_RESULTS_DRAFT.md). Phần dưới diễn giải evidence đã kiểm; không mở thí nghiệm hoặc thay quy tắc quyết định.

## Chính sách dừng là đối tượng can thiệp

K1+ cho bằng chứng ghép cặp rằng xử lý thêm chunk sau khi input đã được phủ có thể làm xấu các endpoint đuôi và tăng chi phí trong cấu hình SonicMaster được thử. Việc một chunk không bổ sung coverage chưa đủ để kết luận output của nó không có tác dụng: model phi tuyến, carry conditioning và phép trộn vẫn có thể thay đổi vùng đã phủ. So sánh S_on−S_off cung cấp phép đo cho chính quyết định dừng đó. Kết quả hữu ích ở mức implementation vì nó nối một điều kiện vòng lặp cụ thể với metric và runtime của cùng nguồn. [K1+ scale](../v28/K1PLUS_SCALE_VERDICT.md), [coverage và support](CHUNK_COVERAGE_FIGURE.md).

Contrast này bao gồm các hệ quả đi kèm chính sách: số chunk được encode, model calls, carry, stitch và export. Nó chưa tách riêng ảnh hưởng của zero padding khỏi các thành phần ấy. Runtime cũng giữ thứ tự arm và first-call effects của protocol, không là benchmark phần cứng với nhiều lần chạy độc lập. Do đó không diễn giải gain thành một định luật rằng bỏ chunk cuối luôn cải thiện mọi pipeline. Sửa clock geometry và dừng chunk dư là hai can thiệp khác nhau; upstream PR5 đã có phần geometry trước SC203. [Phương pháp](PAPER_METHODS_DRAFT.md), [prior art](../v27/UPSTREAM_PRIOR_ART.md).

K3 bổ sung một phân biệt quan trọng: tăng support giải mã không tự bảo đảm chất lượng ở đuôi. Raw full/last3 không đạt WIN, dù whole FAD ở bảng phụ giảm. Aligned last3 ViSQOL chỉ có 37/56 nguồn vì 19 cửa sổ không còn đủ độ dài sau alignment; INCONCLUSIVE ở đây giữ nguyên thiếu evidence, không phải xác nhận không có effect. Pooled common vẫn INCOMPLETE và không được thay bằng một kết luận trên subset. [K3](K3_SCALE_VERDICT.md).

## Gain nhỏ cần giữ trade-off và miền đo

K2, K5 và K7a đạt quy tắc WIN nhưng không cho cùng một loại lợi ích. K2 tăng hai primary whole metrics với runtime tăng. K5 tăng ViSQOL rất nhỏ trong khi FAD xấu đi, dù vẫn nằm trong biên không kém hơn, và runtime tăng. K7a chỉ đạt superiority ở PQ trên các cửa sổ blend của proxy; CI ViSQOL và runtime cắt 0. Những khác biệt này cần đi cùng nhãn WIN, vì nhãn đó không có nghĩa mọi metric đều tốt lên hoặc người nghe sẽ thích đầu ra hơn. [K2](K2_SCALE_VERDICT.md), [K5](../v28/K5_SCALE_VERDICT.md), [K7a](K7A_SCALE_VERDICT.md).

Ở K7a, L10 ghi decoded chunks trong vùng wall_s còn N10 không ghi; cả hai vẫn encode carry. Delta runtime đo đường chạy đã khóa và chứa chênh I/O, không đo riêng chi phí conditioning hoặc một fast path đã bỏ encode. Không có cơ sở báo speedup, trừ I/O khỏi số đã đo hoặc dựng CI điều chỉnh sau outcome. Gain PQ cũng không định vị lỗi ở transformer nói chung. [Đối chiếu source và flags](../../outputs/v29/provenance/k7a_runtime_scope_reading.json).

PQ dự đoán production quality; ViSQOL là metric dự đoán theo recipe và support cụ thể. Các target ngắn được dùng theo contract thực thi, nhưng chưa có validation cảm nhận riêng cho miền đó. FAD đo khoảng cách ở mức cohort; ghép cặp và giữ cùng cỡ mẫu không tự loại finite-sample bias. Nghiên cứu không có human listening hoặc detector robotic đã validate, nên hiệu ứng metric được giữ đúng đơn vị và phạm vi, không đổi thành preference hay bằng chứng giảm robotic. [Phạm vi metric đã đọc](LEARNING_v29.md), [numerical reproducibility](../v28/NUMERICAL_REPRODUCIBILITY.md).

## Localisation chưa nhận dạng được tầng gây lỗi

Câu hỏi ưu tiên về vocal được kiểm tới điều kiện dùng separator như một công cụ đo. Chỉ Mel-Band RoFormer qua TRAIN screen; HTDemucs và SCNet-small không qua native-resum maximum đã khóa. Vì chưa đủ hai separator đạt, các contrasts Sep(Cv)−Sep(C) và Sep(S)−Sep(Cv) trên test chưa được thực thi. Verdict SEPARATOR_FLOOR_TOO_HIGH phải đọc cùng subreason TRAIN_SELECTION_INSUFFICIENT: nó không phải phép đo cho thấy sàn lỗi trên test cao, cũng không xác nhận VAE hoặc transformer là nguyên nhân. [Localisation report](LOCALISATION_REPORT.md), [ruling test](TEST_SUBSET_RULING.md).

Với accompaniment được định nghĩa bằng residual, tổng hai stems đúng mixture theo phép dựng ngay cả khi vocal ước lượng sai. Với native stems, sai số tổng vẫn chỉ phản ánh mixture fidelity. Đồng thuận giữa các separator là điều kiện kiểm độ bền hữu ích nhưng không loại shared bias hoặc biến pseudo-reference thành true stem. Vì vậy thay threshold, ép mixture consistency hoặc chọn thêm separator sau outcome sẽ trả lời một thiết kế khác. Vòng hiện tại giữ nguyên kết quả TRAIN và không mở test. [Learning về pseudo-reference](LEARNING_v29.md), [prereg](PREREG_LOCALISATION.md).

V0 và v29 trả lời hai câu hỏi riêng. V0 loại tuyến split-before-codec đã thử theo degraded pseudo-vocal point gate; gain ở mix không thay điều kiện đó, còn CI PQ cắt 0 không xác nhận harm. v29 kiểm khả năng dùng separation để định vị và chưa qua điều kiện đo. Hai kết quả không chứng minh vocal separation nói chung vô ích. Đề xuất xử lý vocal riêng qua codec hoặc thêm điều kiện stem-aware vẫn chỉ là hướng cho một nghiên cứu TRAIN/fresh độc lập nếu có bằng chứng phân biệt được hai tầng; chưa có cơ sở chọn một hướng từ vòng này. [V0](../v28/V_TRACK.md), [bước tiếp chưa chạy](LOCALISATION_REPORT.md).

## Kết quả âm giới hạn từng giả thuyết đã thử

K6 KILL chỉ loại cấu hình oracle clean-first reference dưới headroom gate đã khóa, không là upper bound cho mọi cách conditioning. K7b NULL giữ bằng chứng primary PQ và ViSQOL giảm trên proxy; nó không phải equivalence và không bác bỏ A²SB, vốn khác representation và thuật toán. K4 exploratory INCONCLUSIVE không được dùng để kết luận mọi lỗi biên đều vắng mặt. Mỗi verdict gắn với contrast, cohort và endpoint riêng; không gộp chúng thành một kết luận chung về codec, transformer hoặc latent fusion. [K6](../v28/K6_PILOT_VERDICT.md), [K7b](K7B_SCALE_VERDICT.md), [A²SB](../v26/learn/K7_PRIOR_ART_UPDATE.md), [K4](../v27/K4_POSITION_REPORT.md).

Giữ các kết quả âm cạnh gain giúp phân biệt việc đạt quy tắc quyết định với câu hỏi cơ chế còn chưa giải đáp. NULL không thay cho phép chứng minh tương đương; INCONCLUSIVE không thay cho kết quả âm đủ evidence; KILL theo pilot không chứng minh một họ phương pháp không thể hữu ích. Các nhãn này cần đọc cùng effect, CI, missingness và lý do gate. [Chỉ mục verdict](PAPER_EVIDENCE_INDEX.md).

## Phạm vi thống kê, dữ liệu và khả năng tổng quát

Đơn vị resampling là nguồn. K1+ dùng đủ 64 nguồn gồm pilot 16; các scale có selection dùng confirmation 56 loại selection 8 nhưng giữ confirmation 8 đã quyết định mở scale. CI source-bootstrap pointwise mô tả cohort cuối theo estimator đã khóa; chưa được hiệu chuẩn conditional hoặc family-wise cho chuỗi lựa chọn, continuation và OR endpoints. Không dùng số cửa sổ hoặc số hàng registry làm tăng n, và không gọi toàn bộ confirmation 56 độc lập với quyết định pilot. [Phương pháp](PAPER_METHODS_DRAFT.md).

Các nguồn K thuộc official TRAIN; fresh chỉ mô tả lịch sử tuyển chọn SC203, không chứng minh model chưa gặp chúng khi huấn luyện. Proxy K7 ghép degraded variants của cùng excerpt, không phải nhạc liên tục tự nhiên. AudioSR chỉ hoàn tất cost probe: reserved-memory vượt gate đã khóa, không OOM, chất lượng chưa đo. Pattern chunk dư trong code của model thứ hai tạo một câu hỏi có cơ sở về generality, chưa tạo replication chất lượng. [AudioSR](AUDIOSR_COST_VERDICT.md), [K7a](K7A_SCALE_VERDICT.md).

Provenance ghi package, cohort, evaluator, source hashes và kết quả cùng exact ref; những liên kết đó giúp kiểm claim và phát hiện lệch snapshot. Chúng không khắc phục bias của pseudo-reference, xác nhận validity cảm nhận hoặc biến lịch sử Git thành đăng ký trước qua registry độc lập. Tương tự, numerical parity trên một fixture không bound sai số toàn cohort hoặc mọi backend. [Chronology](../../outputs/v29/provenance/k7_protocol_chronology_verified.json), [ruling numerical](../v28/NUMERICAL_REPRODUCIBILITY.md).

## Đóng góp hiện tại và khoảng trống của bài

Bằng chứng mạnh nhất hiện tại là can thiệp chính sách dừng có đối chứng trong một implementation và báo cáo các trade-off cùng kết quả âm. Clock geometry của upstream PR5, stepwise audio consensus của A²SB và thảo luận latent artifacts/segment consistency trong SonicMaster được credit như prior art. Phần thảo luận này không nhận các ý tưởng đó là mới và không suy tính mới chỉ từ việc hoàn tất các job. [Mở đầu và prior art](PAPER_INTRO_DRAFT.md).

Framing phù hợp là audit pipeline trong miền đã kiểm. Attribution vocal, generality ngoài setup và ý nghĩa cảm nhận vẫn chưa được hỗ trợ; do đó đánh giá NOT_READY_FOR_TARGET_SUBMISSION giữ nguyên. Các khoảng trống là giới hạn khoa học của evidence hiện có, không phải lý do mở arm/model/cohort mới hoặc nới gate sau outcome. Một bản thảo đầy đủ hơn về diễn giải giúp người đọc đánh giá đúng kết quả, nhưng không tự nâng mức đóng góp lên A*/A hoặc Q1/Q2. [Paper decision](../v28/PAPER_DECISION.md), [readiness](PAPER_READINESS.md).
