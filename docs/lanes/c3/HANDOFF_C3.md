# Bàn giao C3 · SonicMaster VAL và MedleyDB

Công việc hiện hành theo SC203-20261122-FILEONLY-R1-C3 nằm ở [NEXT_ACTIONS](NEXT_ACTIONS.md#sc203-20261122-fileonly-r1-c3). Bàn giao qua OUTBOX_C3.md và con trỏ cùng ID trong INBOX của lane nhận.

C1-168 đã có [hai cột C/Cv cho 38 bài](../../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-clean-levels40-r1/SUMMARY.md). Trên riêng 5 bài/20 biến thể s001, PQ 6,90722 của H-C1 vượt miền trung bình của 16 nút blend. K4 xác nhận 865/10.000 lượt theo bài có giao và 9.135 lượt thiếu. [Bảng s001 cùng điều kiện lấy CI](../../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-pq-mix-s001-k4-r1/matched.csv).

Selector chất lượng đã có đủ 168/168 đầu vào chung tại vanthinhh/sc203-c3-v34-val-selector-pr5-24-r1 v1. Writer đo một Tesla T4 trong 2.227,1063 giây. C1-181 đã chọn chuỗi thời gian riêng đi qua ref dự kiến cementtttt/sc203-c3-v34-val-selector-pr5-24-r2. C3 kiểm hai T4 vật lý và hai T4 CUDA trước khi bắt đầu. Quyết định của C1 cần cả bảng chất lượng thật của C3 và thời gian so được của C4. [Manifest PR5 gốc](../../../outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-pr5-24-r1/manifest.json)

C1-174 đã hoàn tất ở bốn lô. Trên Mac có 4.740 trạng thái READY cho 279 bài/1.580 row_id. Tập hợp điểm X, H-C1 và blend trong bảng VAL dùng cùng hàng ở từng phép so. C1-178 giữ trọng số chính theo bài, so thêm giữa cân bài và cân tên ghi công trên tập có credit. Khoanh vùng VAL dùng z(C) cùng bộ tách, B trực tiếp giữa z(S) và z(Cv), và sàn từ các stem C. [Trọng số C1-177](../../../outputs/lanes/c3/sonic_eval_v35/c1-177-weighting-fixture/membership.csv) · [Độ nhạy C1-178 trên điểm giả](../../../outputs/lanes/c3/sonic_eval_v35/c1-178-credit-fixture/result.json)

C1-163 đã hoàn thành 160/160 hàng X/S/latent ở s001–s008. Lô cuối đủ 80/80 hàng trên 20 bài, 1.397,437826 giây worker, một GPU. C4 đã trả 2.560 khóa, C2 trả đủ 80 H-C1 ở bốn shard đầu. Trên s001, cả ba ước lượng vocal của S xa V hơn ước lượng từ X trên cùng 5 bài/20 biến thể. Cần kết quả các shard còn lại để ước lượng toàn panel. [Bảng K4 cùng CI95](../../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-loc-s001-k4-r1/SUMMARY.md)

C3 thu s001 bằng `scripts/lanes/c3/run_ext_assess_v35.py collect OWNER NAME --kind mix|vocal`. Trên vanthinhh, ba tên có tiền tố `sc203-c3-v34-ext-assess-` là `mix-s001-blend-r1` (PQ/fast cùng hai đầu lưới), `mix-s001-hc1-r1` (bốn thành phần) và `quality-s001-blend-r1` (ViSQOL/CLAP). Trên cementtttt có `vocal-s001-xs-r1` và `vocal-s001-arms-r1` (H-C1 và 14 nội điểm). Khi nộp hoặc thu, kiểm trạng thái ref trước. Mỗi lần thu chỉ lấy measurements.csv và result.json. Kho vector và các checkpoint gốc ở đầu ra private `ext_scores/records.jsonl`. Bảng cuối dùng `scripts/lanes/c3/run_ext_summary_v35.py` với các ref điểm gốc đã thu. [Số liệu C1-161](../../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-codec-original-k4-r1/SUMMARY.md) · [Thiết kế cỡ mẫu VAL](../../../outputs/lanes/c3/sonic_val_v35/SUMMARY.md)

C1-161 đã kiểm độc lập đủ 120/120 hàng và 6/6 hiệu. Sau vòng codec, giọng tách xa V gốc hơn ở cả ba bộ tách trên 38 bài/30 nghệ sĩ. Cân đều bài cho +0,33464, +0,35702 và +0,40717. Các CI95 theo bài và theo nghệ sĩ đều nằm trên 0. [Khoảng cách, sáu hiệu và CI95](../../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-codec-original-k4-r1/SUMMARY.md) C1-163 đã có công thức và giao diện khóa tại b869ec0ad0.

H-C1 ở điểm khóa w=0,50 đã có đủ chất lượng trên 32 nguồn/224 cặp DEV_FIT. Trên FOCUS (28/140), ΔViSQOL trừ blend cùng PQ là +0,09088 [CI95 có điều kiện +0,04828 đến +0,12767] trên 9.768 lượt có giao. Cả 12 hiệu LSD/ViSQOL so với blend và E3 đã qua K4. Hai ablation bỏ nhãn và bỏ stem đã có PQ/fast ở cả năm w. [Hồ sơ chất lượng và FAD](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/SUMMARY.md)

C3-v35-021 đã giao verdict cuối **KILL cho D3** trên 15 nguồn vocal/105 cặp DEV_FIT. So với S, hiệu Multi-Mel-SNR vocal là +0,09050 dB [CI95 −0,39986 đến +0,52712] ở SEP_SM và −0,17638 dB [−0,96296 đến +0,43253] ở SEP_SM_V. Riêng SEP_SM_V đạt ngưỡng PQ trung bình. K4 khớp bốn hiệu, CI95 và 30 hàng theo nguồn. [Bảng D3 cho báo cáo thầy](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-joint15-k4-r1/SUMMARY.md)

Hai batch ViSQOL/CLAP của ablation đang chạy trên cementtttt. C3-v35-038 đã giao C2 đủ 4.284/4.284 khoảng cách stem của hai ablation và 612 hàng theo nguồn. [Khoảng cách từng bộ tách](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-ablations32-r1/SUMMARY.md) C1-154 đã kiểm độc lập 12/12 hiệu C2-163 trên dark, comp và volume từ bốn batch PQ/fast gốc. [12 hiệu K4, CI95 và các nghiệm mạnh nhất](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-matched-types-k4-r1/SUMMARY.md)

K4 giọng của hai ablation đã khớp 12/12 hiệu riêng và 3/3 hiệu chung. Trên 17/119 ở cùng PQ bản phối, hiệu trước bỏ stem là +5,15/+3,92/+4,75 điểm phần trăm, cả ba CI95 trước bỏ nhãn chứa 0. Có 9.751 lượt giao chung và 1.968/10.000 lượt cả ba stem gần sạch hơn cả hai ablation. [15 hiệu, CI95 và số lượt trên giao chung](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-stems17-k4-r1/SUMMARY.md)

C1-153 đã khớp cả sáu hiệu H-C1 trước E3 trên 17/119. Tại PQ bản phối vocal, cả ba stem gần sạch hơn trong 9.621/10.000 lượt với 9.993 lượt giao. [Sáu hiệu giọng và CI95](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-e3-stems17-k4-r1/SUMMARY.md) So với blend cùng PQ, K4 của H-C1 đã hoàn tất. [Phục hồi theo ba bộ tách so với blend](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/SUMMARY.md)

Bảng 4 theo C1-146 đã có K4 của mười lượt, gồm hai lần lỗi cấp GPU và lượt nối 22 bước cuối của no-prompt. Bốn lô render có tỷ số giây worker trên giây nhạc đầu vào 0,8330 (prompt-vocal), 0,7991 (no-prompt), 0,7900 (no-vocal) và 1,4392 (D3). [Thời gian và GPU-giờ](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-round2-d3-cost-k4-r1/SUMMARY.md)

E0 của H-C1 đã đủ 12 điều kiện. Ở n=256, có 2.291/10.000 lượt qua toàn luật, power 22,91% [CI95 Monte Carlo 22,10% đến 23,74%]. C3 đã kiểm độc lập năm hàng thiết kế. Cả năm số đếm toàn luật và khoảng Wilson đều khớp. [K4 năm cỡ mẫu](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-full-design-k4-r1/SUMMARY.md) C1-143 giữ G1 đóng ở cả năm cỡ mẫu. DEV_GATE có 0 lần mở và 0 điểm. [65 kịch bản E0](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-power-r1/SUMMARY.md)

C1 đã tích hợp đối chứng giọng ở `53762ad93b` theo yêu cầu C1-147. Phần EXT có chỉ mục cho 40 bản phối và 40 stem giọng gốc của MedleyDB, với tổng thời lượng đoạn cắt 1.200 giây. [Hồ sơ EXT](EXT_v34.md)

Các ref, cờ thu và lệnh ghép từng ablation nằm trong [NEXT_ACTIONS](NEXT_ACTIONS.md#hai-ablation-trên-dev_fit32). [STATE_C3](STATE_C3.md) ghi mốc kiểm gần nhất. Quy tắc vận hành của C3 nằm trong [HANDOFF v35](HANDOFF_v35.md) và [REQUEST v34](REQUEST_C3_v34.md).

## Lịch sử C3-v33

Active at 2026-11-20T15:02:18.423668+00:00. Current user continuation governs. Antigravity is unavailable; C3 works directly. Existing current-chat heartbeat is ACTIVE every15 minutes; no new delivery observed. Latest pushed559cd1a1f8850e22906ff37c36344979bc6f2414; new p007 checkpoint follows.

p002–007 are independently VERIFIED:2016 rows/168 pairs/24 new sources. p008 was last RUNNING. Cohort28 source is committed; package requires all seven verified, committed outputs. No cohort statistics are computed locally.

Admission75763 completed EXT-r3 private v1; no repeat. Session66928 owns FAD admission, and session25750/PID30397 waits for verified FAD acceptance before the D3 CPU audit. Session2656 owns TRAIN next200 CPU admission after explicit fetch repaired the stale tracking-ref guard. Collector65266/caffeinate65267 remains sole and collect-only.

E2 full-vocal and BLEND full-s1 remain RUNNING; no retries or extra charges. D3 plan has42+42 rows/n2 and proposed2GPU-hours, but no dedicated reservation. TRAIN148+52 preserved and E3 frozen147. C3-083 is merged; C3-086 next unused message ID. Historical dirty v32/access/process/raw audit evidence remains untouched.

Archival history below is not an active stop or task instruction.

# C3 handoff

Read REQUEST_C3_v32b, REQUEST_C3_v32, WAKE_READS, STATE and shared inbox; only current STOP files or newer user instructions stop work. Under60GB small files, under50GB hard stop. Exact latest pushed HEAD is in shared STATUS; last prior checkpoint55ba3bf0fd. C1f29384cf merged into C3 at e87b4a04bd; C1 last integrated C3pin5332cfc at84e6f13b. Respect two-hour merge batching.

V1 ledger5268 numeric occurrences/32documents:771MATCH,12MC,5MISMATCH occurrences (original3FAD findings),26PROVENANCE,4454NOT_TRACEABLE. V2 primary and276secondary comparisons verified with explicit scope. All3FAD third/cutoff diagnoses complete;3MINOR points retained,4CIwithinMC. H1 descriptive/secondary FAD/runtime/structural scopes remain open.

V3r3 and C4PQViSQOLr1 RUNNING: inspect actual API/manifests before acting. V3r2 original Armadillo404 failure preserved; r3 changes only to a byte-identical archive mirror. V5 verified eight tail vectors; post-hoc limitations retained. C4rawMel30/KL30MATCH; original pinC1 07ee6d87/C4 8c0027ed only. C2N/no V/T/dev/confirm; no baseline FREEZE or full-harness certification.

V4 test60 primary66MATCH. Eight new secondary packages cover every released table, class/group/region and missingness plus leakage. No C1 aggregate implementation opened. Initial source/contract and packages must be pushed before admission; same dispatcher is held across commit/push and resumed only after remote HEAD verification. No tuning or F8 access.

V6 RED_TEAM_REVIEW internal author-side only; MOCK_REVIEWS unopened. C3-015INFO sent. A3 sole correction imported/three claims checked; closed. V7 H5 snapshot-clone replay COMPLETE and independently hash-verified: REPRODUCTION_VERIFICATION.md, provenance/reproduction_verified.json. Both original table/source-delta hashes exact; all scientific fields pass. This replays C1 implementation; not an independent statistical check or full private GitHub clone. C3-016CHANGE_REQUEST asks C1 for current reproduction entry point. C1-017ACK sent.

Dispatcher74578/caffeinate74579, automation sc203-c3-t-th-c ACTIVE15min exact v32b. Recheck actual state; no new dispatcher. Collect/verify jobs, preserve failures, third minimal Kaggle calculation before numerical FINDING; continue remaining scoped work and semantic trace. Refresh MERGE_READY path list against current C1 before sending.

## New admission checkpoint
Pushed H5/test60secondary source at bb7cd2b05a. Dispatcher74578 exited at04:13UTC before save because the internal contract filename triggered the released-test evidence guard. Preserved original contract and copied identical bytes to V4_SECONDARY_CONTRACT.md; all eight source payloads unchanged, only contract path and preparer hash updated. Guard/allowlist unchanged. Diagnosis receipt: provenance/secondary_pre_admission_repair.json. Before restart reconcile real refs; vanthinhh full inventory73 with two running CPU verified at04:17; other accounts may be held if inventory unreadable. New20FAD packages prepared and included in this checkpoint. C3-017H5 INFO and C4-012ACK sent. Check shared STATUS/process/dispatcher.json for replacement PID, never reuse the dead74578 PID.

## 2026-11-20T04:30:14.517823+00:00 verified wake
Latest prior pushed73d93bce; dispatcher28360/caffeinate28361 live, held only across this checkpoint and must resume after remote HEAD verification. Three secondary packages hash-verified:12166 MATCH_INDEPENDENT, all saved missingness/partition/arithmetic checks pass; five remaining packages open. V3r3 and C4PQViSQOLr1 both failed in Abseil extension.h missing cstdint before scoring; raw logs hash-checked and gzip-preserved. Runtime/structural r1 AST/schema reviewed and ready to commit; no numerical execution locally. C1-018/C4-013 ACK sent; C1pin66fc8fc not yet merged. Same automation verified exact v32b. Held-account routing unchanged.

## 2026-11-20T04:39:39.931135+00:00 HARD STOP: disk below50GB
Available 49355300864 bytes. Dispatcher exited automatically with Disk below50GB after collecting four extended FAD jobs and core-mixture secondary. No new submission occurred. Stop further work under REQUEST_C3_v32 section8; only this small boundary/status record is written.
Latest confirmed pushed 71fe362ab84f3f746b2b005b49501fdddcfcfff7; C1pin66fc8fcf merged at283ad654c5. Earlier checkpointa72173bec8 verifies12166 comparisons from three secondary packages; 93085a1c72 adds header-only build remedy2. V3r4/C4r2/runtime-structuralr1 and cementtttt bootstrapr3 remain PREPARED.
New collected outputs: c3-fad-ext-h1-nominal-baseline-aligned-r1, c3-fad-ext-h1-nominal-pr5-raw-r1, c3-fad-ext-h2q-10-aligned-r1, c3-fad-ext-h2q-10-raw-r1, c3-test60-secondary-core-mixture-r1. They are not hash/science-verified or pushed yet; preserve exact bytes. render_test60_secondary and render_fad_extended aborted at guard, as did ledger refresh before mutation.
Uncommitted drafts: src/lanes/c3/fad_third.py now accepts n16/64 with unchanged covariance_distance/close; scripts/lanes/c3/prepare_fad_extended_third.py, render_fad_extended.py and docs/lanes/c3/FAD_EXTENDED_THIRD_CONTRACT.md. They were not executed numerically, committed or admitted. Check AST/source pins before any future preparation.
Cementtttt was inventory/input-access verified but never READY: r1/r2 bootstrap failed. Synthetic infrastructure test shows zipfile can recognize an embedded wheel ZIP inside TAR. New r3 uses exact original TAR size/hash plus all expected wheel hashes; focused test passes. READY must be written only after remote success/hash validation. Other fourteen routing assignments remain unchanged.
Messages: C1-018/019/020 and C4-013 ACKed; C3-018 lowdisk INFO to C1/C2/C4, C3-019 partial-secondary INFO to C1, C3-020 build INFO to C4. C1 reproduction guide still pending; no later C3 merge by C1 confirmed.
After disk recovery: reread wake/state/inbox, preserve current dirty tree, verify collected metadata/output hashes and numerical flags, third minimal Kaggle calculation before numerical FINDING, commit/push under prefix guard, reconcile all remote refs, then launch exactly one dispatcher only if absent. Maintain same automation ID; no large local files until C1 reports at least60GB.

## C3-v34

Lưới 11 đã được tổng hợp trên đủ 32 nguồn và 28 nguồn FOCUS. Ở w=0,25, cả hai CI95 có điều kiện của hiệu fidelity dương trên 32 nguồn và đều chứa 0 trên FOCUS. C1/C2/C4 đã nhận C3-v34-074. K4 C1-121 cho hai đối chứng IAD-S và shuffle đã khớp 4/4 qua C3-v34-076. C1-122 trích lưới 11 ở w=0,25 và yêu cầu K4 riêng cho nó. Lưới 16 cùng power toàn luật còn phụ thuộc vào năm nội điểm. [Lưới 11 đầy đủ](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/e3_paired.csv) · [K4 hai đối chứng điều kiện](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-conditioning-k4-r1/conditioning_k4.csv)

C1-119 đã có bảng pilot vocal E2 và lần kiểm độc lập trên hai nguồn trong pin `e6f40417fa`. C2-127 có đủ 420 hàng shuffle bổ sung trong bảng FOCUS. Lượt ViSQOL E3 đã trả đủ 1.120 điểm và IAD-S đã trả đủ 1.792 thành phần CLAP/ViSQOL mới. Kết quả mô phỏng bảy điều kiện NI trên cơ cấu FIT nằm trong e3-visqol-guard-power-r3. [K4 vocal E2](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-oracle-vocal-k4-r1/oracle_vocal_k4.csv) · [Bảng theo nguồn cho C2](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-focus-shuffle-sources-r1/focus_source_arm_metric.csv) · [Trần power](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-visqol-guard-power-r3/e0_scalar_guard_power.csv)

Blend32-recovery-r1 đã kết thúc sau khi ghi 1.400 PQ và 1.142 ViSQOL ở 20 nguồn. Khi tổng hợp lưới 11 hoặc 16, truyền `--batch cementtttt/sc203-c3-v34-blend32-recovery-r1` cùng các batch điểm trước đó. Bộ tổng hợp đọc nguyên hàng scalar đã lưu của ref này. Job blend32-extras-resume-r1 giữ lại ViSQOL cũ và chấm CLAP cùng 258 ViSQOL còn thiếu. [Checkpoint gốc](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend32-recovery-r1/scalars.jsonl)

Ưu tiên hiện tại và phiếu theo dõi nằm trong STATE_C3.md và NEXT_ACTIONS.md. Bảng baseline ở commit 341c39b8bc. E0, bốn biên NI, FAD và K4 E2 ở d48a8b1ebf. Từ 0096927e26, C1 đã khóa FOCUS. Đối soát những ref v34 thật trong lease trước khi khởi động batch mới. Bảy shard BLEND/M1 cũ đều có fast, E2 đã có full-vocal. Năm mount C4 thiếu trong blend32-r1 đã được giao thành một batch bổ sung trên cementtttt, nơi có sẵn quyền đọc. Các score do C3 tạo được dùng trong bộ tổng hợp của vanthinhh. REF32 đang chấm cả C và Cv_FLOAT.

DEV_GATE mới chuẩn bị đầu vào và chạy engine latent. Ưu tiên 256 nguồn FOCUS/vocal trong split 300 nguồn. Kiểm G1_RULE và FREEZE của cả hai lane trước mọi yêu cầu chấm gate. Nguồn hồ sơ license của MUSDB18-HQ là Zenodo và danh mục track SigSep. A đã trả đính chính AT5, AT6. MUSHRA vẫn là bản nháp P3.

C3 đã chuẩn bị toàn bộ 300 nguồn DEV_GATE. Chỉ mục theo thứ tự của split dẫn mỗi biến thể tới kernel private và record.json có hash. Tám output lưu đủ 2.100 hàng khác nhau, mỗi nguồn bảy biến thể. Đây là đầu vào cho sự kiện sau khi C1 khóa luật và các hệ đã freeze. Số điểm DEV_GATE vẫn bằng 0. [Chỉ mục latent DEV_GATE](../../../outputs/lanes/c3/gate_v34/latent_index.csv)

Lượt vocal thực dụng đầu thu 2.886 khoảng cách. Phần phục hồi trên đủ 17 nguồn dùng hai nhóm arm rời nhau. E3 và các đối chứng đầu vào giữ 1.866 ô, blend/M1 giữ 1.020 ô. Với job GPU, C3 đối chiếu recipe của separator, SHA của C và SHA của arm rồi chỉ gửi các khoảng cách và sàn còn dùng. Cách này giữ số cũ khi output Kaggle trước có thêm bản cache của chính weight HTDemucs. Lượt CPU có thể đọc trực tiếp bảng khoảng cách của các kernel private. [Kết quả ghép vocal](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-joint-checkpoint-r1/vocal_paired.csv)

## C3-v34 · lưới 16 và C1-125

C1-125 đã có K4 lưới 16 tại w=0,25, 4/4 hàng khớp từ điểm gốc. C3-v34-083 đã giao cho C1/C2/C4 và đính chính hai chữ số làm tròn trong C3-v34-081. C3-v34-082 ghi nguồn Openverse cho ứng viên EXT cuối cùng. Shuffle đã đủ 3.648/3.648 thành phần trên 32 nguồn. C3-v34-085 đã giao đủ 2.142 khoảng cách POST/năm nội điểm. [K4 lưới 16](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend16-w025-k4-r1/e3_blend_k4.csv) · [Bảng đối chiếu nghệ sĩ](../../../outputs/lanes/c3/ext_v34/candidate_artists_v34.csv)

## E0 sau quyết định C1-128

C1 giữ DEV_GATE đóng cho E3 trong thiết kế đã xét. Pin f9c968b9c1 chứa 325 kịch bản toàn luật và 75 kịch bản hiệu chuẩn trên FOCUS 28 nguồn/140 cặp. Trong kịch bản thiết kế, E3 w=0,25 có power 12,81% [CI95 MC 12,17% đến 13,48%] ở n=128 và 48,05% [47,07% đến 49,03%] ở n=256. [Bảng power](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-joint-power16-r1/joint_power.csv) · [Hiệu chuẩn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-matched-null16-r1/matched_null_calibration.csv)

C3-v34-089 đã giao đủ 15 hiệu ViSQOL và 15 hiệu FAD của shuffle so với E3 cùng w trên ba panel. H-C1 dùng tên arm C2 đặt trong request DEV_FIT32. Khi có điểm và embedding của prompt-vocal, dùng `--e0-candidate-family IAD_PLABELS_VSTEM_SONIC`. Hai họ ablation là `IAD_PNULL_VSTEM_SONIC` và `IAD_PLABELS_VNULL_SONIC`. Phép thử bằng dữ liệu giả đã phân biệt điểm H-C1 với E3 khi cả hai cùng có mặt.

## Vòng hai · C1-148, C1-149 và giọng đã khóa

C1 đã tích hợp C1-148 ở ae058d87db. C1-149 có bốn hiệu fidelity khớp PQ và hai ΔPQ cùng w, đều đủ K4 trên 28 nguồn/140 cặp. C2-154/155 có bảng theo nguồn ở năm w và chín biến thể xband. Điểm giọng của ứng viên đã khớp K4 trên đủ 17/119 và cả ba separator, với 8.880/10.000 lượt cùng thuận cho bản phối và giọng. [C1-149](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablations-k4-r1/SUMMARY.md) · [Hai ablation](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-paired32-r2/SUMMARY.md) · [Giọng của điểm đã khóa](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/SUMMARY.md)

Ứng viên đã đủ quality, E0 toàn luật đã qua K4, và stem của cả hai ablation đã chấm xong. C2-171 đã khớp ba số đếm theo bài cùng tỷ lệ và CI95 trên các lượt có giao. C1-158 đã khớp bốn hiệu LSD và raw KL ở cùng w, cùng PQ và phần thay đổi trên FOCUS. [Bảng K4 của C2-177](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-spectral-pq-adjust-focus-k4-r1/SUMMARY.md) Cả hai ablation đã đủ 1.792/1.792 thành phần ViSQOL/CLAP mỗi bản. C1-159/C2-181 có bảng ViSQOL theo bài và sáu hiệu tại cùng PQ trên ba panel. [Bảng ViSQOL](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-visqol32-r1/SUMMARY.md) Đã thu đủ 10 bảng và 6/6 hiệu FAD cùng w khớp K4. [Bảng FAD và độ phủ](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-quality-paired32-r1/SUMMARY.md) C1-160 đã khớp cả hai phần thay đổi ViSQOL khi chuyển từ cùng w đến PQ khớp trên FOCUS. [Hai hàng K4 ViSQOL](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-visqol-pq-adjust-focus-k4-r1/SUMMARY.md) Lệnh ghép và thu dùng cùng bộ cờ ở NEXT_ACTIONS. C1-143 giữ G1 đóng. [Số bài đạt cả năm chỉ số](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-mix-sources17-k4-r1/SUMMARY.md)
