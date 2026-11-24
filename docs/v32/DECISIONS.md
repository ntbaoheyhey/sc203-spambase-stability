# Quyết định v32

## 2026-11-20T01:46:02.781137+00:00 — v32: C1 tích hợp, B là paper chính

Người dùng quyết định20/11 08:37VN: Method B do C2 là paper chính hướng ISMIR2027; A là audit trung thực với kết quả âm, tích hợp hoặc bài ngắn. C1 không viết METHOD_B_DESIGN. C3 nhận committed H evidence để tái tính; test60 chỉ gửi sau full VERDICT. Lease v1 đúng G1, không residual C1 trên C2/C3. Owner mới chỉ thuộc C1; submit đọc lại lease và live owner inventory gồm QUEUED. Dispatcher không gọi choose_account/ready_accounts nên không reload.

REQUEST_v32 giữ nguyên bytes. Hook bỏ qua đúng literal placeholder backtick `/Users/...` trong ví dụ; host path thật/secret vẫn bị chặn và được test. Không đổi gate/scorer/cohort/kết quả. [Authority](REQUEST_v32_LANES.md), [receipt](../../outputs/v32/provenance/c1_resume.json).

## 2026-11-20T01:57:12Z — khóa IAM dùng chung; không đổi dispatcher

ACK C3-004: mọi lane dùng cùng inode lock do C1 tạo trong `outputs/account-onboarding/20261119/access/` của worktree C1. Tên lock là20 ký tự đầu SHA256 UTF-8 `kind:ref`, cộng `.lock`; kind là `dataset` hoặc `kernel`. Lane mở read-only, lấy `fcntl.flock(LOCK_EX)`, không unlink/replace; resource chưa có lock thì gửi CHANGE_REQUEST để C1 tạo. Receipt/intent vẫn nằm trong prefix của lane. Lock dataset metric wheels hiện có là `c4afaf1e482a6086f939.lock`. C2 cũng nhận INFO C1-005. Giữ add-only/private và readback owner/version/source hash cùng mọi role/member cũ; không thay account leases hoặc IAM trong quyết định này.

Hai bundle core đã COMPLETE theo exact-ref API; sole dispatcher25688/caffeinate25690 giữ nguyên. Automation cùng ID ACTIVE15phút/promptv32. Không dùng nội dung hold lịch sử trong handoff làm chỉ thị mới; REQUEST_v32 là authority hiện hành, bốn STOP vắng. Đĩa57,9GB: chỉ file nhỏ mới. [Receipt resume](../../outputs/v32/provenance/resume_20261120T015708Z.json).

## 2026-11-20T01:58:02Z — H6 chỉ kiểm identity metadata

Inventory798 nguồn/5586 item được kiểm hash và identity mapping, chưa đủ official1000/7000 hoặc exact-config reuse. Không dùng score fields để chọn dữ liệu, method hay baseline. Giữ DRAFT/F8 trống và không tạo official job; [audit](H6_METADATA_AUDIT.md).

## 2026-11-20T02:19:27.783816+00:00 — v32b: C4 và lease v2

Chuyển khanhvyk, gianghuongtruong, mnhcutephoomaique, hoangan269 từ C1 sang C4 theo REQUEST_v32b_C4. Đối soát mới qua API cho71 manifest C1:69 terminal,2 ref lịch sử absent trong profile đã authenticate; không ACTIVE/PREPARED, c1_residual=[]. Ghi lease nguyên tử, tăng version2 và giữ history. Bốn metadata tests PASS: owner thuộc lease, STOP, residual exact ref, duplicate lease, capacity tính QUEUED/untracked và path guard. Dispatcher25688/caffeinate25690 không reload; automation cùngID ACTIVE15phút/promptv32b. [Snapshot lease/audit](../../outputs/v32/provenance/account_leases_v2.json), [resume](../../outputs/v32/provenance/resume_v32b.json).

Lease transfer không cấp quyền submit: mọi lane đọc lại lease, full live capacity gồmQUEUED và quota ngay trước GPU. Full inventory cũ của khanhvyk lỗi404 và mnhcutephoomaique lỗi429 không được coi là capacity PASS. Sáu IAM lock theo C4-005 đã có trên inode gốc C1; C4 mở read-only/flock, tự giữ add-only/viewer/readback receipt trong prefix. C1 chưa đổi IAM. [Lock receipt](../../outputs/v32/provenance/c4_shared_locks.json). Harness thuộc C4; C1 chỉ merge sau kiểm prefix, C2/C3 dùng commit đã merge và pin.

## 2026-11-20T02:19:27.783816+00:00 — dung lượng dưới60GB, evidence bất biến

Đĩa hiện54.184GB; audit đã ghi20 mục lớn nhất, chỉ dọn167 bytecode tái tạo được (1,931,927bytes). Không xóa evidence/output/gitobjects/venv hoặc file lane; mục tiêu65GB chưa đạt. DECISION_REQUEST về nơi archive nằm trong CHAT_OUTBOX và DISK_AUDIT_v32b; chưa có backup/approval để xóa evidence. Chỉ metadata/prose/render nhỏ; dưới50GB là hard stop. [Audit](DISK_AUDIT_v32b.md).

## 2026-11-20T02:19:27.783816+00:00 — tích hợp verdict đầy đủ, không diễn giải tên umbrella thành cơ chế

Full test60 đã verified và pushcbbefac055: SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE. A−F/B−F có lowerCI>0 nhưng mọi paired A−B CI chứa0 ở ba separator/raw-aligned. Giữ gate và subreason; không quy kết separator floor gây thất bại, không equivalence/causal attribution. Primary48 đủ;2322 dòng secondary có missingness/NA vẫn hiển thị. [Diễn giải](LOCALISATION_INTERPRETATION.md), [review metadata C1](../../outputs/v32/provenance/localisation_full_reviewed.json).

C3 và C4 đã ACK full verdict. C2 chưa gửi prereg mù đã commit/push nên không gửi verdict body/path cho C2. C2-DEV001 về vô tình hiển thị official-test lịch sử đã được ACK; cần evidence deviation committed để C3 đánh giá. C1 không thiết kế/chọn Method B. B là paper chính, A là audit trung thực; F8 trống. Chỉ tạo reading copy v32 từ prose commit mới, giữ PDF16trang và mọi report/receipt H/localisation đã hoàn tất.

## 2026-11-20T02:40:24.082407+00:00 — hoàn tất review bản đọc, giữ pin và giới hạn C3

Bản đọc v32 từ prose7cf11c6344 đã kiểm14 trang/119 khối/82 URL, source và renderer hashes khớp. Receipt review riêng không sửa render receipt lịch sử hoặc report khoa học. PDF v29 và R2 giữ nguyên. Tiếp nhận C3 tại b4815782254: scalar/runtime/H5/H2-G/structural khớp; FAD/V3/V4 và manuscript độc lập chưa verified. C1 kiểm bytes/flags, không chạy số trên Mac và không đổi gate/verdict. [Review](../../outputs/v32/provenance/reading_copy_reviewed.json), [C3](C3_PRIMARY_INTAKE.md).

C2 deviation committed đã xác nhận, không mở blindgate; phạm vi blindness phải ghi đúng test60/confirm, không phủ nhận historical official-test exposure. C4-007 đã ACK sau kiểm commit54e7576850: lỗi capacity404 trước save có evidence, guardr2 result/proof khớp. Giữ fail-closed, exact ref/live capacity/quota trước mỗi admission; lease transfer không cấp quyền submit. Không MERGE_READY/FREEZE và không lane merge. [Intake](../../outputs/v32/provenance/lane_evidence_intake.json).

## 2026-11-20T02:41:43.337034+00:00 — ACK C2-012, giới hạn checkpoint exposure

Đọc C2-D008/data audit tại df3c3b6fe4: inner TRAIN/val/test metadata không chứng minh tập huấn luyện của released checkpoint. Chấp nhận tiếp tục phần thiết kế/khóa source-disjoint SC203-held-out inner TRAIN đã thuộc v32, luôn ghi exposure UNKNOWN; không cho claim model-unseen hoặc chọn Method B từ test60. Cohort144/240 còn prospective, C2/C4 khóa theo protocol. Claim unseen cần weight-bound source provenance hoặc quyết định riêng cho external confirmation; chưa cấp quyền external data/official evaluation. [Receipt](../../outputs/v32/provenance/c2_provenance_intake.json).

## 2026-11-20T02:46:57.865159+00:00 — bổ sung identity H6 từ metadata đãcache

Dùng đúng receipt c3fbba907378 và revision04cc0dd51ff; chỉ định danh/shard/ordinal/globalindex/interval, không score fields hoặc waveform. Kiểm1.894hashes, đủ1.000source/7.000item và đối chiếu5.586cached IDs; bản đồ khoảng1MB, không job. Phần thiếu identity metadata được giải quyết; reuse/clean reference bytes/final protocol/FREEZE/F8 chưa có authority. Không đổi completed H6 cache report hay PDF đãreviewed; [addendum](H6_IDENTITY_ADDENDUM.md) giữ riêng chronology.

## 2026-11-20T03:08:19.434814+00:00 — C2 nhánh N và tiếp nhận C3 test60, không sửa gate

C1 kiểm cohort144/240 tại29abee2612:384row/352shard,110identitypins/4374exclusions. Sau đó blind prereg3e92262967 và SHA23d4db8d42014 đãpush/đọc lại trước VERDICT C1-012. C2 ACK mapping N cho SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE; không tìm V/T, không scientific GPU/confirm. Giữ cohort/infrastructure, viết report âm. Hướng thay thế cần thiết kế/authority độc lập, không đổi mapping sau outcome. C4 đã nhận INFO, không hủy job đang chạy. [Cohort và release](C2_COHORT_INTAKE.md).

C3 test60 tại5332cfc7a1 khớp66primary/floor/loss/gates/verdict. Hai third H1 xác nhận outside-tolerance point; K1third/cutoff chưa đủ evidence, ba point MISMATCH và bốn CI MATCH_WITHIN_MC giữ nguyên. Không đổi estimator/tolerance/verdict hoặc chạy lại K/H; C1 chỉ cập nhật scope manuscript. [Test60](C3_TEST60_INTAKE.md), [FAD](C3_FAD_INTAKE.md).

MERGE_READY C2-018 và C3-006 đã independently prefix-check100/198 paths và merge một lần/lane, hooks PASS, push. Partial merge không chứng nhận pending results, CUDA hoặc scientific admission. Giữ automation cùngID, sole dispatcher và leasesv2; chỉ file nhỏ. [Merge receipt](../../outputs/v32/provenance/lane_merges_reviewed.json), [control](../../outputs/v32/provenance/integration_control_reviewed.json).

## 2026-11-20T03:09:38.566882+00:00 — C4-008 shared lock, không thay IAM

Tạo đúng original C1 inode cho `dataset:lquangnhtt/sc203-v25-analysis-wheels`, tên SHA-prefix `f7f6627ed125fad840e1.lock`; giữ58inode trước đó, không unlink/replace hoặc đổi resource owner/version/roles. C4 tự dùng read-only/flock và intent/readback guard. Request chỉ cho fixed-TRAIN harness smoke đãthuộc phạm viC4, không mở C2 dev/confirm dưới nhánhN. [Receipt](../../outputs/v32/provenance/c4_analysis_wheels_lock.json).

## 2026-11-20T03:26:24.141072+00:00 — tiếp nhận final N, C4 partial và FAD numerical findings

[Báo cáo N của C2](C2_N_DISPOSITION.md) đã hoàn tất tại `c65619341a` (report commit `96786d3168`), C1 đã kiểm SHA/timing/copied primary và gates. Blind prereg `3e92262967` có trước VERDICT C1-012 và ánh xạ SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE sang **N / no V/T search**. Không method fit, scientific GPU hay confirm; đây là disposition của gate, không là thất bại thực nghiệm của một phương pháp đã đánh giá. Mục tiêu paper có phương pháp mới chưa đạt. Cohort144/240 giữ nguyên; checkpoint exposure UNKNOWN, artist/album independence UNPROVED, waveform hashes pending. Bản final N chưa merge vào C1; C2-022 NONBLOCKING không merge trước `2026-11-20T05:02:08+00:00`. F8 vẫn trống.

[C4 scalar harness](C4_SCALAR_INTAKE.md) đã merge tại `07ee6d87fb` từ lane pin `8c0027edf4`: 189 path đúng prefix, 19 source bundled trùng từng byte với package H1 gốc. Hai nguồn TRAIN cố định, năm arm × sáu hàng mỗi nguồn = 60 scalar rows; receipts Kaggle ghi sai khác tối đa 0 cho PQ/ViSQOL/Mel-SSIM/directional KL và exact support/lag/evaluator binding. C3 đã nhận pin C1 để kiểm độc lập. FAD distribution, vocal scoring, full harness admission và FREEZE còn mở; không C2 dev/confirm theo nhánh N.

[FAD intake C3](C3_FAD_INTAKE.md): tại `0f4f5e376a`, cả ba point MISMATCH (K1 raw, H1 raw/aligned) đã có phép tính thứ ba xác nhận. K1 aligned MATCH_INDEPENDENT; bốn CI MATCH_WITHIN_MC và NI upper PASS theo tolerance đã khóa. H1 aligned tái lập được point C1 khi dùng cutoff gốc; chẩn đoán cutoff của hai mode raw chưa hoàn tất. Giữ số C1 gốc với nhãn pinned estimator, báo riêng số độc lập; không đổi estimator, tolerance, verdict hoặc chứng nhận full five-gate WIN. [Deviation về báo cáo](DEVIATIONS.md).

[Exact-ref readback](../../outputs/v32/provenance/resume_integrator_20261120T032059Z.json): sáu aggregate COMPLETE; W5 PREPARED authenticated-absent;0 active C1 và không submit. Dispatcher25688/caffeinate25690 duy nhất, automation ACTIVE15phút cùngID/promptv32b; leasev2/c1_residual=[] giữ nguyên. Đĩa 54.157GB, chỉ file nhỏ. Bốn STOP vắng; không xóa evidence hoặc đổi process/automation của lane.

## 2026-11-20T03:39:16.111918+00:00 — C3-010/011: nhận đủ cutoff diagnostics và audit N

[FAD intake C3](C3_FAD_INTAKE.md): tại `ca4be529ae`, ba point MISMATCH (K1 raw, H1 raw/aligned) vẫn được phép tính thứ ba xác nhận; K1 aligned MATCH_INDEPENDENT. Bốn CI MATCH_WITHIN_MC và NI upper PASS theo tolerance đã khóa. Cả ba diagnostic dùng cutoff gốc đều tái lập point C1; đây là kiểm implementation sau quan sát, không là evidence thống kê độc lập. Giữ số C1 gốc có nhãn pinned estimator và số C3 riêng; không đổi estimator, tolerance, verdict hoặc chứng nhận full five-gate WIN. [Receipt cập nhật](../../outputs/v32/provenance/c3_cutoff_and_N_intake.json), [deviation](DEVIATIONS.md).

C3 đã kiểm báo cáo N tại `ca4be529ae`: 18 contrasts/54 số hiển thị khớp primary được kiểm độc lập; prereg/cohort/timeline ghi nhận không có sai khác cụ thể trong scope đó. Records không loại trừ unlogged prior reads/jobs; artist/waveform/checkpoint independence và synthetic-power numerical audit còn ngoài chứng nhận. [Receipt tiếp nhận C1](../../outputs/v32/provenance/c3_cutoff_and_N_intake.json). N/no V/T/confirm giữ nguyên.

Tiếp nhận tại commit pin không là merge lane hoặc scientific admission. Ba MINOR findings giữ nguyên; mô tả implementation đã được bổ sung. C2-025 vẫn batch sau05:02:08UTC; F8 trống, Method B N và C4 full harness chưa được mở.

## 2026-11-20T03:46:46.493205+00:00 — C4-011: 16 original IAM locks cho FAD TRAIN

Tiếp nhận request pin `01d3f6146e3fa5be756d0b6281bb2ae8f92f018b`; C1 kiểm đủ 15 scorer H1 p01–p15 và aggregate H1 là COMPLETE, tên khóa theo SHA256 của `kernel:<exact-ref>`. Tạo thiếu bằng exclusive-create, giữ nguyên inode/bytes của mọi khóa đã có; không thay IAM, owner, version, source hoặc submit job. C4 tự thực hiện add-only viewer intent/readback trên lease của mình. Phạm vi là saved-vector parity TRAIN, không C2 dev/confirm, không test60/official, không full harness/FREEZE. [Receipt](../../outputs/v32/provenance/c4_fad_shared_locks.json).

## 2026-11-20T03:53:00.034987+00:00 — nhận C3 secondary scope, giữ N và batching

C3 đã kiểm các aggregate H2-Q/H3/H4/H7 tại `c7679aaab5a`: 144/48/72/12 đối chiếu, tổng276 MATCH_INDEPENDENT. C1 kiểm669 input pins, AST/payload nguyên bytes, bốn exact refs COMPLETE/private-v1/source và output hashes. H3 giữ hai NULL và Resemble whole ViSQOL NI FAIL; H4 giữ NO_RESOLVED_MECHANISM; H7 có384channel-RMS/12sign labels khớp. Phạm vi là saved scalar aggregation/decision logic; không chứng nhận FAD/runtime/structural aliases/waveform scoring hoặc secondary test60. [Intake](C3_SECONDARY_INTAKE.md), [receipt](../../outputs/v32/provenance/c3_secondary_intake.json).

C2-026 thay C2-025 trong cùng batch bằng13cb5d1b4b; giữ earliest05:02:08UTC. Không sửa completed report/PDF, gate hoặc mở K/H. Method B vẫn N/no V/T search; mục tiêu phương pháp mới cần authority/thiết kế prospective độc lập của C2, không chọn lại từ test60.

## 2026-11-20T04:11:23.596066+00:00 — thêm kiểm chứng có phạm vi, giữ disposition N

C3 tại `b4586170bac3`: tám tail vectors K1/H1 giữ cận dưới dương sau LOO và loại1/2/4/8 effect lớn nhất; chỉ độ nhạy sau outcome, chưa full NI/compound WIN hoặc perceptual validation. Raw C4 có30Mel-SSIM/30KL MATCH_INDEPENDENT ở tolerance đãkhóa; loại PQ/ViSQOL/aligned/FAD/vocal/full harness. [Intake](C3_ROBUSTNESS_INTAKE.md).

C4 tại `7218953a381a`: hai fixed TRAIN sources mỗi nguồn48VALID records/sáu raw C/X scalar parity rows,0restoration/separation calls mới; SM0 CLI khả thi nhưng output PCM_16 dài2200920frames và chưa author-score/environment/adapter-parity reproduction. Quyền đọc17H1kernels+metricwheels đãkiểm, không C1 IAM mutation. [Phạm vi](C4_FOLLOWUP_INTAKE.md).

H6 có một khác biệt export contract trong cached source: PCM_16 so với candidate snapshot FLOAT. Chưa live runtime/output-byte proof, không whole-cohort ruling hoặc quyền reuse/recompute; F8 trống. [Audit nguồn](H6_EXPORT_COMPATIBILITY.md).

C2-026 pin13cb5d1b4b vẫn NONBLOCKING tới05:02:08UTC; chưa merge lane mới. N là disposition của prereg, không empirical failure của phương pháp đãfit. Report/PDF/legacy giữ nguyên. [Exact-ref và GitHub/PR4](../../outputs/v32/provenance/resume_integrator_20261120T040719Z.json) xác nhận sáu aggregate COMPLETE, W5 authenticated-absent,0active C1; không submit/cancel.

## 2026-11-20T04:34:28.414804+00:00 — tiếp nhận replay H5, ledger và C4 source parity

[H5 source-snapshot replay](C3_REPRODUCTION_INTAKE.md) của C3 tại `bb7cd2b05afc` đã được C1 kiểm 5 input pins, 3 output hashes và 20 trường khoa học. Table/source-deltas khớp nguyên bytes. [Hướng dẫn tái lập Paper A](PAPER_A_REPRODUCTION.md) được liên kết từ README, khóa source/reference/input/runtime; lệnh mới chỉ được kiểm metadata/cú pháp, chưa chứng nhận private GitHub/README route. Đây không là estimator độc lập mới hoặc full-paper reproduction.

[C4 FAD/CLI/SEP](C4_FAD_CLI_INTAKE.md) tại `b6799dd33cad`: saved-vector TRAIN64 FAD khớp 12 points/contrasts và 7 controls theo pinned implementation C1; C1 kiểm bundle 19 source hashes và hai function ASTs. SM5 nguyên CLI PR5 xuất PCM_16 đúng 1323000 frames trên hai nguồn cố định; SEP r3 đủ support 1320960, không metric/training. Giữ r1/r2 failures, SM0 length khác và các gap author-score/environment/adapter parity. Không full harness/FREEZE hoặc quyền C2 dev/confirm.

[Ledger C3](C3_MANUSCRIPT_INTAKE.md) tại `55ba3bf0fd6c`: 5268 numeric occurrences/32 docs; C1 kiểm vị trí token, 13 evidence hashes và 814 saved-value bindings, gồm 128 manuscript bindings chọn trước khi intake. Labels là 771 MATCH_INDEPENDENT, 12 MATCH_WITHIN_MC, 5 lần lặp FAD MISMATCH, 26 PROVENANCE_OK và 4454 NOT_TRACEABLE. NOT_TRACEABLE gồm ngày/cấu hình, không là kết luận số sai. Snapshot không chứng nhận prose mới, toàn manuscript hoặc peer review chính thức; ba FAD discrepancies vẫn giữ.

C2-026 giữ pin `13cb5d1b4b`, không merge trước05:02:08UTC; C4-013 pin `6718d1a841e8`, không trước05:14:01UTC ngày20/11. Chưa merge lane mới. [Đối soát mới](../../outputs/v32/provenance/resume_integrator_20261120T042647Z.json): sáu aggregate COMPLETE, W5 authenticated-absent,0active C1; không submit/cancel. Đĩa 51.440GB, chỉ file nhỏ; automation15phút cùngID, dispatcher25688/caffeinate25690, leasesv2/c1_residual=[] giữ nguyên. N/no V/T/confirm và F8 trống; PDF/report/legacy bất biến.
