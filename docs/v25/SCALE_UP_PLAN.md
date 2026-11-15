# Từ pilot đến paper — bản đầu v25i

Cả M02/M03/M05 đã **KILL trong full aggregate; chưa có WIN**. M02 có tín hiệu ViSQOL cần thiết tốt nhất so S (+0,0009305232; CI99,1667% [+0,0002766259;+0,0018009096]), nhưng thất bại full frontier và FAD noninferiority. Bản kế hoạch giữ M02 như giả thuyết codec residual có gate để thiết kế vòng mới trên nguồn mới; không mở replication/scale-up cho phiên bản bị KILL. Phase A và diagnostic dùng để chọn câu hỏi tiếp, không cứu dev cũ.

## Phương pháp và câu hỏi

Cho input X, codec reconstruction V và SonicMaster EXACT S, tạo residual R=X−V. Trong STFT, gate dựa coherence X/V và mức edit S−V; chặn phần residual có nguy cơ đưa degradation đã sửa trở lại, giới hạn năng lượng rồi cộng vào S. M03 kiểm ablation quan trọng bằng phép chiếu loại hướng edit; M05 kiểm giả thuyết thay thế về sai lệch decoder ổn định bằng correction fit từ C/Cv rồi freeze. Full implementation/version và parameters thuộc PILOTS/spec, không bổ sung module sau kết quả mà vẫn gọi cùng phương pháp.

Claim dự kiến cần chứng minh: có phần reconstruction residual dùng lại được, và gate theo restoration edit tách nó khỏi degradation tốt hơn fixed blending hoặc DSP. Không đồng nhất projection với độc lập nhân quả; cần paired ablations, corruption injection và mô hình/codec thứ hai. Không claim giảm robotic voice trước detector validation và human study tương lai.

## Data và stage gates

1. Phiên này:16fit/24dev nguồn TRAIN từ fgd-dev,10reserve chưa mở. Đây là exploratory vì aggregate baseline đã được xem. Một WIN chỉ mở replication, chưa mở test.
2. Replication: khóa trước source-disjoint split từ198 TRAIN mới, kiểm trùng source với fgd-dev/PhaseR/A bằng IDs. Giữ mọi variant của một source cùng split. Chọn sizes sau inventory; không dùng lại24dev để xác nhận. Giữ vocal/no-vocal và degradation group strata từ metadata. Hai seed replicate cho phương pháp có randomness; deterministic method chỉ cần độc lập trên nguồn mới.
3. Full TRAIN23,5k sources: tạo manifest source-disjoint fit/validation/locked-holdout trước metrics. Gợi ý allocation80/10/10 là thiết kế chưa áp dụng; loại toàn bộ nguồn exploratory khỏi holdout. M02/M03 không có training lớn; dùng fit sources để calibration gate nếu pilot chứng minh cơ chế, validation chọn một phiên bản, holdout xác nhận một lần. Nếu cần learned adapter, một decoder nhỏ là nhánh riêng, không tự tăng capacity để cứu kết quả.
4. Official test1.000sources×7variants: một evaluation cuối sau khi code/config/weights/baselines/metric protocol đã freeze. Những số test cũ chỉ description/reproduction; không dùng để chọn. Report cả source bootstrap và groups đã khóa, không chọn subgroup đẹp sau test.

## Compute và lịch dự kiến

Chỉ Kaggle8accounts đã cho phép. Pilot CPU có cap16wall-hours trong PILOTS; PhaseA riêng32quota-hours. Đây là caps, không phải thời gian đã dùng. GPU quota-hours là session duration, GPU-hours báo riêng theo số GPU.

Scale-up cần timing job≤2quota-hours trước phân bổ: đo EXACT infer, codec roundtrip, correction và pinned CPU score trên cùng sample distribution. T0 2,755s/item là throughput session haiGPU đã chia sốitem, **không chia2 thêm**. Đây chỉ là prior; không hứa throughput. Formula remote: `N*measured_session_seconds_per_item/3600 + startup/retry reserve`; đánh giá toàn bộ23,5k×7 cần điền N tương ứng và rate thực. Bảng phân bổ từng account phải dùng fresh quota, không chia đều nếu thiếu asset/slot. CPU scoring báo độc lập, reuse mọi baseline đủ hash/binding. Worker `scale_forecast_worker.py` sẽ tính các kịch bản trên Kaggle từ T0 và timing pilot hoàn tất; không dùng quality/test numbers cho dự toán.

Thiết kế trần cho bước replication tiếp theo:≤24GPU quota-hours tổng,≤3/account nếu có đủ quota và input; CPU score≤48wall-hours tổng. Chỉ chạy bước này sau pilot gate và timing; đây chưa phải launch authorization cho full23,5k. Full scale cần bảng dự báo từ timing job, số configs/epochs cụ thể và retry reserve20%; không điền giờ train giả định như số đo.

Lịch có điều kiện:16–17/11 kết thúc pilot/PhaseA và khóa replication;18–20/11 replication cùng detector validation;21–22/11 báo mentor những gì đủ bằng chứng. Cuối11 đến12/2026 ablations/OOD/model thứ hai; đầu01/2027 khóa manuscript và evaluation. Queue hiện tại có thể làm trễ. Chưa thể xác nhận mentor report đúng hạn vì E1/E9 và taxonomy3groups chưa có validation đầy đủ.

## Đối chứng và ablations

Đối chứng: S EXACT FP32 Euler10/guidance1; VAE-only V/Cv; X; fixed M1 DSP; fixed X/S blend frontier; DisCoder và AudioGAR nếu code/weights/license và protocol tương thích được kiểm; codec swaps DAC/EnCodec với adapter ngân sách bằng nhau. Codec reconstruction tốt hơn không chứng minh restoration tốt hơn. Đối chứng inference-time tốt nhất từ PhaseA được chọn trên TRAIN, kèm matched compute.

Ablations: no gate; coherence-only; edit-veto-only; no energy cap; no orthogonal projection; shuffled residual source negative control; phase-only vs magnitude-only; global vs source-conditioned correction; weak/strong corruption; codec/model transfer. Giữ budget và data support bằng nhau; chỉ chạy biến thể có lý do cơ chế. Timing và memory phải báo cùng chất lượng; một decoder capacity lớn không thay thế insight.

## Evaluation và rủi ro

Pinned CPU FP32 cho FAD,KL×1000,Mel-SSIM,PQ; thêm ViSQOL và detector chỉ sau TRAIN injection gate. Report CIs/source clustering, effect sizes và error bars; raw metric values cùng failure counts. FAD small-n pilot không đủ chứng minh distribution-level improvement; full holdout/test tăng số nguồn và báo bootstrap sensitivity. Không gộp variant thành độc lập khi bootstrap.

Human listening là kế hoạch tương lai do người thực hiện: randomized/blinded paired preference hoặc MUSHRA, reference/anchor rõ, participant screening và consent theo quy trình nhóm; power/sample size dựa pilot người, chưa tuyển/chạy. Không ghi đã nghe hoặc gán perceived improvement từ PQ.

Kill sớm: residual đưa noise/reverb trở lại→fail comparator/margins; correction chỉ lợi reconstruction→kill nếu không transfer S; E1 không đạt AUC/order consistency→loại ear; gain biến mất ngoài synthetic TRAIN→thu hẹp/kill claim; prior art đã có cùng cơ chế→đổi claim và đối chứng; CPU scorer/binding mismatch→INCONCLUSIVE, sửa measurement trước claim; ngân sách/queue không đủ→chỉ giảm balanced subset cho100step/rk4 theo timing đãkhóa nếu cần, khôngbỏconfigs hoặc giảmtheoquality.

## Venue đã kiểm

| Venue | Rank và deadline | Điều kiện fit |
|---|---|---|
| ICML2027 | [A*](https://portal.core.edu.au/conf-ranks/1121/), [abstract14/01/full22/01/2027 AoE](https://icml.cc/Conferences/2027/Dates) | Cần cơ chế/insight tổng quát, transfer model và strong baselines; K1+heuristic riêng lẻ chưa đủ. |
| Interspeech2027 | [A](https://portal.core.edu.au/conf-ranks/494/), [paper09/02/update16/02/2027](https://interspeech2027.org/calls/call_for_papers/) | Chỉ cân nhắc nếu vocal/intelligibility là đóng góp chính có validation; nhóm người phải kiểm, phát triển và chịu trách nhiệm manuscript theo CFP. |
| ACM MM2027 | [A*](https://portal.core.edu.au/conf-ranks/37/), [Hong Kong; dates chưa công bố](https://www.acmmm.org/) | Dự phòng với câu hỏi audio generation/quality rộng; chưa có deadline để cam kết. |

## Outline một trang

Tên tạm: *Preserving Restoration Edits while Recovering Neural Codec Residuals*.

Abstract: cơ chế codec bottleneck; khó khăn residual làm undo restoration; gate/projection có falsifiable prediction; kết quả chỉ điền sau replication. Introduction đặt vấn đề restoration-vs-reconstruction tradeoff, không mở bằng bug. Related work so trực tiếp DisCoder/AudioGAR, postfilter và controllable feature wrapping. Method nêu residual decomposition, assumptions, bounds và inference cost. Experiments tách exploratory/confirmatory/test, matched baselines và nguồn đã thấy. Analysis kiểm khi nào gate đúng/sai và transfer. Limitations có synthetic data, proxy metrics, small-n và human study tương lai.

Figure1: pipeline/attribution và residual gate. Figure2: PQ–ViSQOL–fidelity Pareto với CI. Figure3: ablation theo edit magnitude và degradation. Table1: full held-out quality/cost; Table2: model/codec/OOD transfer; Table3: ablation + detector validity. K1 là appendix engineering side finding, không claim cải thiện baseline S_on. Appendix gồm registry/reproducibility, prereg gates, negative pilots và future listening protocol.

## Cập nhật từ pilot M03 — 16/11 VN

M03 COMPLETE24sources,1541,610228774sCPUworker; scalar gain gate KILL vì PQ/ViSQOL CI99,1667% chứa0 (bảngPILOTS). ScalarNI95% soS qua, chưafullFAD/frontier. Khôngscale M03 hoặcchọnconstants mới từdev. M02COMPLETE có ΔViSQOL+0,0009305232, CI99,1667%[+0,0002766259;+0,0018009096], scalarNIsoS PASS; M05 đã COMPLETE/KILL (ViSQOL giảm, PQ CI chứa 0). M02chỉ làbest-so-far theo necessarygate, chưaWIN. Forecastpackage dùng timingM03 vàT0/legacygenerationreceipts; chỉ dựtoán, chưalaunch23,5k.

## Forecast đã chạy trên Kaggle — 16/11 VN

`scale-forecast-r1` COMPLETE,2hashverified,1registryrow (tổng4001); inputtimingM03/24nguồn vàT0/legacygeneration, không đọcqualitytest. Cácsố dưới là **dựtoán**, chưađãdùng/chưalaunch; gồm reserve20% đãkhóa.

| Kịch bản | S-only quota-h | S/V/Cv alternative quota-h | Method+pinned metrics CPU wall-h |
|---|---:|---:|---:|
|198TRAIN×7variants|1,27284|4,77023|29,67600|
|23.500TRAIN×1variant|21,58140|80,88053|503,16445|
|23.500TRAIN×7variants|151,06981|566,16373|3.522,15115|
|1.000test×7variants, cuối cùng|6,42850|24,09207|149,87877|

Hai cột GPU là cácpipeline **thay thế**, không cộng. T0 đãđo2,75507244444s/item cho cảsessionhaiGPU. RateM03+metrics64,23375953225s/item gồmsetup bêntrongworker vàmetrics, khôngphảicorrection-only latency; khônggồmouterbootstrap, mount/staging, queue, storage/network. LegacyS/V/Cv10,32517434786s/item amortizeCv/7variants; kịch bản1variant cầnđolạitừđầu. Chia8accounts chỉlàgiảđịnh cóinput+quota+slot, hiệnchỉ2ownersđủAassets; khônghứa lịch9,17ngày CPU từgiảđịnh16sessions liên tục nhưthờigian thực tế.

Quyết định: khôngtựđộng generate/score toàn23,5k×7. Saukhi cómethodđủgate, bắtđầureplication198 vớibaselineđãhash-verified cóthểreuse; scoreheld-out theo protocol, training cầnmanifest/rate riêng. Bước198×7 ởprior đangnằmtrong24GPUquota-h và48CPUwall-h đãthiếtkế, nhưngchi phíthựctế cầnfreshpilotvàaccess. ForecastCPUcap5phút bổsung riêng vào16h method/comparator/aggregate; đây khôngphải chi phíGPU. M03KILL khôngđượcscale chỉ vìforecastrẻ.

### Quyết định sau full aggregate

Không launch replication198 hoặc23,5k cho ba phiên bản hiện tại. Giữ outline cóđiềukiện; paper chưa cómethodclaim. Bước quyếtđịnh kếtiếp: kết thúc PhaseA để tìm inferencefactor cóevidence; đọc posthoc residual-energy diagnostic để phânbiệt gate gầnidentity với residual lớn; sauđó viết hypothesis vàpilot mới source-disjoint nếu cònngânsách. Khôngtune24dev vàkhôngmở10reserve trongphiên. E9 chỉqua syntheticgate, chưaadopt; harmlessCvFA29,5% vàthiếuindependentagreement vẫn làmmentor taxonomy21–22/11 córủiro.

2026-11-15T18:20:58.097194+00:00: diagnostic đã hoàn tất; mean intervention RMS M02=1,026%S, M03=5,213%S, paired95%CI âm. Điều này hỗ trợ mô tả can thiệp nhỏ hơn, không giải thích nhân quả hoặc mở scale-up. Ưu tiên tiếp vẫn là đọc PhaseA và so best fixed inference với policy mới trên nguồn khác nếu có bằng chứng; chưa launch phương pháp thứ tư.
