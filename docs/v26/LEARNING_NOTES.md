# Ghi nhớ v26 — học trước khi chạy

Đọc ngày 17/11/2026; bản ghim upstream `ab32b2d`. `U/` = `outputs/v25/provenance/upstream/`; SHA/URL ở `U/source_index.json`. Đã kiểm là đọc tệp hoặc receipt thật; giả định không phải kết quả chạy. Đọc lại sau resume/compaction, trước submit và sau khoảng gián đoạn >15 phút.

## 1. Dự án trong 10 dòng
1. Mục tiêu: cải thiện SonicMaster, hình thành bài báo bằng audit pipeline inference, không retrain (REQUEST_v26.md §0).
2. Mentor 16/11 yêu cầu tiếp SkipChunk và đọc thêm; đây là thông tin người dùng cung cấp, không phải biên bản tôi tự xác minh (§0).
3. K1 là mẫu: lỗi chunk dư và stitch lệch, đã có phép đo TRAIN (`docs/v25/K1_SKIPCHUNK.md:5–18`).
4. Tai E1–E9/E2m full40 đã hoàn tất, 0 adopted; M1 chưa frozen tại handoff (`HANDOFF_v25l_20261117T0305Z.md`, mục M1).
5. Không mở thêm tai/threshold; M2 chỉ appendix mô tả, present = NA khi chưa adopted (REQUEST §4).
6. Phase A giữ để trả lời TA; chưa suy importance khi thiếu 40 joint (`docs/v25/learn/A_FINAL.md:9`).
7. K-track đi K4 → K1+ → K6 → K2 → K3 → K5 → K7, item đang chạy không chặn item sau (REQUEST §5).
8. Hạn VN: học/reconcile 17/11 18:00; M1 17/11 23:59; K4 18/11 23:59; Phase A cutoff 19/11 18:00; M2 19/11 23:59 (§8).
9. K1+/K6 20/11; K2/K3/K5 21/11; R2 22/11 23:59; G1 30/11. Họp 23/11 là giả định (§7–8).
10. Chỉ TRAIN để lựa chọn; panel192 chỉ mô tả, official test khóa F8; mọi compute trên Kaggle, Mac chỉ điều phối (§10).

## 2. SkipChunk: cơ chế và phép đo mẫu
`U/infer_single.py:107–124`: chunk 30 s, overlap 10 s, stride 20 s; điều kiện `start<T` tạo start 0 và 882000 cho T=1323000. Chunk hai có 10 s dữ liệu + 20 s zero. Encode dùng mode (:129–136); decode (:163) có 645×2048=1320960 mẫu theo trace K1, hụt 2040 (46,26 ms). Clamp trước carry (:165–170). Stitch (:172–183) dùng đuôi decoded nên origin chunk sau sớm 2040 mẫu mỗi seam.

`src/v25/engine/core.py:64–71` dừng khi chunk phủ đủ; :81–111 đặt `stitch=fix` theo true start, chuẩn hóa weights trên support thật. EXACT FP32 chạy một pass; OFFICIAL FP32 giữ loop; S_fix restitch chính chunks OFFICIAL, chunk2 riêng tách content/context khỏi vị trí. FP32 ở đây vẫn bật TF32 theo reference (:154–157), không gọi là IEEE FP32 tắt TF32.

Cohort K1 cũ: 12 nguồn TRAIN mới tại thời điểm khóa, 6/6 vocal, 2 degradation mỗi nguồn; không dùng lại để tuyên bố replication mới (`docs/v25/learn/K1.md:17`). `k1_score_worker.py:37–87`: raw/aligned cùng common support 1320960, vùng đầu/tail/crossfade; pinned CPU FP32. `learn/K1.md:40–43`: paired delta rồi mean trong source, percentile CI95 10000 source draws, seed 20261115; không coi 24 clips độc lập. K1 tail S_off−S_on PQ −0,2931 [−0,4689;−0,1402], ViSQOL −0,1660 [−0,2269;−0,1127] là số kế thừa đã ghi trong `K1_SKIPCHUNK.md:12`, không chạy lại. Long proxy lặp cùng interval dưới ba degradation, không phải nhạc liên tục (:20–31).

## 3. Bản đồ pipeline và vị trí cần kiểm
Đã đọc toàn bộ `docs/v25/PIPELINE_MAP.md` và các đoạn upstream dưới đây. Những dòng lịch sử “T0 đang kiểm” trong map không thay trạng thái kết quả mới hơn.

| Bước | Vị trí và điểm cần kiểm |
|---|---|
| Load, channel, rate | `U/infer_single.py:93–105`: mono→stereo, lấy 2 kênh, resample; không normalize. |
| Loader train | `U/official_utils.py:69–94,152–171`: pad/crop, duration=30; normalize chỉ định nghĩa :50–53. Chưa xác minh caller train/alt text: AGR-01. |
| Chunk/pad | `U/infer_single.py:107–124`: start/stride/zero context; engine :204–211. |
| VAE encode | `U/infer_single.py:129–136`: mode, batched; config `U/configs/tangoflux_config.yaml:28` khóa 645 frames. |
| Text/duration | `U/official_model.py:385–418,433–435`: CFG gate >1, pooling masked text, duration token; embedder :272–286. |
| Audio reference | `U/official_model.py:421–430`: None→zero; :524–531 train lấy 1/3 clean, giữ 25%. |
| Timesteps/solver | `U/official_model.py:444–497`: linspace 1→0, Euler; :452 Gaussian bị comment. Train sampler ở `U/official_utils.py:15–47`. |
| Decode/clamp/carry | `U/infer_single.py:163–170`: support ngắn, clamp rồi encode đuôi. `inference_fullsong.py:255–260` không clamp tường minh trước carry. |
| Stitch/export | `U/infer_single.py:172–197`: overlap theo decoded, không trim/subtype tường minh; engine :245–252 trim/pad và lưu raw lengths. |
| Metric | `scripts/v25/k1_score_worker.py:63–77`, `src/v25/toolkit/segments.py:66–84`: support, lag, mono ViSQOL, PCM16; KL/SSIM/PQ/FAD phải giữ preprocessing ghim. |

## 4. Recipe chạy paired experiment bằng công cụ hiện có
1. Khóa cohort metadata và learn/prereg v26; seed rank 20261117, loại mọi cohort cũ/registry; half vocal, đủ 6 groups. K4 ngoại lệ có chủ đích: dùng outputs TRAIN đã có, không inference mới (REQUEST §5.2).
2. Tái dùng `scripts/v25/prepare_k1_stage.py`/stage worker làm mẫu tải input chỉ trên Kaggle; manifest ghim revision, cohort hash, C/X hashes. Tên K1 cũ hard-coded: viết adapter v26 trước dùng, tuyệt đối không chạy lại gói DONE.
3. Mẫu `prepare_k1_inference.py:20–57`: lấy runtime đã COMPLETE, nhúng engine/model/config, AST; `Config.preset('EXACT')`, `Config.preset('OFFICIAL',save_chunks=True)`; S_fix cùng chunks bằng `stitch_chunks(...,'fix')`. WAV FLOAT, trace raw lengths/timings/clamp; engine giữ FP32 và mode.
4. Nhúng spec/source hashes trong `run.py`, ghi private metadata, result_path/collect_roots, timeout dự báo; commit prereg + package chính xác trước submit. `.qa/v15-remote/bin/python` là interpreter. Mẫu scorer `prepare_k1_score.py:16–49` dùng nguyên runtime/pins của `t0-score-r2`; không đổi scorer theo kết quả.
5. Đọc REQUEST §0/§5 + notes + STATE + AG outbox; kiểm STOP/disk/branch. Dùng `scripts/v25/job.py submit outputs/v25/jobs/v26-<job>`: lưu package v26 trong kho job hiện có để bộ đếm :67,:87 thấy mọi phiên; cohort/provenance/report mới ở v26. Không cần dispatcher mới. GPU phải quota thật mới (:101–106), ≤2 GPU/≤5 CPU/account.
6. Guard `scripts/v25/dispatch_io.py:exact_ref_before_submit`, được gọi bởi `job.py:130–148`: status + inventory đúng owner, phân trang; ref tồn tại thì reconcile source SHA/private, không tạo version mới. 403 đơn lẻ không chứng minh absence (`docs/v25/BLOCKED.md:9–10`). Không submit bên ngoài guard.
7. `job.py status <folder>`; terminal thì `job.py collect <folder>`: bytes/hash, metadata nhỏ về Mac; audio giữ Kaggle, bảng ≥5 MB chỉ stream hash (:198–246). Kiểm từng hash và result coverage, không đánh đồng COMPLETE kỹ thuật với đủ cấu hình.
8. `python -m src.v25.toolkit.registry <manifest>` nhập rows idempotent, từ chối SHA/identity/run_id conflict (`registry.py:59–168`). Báo CI từ worker Kaggle, bootstrap source 10000; FAD là metric tập hợp, không gán cho một clip. Runtime, raw/aligned, missingness cùng báo.
9. Thu/commit kết quả; cập nhật PIPELINE_AUDIT, STATE≤20 dòng và handoff. Tối đa 3 code attempts với remedy cụ thể; không làm lại DONE. Bước chưa biết phải ghi trước launch, không đoán mounts/runtime.

## 5. Dùng output Antigravity
Chỉ đọc `~/Documents/ChatGPT/sc203-ag-v26/OUTBOX_AG.md`, không ghi thư mục đó. Copy output vào `docs/v26/ag_import/YYYYMMDD/`, lưu SHA256/nguồn/thời điểm trong IMPORT_LOG. Lấy ≥3 claim ngẫu nhiên/file, tự mở file:line hoặc URL/page; ghi PASS/FAIL trong AG_VERIFY_LOG. Có FAIL thì chỉ dùng claims đã tự kiểm, không nhập toàn bộ làm fact (REQUEST §1). Hiện outbox chưa tồn tại lúc kiểm đầu; không suy Antigravity đã nhận hoặc làm xong.

## 6. Bài học đắt, quy tắc hiện tại
- Đẩy output về X để tăng Mel-SSIM không đủ chứng minh chất lượng (`REQUEST_v25j_FOCUS.md:36`): ưu tiên PQ/ViSQOL vùng đích; Mel-SSIM phụ.
- Small pilot không chứng minh generality (`K1_SKIPCHUNK.md:11–18`): pilot16 → scale64, source CI, không đổi gate sau số liệu.
- Thin-SVD lệch reference (`BLOCKED.md:3–4`): giữ pinned FAD/threshold, acceptance thật trước recovery.
- Job COMPLETE nhưng worker sai route (`BLOCKED.md`, 17/11 09:23): kiểm required_configs, không chỉ status API.
- DNS/transport vòng lặp (`BLOCKED.md:18–27`): tối đa ba remedies rồi park, dùng nhánh độc lập.
- 403/uncertain save (:9–10): chứng minh absence, không submit lại mù.
- Ceremony và restart không có tiến triển (`RECONCILE.md:180–267`): chỉ commit state change/kết quả/launch thật, không commit “still running”.
- Zero seed floor (`learn/A_FINAL.md:19`): deterministic không phải noise estimate; dùng CI giữa nguồn.

## 7. Quiz tự kiểm (10 câu)
1. Vì sao 30 s có hai chunks? `start<T`, stride20 s (`U/infer_single.py:118–124`).
2. Thiếu bao nhiêu mẫu? 1323000−645×2048=2040; trace K1, báo cáo :14; phép tính không thay GPU evidence.
3. Clamp trước carry ở đâu? `U/infer_single.py:165–170`; fullsong :255–260 khác.
4. Train pooled audio nhận gì? 215 clean latent frames đầu; giữ 25% (`official_model.py:524–531`).
5. First-chunk infer nhận gì? None → zero projection (:421–426); CFG ghép zero/reference khi guidance>1.
6. Entry 100 Euler/empty text? `U/inference_ptload_batch.py:277–292`.
7. Metric nào mono? CLAP embedding mixdown `scripts/v20/metric_runtime.py:87–93`; ViSQOL `ablation_metrics.py:104`; Mel-SSIM/KL mixdown tại `scripts/v16/upstream_runtime.py:25–28,42–46` (khớp source nhúng t0-score-r2 SHA1c44f286…); PQ mono theo [source chính thức](https://raw.githubusercontent.com/facebookresearch/audiobox-aesthetics/main/src/audiobox_aesthetics/infer.py):138–164. Version ghim0.0.4 sẽ được worker xác minh; stereo attribute riêng ở `outputs/v25/provenance/pinned_scorer/evaluate_control_multiple_degs_mass.py:98–110`.
8. Vì sao floor zero? mode + eval + flow bắt đầu từ X, Gaussian bị comment (:452); raw roundoff PQ/FAD vẫn giữ (`learn/A_FINAL.md:19`).
9. Có ViSQOL 1 s hoặc block46 ms không? Wrapper ghim trả None dưới3 s (`segments.py:70`); báo NA và context riêng, không pad giả để gọi “1 s score”.
10. Vì sao resample source? Hai degradation cùng source phụ thuộc; paired indices giữ các arms cùng draw (`learn/K1.md:40–43`; [SciPy bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html), paired=True).
