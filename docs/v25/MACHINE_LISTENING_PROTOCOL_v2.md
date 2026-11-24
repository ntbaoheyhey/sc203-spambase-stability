# Protocol machine-listening v2 — khóa16/11/2026 trước full40/W2

V1 tại MACHINE_LISTENING_PROTOCOL.md giữ nguyên. V2 kế thừa toàn bộ units/support, prompt nguyên văn, source bootstrap, gates, severity và attribution của v1, với các thay đổi dưới đây chỉ từ TRAIN pilot và v25j. Trạng thái DESIGN_LOCKED, chưavalidated.

1. Harmless PCM16: transport có headroom và inverse gain như learn/EARS_V2; không bỏ controls vì stem peak>1, khôngclip, không thay primary waveform. Log gain và quantizationerror; fixtures bắt lỗi overload.
2. PrimaryDSP E1–E9 giữv1. Mỗi full40 validation thêm `ViSQOL_shared_headroom` (learned-quality family), cùngdomain và three-disjoint-crops, independent recompute cả2orders. Pair đăngký E1/E2/E3/E4/E5/E6/E8/E9=primary+ViSQOL nếu cả2pass; E7 chưapair vìmono. MFCC/LPC chỉ là ứng viên, chưa chạy hoặc đượcadopt. Intelligibility/muted-subcode cầninjection/worker riêng trướclaunch, không suy từcodekhác.
3. Mỗi code trả AUC/CI95, hit@TRAIN10%FPR, selfFA, harmlessFA riêngC/Cv, validn, swaps và cross-artifact confusion. E1WORLDsham; codeskhácmatchedunmodifiedsubstrate. V1E9 result giữlịch sử; validationv2 là measurement mới, không xóa hoặc sửa verdict cũ.
4. ≥40validpaired sources trêncảC/Cv và đủcontrolsTRAIN mới xétADOPTED-ear; muốnconfirmed-code phải cópairkhácfamily quaTRAIN vàagreement W2 κ≥.40 hoặcSpearman≥.50. Singlefamily: scoredescriptive, present=NA. Không nới gate, không thửpair trênTEST rồichọn.
5. Cv-only firing chỉ cho codec presence khi cảhaiadoptedears đồngý, vớiτ fitC controls và matchedCv sensitivity đãđạt; thiếu/disagreement→NA. ReportFAcao làgiới hạn, khôngtựgọi codec thật chỉ vìmộttai fire.
6. PromptQwen section3v1 và4pilotIDs giữ nguyên; pilot≤80calls/3600s. Memory/schema/swap/selfchecks cầnPASS trướcfull; tốiđa1fixedretry,platformfailures riêng. Không chạytestPhaseT khiF8trống.
