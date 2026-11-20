# Gói chuẩn bị F8 — DRAFT_G3_FREEZE_F8_PENDING

Bổ sung H6: [identity metadata đầy đủ](../v32/H6_IDENTITY_ADDENDUM.md) đã đối chiếu1.000source/7.000item tại revision đãpin và1.894shard hashes. Inventory cache798source/5.586item khớp toàn bộ;202source/1.414item chưa có trong17cặp cache không đồng nghĩa thiếu trên Kaggle. Chưa waveform/reference bytes, exact-config reuse, final protocol/FREEZE/F8; không official package. PDF v32 giữ snapshot prose trước bổ sung này.

Ngày19/11/2026, cập nhật20/11. Gói này chuẩn bị quyết định của nhóm cho Bài A; **chưa xin thực thi ngay**. Chưa có G3 PASS, `docs/v25/FREEZE.md` hoặc F8 được điền. H1 full64 đã verified (PR5−baseline WIN, incremental structural NULL); H3 full16 đã COMPLETE nhưng hai ứng viên đều quality NULL, không có replicated quality benefit. Lựa chọn cuối, protocol và tổng budget vẫn chưa chốt. `m1_freeze.json` là detector freeze, không phải method freeze. [Prereg H6](prereg/H6.md), [snapshot ứng viên và pins](../../outputs/v30/f8/candidate_plan.json), [script kiểm metadata](../../scripts/v30/f8_readiness.py).

Cập nhật v32: B do C2 là paper chính, nên gói A này giữ DRAFT và chưa đại diện final method của bài chính. H2-Q đã WIN_SHORT_GRID full16×6 nhưng không mở G3/FREEZE/F8 hoặc thay baseline table. C1 phối hợp scope cuối sau protocol của C2 và findings của C3; không thêm official job. [Quyết định](../v32/DECISIONS.md).

[Audit metadata v32](../v32/H6_METADATA_AUDIT.md) xác nhận17 cặp cases/stage đã cache:5586 item riêng/798 nguồn,7 item/nguồn; không ambiguous item→source. Chưa đủ chứng nhận danh sách1000/7000, chưa kiểm exact-config reuse; một cases benchmark thiếu companion manifest cục bộ. Audit chỉ định danh/hash, không mở waveform hoặc dùng score fields. Các gate bên dưới giữ nguyên.

## Cấu hình ứng viên cụ thể

K1+ S_on: engine FP32, VAE mode, Euler10, guidance1, seed0, given prompt, input_gain=none, clamp=true, official stitch, nominal chunk1323000/stride882000, skip_redundant=true, FLOAT export. Giữ valid support1320960; 2040 zero-fill ngoài support được báo riêng. Không thêm K2/K5/K7 chỉ vì chúng có WIN nhỏ. Snapshot này pin code hiện hành; không giả rằng phương pháp cuối đã được chọn qua G3.

Các comparator đã có triển khai/pins để đưa vào final freeze: S_off với duy nhất stop=false; PR5 exact headcdf43061f2474e54ec91bd0b4903eb3e5d15a229 cùng adapter H1; degraded X, VAE-only V, clean reconstruction Cv và clean C. PR5 giữ final unused carry/export contract đã khai báo. Baseline lịch sử thiếu hardware pin nên không đưa so runtime lịch sử vào claim matched hardware. Các baseline rộng hơn theo v25j §4.7 (DSP, best Phase A, codec/prior-art nếu tương thích) cần chốt inclusion/exclusion có lý do trên TRAIN trước FREEZE; gói này chưa tự nhận bảng baseline đã hoàn chỉnh.

## Phạm vi và bảng đầu ra dự kiến

Một evaluation của frozen method và frozen baselines trên toàn bộ1000source×7variant=7000clips. Không mở waveform ngoài test60 trước F8. Test đã được xem trong run7000/panel192; subset60 chỉ localisation, không pristine confirmation. Freeze cuối phải pin exact1000source/7000item list, source/variant/reference mapping và mọi artifact được phép reuse. Dữ liệu COMPLETE phù hợp exact config được reuse theo hash; không tự chạy lại để có receipt mới.

[SonicMaster v5, Table3/§5.1](https://arxiv.org/html/2508.03448v5#S5) dùng FAD-CLAP, KL (display×1000), Mel-SSIM và Audiobox Production Quality. SC203 giữ evaluator đã pin; thêm ViSQOL theo v25j. Bộ ears chỉ được dùng nếu adopted pair đã frozen; M1 hiện0adopted nên ghi NA kèm lý do, không nâng single-family thành validation. Không nghe bằng tai.

Các bảng cần freeze: (T1) whole scores/CI theo arm và Single/Double+Triple/All; (T2) paired S_on−S_off, P5−S_off và S_on−P5, cùng head/tail đã khóa; (T3) per-degradation/vocal-class mô tả và missingness; (T4) inference/runtime/memory/quota, hardware/setup riêng; (T5) failure/shortfall/NA và test-exposure disclosure. Không nhận bảng snippet thành full-song natural evaluation. Quy tắc mapping bảy variants sang Single/Double+Triple, reference multiplicity của FAD và các contrast/gates cuối phải được pin trong FREEZE, không suy ra chỉ từ tên Table3.

Bootstrap dự kiến giữ10000source draws/seed20261117, mọi7variants của một source đi cùng nhau, cùng indices cho các arm. Không lấy7000clip làm7000nguồn độc lập. FAD tính ở collection level với reference/candidate/baseline bindings và full draw coverage; không mean per-source FAD. CI pointwise và hiệu chỉnh family phải ghi riêng; H5 hồi cứu không tự cung cấp FWER cho final protocol. Không đổi margin K theo test.

## Compute để nhóm xét

Planning anchors từ aggregate K1+ đã đo trên TRAIN64: S_on mean6.1234543967s/source, S_off11.3571988272s/source, gồm pipeline/export; model setup báo riêng. Nếu cùng tốc độ/hardware và phải infer toàn7000, các hạng chi phí là `7000×6.1234543967/3600` và `7000×11.3571988272/3600` worker-GPU-hours. Đây là phép ngoại suy kế hoạch, không benchmark final hoặc bảo đảm quota; thiếu historical hardware pin khiến không dùng nó làm so tốc độ. PR5 dùng mean H1 đã verified11.9061753066s/source, nên hạng dự toán là `7000×11.9061753066/3600`; V/Cv/setup/transfer/recovery được cộng riêng. Reuse hợp lệ sẽ giảm compute, không giảm số item phải kiểm.

Scoring mới là hạng lớn: decision scorer K1+ bốn nguồn mất37–57phút theo receipt cũ. Nếu workload final bằng package đó,7000clips tương ứng1750packages×[37,57]phút CPU-session time, chưa FAD/bootstrap hoặc thêm PR5/baseline. Không lấy đây làm upper bound của protocol nhiều arm. Cần chốt tổng dự toán sau final baseline list, kiểm quota live của từng owner; tối đa2GPU/5CPU gồmQUEUED, locality/no-duplicate/private giữ nguyên. Gói còn thiếu total budget, không ghi số tổng giả.

## Chạy đúng một lần và điều kiện mở

Trước admission: G3 receipt PASS và committed FREEZE chứa code/config/weights/evaluator/cohort/analysis/tables; F8 do nhóm điền và tham chiếu đúng hash FREEZE; exact-ref inventory; ledger một evaluation với mọi shard/ref/attempt. Dispatcher duy nhất kiểm từng ref trước submit. Sau COMPLETE không chạy lại. Recovery chỉ khi platform failure có evidence, cùng bytes/config/source/seed/support, ghi nguyên failure; không đọc kết quả rồi đổi thiết kế.

Script hiện tại chỉ đọc snapshot/pins, không tạo ledger hoặc job. Nhóm có thể xét scope/cost assumptions trong gói này; quyết định thực thi chỉ có nghĩa khi G3/FREEZE/budget được hoàn chỉnh. Các phần thiếu được giữ hiển thị để không nhầm chuẩn bị H6 với quyền chạy official test.

Cập nhật20/11/2026: snapshot candidate_plan.json giữ nguyên chronology và pins trước H1. Script metadata phân biệt danh sách thiếu lịch sử với current_train_evidence đã kiểm hash; H1 và H3 không còn thiếu kết quả. H3 COMPLETE không có nghĩa generality quality PASS: formal POLICY_CLASS_OBSERVED_QUALITY_MIXED bao gồm AudioSR/Resemble đều NULL và Apollo structural NULL. Điều này không chọn lại candidate/comparator, mở G3/F8 hoặc tạo official package; mọi thiếu hụt final protocol/budget vẫn giữ. [H1 report](H1_REPORT.md), [H3 report](H3_REPORT.md).

## Bổ sung kiểm source export

H6 có một khác biệt export contract trong cached source: PCM_16 so với candidate snapshot FLOAT. Chưa live runtime/output-byte proof, không whole-cohort ruling hoặc quyền reuse/recompute; F8 trống. [Audit nguồn](../v32/H6_EXPORT_COMPATIBILITY.md). Không sửa candidate snapshot hoặc hợp thức hóa conversion của output lịch sử; final freeze cần binding đúng bytes/config đãđược phép.
