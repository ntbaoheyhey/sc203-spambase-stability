# Pilot phương pháp v25i

Thiết kế và split khóa trước kết quả. Cả năm method/comparator jobs và full aggregate đã COMPLETE: **M02, M03, M05 đều KILL; không có WIN.** Mọi thay đổi sau khi xem dev tạo nghiên cứu mới với nguồn đánh giá mới; không cứu phiên bản này bằng tuning dev.

## Câu hỏi và phân chia

Codec là cơ chế ưu tiên từ Phase R; tỷ lệ97,9% chỉ thuộc Mel-SSIM, không phải mọi sai số cảm nhận. fgd-dev đã có baseline aggregate nên đây là pilot exploratory. Không đọc official test để chọn hoặc fit. Hash metadata với prefix `20261115:v25i-method` để chia50 nguồn có baseline đọc được thành16 fit,24 dev,10 reserve; một variant/nguồn chọn bằng hash, không bằng score. File split ghi đầy đủ source/sample IDs, official_split và SHA manifest; commit trước launch. Fit không giao với dev/reserve. Reserve không được dùng trong phiên này.

M02 đưa một phần X−V vào S, chỉ khi tương quan phổ đủ cao và S−V không chỉ ra restoration edit lớn. H-M02: ràng buộc này tránh đưa degradation trở lại tốt hơn blend tuyến tính. Falsifier: không có gain quality đủ CI, hoặc vi phạm noninferiority.

M03 trừ thành phần residual X−V cùng hướng với S−V trước khi chèn có giới hạn. H-M03: loại bỏ hướng edit bảo toàn restoration và phục hồi phần codec residual còn lại. Falsifier giống H-M02; nếu chỉ tăng Mel-SSIM mà PQ/KL xấu thì KILL.

M05 fit correction phổ phức bảo thủ từ C/Cv trên16 fit sources, freeze coefficients và hash trước apply S dev. H-M05: sai lệch decoder đủ ổn định để transfer mà không hoàn tác restoration. Falsifier: reconstruction fit không transfer thành gain dev hoặc vi phạm margin. Inference M02/M03 chỉ nhận X,V,S; M05 apply chỉ nhận S và hệ số đã freeze. C dev chỉ vào evaluator.

Các công thức, constants, cửa sổ STFT và clamp chính xác xuất hiện trong spec và source hash của package. Không chọn constants bằng dev. Top3 là M02/M03/M05 theo METHOD_CANDIDATES; đây là thiết kế, không phải bằng chứng mới.

## Comparator và tiêu chí khóa trước score

Reuse S/X/M1/C với audio hash, clean hash, attributes và metric binding ghim `5084447f83e7c298bac97d0e425b90513f1f8c03c2bede18cc7315d7f4b62690`. M1 giữ40steps, loudness/envelope weights0,1. Chấm thêm blends `(1−α)S+αX`, α={0,10;0,25;0,50;0,75}; endpoints S/X reuse. Đây là frontier rời rạc cố định, không tuyên bố trội hơn mọi α liên tục. Để tránh chọn comparator thuận lợi sau kết quả, quy tắc WIN mạnh hơn yêu cầu Pareto: cùng endpoint phải trội S, M1 và từng blend/endpoints.

Primary endpoints: PQ hoặc ViSQOL. Bootstrap paired theo source,10.000 draws; family3methods×2endpoints, CI hai phía99,1667% (Bonferroni6) và lower bound>0 trên mọi comparator cho cùng endpoint. Không dùng E1 chưa validated để thắng hoặc gán tên artifact. So sánh giao các comparator theo intersection-union; không đổi endpoint giữa comparator.

Mọi WIN còn cần CI95% source-bootstrap qua các noninferiority margins sau trên mọi comparator: ΔPQ≥−0,10; ΔMel-SSIM≥−0,01; ΔKL×1000≤+0,10; ΔFAD≤+0,02. ViSQOL thêm guard Δ≥−0,05. Các margin là quyết định thiết kế bảo thủ, không phải ngưỡng khác biệt cảm nhận đã validated; báo mọi effect/CI thô. Lower CI cho metrics tăng-tốt, upper CI cho giảm-tốt. Không kết luận noninferiority từ point estimate.

FAD là set-level, không trung bình per-item FAD. Bootstrap2.000 draws source paired; giữ clean embedding cùng source resample. Low-rank covariance formula phải parity trên Kaggle với pinned formula trước dùng, tolerance tuyệt đối1e−6; small-n24 có bias/phương sai lớn, không xem FAD pilot như full-test. Không có FAD/identity/binding hợp lệ => INCONCLUSIVE, không WIN. Đủ dữ liệu mà không qua mọi success gate => KILL phiên bản; ghi rõ thiếu precision hay hướng hiệu ứng thất bại, không gọi là proof of no effect.

## Chi phí và trình tự

Kaggle CPU singleton FP32, PCM16/44,1kHz stereo/1.320.960frames; không T8, không scientific compute trên Mac. Hai comparator shards12 nguồn, cap3h/shard; M02/M03/M05 cap3h/method; aggregate cap1h. Worst-case wall cap16h, gồm comparator dùng chung; chia đều chi phí comparator vào3methods thì mỗi pilot≤5,34h, tổng≤16h trước retry. CPU GPU quota=0 nhưng vẫn ghi CPU wall hours, không lách budget. Retry phải cộng chi phí đã dùng và vẫn≤10h/method,≤30h total; tối đa3 lỗi mã/job.

Fixtures chạy Kaggle trước audio: source disjointness/TRAIN-only; identity/zero residual; finite stereo/support; clean-free method interfaces; M05 freeze; FAD parity; bootstrap determinism. Exact run.py+manifest+hypotheses/split commit trước submit. Một manifest/job, ghi mọi fit/render/score/aggregate vào registry; imported baselines ghi reuse provenance, không giả báo compute mới.

## Trạng thái

Thiết kế được khóa bởi commit chứa exact package/spec/split trước submit. Kết quả M03 ở dưới; manifest mỗi job là nguồn trạng thái chạy. Mọi thay đổi implementation trước submit có bản sao .qa/v25i_prepared_backups; không tính là scientific attempt. Full aggregate dùng method_v25i_stats.full_gate đã khóa cùng launch; chỉ package sau khi có result hashes, không đổi tiêu chí theo kết quả.

## Sơ đồ giải thích thiết kế đã khóa

`outputs/v25/figures/method_design.mmd` mô tả các đường dữ liệu của exact launch packages. C dev chỉ đi vào evaluator; M05 dùng C/Cv của16fit sources rồi freezeH trước dev. Sơ đồ không thêm module, đổi constants hoặc thay tiêu chí đã đăng ký. Đây là artifact thiết kế, không phải kết quả pilot.

## M03 — kết quả cần thiết so S, 16/11 VN

Đã kiểm job `method-m03-r1` COMPLETE:24nguồn TRAIN,1541,610228774s CPU worker,0GPU;7collected hashes đúng;24registryrows nhập(tổng4000). Fixtures identity/zero residual/finite stereo/energy cap/bootstrap determinism PASS; FAD synthetic parity max4,163336342344337e−17. Chưa có FAD trêncohort vàfullfrontier.

| ΔM03−S | Mean | CI95% | CI99,1667% Bonferroni6 |
|---|---:|---|---|
| PQ |+0,0007245342|[−0,0093889584; +0,0107986098]|[−0,0131362339; +0,0141415897]|
| ViSQOL |+0,0105260818|[−0,0082130824; +0,0322193318]|[−0,0136135878; +0,0408772471]|
| Mel-SSIM |+0,0118453214|[+0,0073762126; +0,0165959864]|[+0,0061576193; +0,0181756302]|
| KL×1000 |+0,0202603796|[−0,0082812089; +0,0605402783]|[−0,0159689756; +0,0751711335]|

**KILL phiên bản M03:** cảPQ/ViSQOL CI family còn chứa0 nên không qua gain gate; scalar NI95% soS qua cácmarginđãkhóa. Mel gain không cứu được endpointchính. Đây là thiếu bằng chứng theo tiêu chí, không proof of no effect hoặc phủ định mọi projection method. Không đổialpha/projection/endpoint trên24dev. Fullaggregate khi blends/M02/M05 xong vẫn báofrontier/FAD nhưđãđăngký; không thể đảo earlyKILL thànhWIN bằng tuning. Nguồn `collected/method-pilot/necessary_gate.json`; bootstrappairedsource10000draws, seed20261115.

## Lịch sử M02 — gate cần thiết trước full aggregate (đã bị thay bằng KILL)

Đã kiểm `method-m02-r1` COMPLETE24TRAINsources,1678,434338816sCPU worker,0GPU;7hashverified,fixturesPASS;24registryrows nhập(tổng4025 gồmforecast).

| ΔM02−S | Mean | CI95% | CI99,1667% Bonferroni6 |
|---|---:|---|---|
| PQ |+0,0006761154|[−0,0005615314; +0,0018918157]|[−0,0010281508; +0,0024061782]|
| ViSQOL |+0,0009305232|[+0,0004270839; +0,0015386204]|[+0,0002766259; +0,0018009096]|
| Mel-SSIM |+0,0001896666|[+0,0000977382; +0,0002928378]|[+0,0000699650; +0,0003329299]|
| KL×1000 |−0,0022691178|[−0,0060619457; +0,0006855078]|[−0,0075183463; +0,0014569200]|

Necessary gain (ViSQOL) vàscalarNI soS PASS; hiệuứng rất nhỏ, khôngngưỡngperceptualđãvalidated. Verdictkhóa **PENDING_FULL_COMPARATORS**: khôngđượcWIN khi chưaM1/X/blendfrontier/FAD; khôngđổiendpointhoặctolerances. M02làbest-so-far theo necessarygate đãquan sát, chưađánhbại simplestbaselines hoặcchứngminhA/A*novelty.

Forecast timing-only COMPLETE trênKaggle cócap5phútCPU riêng, bổsung16hcap method/comparator/aggregate; khôngtiêuGPUquota. M03/M02 chưa córetry. Fullaggregate giữthứtựsource của devsplit để táilập đúng bootstrapsoS; assertion đối chiếuCI với necessarygate đãhashbound vàgiữearlyKILL.

## M05 — KILL ở necessary gate, 2026-11-15T18:04:29.005737+00:00

Đã kiểm 24 nguồn dev sau fit trên 16 nguồn TRAIN, freeze coefficient SHA `9d40975fad71f58b8747604bcc9751a4b75aea9947e0ef6ef6cba94394dc9a68`; worker 2.370,51799074 s CPU. Tám metadata hashes đúng; 25 registry rows gồm fit đã nhập.

| ΔM05−S | Mean | CI99,1667% |
|---|---:|---|
| PQ | +0,0024159352 | [−0,0013427950; +0,0057422511] |
| ViSQOL | −0,0132005528 | [−0,0186671904; −0,0077994541] |

KILL vì PQ không loại 0 và ViSQOL giảm; scalar NI so S vẫn qua margins. Không chỉnh correction bằng dev. Mel-SSIM Δ−0,0013203708, CI95% [−0,0022936612; −0,0000821566]; KL×1000 Δ+0,0237442559, CI95% [−0,0017140064; +0,0497044183]. Full aggregate/frontier/FAD đã đủ input hashes và được package theo tiêu chí khóa.

Diagnostic M02/M03 riêng là post-hoc, dùng output đã lưu, không rerender/rescore/tune; cap thêm 0,5 CPU wall-h. Tổng worst-case method/comparator/aggregate + forecast + diagnostic = 16,5833333333 CPU wall-h, dưới 30; chia shared caps vẫn dưới 10/method. Diagnostic đã COMPLETE; kết quả và giới hạn ở cuối tài liệu.

## Full frontier và FAD — verdict cuối của ba phiên bản

`method-aggregate-r2` COMPLETE trên Kaggle, worker46,5548506sCPU;6metadata/figure hashes đúng;3registry rows nhập. Parity FAD với công thức pinned trêncohort thực qua1e−6; bảng soS scalar tái lập necessarygate trong1e−12. Giữ nguyên bootstrap10.000scalar/2.000FAD vàtấtcảmargin.

| Method | Full verdict | ΔFAD so S, CI95% | Lý do |
|---|---|---|---|
| M02 | KILL | +0,0443778678 [0,0254991173;0,0668661880] | ViSQOLgain soS rất nhỏ không trội mọi comparator; FADsoS vượtmargin+0,02 |
| M03 | KILL | +0,0389791714 [0,0153425250;0,0685237387] | Necessarygainfail; fullfrontier/NI cũngfail |
| M05 | KILL | +0,0511277997 [0,0324940678;0,0728014770] | ViSQOLgiảm; fullfrontier/NI fail |

M02 vẫn là ứng viên cónecessary signal tốt nhất trongba phiên bản đãthử, nhưng khôngđượcscale nhưwinner: soM1 ΔViSQOL−0,0575919074, CI99,1667%[−0,2907644393;+0,2167260179]; so blend0,1 ΔViSQOL−0,0046054279 [−0,0247862600;+0,0206043880]. Không endpointPQ/ViSQOL nào thắng cùngendpoint trêncả7comparators cho bất kỳmethod. NI trênmọicomparator rấtchặt vàMel đốiX/M1 thấtbại; riêngFADsoS đãđủ làmM02khôngWIN. Không đổi quy tắc saukếtquả.

Hình đãtạo trênKaggle: `outputs/v25/jobs/method-aggregate-r2/collected/method-aggregate/method_effects_vs_S.png`. Hình chỉ soS; verdict dùng đầyđủfrontier. FADn24 cóbias/phươngsai; KILL là quyếtđịnhphiênbản theo protocol, không proof mọi residualmethod vôích. Posthoc mechanism diagnostic chỉgiảithích, khôngđảo verdict.

## Diagnostic sau pilot — 2026-11-15T18:20:58.097194+00:00
Đã kiểm `method-diagnostic-r1` COMPLETE trên24nguồn TRAIN: worker341,215163893sCPU,0GPU,0newaudio/qualityscore; 6 metadata hashes đúng,24registry rows nhập (tổng5887). Fixtures RMS/paired bootstrap PASS.

| RMS(Y−S)/RMS(S) | Mean | CI95% theo nguồn |
|---|---:|---|
| M02 |0,0102577146|[0,0061981938;0,0149276386]|
| M03 |0,0521296666|[0,0390850554;0,0650281074]|
| M02−M03 |−0,0418719521|[−0,0515659650;−0,0320185968]|

Giả thuyết mô tả M02 can thiệp ít hơn M03 được hỗ trợ; không chứng minh gate là nguyên nhân hoặc can thiệp nhỏ là tốt. Quantization/clamp nằm trong delta output đã lưu. Đây là phân tích post-hoc exploratory trên dev cũ; không thay primary verdict, không mở reserve và không tune lại gate. Ba phiên bản vẫn KILL.
