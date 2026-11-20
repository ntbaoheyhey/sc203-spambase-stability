# Deviations và đính chính diễn giải v32

## C1-D001 — 2026-11-20T03:26:24.141072+00:00: phạm vi tái lập FAD, không thay phân tích

C3-007/008/009 tại `0f4f5e376a1b105246555c4dab3058d8c6cdcbad` xác nhận ba point K1 raw/H1 raw/H1 aligned khác số C1 ngoài tolerance tương đối đã khóa bằng SVD độc lập và phép tính covariance thứ ba. CI của bốn mode vẫn MATCH_WITHIN_MC, NI upper PASS; không có bằng chứng gate thay đổi trong phạm vi đã kiểm. [Receipt C1](../../outputs/v32/provenance/c3_fad_findings_intake.json), [bảng đối chiếu](C3_FAD_INTAKE.md).

Mô tả estimator được bổ sung: float64, covariance ddof1, đối xứng hóa trước eigendecomposition và cutoff `10*eps64*d*max(lambda_max,1)` cho mỗi căn ma trận PSD. Eigenvalues dưới cutoff bị đặt0. Đây là cutoff trong implementation gốc, không phải tolerance của phép kiểm C3. Formula Gaussian FAD và lựa chọn số học không được gọi là trùng mọi machine point.

C3 diagnostic dùng cutoff quan sát đã tái lập H1 aligned; K1 raw/H1 raw chưa chẩn đoán xong. Đây là phần giải thích số học, không là independent statistical evidence hay sửa phương pháp để làm PASS. C1 giữ mọi point/CI/result/verdict gốc, gắn nhãn pinned estimator trong phần prose có cập nhật và trình bày số C3 riêng. Không thay gate, margin, estimator, seed, cohort, tolerance hoặc completed report/PDF; không rerun nghiên cứu K/H.

Phạm vi thay đổi là documentation/intake sau outcome. Không claim full independent five-gate WIN, causal/perceptual benefit hoặc bias đã loại bỏ. Receipt source AST/hash được ghi riêng; không thực thi hàm số học trên Mac.

## Bổ sung C1-D001 — 2026-11-20T03:39:16.111918+00:00: đủ ba cutoff diagnostics

C3-011 tại `ca4be529ae126259dccb36ec2cb973b28c5c7c17` đã bổ sung K1 raw và H1 raw; cả ba mode tái lập point C1 với cutoff gốc. C1 kiểm input/source/output hashes và remote private-v1/source của hai job mới. [Receipt](../../outputs/v32/provenance/c3_cutoff_and_N_intake.json). Ba independent point MISMATCH và bốn CI MATCH_WITHIN_MC/NI upper PASS giữ nguyên; diagnostic không thay clean-room evidence hoặc chứng nhận coverage/full five-gate WIN. Không sửa report/PDF, estimator, tolerance, cohort, seed hay verdict. Các dòng pending phía trên ghi đúng snapshot ban đầu.

## C1-D002 — 2026-11-20T04:11:23.596066+00:00: sửa temporal source assertion

Review session84338 thoát1 trước khi tạo receipt vì yêu cầu source tại intake revision bằng source tại submission cũ. C3 đã sửa URL Armadillo giữ checksum cho job waveform khác; raw Mel/KL frozen package không đổi. C1 kiểm source/hash/AST đúng submission, ghi riêng diff revision trong [receipt](../../outputs/v32/provenance/c3_robustness_c4_intake.json). Không nới parity/tolerance hoặc sửa lane/package/result.

## C1-D003 — 2026-11-20T04:11:23.596066+00:00: in nhầm embedded historical metadata

Khi tìm subtype trong cached auto_s15.py, tìm kiếm rộng đã in literal cases kèm author-provided content-score fields. Không chạy evaluation hoặc dùng metadata đó cho selection/tuning/exclusion; không khẳng định test pristine. Các bước sau chỉ dùng AST export contract. [Disclosure và scope](H6_EXPORT_COMPATIBILITY.md); không mở F8 hoặc thay cohort.

## C1-D004 — 2026-11-20T04:34:28.414804+00:00: sửa vị trí nguồn trong review FAD C4

Lần review dở trước đó dừng ở `KeyError: psd_sqrt` vì tìm trực tiếp định nghĩa hàm trong `distribution_fad.py`. Worker thực tế gọi `pinned_engine` trên `paired_metrics.py` được giải nén từ `c1_sources.json`. C1 sửa reviewer: kiểm payload SHA, đủ19 file hashes, call-site AST rồi hai function ASTs so với nguồn H1 gốc. [Receipt PASS](../../outputs/v32/provenance/c4_fad_cli_sep_intake.json). Không import/thực thi hàm trên Mac, không sửa lane, estimator/tolerance/output hoặc verdict; không Kaggle attempt mới.
