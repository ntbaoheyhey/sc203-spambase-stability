# H1 — structural verdict đủ64; so chất lượng PR5 đang chấm

Ngày19/11/2026. [Prereg](prereg/H1.md) giữ bốn arm khái niệm trên TRAIN64 tái dùng, không fresh confirmation. Hai câu hỏi phải báo riêng.

**PR5+K1+ so PR5: NULL_STRUCTURAL_IDENTICAL_PLAN trong miền input1323000 samples.** Đủ bốn job inference, mỗi job16 nguồn, đã COMPLETE và kiểm metadata/hash. Mọi nguồn có starts[0,880640] ở cả PR5 và strict native-coverage stop; P5K1 alias nguyên waveform/record P5 như khóa trước outcome. [Bằng chứng toàn64 và pins](../../outputs/v30/provenance/h1_structural64_verified.json). Đây là đồng nhất cấu trúc của hai execution plans, không phải kiểm định equivalence bằng metric, không có hai quan sát độc lập, không suy ra mọi độ dài đều như nhau. Không có thêm gain hoặc speedup từ việc áp cùng stop ở miền30s này.

**PR5 so baseline: INCOMPLETE_AGGREGATION.** Chưa có full64 aggregate, nên chưa có verdict chất lượng. Scoring decision dùng lại baseline/K1+ waveforms, thêm PR5 và common support1320960, aligned intersection mới. Đủ64 rồi aggregate paired bootstrap10000/seed20261119, tail superiority và đủ năm whole NI theo prereg. Không nhận các score từng phần làm verdict.

Exact upstream PR5 head `cdf43061f2474e54ec91bd0b4903eb3e5d15a229`; giữ credit clock fix của upstream. PR5 trả đủ1323000 samples; scoring common bỏ2040 mẫu ngoài support chung, nên chưa chứng minh chất lượng toàn input hoặc khắc phục shortfall của K1+. Adapter giữ final unused carry encode; baseline lịch sử thiếu hardware pins. Runtime, khi có, chỉ mô tả đường thực thi đã đo, không claim hardware-matched speedup hoặc riêng chi phí clock.

K1+ WIN64 và các K khác không đổi; H2 sẽ kiểm miền độ dài riêng. Localisation test60 vẫn ưu tiên1. F8 trống, readiness NOT_READY_FOR_TARGET_SUBMISSION.

Tiến độ 2026-11-19T09:01:30.004985+00:00: 9/16shards scoring COMPLETE/verified; đủ16packages đã commit, dispatcher tiếp tục. Chưa đủ64/aggregate, chưa quality verdict.

Tiến độ 2026-11-19T10:04:37.906979+00:00: Scoring14/16verified; chưa aggregate64, chưa quality verdict. [Snapshot](../../outputs/v30/provenance/resume_progress_20261119T1005Z.json).

Tiến độ 2026-11-19T17:22:44.098285+00:00: đủ 16/16 scorer đã verified; exact ref aajayagh/sc203-v30-h1-aggregate-r1 RUNNING. [Snapshot trước proof Apollo p1](../../outputs/v31/provenance/progress_20261119T172124Z.json), [proof Apollo p1](../../outputs/v30/provenance/v30-h3-apollo-score-p1-r1_verified.json), [audit exact refs](../../outputs/v31/provenance/wake_reconcile_20261119T171914Z.json).
