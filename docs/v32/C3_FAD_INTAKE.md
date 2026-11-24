# C1 tiếp nhận ba sai khác điểm FAD đã xác nhận

Cập nhật 2026-11-20T03:39:16.111918+00:00, lane pin `ca4be529ae126259dccb36ec2cb973b28c5c7c17`. C3-007/008/009 giữ MINOR point MISMATCH dưới tolerance tương đối đã khóa; phép tính thứ ba vẫn khớp C3 SVD. C3-011 bổ sung đủ ba cutoff diagnostics; C1 đã kiểm input/source/result hashes, hai raw job được remote private-version/source readback. [Receipt cập nhật](../../outputs/v32/provenance/c3_cutoff_and_N_intake.json); [receipt third calculations trước đó](../../outputs/v32/provenance/c3_fad_findings_intake.json). Arithmetic trên Kaggle, không tính lại trên Mac.

| Study / mode | Point C1 gốc | Point C3 độc lập | Phép tính thứ ba |
|---|---:|---:|---:|
| K1 / raw | -0.0052178925436062729 | -0.0052191615633334631 | -0.0052191615632040111 |
| H1 / raw | -0.0013531516852857695 | -0.0013536188531659832 | -0.0013536188535460125 |
| H1 / aligned | -0.00058329804693235676 | -0.00058406752384299043 | -0.00058406752424611241 |

Ba phép tính covariance thứ ba đều khớp SVD độc lập C3, khác point C1 ngoài tolerance đã khóa. K1 aligned vẫn MATCH_INDEPENDENT theo [intake trước](../../outputs/v32/provenance/c3_fad_intake.json). Cả bốn CI MATCH_WITHIN_MC và NI upper PASS; H1 chỉ bao gồm P5−S_off. Bốn CI dùng 10.000 draws và phạm vi tolerance MC đã khóa, không xác nhận coverage hoặc toàn bộ five-gate WIN.

Cả ba diagnostic áp cutoff gốc đều tái lập point C1:

| Study / mode | Point diagnostic | Sai khác tuyệt đối với C1 do job ghi |
|---|---:|---:|
| H1 / raw | -0.0013531516852903769 | 4.6074255521943996e-15 |
| H1 / aligned | -0.00058329804693385556 | 1.4988010832439613e-15 |
| K1 / raw | -0.0052178925436062729 | 0 |

Đây là tái lập implementation đã quan sát, không phải evidence thống kê độc lập. Ba point MISMATCH so với SVD/third vẫn được giữ; không đổi chúng thành PASS bằng việc thay tolerance hoặc cutoff. Hai raw diagnostics còn pending trong snapshot trước nay đã có output/proof tại ca4be529ae.

Pinned `pinned_fad.py` có SHA256 `1254703c13b182adb00cce42bba755181cb0d40c93f146b050abbd9f2524e1be`; dùng sample covariance ddof1, float64 và cắt eigenvalues dưới `10*eps64*d*max(lambda_max,1)` trong cả hai matrix square roots. [Deviation và cách báo cáo](DEVIATIONS.md) phân biệt formula với lựa chọn số học. Số C1 trong report/machine artifact vẫn giữ nguyên, có nhãn pinned estimator; bảng trên báo số độc lập riêng. Không đổi estimator, tolerance, prereg, bootstrap, cohort, verdict hoặc rerender PDF đã reviewed.

[Primary test60](C3_TEST60_INTAKE.md) đã khớp tại5332cfc7a1; waveform/secondary và full manuscript audit vẫn chưa được chứng nhận. C3 commit mới chưa merge thêm vào C1; việc đọc evidence tại pin không vượt batching hai giờ/lane. [FINDINGS C3 tại pin](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/0f4f5e376a1b105246555c4dab3058d8c6cdcbad/docs/lanes/c3/FINDINGS.md).

Lịch sử intake được giữ ở [bốn FAD result](../../outputs/v32/provenance/c3_fad_intake.json) và [hai H1 third/test60](../../outputs/v32/provenance/c3_test60_third_intake.json); trạng thái K1 third pending trong các snapshot đó đã được cập nhật bằng receipt mới, không ghi đè evidence cũ.
