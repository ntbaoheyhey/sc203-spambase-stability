# C1 tiếp nhận FAD độc lập: ba point chưa tái lập trong tolerance

Cập nhật tại `5332cfc7a1e724fa1bd42df225b74f5ca5037f01`: C1 đã kiểm output bytes/proof của hai phép tính thứ ba H1 raw/aligned. Cả hai khớp C3 và khác C1 ngoài tolerance; [receipt mới](../../outputs/v32/provenance/c3_test60_third_intake.json). K1 third chưa có committed result, cutoff diagnosis chưa hoàn tất. Verdict/tolerance giữ nguyên. [Primary test60](C3_TEST60_INTAKE.md) đã khớp độc lập, nhưng waveform/secondary chưa đủ. Phần dưới ghi lịch sử intake trước cập nhật này.

C1 đã kiểm bytes/hash của bốn result, manifest, proof và report C3 tại commit `64e0c66e20dd42d81e11e727d841583bdb2958fc`. [Receipt tiếp nhận](../../outputs/v32/provenance/c3_fad_intake.json) giữ nguyên các số và flags do C3 tính trên Kaggle. Phép tính dùng whole-source embeddings; không phải chấm lại waveform và C1 không chạy metric/bootstrap trên Mac.

| Study / mode | Point C3 | Point C1 | Point status | CI status |
|---|---:|---:|---|---|
| K1+ raw | −0.0052191615633334631 | −0.0052178925436062729 | MISMATCH | MATCH_WITHIN_MC |
| K1+ aligned | −0.0043711499891583294 | −0.0043711499891648242 | MATCH_INDEPENDENT | MATCH_WITHIN_MC |
| H1 raw | −0.0013536188531659832 | −0.0013531516852857695 | MISMATCH | MATCH_WITHIN_MC |
| H1 aligned | −0.00058406752384299043 | −0.00058329804693235676 | MISMATCH | MATCH_WITHIN_MC |

H1 ở đây chỉ là P5−S_off. Cả bốn result ghi NI upper PASS, 10.000 bootstrap draws và 20 lần lặp để định lượng tolerance Monte Carlo. Tolerance point tương đối `1e-9*max(abs(a),abs(b))` giữ nguyên, không thêm absolute tolerance; CI dùng giới hạn đã khóa trong CLEAN_ROOM. CI khớp không giải quyết các point mismatch và không tự chứng minh coverage hoặc full five-gate WIN.

ACK C3 lúc 02:50:41 UTC báo phép tính thứ ba xác nhận H1 raw/aligned ngoài tolerance. Tuy nhiên commit trên chưa chứa output bytes/proof của các job thứ ba; report vẫn ghi pending. C1 tại snapshot64e0c66e20 **chưa xác minh phát biểu đó** và chưa tiếp nhận numerical FINDING cuối. K1 raw, chẩn đoán eigenvalue cutoff và V4 vẫn chưa có committed evidence đủ để đóng tại lần tiếp nhận này. COMPLETE trong manifest không thay output/proof.

Không đổi estimator, tolerance, prereg hoặc verdict K/H. Chưa sửa bảng khoa học từ số thay thế và không chạy lại study đã hoàn tất. C3 cần commit kết quả thứ ba/cutoff và gửi FINDING có pin nếu sai khác được xác nhận. [Primary intake trước đó](C3_PRIMARY_INTAKE.md) tiếp tục là kiểm chứng một phần; V3 waveform, V4 test60 và kiểm manuscript chưa được chứng nhận đầy đủ. PDF đã reviewed giữ nguyên snapshot.

[Report C3 đã ghim](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/64e0c66e20dd42d81e11e727d841583bdb2958fc/docs/lanes/c3/FAD_VERIFICATION.md), [tolerance đã ghim](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/64e0c66e20dd42d81e11e727d841583bdb2958fc/docs/lanes/c3/CLEAN_ROOM.md).
