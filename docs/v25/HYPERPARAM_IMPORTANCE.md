# Phase A — sweep đã khởi chạy, chưa có kết luận chất lượng

Cập nhật 2026-11-15T18:00:13.497958+00:00. Đã kiểm: pilot 116 EXACT inferences COMPLETE; projection timing-only COMPLETE và 4/4 tests PASS trên Kaggle. Giữ đủ 62 cấu hình × 64 nguồn. Bốn shard đã submit/private-verified; 9 gói còn lại được dispatcher gửi khi có slot. Chưa có importance hoặc verdict H-A1–7. Không dùng timing như bằng chứng chất lượng.

## Dữ liệu và cấu hình đã khóa

`a_train64.json`:64nguồn official-TRAIN mới,32vocal/32no-vocal, không trùng K1/T5 và2943nguồn cũ. EQ/Dynamics/Reverb/Amplitude/Stereo có13/13/13/13/12nguồn; một single-degradation/nguồn. Haiowner aajayagh/lquangnhtt đã có đủ64inputs hash-verified; sáuowner khác bịloại sau fixedretry, khôngretry thêm.

`a_configs_requested.json`:22OFAT kểcả reference và40randomjoint, seed20261115;62×64=3968ô inference. Hash ma trận `ab9b615d6fd2691b95ad6d7b53ae5415207a03074d463f2e5da421d74877f1fb`. Tái dùng outputpilot chỉ khi params/item khớp vàhash đúng, không lặp inference. Bổ sung128V/Cv controls FP32 cùng64nguồn để kiểm H-A2.

## Timing và ngân sách đã khóa

| Đại lượng | Giá trị | Phạm vi |
|---|---:|---|
| Pilot worker wall |2208,000600901s|116inferences,haiGPU; không phải queue time|
| Pilot GPU-hours |1,2266670005|Worker wall×2; không phải account quota delta|
| Pilot charge |3,8362519569444444quota-h|Cận bảo thủ từdelta account; có thể gồm việc đồng thời|
|12sweep shards+1codec control|23,116666666666667quota-h|Tổng session-time caps, không phải giờ đã dùng|
|Tổng PhaseA cap|26,95291862361111quota-h|Gồm pilotcharge vàcontrols, dưới trần32|
|Phân bổ sweep aajayagh|15,233333333333333quota-h|Freshquota kiểm trước từnglaunch|
|Phân bổ sweep lquangnhtt|7,883333333333334quota-h|Freshquota kiểm trước từnglaunch|

Bằng chứng: `outputs/v25/jobs/a-pilot-lquangnhtt-r1/collected/a-inference/result.json`, `outputs/v25/jobs/a-projection-r1/collected/a-projection/result.json` và `projection-tests.log`. Cảcohort64đượcgiữ cho mọi cấu hình, kểcả100step/rk4. Projection đọc0qualitynumbers; dùngmax4pilot timings/bộsteps-solver-guidance, margin25%+2s/item, startup180s/job; mỗijob≤7200s. Đây là giả định planning cócap, không cam kết throughput tương lai. Quota-hours theoKaggle; GPU-hours là đơnvị bổsung×2.

## Thực thi và phân tích còn lại

Exact packages đãcommit536670af47 trướcsubmit. `dispatch_a_sweep.py --watch` chỉ thực thi13gói cóprojectionSHAđúng, tínhQUEUED vào≤2GPU sessions/account vàkhôngretry tựđộng khi lỗi/submit khôngrõ. Không gửi duplicate hoặc đổisharing. Manifest từngjob giữstatus/quota/hash; mỗi scientificrun nhậpRUN_REGISTRY sau collect/hashverify. Dữliệu/audio/model giữprivate trênKaggle.

Khi outputđủ: pinned singletonCPU FP32 evaluator, FADset-level, KL×1000, Mel-SSIM, PQ, ViSQOL; khôngT8. OFATpairedsource-bootstrap95%CI, seed0..4noise floor. fANOVA trên40joint configs cùngmiềnđãkhóa, kiểmpredictiveerror theoconfig, khôngcoi64sources là64configsđộclập. Importance là mô tả miềnđãthử, khôngcausalproof. H-A1–7 giữfalsifiers trongHYPOTHESES; E1/E2/E5/E6/E9 chỉ dùng khi quaT5 vàindependentagreement. Khônghumanlistening, không chọn từofficialtest. Nguồn phương pháp: `learn/A.md`.


Pilot đường chấm `a-score-pilot-r1` COMPLETE trên 4 nguồn TRAIN, worker 501,105531075 s CPU. Sáu metadata hashes đúng; 13 registry rows nhập. Independent repeat PASS: sai khác SSIM/KL/PQ/ViSQOL/CLAP đều bằng 0; common support 1.320.960 frames, pinned binding giữ nguyên. Có thể package scoring cho các shard đã COMPLETE; không đổi ma trận/cohort sau xem kết quả. Cross-owner lquang→aaj bị HTTP403 nên giữ scoring cùng owner, không đổi sharing.
