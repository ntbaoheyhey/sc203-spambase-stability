# Phase A — tiến độ và số mô tả đã kiểm

Cập nhật 2026-11-16T06:04:22.893391+00:00. Đã kiểm allocation: {'COMPLETE': 10, 'RUNNING': 2, 'PREPARED': 1}. Đã phân tích 5 cấu hình đủ64TRAINsources; joint=5/40. Chưa chọn cấu hình tốt nhất; chưa có method WIN hoặc kết luận nhân quả.

## Hợp đồng giữ nguyên
62configs×64official-TRAIN nguồn source-disjoint;22OFAT gồm O00 và40joint. Matrix SHA `ab9b615d6fd2691b95ad6d7b53ae5415207a03074d463f2e5da421d74877f1fb`. EXACT FP32 là reference; pinned CPU FP32 evaluator, T8 NOT ADOPTED. Inference chỉ haiowner đã cóAinputs; metadata analysis được chép private sang ownerCPU trống, không retry audio staging sáuowner.

Reservation bảo thủ hiện **31.186251956944446/32Kaggle quota-hours**, gồm pilot/failures/smoke/repair; không phải actual spend. Manifest giữfreshquota trước/sau vàphạmvi accountdelta. Pilot4đãchấm khớp duy nhấtO00 bằngparams/item/waveformSHA; O01là5steps. Reuse-score-r1 SUPERSEDED_PRE_SUBMIT; r2 chấm32O01–08cònthiếu, không inference hoặc chấm lại4O00.

## Số mô tả đã tính trên Kaggle
CI95% paired-sourcebootstrap10.000scalar/2.000FAD; chưa điều chỉnh multiplicity, không phải WIN gate. FAD set-level hữu hạn n; bootstrap không loại bias. Mỗi hàng gồm64TRAINsources.

| Config | PQ [CI95] | ViSQOL [CI95] | FAD [CI95] | Bằng chứng |
|---|---|---|---|---|
| J02 | 7.319499 [7.127248; 7.497056] | 3.341838 [3.178941; 3.495433] | 0.497209 [0.488492; 0.606592] | `outputs/v25/jobs/a-analysis-p03-r1/collected/a-analysis/J02.json` |
| J11 | 7.742543 [7.598825; 7.870500] | 3.818108 [3.759295; 3.874654] | 0.455572 [0.437244; 0.526083] | `outputs/v25/jobs/a-analysis-p03-r1/collected/a-analysis/J11.json` |
| J16 | 7.668086 [7.505165; 7.812609] | 3.724094 [3.647005; 3.793922] | 0.341769 [0.337327; 0.401130] | `outputs/v25/jobs/a-analysis-p00-p05-r1/collected/a-analysis/J16.json` |
| J20 | 7.803550 [7.661156; 7.925816] | 3.823313 [3.769787; 3.874666] | 0.322546 [0.314338; 0.379132] | `outputs/v25/jobs/a-analysis-p00-p05-r1/collected/a-analysis/J20.json` |
| J39 | 7.664775 [7.501776; 7.815513] | 3.692312 [3.586943; 3.786586] | 0.468383 [0.457810; 0.547664] | `outputs/v25/jobs/a-analysis-p00-p05-r1/collected/a-analysis/J39.json` |

## Cổng phân tích còn thiếu
- O00 đủ64 tronganalysis: chưa có; chưa OFAT vsO00 vàseed0–4noise floor đầy đủ.
- fANOVA/PED-ANOVA pending, n joint=5/40. Không fit importance từpartialjoint.
- Runtime từngconfig làoutcome; cần tổng hợp measurementwall từinference, tách startup/sessionthroughput.
- H-A1–H-A7 chưa đủevidence; nhánh cần detector ghi INCONCLUSIVE khi tai chưavalidated. Không dùng TEST/192đểfit.

## Dụng cụ đã kiểm và bước tiếp
A-stats6/6PASS; identity8/8PASS gồm ambiguous-match rejection; importance7/7PASS trênKaggle (9.483965825s, Optuna4.5.0/sklearn1.7.2/numpy2.2.6/scipy1.15.3). Fixture PASS kiểm dụng cụ, không phải importance thực. Sourcehash nằm trongmanifest tươngứng.

Khóa fullimportance: categorical levels nguyênmatrix;40configs là40trials; RF64/depth64/seed20261116; LOOCV theo config, baseline mean39; chỉ diễn giải nếu MSE vàMAE đều tốt hơnbaseline, khôngtune. PED top25% gồm ties, globalspace vàdirection đúngoutcome; lưu raw/normalized riêng. Seedfloor=95thpercentile của10absolute paired-source mean differences giữa5seeds. Effect dướiseedfloor ghi chưa phát hiện vượtseednoise, khôngequivalence.

R1cutoff:19/11/2026 18:00VN. Kết quả saucutoff làaddendum cóngày; khôngsửaim lặng. Phương pháp vànguồn: `docs/v25/learn/{A,A_FINAL}.md`; hypotheses:`docs/v25/HYPOTHESES.md`. Giả định chưa kiểm: surrogate đủ predictive vàcácknob tạoeffect vượtseednoise.

## Runtime inference — mô tả từ metadata đã khóa
Primary là raw `record.wall_s`, gồm lazy VAE load nếu có; preload ngoài loop, đọc input, export và queue không nằm trong primary. Mean/median và CI source-bootstrap có điều kiện trên các phiên đã chạy, không đo biến thiên giữa nhiều phiên hoặc chứng minh speedup nhân quả. Không bỏ cold rows, không gọi latency là session throughput. Learn: `docs/v25/learn/A_RUNTIME.md`.

Chưa có aggregate runtime được collect; acceptance CPU Kaggle phải PASS trước bảng thật. Gói `a-analysis-runtime-tests-r1` kiểm8fixtures, không phải runtime outcome hoặc importance.
