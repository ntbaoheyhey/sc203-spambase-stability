# Localisation v29b — đủ ba inference, đang chấm test60

Cập nhật19/11/2026, sau lần tiếp tục của người dùng. Chưa có verdict test: **PENDING_TEST60_RESULTS**. Ba separator được nhận theo [ruling v29b](REQUEST_v29b.md), receipt metadata [residual selection](../../outputs/v29/provenance/train_selection_residual_v29b.json). Native vocal giữ nguyên; accompaniment=mixture−vocal. Resum NOT_APPLICABLE_IDENTITY không là bằng chứng stem accuracy.

[Chẩn đoán TRAIN1592523](TRAIN_OUTLIER_1592523.md) đã hoàn tất từ output cũ, không rerun model. Gate C thất bại chủ yếu kèm DC offset; C không vượt ngưỡng clipping đã kiểm. Không loại nguồn hoặc tune test. [Native FAIL lịch sử, nguyên nội dung](LOCALISATION_NATIVE_MODE_APPENDIX.md) giữ SEPARATOR_FLOOR_TOO_HIGH / TRAIN_SELECTION_INSUFFICIENT dưới native mode; đây không phải verdict test residual.

Cohort60 và hashes giữ nguyên: 48 vocal+12 no-vocal, sáu nhóm, X/C/Cv/V/S; prefix1320960. [Prereg và deviation](PREREG_LOCALISATION.md) giữ thresholds consistency/leakage/monotonicity/cost, metrics, same-source stratified bootstrap10000/seed20261118, ≥2/3 separators/veto/alignment và metric agreement. F8 trống, nguồn test khác không chạm.

Staging cùng owner `aajayagh/sc203-v29-test-stage-r1` đã COMPLETE và kiểm metadata/hash tại 2026-11-19T06:12:14.683125+00:00. Scorers core và supplement dùng cùng cohort/support; chỉ aggregate đủ cohort mới được verdict. A=Sep(Cv)−Sep(C), B=Sep(S)−Sep(Cv), separator floor: **chưa có aggregate đủ cohort để báo số test**. Không điền0 hoặc suy từ TRAIN. Không có true stems; nhãn HTDemucs tự động và pseudo-reference có bias.

HTDemucs, SCNet và Mel r2 đều COMPLETE/verified, mỗi model đủ60 nguồn×5 phiên bản×2stems. Mel r2 kiểm69 output hashes; r1 ERROR metadata giữ nguyên. [Index inference niêm phong](../../outputs/v29/provenance/test_inference_index.json) đã commit `cb7e2d706f`, sau [Mel proof](../../outputs/v29/provenance/v29-test-melband-kj-r2_verified.json).

[Hợp đồng scorer/aggregate](LOCALISATION_IMPLEMENTATION.md) khóa trước outcomes. 30 core×2 nguồn và60 supplement×1 nguồn chuẩn bị theo [mapping sáu owner](../../outputs/v29/provenance/scoring_account_plan.json), batch6 commit trước admission. Các job đầu đã được dispatcher duy nhất submit; giữ inference owneraajayagh và private input grants đã duyệt. Sáu bundle cùng owner với scorers, aggregate nthkhanh chỉ khi đủ90 proof. Chưa có aggregate A/B/F đủ cohort hoặc test verdict; không chọn/tune từ score từng phần.


Tiến độ hiện hành 2026-11-19T16:49:36.054755+00:00: core11/30 và supplement60/60 verified; bốn supplement bundles COMPLETE/verified, hai core bundles chưa đủ dependency. Core10RUNNING/9PREPARED theo mapping, không đổi routing hoặc verdict từ subset. [Snapshot](../../outputs/v31/provenance/progress_20261119T165450Z.json).

Các mốc dưới đây là lịch sử.


Tiến độ 2026-11-19T09:01:30.004985+00:00: đủ90packages theo mapping,49packages thiếu đã được chuẩn bị/commit9lô. Core {'RUNNING': 2, 'PREPARED': 28}; supplement {'COMPLETE': 26, 'RUNNING': 9, 'SUBMITTED': 4, 'PREPARED': 21}. Đã kiểm0/30core và26/60supplement; chưa full-cohort aggregate.12core r1 ERROR do parent thư mục tạm trước metric;8r1 superseded trước submit, giữ toàn bộ evidence. Remedy1 tạo parent trước Extras, không đổi metric/gate; mapped attempts ở core_scoring_attempts.json. Không lập verdict từ subset. [Inventory](../../outputs/v30/provenance/resume_scoring_inventory.json).

Tiến độ 2026-11-19T10:04:37.906979+00:00: Core0/30, supplement52/60 verified; chưa đủ90proof và sáu bundle, chưa test verdict. [Snapshot](../../outputs/v30/provenance/resume_progress_20261119T1005Z.json).
