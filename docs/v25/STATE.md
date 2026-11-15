# Trạng thái SonicMaster v25
Cập nhật: 2026-11-15T16:24:53.393258+00:00; REQUEST v25g + REQUEST_SESSION_v25i; IN_PROGRESS.
Branch research-v5-panel; pull --ff-only up-to-date; không root STOP.
Disk >50 GB; SC203 101312704 KiB; 5 legacy files giữ nguyên, đã backup SHA.
Mac chỉ orchestration/metadata; không tải audio/model; tổng download cũ <60GB chưa xác minh.
Không human listening; T4/kits/rater/manual gates CANCELLED_BY_USER; nhãn tự động.
S1–S3/inventory/L0 DONE; T1/T2/T3/T7 DONE; không làm lại.
T0 DONE parity32/32; EXACT2.755s/item; APPROX0.926s/item.
APPROX−EXACT ViSQOL−.049[−.107,−.005]; baseline EXACT; V/Cv FP32.
T6 DONE test1000=530/317/153; train198=119/57/22 vocal/no_vocal/ambiguous.
K0 DONE20/20items,40/40regions EXACT; mincorr.9999999781;5600 làS_on.
Scorer→Table1/F7 UNRESOLVED; search closed; không Reproductionv2.
K1 inference COMPLETE24clips/4arms; CPU p0/p1 COMPLETE24clips/1200regions; synthesis COMPLETE3/3fixtures, đã thu/import.
K1 long lquang rejected2GPU limit trước compute; mirror aaj PRIVATE_VERIFIED,12inputs; job900s SUBMITTED/private verified.
Long proxy nối3degradation cùng30s; loại splice30/60s khỏi seam interpretation.
A stage gốc64/128PCM identities DONE; giữ62configs và budget32Kaggle quota-hours gồm pilot.
A pilot4×29 EXACT QUEUED; chưa runtime/quality; projection fixtures4/4 PASS; chưa có projection thật hoặc quyết định subset.
A staging CLOSED: aaj r4 COMPLETE64; sáuowner còn lại platform fail→DROP saufixedretry.
A sweep sẽ dùngaaj+lquang đủ64inputs; giữmọicheckpoint/logs; không retryowner đãdrop.
W1 sample192sources/12cells×16+16repeats DONE; sampleSHAfb708e2b….
W1 audio COMPLETE192 C/X/V/Cv/S; S EXACT; V/CvFP32;1473.768s;576registry rows imported.
W1 metadata7files SHA verified; audio ởKaggle;16repeats sẽ rerun scoring độc lập.
T5 wheels10 COMPLETE/private; assetsr2 QUEUED offline, không submit lại.
Machine assets COMPLETE24files/3wheels; owner machine-wheels PRIVATE_VERIFIED.
Machine listening protocol locked; calibration fixtures8/8PASS trênKaggle; chưa ear validated.
Machine pilot chờT5assets; duplicate wheels xử lýtheoSHA; registry3819rows.
Expanded battery/W2 chưa chạy; cần machine pilot/fullTRAIN gates và independent agreement.
T8 CLOSED NOT ADOPTED: CPU50/50, KL×1000 diff1.485e−4>1e−6; pinned evaluator giữ nguyên.
T8 batch1110.329s/worker1217.177s CPU;50rows nhập; GPU UNVALIDATED/NOT ADOPTED.
W3 CPU pilot COMPLETE25whole/150segments; 5/5 repeats identical; chỉ mô tả test, không dùng chọn method.
K1: H-a PASS; H-c chỉ point-mean PASS, chưa equivalence; H-b/d INCONCLUSIVE vì E9 chưa validated.
v25i: research notebook/anatomy→12candidates/top3pilots≤30h→scale-up; training nhỏ được phép trênTRAIN/dev.
run.py+manifest commit trước submit; collect commit≤30phút; path-specific git add.
Handoff: tiếp tục queue→khóa top3/split/criteria→launch method pilots; chưa có method WIN/KILL.
