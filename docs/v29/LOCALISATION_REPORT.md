# Localisation v29b — residual mode đang thực thi

Cập nhật 2026-11-19T06:02:50.524228+00:00. Chưa có verdict test mới: **PENDING_TEST60_RESULTS**. Ba separator được nhận theo [ruling v29b](REQUEST_v29b.md), receipt metadata [residual selection](../../outputs/v29/provenance/train_selection_residual_v29b.json). Native vocal giữ nguyên; accompaniment=mixture−vocal. Resum NOT_APPLICABLE_IDENTITY không là bằng chứng stem accuracy.

[Chẩn đoán TRAIN1592523](TRAIN_OUTLIER_1592523.md) đã hoàn tất từ output cũ, không rerun model. Gate C thất bại chủ yếu kèm DC offset; C không vượt ngưỡng clipping đã kiểm. Không loại nguồn hoặc tune test. [Native FAIL lịch sử, nguyên nội dung](LOCALISATION_NATIVE_MODE_APPENDIX.md) giữ SEPARATOR_FLOOR_TOO_HIGH / TRAIN_SELECTION_INSUFFICIENT dưới native mode; đây không phải verdict test residual.

Cohort60 và hashes giữ nguyên: 48 vocal+12 no-vocal, sáu nhóm, X/C/Cv/V/S; prefix1320960. [Prereg và deviation](PREREG_LOCALISATION.md) giữ thresholds consistency/leakage/monotonicity/cost, metrics, same-source stratified bootstrap10000/seed20261118, ≥2/3 separators/veto/alignment và metric agreement. F8 trống, nguồn test khác không chạm.

Staging cùng owner `aajayagh/sc203-v29-test-stage-r1` đã COMPLETE và kiểm metadata/hash tại 2026-11-19T06:12:14.683125+00:00. Scorers core và supplement dùng cùng cohort/support; chỉ aggregate đủ cohort mới được verdict. A=Sep(Cv)−Sep(C), B=Sep(S)−Sep(Cv), separator floor: **chưa có số test**. Không điền0 hoặc suy từ TRAIN. Không có true stems; nhãn HTDemucs tự động và pseudo-reference có bias.

Cập nhật 2026-11-19T06:33:48.172736+00:00: HTDemucs/SCNet test60 COMPLETE/verified; Mel r2 RUNNING, r1 ERROR metadata đã giữ. [Hợp đồng scorer/aggregate](LOCALISATION_IMPLEMENTATION.md) khóa trước outcomes; chưa có số A/B/F hoặc test verdict.
