# C2 decisions
## C2-D001 — 2026-11-20T01:47:12.335527+00:00 — checkout and scope
Full checkout selected with 73.67 GB available (above the 70 GB user threshold), avoiding any sparse/shared-config change. The create_worktree service did not return an operation ID; its pending cell was terminated after checking that no checkout process had started. Used the explicitly requested Git worktree creation command and attached the resulting lane with attach_worktree. C1 independently advanced while this ran; no C1 working file or branch was modified by C2. No original evidence deleted.

## C2-D002 — original request and repository hook
REQUEST_C2_v32.md is the byte-exact local request, SHA256 cef56c242979b2d61c376f344b6e0d65401b69f6ac657568d4e0a37a978dd32c. It remains untracked because its text contains the literal home-path placeholder prohibited by the repository hook. REQUEST_C2_v32_REPO.md is the tracked recovery copy; exactly that single placeholder is normalized to tilde. This preserves the original locally without weakening the hook. All substantive instructions are identical.

## C2-D003 — blind receipt
Do not expose a VERDICT body before the prereg commit has been pushed. Request delayed delivery from C1; inbox header metadata may be checked for other messages. Do not infer a branch from manifest progress or partial outcomes. No method or degradation selection has occurred.

## Pending decisions
Checkpoint exposure remains UNKNOWN. Cohort/design decisions were subsequently frozen in C2-D009/D010; the delivered categorical verdict closes the current study under N in C2-D011. No alternative scientific study is authorized by this pending provenance question.

## C2-D008 — minimum learning and checkpoint provenance decision request
Minimum L1-L6 synthesis and independent A2 review are saved before preregistration. The published HF container split and inner metadata splits are different; the earlier suspicion that inner splits did not exist is corrected. Current evidence does not bind released SonicMaster weights to an exact source-ID training manifest. DECISION_REQUEST to C1/team: establish checkpoint-bound training/validation provenance or authorize a separate externally sourced confirmation with suitable target stems before claiming unseen-music generalization. It is not established that official test is the only unseen source, and official test remains closed. Continue source-disjoint SC203-held-out inner TRAIN work with exposure UNKNOWN and no unseen-checkpoint claim. DATA_SELECTION_CRITERIA's mic/real/clip shortlist and 144/240 planning sizes remain prospective until refreshed identities and synthetic power receipt are locked.

## C2-D004 — standing wake
Created exactly one heartbeat automation SC203 C2 tự thức, ID sc203-c2-t-th-c, every 15 minutes, with the verbatim resume message. Existing C1/C3 automations untouched.

## C2-D005 — infrastructure admission and disk
Current shared disk is below 60 GB and above 50 GB. Only small code/metadata files are created. No evidence deletion. Admission initially permits only bootstrap/guard-tests/metadata-audit with data_scope NONE, CPU and no test kernel mounts. Scientific work remains locked until blind prereg/cohort authority is implemented. New-account CPU bootstraps prove identity/private mounts/manifest hashes, not CUDA fitness.

## C2-D006 — canonical IAM serialization
C1-005 authorizes read-only open and exclusive flock on existing C1-owned resource lock inodes. C2 now fails closed if a canonical lock is missing; C1 must create it. Earlier C2-local lock files remain historical evidence and are no longer used. No IAM mutation has occurred during this correction. Fifteen metadata-only tests pass, including inode/byte preservation and missing-lock refusal.

## C2-D007 — v32b C4 ownership and blinding
Saved user supplement verbatim with its pasted Markdown escapes. C4 implements all comparators and owns the evaluation harness. C2 will use a C1-merged pinned harness and send changes to C4. Cohorts remain C2 responsibility and are prioritized after minimum learning. C4 baseline FREEZE precedes exposure to C2 method outcomes; C2 method FREEZE precedes any confirm baseline score access. One confirm pass covers all arms. Automation retains sc203-c2-t-th-c and the 15-minute interval with the new resume text. Lease validation now includes all lanes, including C4.

## C2-D009 — immutable metadata cohort lock
Selection authority935ba5d808086ddfcf4d35f317bc229825f24f9e preceded execution. Cohorts locked at2026-11-20T02:42:08.371733+00:00, verified384 rows/352 shards, pushed at29abee26123fb19bb0c621e3db27d7ba922b8639 and immediately delivered to C4 as C2-014. Dev144 and confirm240 remain source-disjoint inner TRAIN; waveform hashes were never staged under the later N disposition. COHORTS.md and cohort_lock_verification.json bind all membership and exclusions. No replacement or retrospective selection.

## C2-D010 — final blind prereg authority
The final authority is3e9226296718fe2bfca42ed3be90e636d5daee23, PREREG_METHOD_B.md SHA25623d4db8d42014c50d66e373fd49cbe7b7793b5f67c8fcc5eeae512ce34acb89b, pushed/read back before C1 delivered the verdict. The initial c5f3245 draft was corrected using upstream CFG code before any outcome; C2-DEV003 preserves the history. C1 INFO C2-016, C4 CHANGE_REQUEST C2-017, C1 MERGE_READY C2-018 and C3 INFO C2-019 carry the final authority. No C2 method outcome existed.

## C2-D011 — N disposition and reasoned stop recommendation
C1-012 delivered SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE at2026-11-20T03:01:10.957073+00:00, after the prereg push. Follow N exactly: no V/T scientific GPU, method fit, source staging for a method or confirm evaluation. Completed report NEGATIVE_REPORT.md binds the full-cohort C1 evidence without recalculating statistics locally. Recommend closing the current mechanism-selected Method B route because neither required localisation label was delivered. This does not establish inadequate separators, equivalence of stages, zero restoration headroom or impossibility of a future method. The positive-method paper objective remains unresolved; a new direction needs independent prospective authority. C4 and C3 received C2-020/021; C1 received same-ID ACK C1-012. Preserve evidence and existing lane automation/processes.

## C2-D012 — 2026-11-20T07:35:36.288397+00:00 — v33 và A2 không khả dụng
V33 là thẩm quyền mới cho IAD; N vẫn đóng. C2 tự đọc nguồn, thiết kế, code và kiểm chứng vì Antigravity không khả dụng. Đĩa hiện trên 50 GB. Giữ trạng thái trước v33 trong history/. Không sửa lease hoặc file lane khác.

## C2-D013 — 2026-11-20T08:09:37.495618+00:00 — LR đối xứng trước run
C4-017 REJECT và C1-039 được chấp nhận. Đề xuất riêng DFT0 lr 1e-5 chưa từng chạy và đã bị thay thế. IAD/DFT0 cùng AdamW lr 1e-4, steps/data/order/seed/crop/loss/precision; khác số tham số phải báo. Nếu baseline lỗi, giữ failure, không hạ riêng lr. 200 bước chỉ là smoke.

## C2-D014 — 2026-11-20T08:38:14.519709+00:00 — hạ tầng và loss smoke
Pacing1.1giây đã đọc đủ106 kernel sở hữu, không retry429, mechanics r1 private submit thành công. R1 sau đó lỗi DNS PyPI trước import/test, không có kết quả tensor hoặc chất lượng. R2 giữ nguyên ref mới và dùng archive wheel đã pin offline; không xóa r1. Fixed probe một crop mỗi nguồn được khóa trước training, lưu trong checkpoint để resume không đổi baseline. Loader nhận schema C3 thực, kiểm cả FLAC và decoded float32 hash, no-X không mở X. Budget reserve toàn timeout dualT4 và giữ30 GPU-giờ C4 trước mọi run GPU.

## 2026-11-20T09:39:14.155513+00:00 — Giữ nguyên overlap và kết thúc consumer NCT

Nguồn NCT đã nối vào trainer/probe/render, giữ chunk_index và chỉ đọc z_hat. Kaggle CPU consumer12/12 pass, tám nguồn file/tensor/PCM/native-crop đã kiểm. Đây là validation của consumer, không model/metric call trên dữ liệu thật. Không thay frozen smoke c2e18eb14b đang chạy. C3 DEV_FIT4 được đọc lại privatev1 từ hng. Full E2 vẫn phải khóa paired recipe sau throughput trước mọi outcome DEV_FIT; render admission từ chối dùng smoke làm full experiment. C1 đã merge gói trước6c632823c0. Các claim được phục vụ: C1a/C1b/H-A/H-B/A0/R0.

## 2026-11-20T09:50:45.647237+00:00 — Smoke thật và đề xuất full E2 trong ngân sách còn lại

Smoke r2 được xác minh lại sau source-membership guard: đủ200 bước/tám nguồn, hai T4, loss và gradient hữu hạn; fixed TRAIN probe giảm. Không suy held-out quality từ probe. E2b vẫn charged8/10 kể cả failure. C2-052 đề xuất fresh400steps/stage64 trong server3600s/trainer3420s, final2GPU-h, nguyên science pin c2e18eb14b; chưa full submit và không warm-start. Chờ ACK feasibility C4, trong lúc đó hoàn tất controls, render integration và chuẩn bị E3.

## 2026-11-20T11:15:22.440839+00:00 — Sửa heartbeat theo yêu cầu người dùng

Đọc lại prompt mới: nguyên bytes trùng REQUEST_C2_v33.md, SHA1cce31fc9733399db856bf4d50d00b1a9d66c4f8ed7c3b517a8c6aebc254910b. Automation sc203-c2-t-th-c trước đây PAUSED và trỏ chat cũ; đã cập nhật bằng app tool thành ACTIVE, mỗi15phút, target current chat01a1f7df-2165-71f3-baa4-eaafffa2abb4, giữ nguyên resume prompt. Đọc lại cấu hình xác nhận đúng; chưa quan sát lượt tick mới. Antigravity không khả dụng; C2 tự làm A2.

## 2026-11-20T11:21:17.011572+00:00 — Full E2 paired ACK trước submit

C4-056 đã ACK exact recipe SHA4c3f190f135c640ccda7d401cf4eb0be0b0c132b9cecb0f3946007dc515ae23c, fresh400steps/stage64. DFT0 smoke200 mất1150.355924443 giây; throughput64 nguồn vẫn là dự phóng. Giữ nguyên code/data/order/lr/seed/crop/loss/precision, chỉ no-X/output khác. E2b-r1 dùng final2GPU-h; không tự retry khi hết cap. CPU readback nạp checkpoint smoke bằng render loader và optimizer nhưng không audio inference/quality hay GPU resume; dùng để bắt lỗi vận chuyển trước render thật.

## 2026-11-20T11:27:57.360290+00:00 — Nạp checkpoint thật và chuẩn bị E3

Kaggle CPU readback COMPLETE: smoke checkpoint byte-pinned nạp được bằng render loader thật, 40 learned tensors khớp, 229856 parameters, 120 optimizer tensors hữu hạn; probe không đổi. Đây chưa phải GPU resume hoặc real audio inference. E2b-r1 đã RUNNING, full timeout2GPU-h đưa E2b lên10/10; không retry tự động. Worker E3 mới dùng đúng NCT manifest/contract và giữ science sources đã được12/12+TRAIN8 kiểm; chưa có E3 recipe/delivery hoàn chỉnh hay submit. C3 train-p000 là PARTIAL147/200, có đủ64 nguồn stage64; cần C3 xuất release COMPLETE trước khi dùng, không tự đổi evidence C3.

## 2026-11-20T11:35:01.526973+00:00 — tiếp tục sau handoff

Prompt mới có SHA1cce31fc... trùng bản v33 đã lưu. Commit4385e8f002 hoàn tất và push/readback sau lỗi remote được khắc phục bằng HTTP/1.1, không force. Cập nhật trạng thái cũ để không submit lại E2b. Heartbeat vẫn ACTIVE15min đúng current chat, chưa quan sát delivery. C3 usable prefix147 có quyền dùng nhưng shard gốc PARTIAL_CHECKPOINT; yêu cầu manifest chọn prefix do C3 sở hữu để giữ loader khoa học nguyên bytes. Chuẩn bị DEV_FIT4/28 pairs và metadata verifier bảo vệ đủ sweep/hash/support trước request C3. CLAIMS_MAP: công việc phục vụ C1a/C1b/A0/R0; không thêm arm hoặc mở protected gate.

## 2026-11-20T11:41:55.503756+00:00 — E3 prefix và recipe đối xứng

C3-053 đã tạo manifest COMPLETE riêng147 mục, SHA0e123ce98eeedba12e6912a680951023c8d4e368c5066d05e3a7f3ab9b93e9ee; parent147/200 giữ PARTIAL_CHECKPOINT. C2 chỉ nhúng nguyên bytes và giữ data_root tại mount gốc, không sửa loader/train/model đã numerical verify. C4-064 ACK prospective2000steps/147sources/server14400/trainer14220; exact shared recipe a571502d37c369ab3cdbb1e808a60e6a5e4aa01ba55b241fe802087c0a2080cc cần ACK sau push. Trước GPU sẽ kiểm147 tensor/PCM/native crops trên Kaggle CPU. Metadata controls41/41 pass sau sửa vị trí hai dòng trong test; không chạy tensor/audio trên Mac. Phần transport mới được kiểm riêng với metadata, không tuyên bố đó là consumer thật.

## 2026-11-20T11:52:20.257947+00:00 — consumer E3 thật đã đạt

Kaggle CPU xác minh toàn147 mục canonical, giữ ordered item IDs và original hashes;12/12 tests, C/X PCM, z_hat NCT [2,64,645], native windows [550,120] đều pass. Result04d02d75e31f80d071406552d8d7ed861ae50089526fe2634c6c88b6b5450256; GPU0, chưa inference/quality thật. C4-067 exact recipe ACK được lưu shared_e3_ack_v33.json trước GPU. Đủ điều kiện đóng gói E3, vẫn cần fresh lease/live sessions/quota/budget và private/source readback trước save.

## 2026-11-20T12:01:12.201274+00:00 — E3 single-save sau verified consumer147

Package093965630e đã hook/push/readback trước save. Live owned inventory48 refs kiểm đủ, chỉ E2b RUNNING dùng1GPU session,0CPU; quota ngay trước save7.065798853611112h. E3-r1 accepted privatev1 từ11:59:35Z, requested14400s, charged/reserved8/20 GPU-h; total P1 reservation48/100 gồm C4 reserved30. Không suy actual CUDA từ metadata. C2-063 gửi C1 exact immutable54path delivery; C2-062 giao C4 CPU147/source proof. Giữ E2b10/10 và không submit lại. Read-only status helper lỗi import path đã sửa bằng import account_pool_c2 trước; không save/compute hoặc thay science source trong lần lỗi.

## 2026-11-20T12:09:33.935794+00:00 — Gỡ thiếu quota của đối chứng E3 bằng đề xuất lease

C4-073 báo mọi account C4 dưới 4 giờ session. C2 đã audit chỉ đọc hai account còn lease C2. vyonle có 40 kernel sở hữu, 0 session GPU/CPU đang hoạt động và 6,199029722222223 giờ quota; không có C2 job hiện hành, K0 private v1 đọc được, nhưng C3 latent TRAIN trả403 và cần grant sau điều phối. sirvesta128 có 111 kernel, 0 session và30 giờ quota, đủ private inputs; song smoke GPU cũ không thấy NVIDIA driver và chưa có GPU-success proof, nên không trình bày như CUDA-ready. Hai audit lưu tại outputs/lanes/c2/*_transfer_audit_v33.json.

Đề xuất C1 chuyển vyonle cho C4 sau audit/lease update, giữ recipe E3 và ngân sách cũ; sirvesta là phương án dự phòng có giới hạn đã nêu. C2 không submit job mới lên hai account này trong lúc C1 quyết định, không tự sửa ACCOUNT_LEASES.json. Đây là khắc phục capacity, không thay design hoặc xin tăng cap.

## 2026-11-20T12:13:18.211020+00:00 — Full E2b đã có checkpoint hoàn chỉnh

Verifier xác nhận đủ400 bước/64 nguồn và actual2T4, tất cả loss/gradient hữu hạn, n8 fixed probe giữ tọa độ và giảm. Không lấy TRAIN probe làm kết luận chất lượng. Giữ10/10 charge dù worker ngắn hơn timeout; không lặp save. Tiến hành render DEV_FIT4 sau khi commit/push kết quả, trước mọi lựa chọn w/quality. E3 không warm-start từ checkpoint E2.

## 2026-11-20T12:26:17.744902+00:00 — Render E2 từ checkpoint đầy đủ và kiểm cap scorer

Full E2b đã hook PASS, push/readback fc00886143612c8bbe60612423e33ff43e4449ed; C2-068 gửi C1/C4. Gói render 28 cặp × 5 w giữ PR5 geometry/common support, pin checkpoint và API v1.1, đã hook/push/readback daf8787474e2e5c669558e56eba2bad484a07b4d. Static admission và embedded AST/hash kiểm PASS, dự kiến thêm 1 GPU-giờ trong cap render/eval 10. Không suy chất lượng từ TRAIN probe.

Lần gọi đầu bị lớp bọc ngoài giữ cùng v33_submission.lock mà job_c2 tự lấy ở entrypoint. Manifest vẫn PREPARED, không start/save intent, tiến trình con đứng ở flock trước main/authenticate. Đã kết thúc riêng tiến trình con đang chờ khóa, rồi gọi job_c2 trực tiếp để dùng khóa có sẵn; không bỏ guard hoặc repeat một save đã gửi. Không có GPU charge cho bước khóa cục bộ. Các lần submit sau không được bọc thêm chính khóa này.

C2-069 gửi C3/C1 vì nhánh FOCUS cũ trong job_c3 có thể cấp tới 12 giờ cho full scoring, vượt cap IAD. Fast là CPU; full phải có hard server timeout và reservation trong tổng render/eval 10 trước save. Chưa đổi scorer math/pin hoặc tự cấp thêm ngân sách. DEV_FIT pilot đủ năm nhóm nhưng số nguồn theo nhóm là EQ4, Dynamics3, Reverb3, Amplitude4, Stereo2; metadata inventory devfit4_coverage_v33.json không dùng quality outcome và không đổi membership.

## 2026-11-20T12:37:59.912990+00:00 — Đối soát paired E2 và lời nhắc

C2 kiểm độc lập immutable C4 E2a6f8fc0541f bằng verify_paired_e2.py: toàn1600 lượt source/variant/crop theo400 bước trùng E2b, recipe chỉ khác no-X/architecture, source và10artifact hashes khớp. Cần báo capacity asymmetry78122626 versus229856params; đây chưa cô lập hiệu ứng X và chưa quality. Công việc phục vụ C1a/H0/R0 trong CLAIMS_MAP. Không đổi training hoặc ngân sách.

App/TOML reconfirm heartbeat ACTIVE15min đúng chat01a1f7df-2165-71f3-baa4-eaafffa2abb4; thread hiện vẫn inProgress. Chưa quan sát tick tự động tiếp theo; không gán nguyên nhân thiếu delivery khi chưa có log scheduler. Không tạo automation trùng. E2 render/E3 fresh API vẫn RUNNING.

## 2026-11-20T12:41:50.692521+00:00 — Khóa source evaluator ở đúng trường API

C3 prepare_scores_v33.py chỉ enforce requested_harness_commit, không dùng trường scorer_commit của renderer C2. Đã bổ sung trường được enforce cho future requests và kiểm3 metadata tests với validator pinned C3;12 source files của scorer hiện khớp aa1b21ce31. E2 đã submit giữ nguyên raw scoring_request/hash; lúc collect tạo request dẫn xuất chỉ thêm trường pin và origin hash. Đây là sửa transport, không sửa audio/model/metric hoặc repeat save. Full budget authorization vẫn chưa cấp.

## 2026-11-20T12:49:23.351681+00:00 — Giữ bundle E3 bất biến và ghép charge của C3

Metadata c3_request.py nằm trong16 hash của proof NCT dùng cho E3 resume. Vì vậy đã giữ file nguyên bytes trở lại và chuyển việc bổ sung requested_harness_commit sang prepare_c3_request.py đứng ngoài bundle. Kiểm cả16hash khớp; không đổi/giả proof hoặc sửa code train/render. Request sau render vẫn khóa evaluator bằng field C3 thực thi.

Budget C2 trước đây chỉ cộng job của C2 và30GPU-h C4, chưa cộng chấm IAD do C3 thực hiện. Đã thêm delegated_gpu_reservations trong policy, hiện rỗng; charge cụ thể sẽ commit trước authorization và không tự hoàn khi failed/unknown. Guard C2 nay cộng vào cùng render_eval10 và P1 total100, kiểm mỗi stage≤4; C3 vẫn có ledger single-save riêng. Đây là đối soát một khoản charge giữa hai lane, không tăng cap hoặc authorize job mới.

## 2026-11-20T12:52:14.903717+00:00 — E2 render thật đã hoàn tất

Đủ140waveforms/28pairs/4sources/5w, full400step checkpoint đã nạp trênactual2T4. Verifiermetadata và C3validator cho derivative fastPASS; raw request và audio giữ nguyên, no local science. Worker1231s không hoàn charge1GPU-h. Ưu tiên immutable deliveryC3 trước full; full vẫn phải ghép main+vocal trongstage4. Đây phục vụ C1a/A0/R0, chưa efficacy hoặc G1.

## 2026-11-20T12:59:53.844736+00:00 — Ghép metadata E2 và kiểm lịch nhắc

Commit2d9fa08be82237413fc4d0be5151536c8e0b6a47 đã hook PASS/push/readback; C2-077 giao C3 fast140 và C2-078 supersede MERGE_READY C2-071 với96paths. C4 render pin c880163ac6c19fc39317ffc7418ac9f72552e22b đã C2 intake nguồn/metadata độc lập:28DFT0, cùng28pairs/4sources, hash C/X và13files renderer khoa học đều khớp. Full paired request168records là draft, chưa GPU authorization; SHAe307a4c7c13282a40e82d680d4410adc4107ce4d95163fbff8e33c5c5e50497d. C3 cần gói main+vocal dưới7200s/T4x2; C2 commit reservation trước khi cấp quyền.

Heartbeat cùng ID vẫn ACTIVE15min đúng CODEX_THREAD_ID qua app/TOML/SQLite đọc-only; lần chạy cuối04:59:37Z chưa đổi, thời điểm thử tiếp vẫn dịch khi current turn inProgress. Không có delivery mới hoặc lỗi C2 mới sau sửa11:14; nguyên nhân chưa xác nhận. Giữ cấu hình đúng, không tạo lịch trùng. Tài liệu official https://learn.chatgpt.com/docs/automations?surface=app xác nhận lịch trong chat dùng context hiện có và hỗ trợ phút; không mô tả trường hợp chat bận.

## 2026-11-20T13:05:58.214603+00:00 — Heartbeat hoãn khi chat còn lượt đang chạy

Đọc trực tiếp bundled scheduler của app26.1111.21308/build27194 bằng REA CLI và kiểm SHA JS độc lập. Busy predicate trả active_without_completed_turn nếu latest turn chưa completed; nhánh scheduled ghi lại nextRunAt rồi return trước startTurn; helper retry là min(next schedule, now+60s). Điều này giải thích hợp lý readback C2 turn inProgress/next attempt dịch chuyển/last_run chưa đổi, nhưng chưa bắt runtime debug blockReason. Đây là cơ chế đã xác minh bằng static code, không tự nhận delivery đã thành công. Giữ ACTIVE15min/current chat, không đổi lịch/tạo trùng hoặc ngắt công việc chỉ để thử tick. Evidence và giới hạn REA ở heartbeat_v33.json; bundle lớn chỉ .qa local, không commit source ứng dụng.

## 2026-11-20T13:11:14.812245+00:00 — Tiếp tục và review chấm đầy đủ

Đọc lại REQUEST_C2_v33; STOP absent/đĩa267GiB/leasev3. Paired168 đã push/giao C2-079 tại2502e7c1e6; sửa memory cũ. C3 fast140 RUNNING, E3 fresh API RUNNING; không repeated save. Reminder view/TOML ACTIVE15min khớp current chat, chưa delivery mới. C2-082 yêu cầu sửa truncated-result JSON và ghi actual GPU allocation; ba process tests PASS, fault injection metadata-only tái hiện JSONDecodeError khiến parent bỏ vocal. Chưa reservation/authorization; scorer math nguyên.

## 2026-11-20T13:21:04.992882+00:00 — Điểm fast E2 có đủ sáu arm

C2 đã xác minh độc lập trên Kaggle và immutable C3 f966382c65: 140 hàng IAD/oracle, 28 hàng DFT0, cùng 28 cặp/bốn nguồn. Chẩn đoán waveform 140 hàng và chín controls cũng khớp source/result/PCM bindings. Giữ nguyên raw results trong scores/, không tính thống kê trên Mac. C3 tiếp tục paired source summaries; chưa chọn w hoặc nhận Pareto. Sáu tests của wrapper đã sửa đều PASS trong C2 .qa; cần union audit và final diff trước reservation cụ thể. Hai audit tài nguyên chỉ đọc xác nhận doanemily/vientaifjs có phiên trống và hơn4quota-h, dự phòng nếu E3 cần exact resume; không chuyển phiên đang chạy hoặc tiêu GPU mới.

## 2026-11-20T13:33:58.949040+00:00 — Audit hợp nhất đạt và giữ ngân sách E2 cụ thể

C2 đã kiểm độc lập privatev1/source/result của audit C3 f94b6271da. Cả265 tài sản dựng lại từ draft khớp hash/uniqueness/mount; đây không là numerical-runtime validation. Dự trù4GPU-giờ cho E2 full-vocal, ledger53/100 và render_eval5/10. Chưa cấp quyền save: cần final immutable diff rồi C2-086. Leasev4 chuyển vyonle sang C4; C2 cập nhật lựa chọn account.

## 2026-11-20T13:40:06.382952+00:00 — Có bảng E2 theo nguồn, chưa chọn w

C2 đã đọc độc lập summary C3 48f1445cd3, result453e7f5d, kiểm source/package/input hashes và toàn168 provenance. Đủ1600 ô thống kê/3020 hàng nguồn; chỉ định dạng lại số đã tính trên Kaggle. Tín hiệu Mel-SSIM dương đi kèm KL và proxy reverb/xband bất lợi ở một số đối chiếu. Giữ đủ bốn w, chưa efficacy/Pareto/G1 claim; E3 recipe không đổi. Báo cáo E2_PAIRED_FAST_v33.md trình bày đủ năm nhóm và missingness.

## 2026-11-20T13:45:41.992760+00:00 — Duyệt artifact E2 đầy đủ cụ thể

Final C3 bdcb0b4f07/source9e0349cd giữ nguyên cả17 tệp khoa học, requeste307a4c7, mounts và deadlines. Chỉ gpu_budget/code_commit và id/title thay đổi đúng giới hạn đã thống nhất. Quota đọc13:44Z2.360649 giờ đủ phiên7200s; C3 phải đo lại ngay trước save. Phê duyệt sẽ có hiệu lực khi C2-086 được gửi sau push, chỉ một save trong reserve4, không hoàn failures. Đồng thời C2 đã independently kiểm C4 E3 RUNNING:19embedded files giống hệt gói C2; chỉ no-X/output khác, chưa actualGPU/outcome.

## 2026-11-20T13:47:40.010681+00:00 — C2-086 đã phát hành

Approval70db88189750e2a37fd36254fb9500af7bdda757 đã hook PASS/push/readback rồi mới gửi C2-086 dưới flock tới C3/C1/C4. Chỉ exact ref/source9e0349cd được save một lần sau fresh admission; ledger53/100 giữ nguyên. Kết quả hoặc actualGPU chưa có. API E3 live-output13:46Z trả0log/0metadata filenames, nên không suy step hay tình trạng checkpoint từ sự vắng mặt đó.

## 2026-11-20T13:55:42.234663+00:00: Reference coverage and live scoring
Reference full/vocal join is verified for X/S/Cv only (84 rows, 4 sources, 28 pairs), not IAD quality. Preserve initial intake before correcting the main/vocal provenance shape; all measured files remain byte-identical. Direct API confirms the authorized E2 full kernel RUNNING/private v1 with exact source; immutable C3 admission/ledger intake remains pending. Heartbeat configuration still matches the current chat every 15 minutes, delivery unobserved; do not duplicate or reset it.

## 2026-11-20T13:59:42.517552+00:00: C2-086 execution intake
C3 e96b0b6a0f immutable admission and live owner API independently match the exact approved E2 artifact, private v1, kernel146209438. Inventory121/3pages includesQUEUED, CPU1/GPU0; quota2.360649h was read99.787948s before save. Reservation timestamp precedes save; the same4GPU-h is mirrored once, no new charge. Actual hardware and metric outcome remain unobserved. E3 source hashes and original five-strength/28-pair render recipe unchanged; package only after complete verified checkpoint.

## 2026-11-20T14:16:17.560340+00:00 — Tiếp tục sau handoff

Đọc lại prompt v33, guards và inbox. C1-072 đã merge C2-090; không gửi lại pin cũ. Ba owner API readback lúc14:13Z giữ đúng privatev1/source và RUNNING. Rà soát checker E3, bốn metadata controls PASS; chưa kiểm E3 thật. Clean CLAP giữ nguyên vector và anchor drift; không tính FAD trên Mac. Sửa NEXT_ACTIONS đã cũ về quyền đọc doanemily. App/TOML/SQLite của lịch15phút vẫn khớp chat hiện tại, nhưng chưa có delivery mới; không reset lịch hoặc tạo bản trùng.

## 2026-11-20T14:34:26.440403+00:00 — Chẩn đoán E2 và lịch nhắc

Tiếp tục yêu cầu hiện hành sau khi đọc lại attachment; handoff chỉ là ngữ cảnh, không khôi phục lệnh dừng cũ. C3-082 được kiểm nguyên bytes/source/API và provenance, định dạng mọi mức w và năm nhóm từ bảng Kaggle. Không tính lại thống kê trên Mac. Zero lag/flags chỉ thuộc độ phân giải và bộ chẩn đoán đã định; clamp có sẵn giới hạn suy luận về overshoot. C1-076 đã tích hợp C2-092. Lịch cùng ID ACTIVE15min trỏ đúng chat hiện tại; chưa quan sát lượt tự động mới nên không báo đã giao nhắc và không tạo lịch trùng.

## 2026-11-20T14:39:38.609398+00:00 — Thu kết quả chịu được lỗi đọc API

Áp dụng sửa collector đã được C3/C4 kiểm sau HTTP429: status process riêng, timeout hữu hạn, collect-only giữ last-known manifest và báo deferred_reads khi không đọc được. Admission vẫn fail-closed; SUBMITTING không retry và STOP vẫn dừng. Sáu metadata regressions PASS; job_c2.py,16 E3 source hashes, recipe, cap và active kernels không đổi. Hash ledger trong manifest E3 được kiểm ở submission commit; ledger hiện hành đã có reservation C2-086, không ép nó quay lại giá trị cũ. Commit/push code trước khi thay đúng một dispatcher C2; dispatcher hiện tại chưa bị dừng tại checkpoint này. C2-093/094 đã gửi pin4b4c32a959,26paths; không tự thay pin đang review.

## 2026-11-20T14:52:15.181867+00:00 — Tiếp tục C2 và đóng câu hỏi layout FAD

Đã đọc lại prompt gốc, guards, lease v4 và inbox. Antigravity không khả dụng nên C2 tự làm phần A2. C3-084/C1-079 đã trả lời câu hỏi layout; package ec81bc94 giữ đủ variant và số lần xuất hiện của mỗi nguồn trong bootstrap, hai sensitivity có estimand riêng. Chưa có kết quả FAD hoặc full E2/E3 để kết luận chất lượng. Lịch 15 phút đã đúng chat nhưng chưa xác minh được một delivery mới; giữ nguyên ID và cấu hình, không tạo bản trùng.

2026-11-20T15:10:45.106437+00:00: đã đọc lại prompt v33, không có STOP hiện hành, đĩa trên50GB. Hai exec cũ đã kết thúc exit0: C2-097 delivery confirmed tại6ee1150e5d và E3 render single-save accepted privatev1/kernel146220729. Admission/source/readback verified; ledger54/100, render_eval6/10, còn4 cho E3 full. RUNS/STATE/NEXT_ACTIONS đã đối soát. C4-116 thông báo sửa metadata verifier ởe0052407f7, chưa outcome DFT0. App/TOML/SQLite15:09Z vẫn ACTIVE15min/current chat, new delivery chưa observed. Không đổi science, không save mới hoặc reset schedule.

## 2026-11-20T17:04Z — Đối chứng thông tin riêng của X

IAD-S dùng S_FLOAT.wav từ release latent để giữ nguyên số lượt chạy encoder, decoder và adapter ở mỗi bước. Waveform S và X dùng cùng tọa độ native và cùng halo. IAD-shuffle ghép 32 nguồn thành một chu trình theo seed 20333, giữ chiều dài và ghép các biến thể cùng thứ tự trong mỗi nguồn. C3 nhận ID nguồn cho để đo cả độ gần với đích và với nguồn cho. Cả năm mức w đều thuộc phân tích ghép theo nguồn.

## 2026-11-20T17:20Z — Chọn thiết bị cho smoke và tiếp tục IAD-S

IAD-S r1 được Kaggle nhận nhưng worker thấy 0 CUDA và dừng ở 0 bước. R2 chuyển sang doanemily, nơi có quyền dùng TRAIN và đủ thời gian cho một session 9.900 giây cùng render shuffle đang chạy. Giới hạn session chỉ quyết định thời điểm lưu checkpoint. Nếu còn thiếu bước, r2 sẽ được tiếp tục cùng optimizer, RNG và tọa độ kế tiếp. Smoke H-C1/H-C2 dùng CPU Kaggle trên sirvesta128 với hai nguồn mỗi split. Việc chọn arm và w vẫn cần đường Pareto thực tế trên DEV_FIT32.

## 2026-11-20T17:32Z — Phân biệt kết quả oracle và lựa chọn thực dụng

C2 đã đọc P1_PARETO ở nhánh tích hợp 1a5106fa6f và tin C1-089. Trong E2 oracle (4 nguồn), PQ trung bình đi từ 7,378 khi w = 0 xuống 7,146 khi w = 1. C3 báo tại w = 1 hiệu Mel-SSIM so với blend cùng PQ là +0,0622 với CI95 [0,0144 đến 0,1007]. M1 cho dấu khác nhau ở hai thước đo fidelity. Vì vậy hồ sơ ứng viên sẽ giữ cả M1, DFT0 và blend cùng PQ. C2 đã chuẩn bị phương án feature matching. Việc chọn w và quyết định huấn luyện vòng 2 cần C3 chấm E3 thực dụng, IAD-S và IAD-shuffle trên DEV_FIT32.

## 2026-11-20T18:45:29Z — Đủ DEV_FIT32 cho C1b, H-A và H-B

E3 thực dụng có đủ 32 nguồn với 224 cặp và 1.120 waveform. Bảy nhóm của job mở rộng hoàn tất trong 6.098,44 giây worker trên hai T4 được cấp, tạo 980 waveform. Gộp với 140 waveform của job gốc, dùng chung stage C/X để tránh hai mount cùng khớp một file. C3 chấm cả lưới và bootstrap theo nguồn. Chưa chọn điểm vận hành. [Output của worker](../../../outputs/lanes/c2/jobs/c2-v34-iad-fit196-r1/collected/iad-render-runtime/result.json) · [Gói C3](../../../outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json)

## 2026-11-20T19:05:04Z — Hai đầu đường blend trên DEV_FIT32

C1-097 báo S trừ X trên cùng 32 nguồn có PQ tăng 0,5864 (CI95 0,3871 đến 0,7605), Mel-SSIM giảm 0,1540 và Multi-Mel-SNR giảm 3,902 dB. Hai đầu này xác định khoảng PQ quan sát của S và X. Để chọn w thực dụng, C2 dùng các nội điểm blend đo trên cùng nguồn cùng với điểm E3, M1 và DFT0 do C3 giao.

## 2026-11-20T19:23:04Z — Đối chứng X sai đã đủ 32 nguồn

Checkpoint E3 và ẑ của clip đích giữ cố định. Mỗi nguồn dùng X của một nguồn khác trong cùng cohort, seed 20333. Đủ 224 biến thể cho cả năm w. So hash PCM giữa hai output ghép cùng clip, cả 224 cặp trùng ở w = 0. Ở mỗi w dương, cả 224 cặp khác nhau. Kết quả xác nhận thay X làm đổi output. Mức hại và dấu hiệu chép nội dung cần C3 đo trên cùng waveform. Gói đã ghép sẵn reference đúng, X nguồn cho và năm cặp arm cùng w. [Gói chấm](../../../outputs/lanes/c2/requests/v34_shuffle_devfit32_full.json) · [Kết quả renderer](../../../outputs/lanes/c2/jobs/c2-v34-shuffle-fit32-r1/collected/iad-render-runtime/result.json)

## 2026-11-20T19:37:54Z — So lợi ích riêng của X ở cùng chất lượng

C2-105 đã giao C3 gói shuffle ở commit 1771d7feed, gồm E3 đúng X cùng w và X của nguồn cho. Với IAD-S, cùng một w có thể cho PQ khác E3. Theo điều kiện quy nguyên nhân trong G1_RULE của C1, gói IAD-S sẽ yêu cầu thêm hiệu E3 trừ IAD-S ở PQ của từng điểm E3 trên hai metric fidelity. C3 nội suy giữa các mức w kề nhau của IAD-S, dựng lại giao điểm trong mỗi lượt bootstrap theo nguồn và báo cả trường hợp thiếu giao. Phép so cùng w vẫn đo thay đổi do đổi tín hiệu điều kiện ở cùng cường độ. [Luật G1 đang soạn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/f5cefab457dc96eb3c3ead80a1bdd25dbd1af9ab/docs/v33/G1_RULE.md)

## 2026-11-20T19:41:03Z — Diễn giải shuffle và vocal

Trên 224 cặp của 32 nguồn, phép hoán vị bảo toàn số nhãn lỗi trên từng biến thể. Có 181 cặp không chung loại lỗi, 36 cặp chung một phần và 7 cặp trùng toàn bộ tập nhãn. Có 18 trong 32 cặp nguồn đổi nhãn vocal/instrumental. Khi C3 giao số, hiệu fidelity của shuffle sẽ được mô tả là ảnh hưởng của việc thay X bằng bản ghi khác. Hệ số chiếu đo mức dịch theo hiệu waveform giữa hai bản ghi. Các số đếm mô tả toàn bộ phép ghép cố định. [Gói shuffle](../../../outputs/lanes/c2/requests/v34_shuffle_devfit32_full.json)

Theo C3-v34-021, đối chiếu codec sạch E2 có một nguồn vocal đủ bảy biến thể. Ở w = 1, tỷ lệ thu hồi khoảng cách trên sàn của nguồn này là 0,2454 với HTDemucs, 0,2272 với SCNet-small và 0,3109 với Mel-Band RoFormer. Cỡ mẫu một nguồn chưa cho CI theo nguồn. Điểm vận hành E3 và quyết định về nhánh vocal vẫn dùng số thực dụng trên panel đã khóa. [Bảng đối chiếu D(E(C)) do C3 giao](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7e18edfea0f9eacc50c74456538fad8f394f1383/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-panel-r2/oracle_vocal_summary.csv)

## 2026-11-20T20:03:11Z — X sai kéo waveform về phía nguồn cho

C3-v34-024 đã giao đủ 1.120 phép đối chiếu. Khi cấp X của nguồn khác, waveform tiến gần nguồn cho và xa C đích hơn ở cả bốn w dương. Bảng dùng hiệu MSE của shuffle trừ E3 đúng X tại cùng w, trên 224 cặp ở mỗi mức. Khoảng tin cậy 95% dùng 10.000 lượt bootstrap theo nguồn đích, có điều kiện trên hoán vị seed 20333.

| w | n nguồn | Hệ số chiếu [CI95] | ΔMSE tới X nguồn cho [CI95] | ΔMSE tới C đích [CI95] |
|---:|---:|---:|---:|---:|
| 0,00 | 32 | 0,000 [0,000 đến 0,000] | 0,00000 [0,00000 đến 0,00000] | 0,00000 [0,00000 đến 0,00000] |
| 0,25 | 32 | 0,177 [0,107 đến 0,272] | −0,01218 [−0,01504 đến −0,00954] | 0,00132 [0,00051 đến 0,00225] |
| 0,50 | 32 | 0,355 [0,206 đến 0,562] | −0,02296 [−0,02807 đến −0,01820] | 0,00270 [0,00143 đến 0,00420] |
| 0,75 | 32 | 0,526 [0,288 đến 0,858] | −0,03113 [−0,03775 đến −0,02489] | 0,00427 [0,00263 đến 0,00625] |
| 1,00 | 32 | 0,671 [0,342 đến 1,132] | −0,03585 [−0,04325 đến −0,02880] | 0,00600 [0,00395 đến 0,00846] |

Ở w = 1, hệ số bằng 0,935 [0,317 đến 2,095] trên hợp FOCUS/vocal (28 nguồn, 140 cặp) và 0,393 [0,281 đến 0,540] trên các bản phối có giọng (17 nguồn, 119 cặp). Đây là phép chiếu waveform của bản phối. Số liệu hỗ trợ A0 về ảnh hưởng của điều kiện sai. Để kết luận C1b về lợi ích riêng của X đúng cần hai hiệu fidelity so với IAD-S tại PQ khớp. Việc chọn w cần thêm đường blend, DFT0, M1 và endpoint vocal do separator đo. [Bảng do C3 giao](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/08def8d97d58f8c795659f85e7072f94bf35a638/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-donor-r1/donor_summary.csv)

## 2026-11-20T20:08:09Z — IAD-S đủ ngân sách đối chứng

R2 dừng đúng thời hạn sau 1.938 bước, trạng thái RESUME_REQUIRED. R3 tiếp 62 bước từ checkpoint e2e01f80 trên cùng account rồi kết thúc ở bước 2.000. Cả IAD và IAD-S bắt đầu với mean loss 1,99603 trên tám nguồn probe TRAIN cố định. Sau 2.000 bước, IAD-S đạt 1,54168 trên probe này. Đây là số chẩn đoán huấn luyện. So sánh cơ chế sử dụng output DEV_FIT32 đã giao cho renderer hai thiết bị. [Kết quả r2](../../../outputs/lanes/c2/jobs/c2-v34-iads-train-r2/collected/iad-train/result.json) · [Kết quả r3](../../../outputs/lanes/c2/jobs/c2-v34-iads-train-r3/collected/iad-train/result.json)

## 2026-11-20T21:14:29Z — IAD-S đầy đủ và điểm FAD thực dụng đầu tiên

IAD-S đủ 32 nguồn, 224 cặp và năm w, tổng 1.120 waveform. Cả 224 PCM tại w = 0 trùng E3 đúng X. Ở mỗi w dương, hai hệ cho PCM khác nhau trên cả 224 cặp. C3 có thể dùng lại điểm w = 0 theo từng cặp và giữ danh tính hai hệ. Diễn giải lợi ích riêng của X dựa trên hai hiệu fidelity tại cùng Audiobox PQ. [Gói IAD-S](../../../outputs/lanes/c2/requests/v34_iads_devfit32_full.json) · [Kết quả renderer](../../../outputs/lanes/c2/jobs/c2-v34-iads-fit32-r1/collected/iad-render-runtime/result.json)

C3-v34-028 đã giao FAD-CLAP thực dụng trên hợp FOCUS/vocal, 28 nguồn và 140 cặp. FAD thấp hơn có lợi. Hiệu E3 trừ S là −0,05600 [CI95 −0,10373 đến −0,01555] ở w = 0,25 và +0,00227 [−0,03004 đến +0,03590] ở w = 1. Cận trên mô tả ở w = 1 cao hơn biên lập kế hoạch +0,02. Ở w = 0, hiệu là −0,05193 giữa output FLOAT của renderer và S tham chiếu PCM16. Mốc này giúp phân biệt chênh lệch đã có khi nhánh adapter tắt với chênh lệch khi tăng w. G1 dùng luật riêng sau khi khóa. Việc chọn w và có dùng loss cảm nhận hay không còn phụ thuộc PQ, fidelity, các baseline thực dụng và IAD-S. [Bảng FAD của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/d7ab51bdc90ae9edf83f1647f2087f17ffead30e/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-reference-fad32-r1/fad32.csv)

## 2026-11-20T21:32:16Z — So waveform ở w = 0 với hai bản S

C2 đã đối chiếu 32 nguồn, 224 cặp trên hai kênh của 1.320.960 mẫu đầu. So với S FLOAT cùng latent, sai khác tuyệt đối lớn nhất của w = 0 là 3,09944 × 10⁻⁶, bằng 0,102 bước PCM16. RMS trung bình cân đều nguồn là 9,23106 × 10⁻⁸ [CI95 7,49352 × 10⁻⁸ đến 1,10610 × 10⁻⁷]. Trên hợp FOCUS/vocal gồm 28 nguồn, 140 cặp, RMS là 9,86239 × 10⁻⁸ [7,90417 × 10⁻⁸ đến 1,19136 × 10⁻⁷].

So với S PCM16 trên đủ 32 nguồn, RMS của w = 0 là 1,759643 × 10⁻⁵ [1,756120 × 10⁻⁵ đến 1,761445 × 10⁻⁵], so với 1,759613 × 10⁻⁵ [1,756088 × 10⁻⁵ đến 1,761417 × 10⁻⁵] giữa hai bản xuất S. Sai khác cực đại của w = 0 so với S PCM16 là 3,25292 × 10⁻⁵. Đơn vị PCM16 là 3,05176 × 10⁻⁵. Các khoảng dùng bootstrap theo nguồn. C3 cần đọc hiệu FAD tại w dương cùng với mốc w = 0 của chính renderer. Nguyên nhân của chênh lệch ở không gian embedding cần đối chiếu đường trích CLAP. [Kết quả CPU của C2](../../../outputs/lanes/c2/jobs/c2-v34-w0-reference32-r1/collected/w0-reference/result.json) · [Bảng FAD do C3 giao](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/d7ab51bdc90ae9edf83f1647f2087f17ffead30e/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-reference-fad32-r1/fad32.csv)

## 2026-11-20T21:44:36Z — Đọc đường E3 thực dụng trước khi chọn vòng 2

C3-v34-031 cho thấy E3 tăng fidelity so với S nhưng mất Audiobox PQ khi tăng w. Trên 32 nguồn, 224 cặp ở w = 1, Mel-SSIM tăng 0,14525 [CI95 0,12772 đến 0,16138], Multi-Mel-SNR tăng 0,6341 dB [0,3018 đến 0,9785] và PQ giảm 0,16773 [hiệu −0,26043 đến −0,06742]. Chênh lệch trực tiếp với M1 trên cùng 32 nguồn có hai hướng khác nhau. E3 tăng 0,02588 Mel-SSIM [0,00735 đến 0,04514] và giảm 3,416 dB Multi-Mel-SNR [hiệu −5,107 đến −1,693]. Phép so PQ với M1 mới có bốn nguồn.

Tại w = 1, trên bốn nguồn đã có toàn lưới blend (28 cặp), hiệu E3 trừ blend tại PQ 7,0720 là +0,08678 Mel-SSIM [0,02799 đến 0,13583] và +0,9772 dB [0,2823 đến 1,8864]. Đủ giao ở 10.000 lượt bootstrap. Kết quả này dùng latent dự đoán của E3. Cần đủ lưới blend trên 32 nguồn để đọc hiệu cùng PQ cho toàn DEV_FIT32. [Bảng hiệu ghép của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/524682e76635d2d71937fd7a06ec5ab2a60a5058/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_paired.csv)

Ở w = 0,25 trên hợp FOCUS/vocal, 28 nguồn và 140 cặp, PQ trừ S là −0,0107 [−0,0402 đến 0,0180], Mel-SSIM +0,04285 [0,03501 đến 0,05092] và Multi-Mel-SNR +0,5807 dB [0,3813 đến 0,8210]. Raw KL trừ S là +0,0000776 [0,0000383 đến 0,0001199]. Ở w = 1, raw KL tăng +0,000825 [0,000610 đến 0,001058], vượt biên lập kế hoạch +0,0002743315 ngay cả ở cận dưới mô tả.

Sai số thuộc tính E3 trừ S trên các hàng đơn lỗi đủ điều kiện được ghi dưới đây. Giá trị dương nghĩa là sai số tăng. Mỗi cột dùng CI95 theo nguồn.

| Loại | n nguồn | w = 0,25 | w = 1 |
|---|---:|---:|---:|
| dark | 8 | −0,00023 [−0,00147 đến 0,00104] | −0,00018 [−0,00152 đến 0,00093] |
| xband | 8 | 0,00432 [0,00047 đến 0,01153] | 0,01442 [0,00451 đến 0,02921] |
| comp | 5 | −0,00194 [−0,00326 đến −0,00054] | −0,00472 [−0,01244 đến 0,00301] |
| volume | 17 | −0,00059 [−0,00176 đến 0,00045] | 0,00134 [−0,00531 đến 0,00840] |

Trên xband ở w = 1, sai số cosin tăng so với S. Dấu này phù hợp với giả thuyết một phần lỗi phổ của X trở lại output. Ba loại còn lại có các khoảng chứa 0 ở mức này. Cổng theo nhãn là giả thuyết phù hợp với sự khác nhau này. PQ giảm ở w lớn cũng đáp ứng điều kiện chuẩn bị loss cảm nhận. C2 giữ cả hai phương án ở mức chuẩn bị. Quyết định dùng lượt huấn luyện vòng 2 cần thêm đường blend, IAD-S tại PQ khớp, DFT0 và endpoint vocal. [Bảng lỗi theo loại của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/524682e76635d2d71937fd7a06ec5ab2a60a5058/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_type_errors.csv)

## 2026-11-20T21:56:09Z — Ưu tiên đối chiếu w = 0,25 trên đường PQ đầy đủ

C2 đã đọc P1 tại 9d9cb5b3e0. Trên hợp FOCUS/vocal, w = 0,25 là mức dương duy nhất mà toàn bộ CI95 của hiệu KL nằm dưới biên lập kế hoạch +0,0002743315. Ở w = 0,50, khoảng [0,000217 đến 0,000413] cắt biên. Ở w = 0,75 và 1, cả khoảng nằm trên biên. C2 ưu tiên kiểm w = 0,25 khi đủ các nội điểm PQ. Trên bốn nguồn hiện có, phép ghép với blend ở mức này mất giao trong 1.865/10.000 lượt. Tại PQ trung bình của M1 trên bốn nguồn, C1 báo hiệu E3 nội suy +0,0165 Mel-SSIM và −0,787 dB Multi-Mel-SNR, chưa có CI. [P1 của C1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/9d9cb5b3e0ef62ba0de376fb55f6e4d823bbd302/docs/v34/P1_PARETO.md)

Theo C3-v34-033, trên 28 nguồn FOCUS/140 cặp, FAD của E3 trừ chính renderer khi tắt adapter là −0,00407 [CI95 −0,03970 đến +0,01790] ở w = 0,25 và +0,05421 [+0,00785 đến +0,09867] ở w = 1. Ở w = 1, hiệu là +0,06800 [+0,03632 đến +0,10691] trên toàn bộ 32 nguồn và +0,06732 [+0,00981 đến +0,12374] trên 17 bản phối vocal. C3 dùng cùng lượt bootstrap cho cả hai FAD. C2 dành lượt thiết kế còn lại đến khi IAD-S và blend đủ nguồn cho phép đọc hiệu ở cùng PQ. Hai so sánh này có thể đổi quyết định dùng checkpoint vòng 1, học cổng theo lỗi, hay đổi loss. Bằng chứng để chọn nhánh stem phụ thuộc thêm endpoint của ba separator. [Bảng K4 của C3](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-fad-k4-r1/output)

## 2026-11-20T22:27Z — Độ nhạy của CLAP với bản xuất trên hai clip

C3-v34-035 đã trích lại ba phiên bản âm thanh trong cùng lần nạp CLAP. Ở 1683638_deg7, clip có sai khác mẫu lớn nhất giữa w = 0 và S FLOAT, khoảng cách L2 giữa hai embedding là 0,0000382. Đổi tham chiếu sang S PCM16 cho L2 bằng 0,0005349. Ở 1656490_deg6, clip có khoảng cách embedding lớn nhất trong 224 cặp, L2 giữa w = 0 và S PCM16 bằng 0,4798333. Giữa w = 0 và S FLOAT, L2 là 0,0033961. Riêng S FLOAT đối chiếu S PCM16 cho L2 bằng 0,4821161. Hai lần đọc S PCM16 trong cùng model cho L2 bằng 0 ở cả hai clip. Việc đổi bản xuất đủ tái hiện chênh lệch trên clip cực trị. Hai clip được chọn có chủ đích. Ước lượng tác động trên panel dùng bảng FAD ghép theo nguồn và mốc w = 0 của C3-v34-033. [Số theo cửa sổ và cặp waveform](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/9dc88039acd3af38dd14643312358c0278f279ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-clap-export-probe-r1/clap_probe.csv)

## 2026-11-20T23:03:02Z — Đối chứng cùng kiến trúc IAD-S trên DEV_FIT32

Thay S bằng X thật cải thiện hai thước đo fidelity ở cùng cường độ adapter. Ở w = 1 trên 32 nguồn/224 cặp, E3 đúng X trừ IAD-S đạt +0,13725 Mel-SSIM [CI95 0,12024 đến 0,15271] và +0,6364 dB Multi-Mel-SNR [0,3842 đến 0,9027]. Hiệu Audiobox PQ là −0,10115 [−0,22810 đến +0,02962]. Trên hợp FOCUS/vocal, 28 nguồn/140 cặp, các hiệu là +0,13334 [0,11032 đến 0,15592], +0,8647 dB [0,5222 đến 1,2592] và −0,08094 [−0,22588 đến +0,06737]. Riêng lỗi cosin xband đơn tăng +0,01238 [0,00454 đến 0,02280] trên tám nguồn/chín cặp.

C3 lấy từng PQ của E3 làm đích. Miền PQ trung bình của IAD-S là [7,56926 đến 7,65297] trên DEV_FIT32 và [7,52165 đến 7,59730] trên FOCUS. Bảng ghi hiệu điểm ở cùng PQ khi có giao và số lượt bootstrap có giao trong tổng số 10.000. Mỗi lượt lấy mẫu lại cả nguồn và dựng lại hai đường.

| w | ΔMel-SSIM ở PQ khớp, n=32 | ΔMulti-Mel-SNR (dB), n=32 | Lượt có giao, n=32 | Lượt có giao, FOCUS n=28 |
|---:|---:|---:|---:|---:|
| 0,00 | −0,01044 | −0,0541 | 10000 | 10000 |
| 0,25 | 0,03883 | 0,5371 | 8701 | 7586 |
| 0,50 | 0,09529 | 0,7721 | 4965 | 5310 |
| 0,75 | Ngoài miền | Ngoài miền | 2147 | 3201 |
| 1,00 | Ngoài miền | Ngoài miền | 622 | 1361 |

Ở w = 0,25, trên 32 nguồn, CI95 có điều kiện khi có giao là [0,03228 đến 0,04746] cho Mel-SSIM và [0,4155 đến 0,6720] dB cho Multi-Mel-SNR. Trên FOCUS ở cùng w, hai hiệu điểm là +0,03294 và +0,5610 dB, các CI95 có điều kiện là [0,02645 đến 0,04165] và [0,3963 đến 0,7531]. Ở w = 0, cả hai hệ trùng PCM khi so trực tiếp. Ở cùng PQ của điểm này, một đoạn khác trên đường IAD-S có thể đạt fidelity cao hơn. [Bảng hiệu ghép của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_paired.csv)

C2 giữ cách diễn giải theo mức bằng chứng. Đối chứng cùng w cho thấy X đúng mang thêm fidelity sau khi ghép kiến trúc và lịch huấn luyện. Tại cùng PQ, hai hiệu dương ở w = 0,25 chỉ có khoảng trên các lượt có giao. Mọi w dương đều mất giao trong một phần lượt bootstrap. Vì vậy claim lợi ích riêng ở cùng PQ trên toàn quần thể vẫn mở. Ở w cao, cả sai số xband và mất miền PQ đều bất lợi cho checkpoint hiện tại. Giữ w = 0,25 là điểm cần đọc trước khi C3 giao đường blend đủ 32 nguồn. [Điểm và sai số theo loại](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_type_errors.csv)

## 2026-11-20T23:32:43Z — Dấu vết của bài cho ở các cặp trùng nhãn lỗi

Đổi bài cung cấp X làm output dịch về phía bài cho ngay cả trong bảy cặp có cùng bộ nhãn lỗi. C2 ghép bảng điểm theo biến thể của C3 với hoán vị seed 20333 đã giao ở C2-105. Ba nhóm dựa trên nhãn lỗi của X cho và X đích, đã được đếm lúc 19:41 UTC trước khi có điểm donor. Mỗi CI95 dưới đây là khoảng percentile pointwise của 10.000 lần lấy mẫu lại nguồn đích, với hoán vị cố định. Hiệu MSE lấy shuffle trừ E3 đúng X. [Bảng điểm gốc theo cặp](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/08def8d97d58f8c795659f85e7072f94bf35a638/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-donor-r1/donor_variants.csv) · [Kết quả cho đủ năm mức w](../../../outputs/lanes/c2/v34_shuffle_label_overlap.csv)

| Bộ nhãn lỗi ở w = 1 | Nguồn đích / cặp | Hệ số chiếu trung bình [CI95] | ΔMSE tới X cho [CI95] | ΔMSE tới C đích [CI95] |
|---|---:|---:|---:|---:|
| Trùng toàn bộ | 7 / 7 | 4,749 [0,187 đến 13,754] | −0,04812 [−0,08421 đến −0,01727] | +0,00389 [−0,00318 đến +0,01223] |
| Trùng một phần | 23 / 36 | 1,172 [0,335 đến 2,569] | −0,03261 [−0,04807 đến −0,01938] | +0,00108 [−0,00250 đến +0,00479] |
| Không trùng | 32 / 181 | 0,359 [0,294 đến 0,442] | −0,03744 [−0,04549 đến −0,02975] | +0,00721 [0,00495 đến 0,00985] |

Cả bảy cặp trùng nhãn đều có hệ số chiếu dương và MSE tới X cho giảm ở w = 0,25 và 1. Ở w = 1, năm cặp có MSE tới C đích tăng, hai cặp giảm. Hệ số chiếu có trung vị 0,341. Riêng cặp volume 1352918_deg4 nhận X từ 2235925_deg4 có hệ số 31,679 với bình phương chuẩn của hiệu hai X chỉ 0,768 (sáu cặp còn lại từ 56.822 trở lên). Phép chiếu chia cho bình phương chuẩn của hiệu hai X nên hệ số có thể vượt 1. C2 giữ cặp này trong mọi ước lượng và dùng cả dấu theo cặp lẫn MSE để đọc kết quả. [Các cặp nguồn cho và đích](../../../outputs/lanes/c2/requests/v34_shuffle_devfit32_full.json) · [Mã tổng hợp theo nguồn](../../../scripts/lanes/c2/shuffle_label_overlap.py)

Đối với A0/C1b, dữ liệu ủng hộ kết luận hẹp rằng thay bản ghi điều kiện có thể làm output gần bản ghi cho hơn ngay cả khi tên lỗi giữ nguyên. Cả bảy cặp trùng nhãn đều là cặp đơn lỗi, năm cặp đổi trạng thái vocal/instrumental, một cặp có cờ hidden clipping khác nhau giữa X cho và X đích. Mức độ lỗi cũng có thể đổi. Độ lớn hiệu giữa ba nhóm phụ thuộc vào các nguồn và số biến thể của từng nhóm. Cổng H-C1 chỉ nhận nhãn lỗi nên phép shuffle giữ vai trò riêng khi diễn giải độ nhạy với bản ghi.

### Miền PQ của hai đối chứng ở điểm ưu tiên

C2 giữ w = 0,25 làm điểm đọc đầu tiên khi đủ lưới blend. C3-v34-043 đã tính lại các hiệu IAD-S từ điểm gốc. Ở w = 0,25, hai hiệu fidelity dương, với CI95 có điều kiện ở 8.701/10.000 lượt trên 32 nguồn và 7.586 trên FOCUS (28 nguồn). Đối với blend, C3-v34-039 báo số lượt mà hai đầu S/X đã kẹp PQ của E3 như bảng dưới. Mỗi lượt như thế bảo đảm có ít nhất một giao điểm trên lưới đầy đủ. Những lượt còn lại vẫn có thể giao ở nội điểm. Để tính hiệu fidelity cần điểm của chính đoạn blend cắt PQ đích. [Đối chứng IAD-S đã được C3 tính lại](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/464389a27efff1e26d68d098591a48c2d2677cde/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-iads-k4-r1/iad_s_k4.csv) · [Số lượt hai đầu blend kẹp PQ](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e0-pq-support32-r1/e3_pq_support.csv)

| w E3 | Số lượt giữa hai đầu blend / 10.000, 32 nguồn (224 cặp) | Số lượt giữa hai đầu blend / 10.000, FOCUS 28 nguồn (140 cặp) |
|---:|---:|---:|
| 0 | 7.562 | 7.037 |
| 0,25 | 9.032 | 7.619 |
| 0,50 | 9.860 | 9.162 |
| 0,75 | 9.935 | 9.520 |
| 1 | 9.992 | 9.915 |

Ở w = 1, gần như mọi lượt có PQ nằm giữa hai đầu blend. Trên FOCUS, CI95 của raw KL trừ S ở mức này vẫn hoàn toàn trên biên lập kế hoạch. Khi C3 giao lưới blend, C2 sẽ đọc cả Mel-SSIM lẫn Multi-Mel-SNR tại giao điểm, cùng sai số xband và KL theo FOCUS. Việc chọn nhánh vocal dùng thêm endpoint theo separator. Quyết định huấn luyện vòng hai và điểm vận hành vẫn mở. [Đường Pareto của C1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/f50dd483d6185997d6f1df310466c7ce9a339bdf/docs/v34/P1_PARETO.md)

## 2026-11-21T00:19:45Z — Ưu tiên thử cổng theo loại lỗi nếu dùng vòng hai

Nếu đường blend đầy đủ cho thấy cần vòng thiết kế còn lại, C2 ưu tiên phép thử H-C1. Trên tám nguồn có chín biến thể đơn lỗi xband đủ tiêu chí FOCUS, cấp X đúng thay cho S làm tăng cả fidelity lẫn sai số phổ ở cùng w = 0,25. Cặp thí nghiệm chính cho H-C1 sẽ giữ cùng nhánh vocal, cùng loss E3 và cùng 459.812 tham số, rồi so cổng có nhãn với cổng nhận vector 0. Cặp có vocal và bỏ vocal giữ cùng cổng có nhãn để đo đóng góp của stem. C2 sẽ đối chiếu đủ năm w, giữ riêng sai số cosin xband và đọc đồng thời hai endpoint fidelity tại PQ khớp trên toàn DEV_FIT32 và FOCUS. Việc dùng lượt huấn luyện và chọn w vận hành vẫn phụ thuộc phép so với blend ở cùng PQ. [Thiết kế ba cấu hình](IAD_DESIGN.md)

C1-107 dùng sai số cosin E3 trừ S và biên lập kế hoạch +0,005076. Ở w = 0,25, C3 đo hiệu +0,004317 [CI95 0,000466 đến 0,011533]. Cùng w và cùng chín cặp, IAD-S trừ S là +0,000890 [−0,000403 đến 0,003062], còn E3 đúng X trừ IAD-S là +0,003426 [0,000501 đến 0,008602]. Trong kịch bản C1 giữ SD ở 0,010113 và dùng đủ 84 nguồn xband khả dụng, power của riêng phép NI là 98,9% nếu hiệu thật bằng 0 và 5,9% nếu hiệu thật bằng trung bình DEV_FIT. SD này được ước lượng trên tám nguồn. Biên NI áp dụng cho hiệu so với S. [Mô hình và giả định của C1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e105622782d83f53b0ead17b771ff96a15a3bb25/docs/v33/G1_RULE.md) · [Các hiệu sai số đo bởi C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_type_errors.csv)

Bảng ghi E3 đúng X trừ IAD-S ở **cùng w**. Các khoảng là CI95 pointwise của C3, lấy mẫu lại theo nguồn. Sai số cosin dương nghĩa là thuộc tính phổ xa bản sạch hơn, còn hai chỉ số fidelity dương nghĩa là gần bản sạch hơn theo các phép đo đó. [Fidelity và PQ theo mask đã khóa](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_paired.csv)

| w | Nguồn / cặp xband | Δ sai số cosin [CI95] | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | ΔPQ [CI95] |
|---:|---:|---:|---:|---:|---:|
| 0 | 8 / 9 | 0 [0 đến 0] | 0 [0 đến 0] | 0 [0 đến 0] | 0 [0 đến 0] |
| 0,25 | 8 / 9 | +0,00343 [0,00050 đến 0,00860] | +0,04945 [0,03125 đến 0,06824] | +0,4564 [0,0224 đến 1,0013] | −0,00372 [−0,02519 đến 0,01816] |
| 0,50 | 8 / 9 | +0,00622 [0,00153 đến 0,01371] | +0,11675 [0,08223 đến 0,15153] | +0,5019 [−0,1348 đến 1,2252] | +0,02496 [−0,02085 đến 0,08414] |
| 0,75 | 8 / 9 | +0,00893 [0,00295 đến 0,01721] | +0,16612 [0,12634 đến 0,20540] | +0,3213 [−0,4208 đến 1,0638] | +0,08987 [0,01845 đến 0,17784] |
| 1 | 8 / 9 | +0,01238 [0,00454 đến 0,02280] | +0,19021 [0,14859 đến 0,23036] | +0,1537 [−0,6943 đến 0,9883] | +0,11534 [0,02587 đến 0,21565] |

Ở hai w cao nhất, Audiobox PQ của E3 vượt IAD-S ở cùng w dù sai số cosin xband tăng. Vì vậy một loss hướng cảm nhận chỉ giải quyết một phần câu hỏi thiết kế. Phép thử cổng theo nhãn sẽ đo xem có thể giảm việc đưa lỗi xband trở lại bản phục hồi mà vẫn giữ phần fidelity thu được từ X hay không. TRAIN của adapter có 14 nguồn mang nhãn xband, trong đó tám nguồn thỏa mask đơn lỗi. [Độ phủ nhãn trong TRAIN](learn/prompt_gate.md)

**Ước lượng điểm tại cùng PQ trên riêng xband.** C2 lấy trung bình cân đều nguồn của PQ, Mel-SSIM và Multi-Mel-SNR, rồi dùng cùng hàm nội suy theo các đoạn w kề nhau của C3. Miền PQ trung bình của IAD-S là [7,91219 đến 8,01274]. Tại E3 w = 0,25, PQ đích 8,00146 khớp với w nội suy 0,28454 của IAD-S. Hai hiệu là +0,04905 Mel-SSIM và +0,45516 dB. Tại E3 w = 0,50, các hiệu là +0,11943 và +0,51045 dB. Mức 0 khớp đúng cả hai đầu ra tắt. Ở w = 0,75 và 1, PQ đích lần lượt là 8,03412 và 8,02753, cao hơn cả lưới IAD-S trên tám nguồn này. Phép tính từ các trung bình cho ước lượng điểm. CI95 và số lượt có giao trên xband cần dữ liệu ghép theo nguồn. [Năm điểm xband](../../../outputs/lanes/c2/v34_xband_iads_matched_means.csv) · [Trung bình trên từng nhóm của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/iad_by_type_private.csv) · [Hàm nội suy của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/464389a27efff1e26d68d098591a48c2d2677cde/src/lanes/c3/iad_s_k4_v34.py)

C2-114 yêu cầu C3 xuất các điểm đã chấm trên chín biến thể đơn lỗi. Ở ba trong tám nguồn, trung bình thuộc tính xband trong bảng toàn nguồn còn chứa một biến thể đa lỗi. Bảng theo đúng mask sẽ cho phép ghép cùng nguồn giữa hai hệ trong từng lượt bootstrap và xem độ nhạy khi bỏ lần lượt một nguồn. Phép ước lượng chính giữ đủ tám nguồn. Đây là phân tích phụ, có thể làm song song với việc hoàn tất đường blend.

## 2026-11-21T00:31:58Z — Khoảng tin cậy tại cùng PQ và ảnh hưởng của từng nguồn xband

Ở PQ của E3 w = 0,25 trên tám nguồn xband đơn, cả hai hiệu fidelity so với IAD-S đều dương trong ước lượng điểm và có CI95 dương trên 8.756 lượt bootstrap có giao. Có 1.244 lượt thiếu giao. Sai số cosin E3 so với S tăng ở cả tám nguồn, với độ lớn tập trung nhiều nhất ở một bản nhạc. Hai quan sát này là cơ sở để C2 giữ ưu tiên thử cổng theo loại lỗi nếu phép so với blend dẫn tới vòng hai.

C3-v34-046 đã giao bảng cho C2-114 ở commit d1053c37f1. C2 lấy trung bình hai biến thể của nguồn 1184762 trước khi cân đều tám nguồn. Mỗi lượt lấy lại cùng nguồn cho E3, S và cả đường IAD-S. C2 tính lại PQ đích, mọi đoạn giao và fidelity tốt nhất của đối chứng cho từng metric. Bảng dưới ghi hiệu E3 trừ IAD-S, với CI95 pointwise theo nguồn. Ở w = 0,25 và 0,50, khoảng chỉ áp dụng cho các lượt có giao. Ở hai w cao hơn, bảng xuất vẫn lưu các phân vị cho phần lượt giao dù PQ đích trên đường trung bình nằm ngoài miền IAD-S. Ở w = 0, các waveform trùng nhau khi so trực tiếp. Trong một số lượt bootstrap, đoạn khác của IAD-S đạt fidelity cao hơn tại cùng PQ nên cận dưới của hiệu ghép âm. [99 hàng theo biến thể của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/d1053c37f18982e72b0c74fe9f90c488da0dba1d/outputs/lanes/c3/devfit32_v34/locked_single_xband_variants.csv) · [Hiệu ghép và độ phủ](../../../outputs/lanes/c2/v34_xband_source_sensitivity/matched_pq.csv)

| w E3 | Nguồn / cặp | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Lượt có giao / thiếu giao |
|---:|---:|---:|---:|---:|
| 0 | 8 / 9 | 0 [−0,01057 đến 0] | 0 [−0,10144 đến 0] | 10.000 / 0 |
| 0,25 | 8 / 9 | +0,04905 [0,02816 đến 0,06952] | +0,45516 [0,10034 đến 1,02223] | 8.756 / 1.244 |
| 0,50 | 8 / 9 | +0,11943 [0,08057 đến 0,15369] | +0,51045 [−0,10133 đến 1,25614] | 7.701 / 2.299 |
| 0,75 | 8 / 9 | Ngoài miền | Ngoài miền | 2.109 / 7.891 |
| 1 | 8 / 9 | Ngoài miền | Ngoài miền | 3.396 / 6.604 |

Ở w = 0,25, khi lần lượt bỏ một nguồn, cả tám tập còn lại đều có giao trên đường trung bình và cả hai hiệu điểm vẫn dương. Khoảng biến thiên của tám ước lượng trên bảy nguồn là +0,04215 đến +0,05739 Mel-SSIM và +0,23269 đến +0,58810 dB. Các khoảng này mô tả độ nhạy đối với một nguồn bị bỏ. CI95 được tính trên đủ tám nguồn trong bảng phía trên. [Tất cả phép bỏ một nguồn](../../../outputs/lanes/c2/v34_xband_source_sensitivity/leave_one_source_out.csv)

Nguồn instrumental 1514378 có một biến thể đủ tiêu chí, 1514378_deg2, với một bộ EQ xband 12 dải. Sai số cosin của biến thể này ở w = 0,25 là 0,03901 cho S, 0,04721 cho IAD-S và 0,06832 cho E3 đúng X. Hiệu E3 trừ S là +0,02931, đóng góp 84,9% tổng tám hiệu theo nguồn. Nếu bỏ riêng nguồn này, hiệu trung bình giảm từ +0,004317 xuống +0,000746 và SD mẫu giảm từ 0,010113 xuống 0,000578. Bảy nguồn còn lại đều có hiệu dương. Ở w = 1, ngay cả khi bỏ 1514378, hiệu trung bình của bảy nguồn còn lại là +0,007492, cao hơn biên lập kế hoạch +0,005076 của C1. Đây là so sánh điểm trong phép phân tích độ nhạy. 1514378_deg2 là trường hợp duy nhất dùng 12 dải trong chín biến thể. Tách ảnh hưởng của số dải khỏi đặc điểm của bản nhạc cần thêm nguồn có cùng cấu hình. Phép so với biên xband của C1 giữ đủ tám nguồn. Quyết định dùng vòng hai vẫn dựa trên hai thước đo fidelity tại PQ khớp với blend trên đủ DEV_FIT32, kèm các sai số FOCUS. [Các số gốc của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/d1053c37f18982e72b0c74fe9f90c488da0dba1d/outputs/lanes/c3/devfit32_v34/locked_single_xband_variants.csv) · [Cấu hình lỗi của chín biến thể trong gói E3](../../../outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json)

## 2026-11-21T01:21:06Z — Các mức blend có fidelity thấp hơn E3 trên cả hai thước đo

Ở w = 0,25, E3 cao hơn blend về cả Mel-SSIM và Multi-Mel-SNR trên đường trung bình khi 0 ≤ α < 0,29631 ở DEV_FIT32 và 0 ≤ α < 0,23575 ở FOCUS/vocal. Multi-Mel-SNR là thước đo hòa trước ở cả hai tập. Vị trí blend khớp Audiobox PQ trên toàn panel vẫn cần các PQ nội điểm. C2 giữ w = 0,25 là mức xét đầu tiên và sẽ đối chiếu từng giao điểm PQ với các khoảng α này. [Các khoảng theo cả năm w](../../../outputs/lanes/c2/v34_blend_fidelity_intervals/alpha_intervals.csv)

C2 dùng 11 điểm fidelity của C3 ở α từ 0 đến 1 và nội suy tuyến tính theo từng đoạn kề đúng như P1. Trên mỗi đoạn, giữ các α tại đó cả hai hiệu E3 trừ blend đều dương. Một điểm hòa thuộc biên ngoài của khoảng. Quy tắc so tại cùng PQ của C1 lấy giá trị blend tốt nhất cho từng endpoint từ mọi giao điểm. Vì vậy, trên các đường trung bình, hai hiệu tại cùng PQ dương khi có giao điểm và tất cả giao điểm đều nằm trong miền ở bảng dưới. Các mốc α trong bảng được làm tròn. Đây là nội suy giữa các điểm đã chấm. [Bảng theo nguồn của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/source_arm_metric.csv) · [Các điểm FOCUS trên mask đã khóa](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/focus_scores.csv) · [Quy tắc nội suy](learn/perception_distortion.md)

| w E3 | α cho hai hiệu dương, DEV_FIT32 (32 nguồn / 224 cặp) | CI95 của α đầu tiên mất lợi thế trên DEV_FIT32 | α cho hai hiệu dương, FOCUS/vocal (28 nguồn / 140 cặp, ước lượng điểm) |
|---:|---|---|---|
| 0 | Rỗng | 0 đến 0,00000132 | Rỗng |
| 0,25 | 0 ≤ α < 0,29631 | 0,16069 đến 0,34238 | 0 ≤ α < 0,23575 |
| 0,50 | 0 ≤ α < 0,65494 | 0,29616 đến 0,71499 | 0 ≤ α < 0,41897 |
| 0,75 | 0 ≤ α < 0,91298 | 0,24621 đến 0,93453 | 0 ≤ α < 0,45947 hoặc 0,75576 < α < 0,90300 |
| 1 | 0 ≤ α < 0,90996 | 0,09962 đến 0,93814 | 0 ≤ α < 0,41292 hoặc 0,78589 < α < 0,90402 |

Trên 32 nguồn, mỗi lượt trong 10.000 lượt bootstrap (seed 20261120) lấy lại cùng nguồn cho E3 và mọi α. C2 tính α đầu tiên mà ít nhất một trong hai hiệu hết dương khi đi từ S về X. Đại lượng này bằng 0 nếu hai hiệu chưa cùng dương tại S và bằng 1 nếu duy trì tới hết lưới. CI95 là hai phân vị của đại lượng đó trên toàn bộ lượt. Mức w = 0 so bản xuất FLOAT của renderer với S PCM16, có sai khác ở độ chính xác số. Với FOCUS, bảng công bố cung cấp trung bình trên đúng mask. Trung bình theo nguồn của toàn bộ bảy biến thể chỉ dùng cho DEV_FIT32. Vì vậy các biên FOCUS trong bảng là ước lượng điểm. [Mã phân tích](../../../scripts/lanes/c2/blend_fidelity_intervals.py) · [Các hiệu tại từng α đã chấm](../../../outputs/lanes/c2/v34_blend_fidelity_intervals/fixed_alpha_contrasts.csv)

Trên 32 nguồn, ở w = 0,25 và α = 0,20, hiệu E3 trừ blend là +0,02021 Mel-SSIM [CI95 0,01511 đến 0,02540] và +0,06894 dB Multi-Mel-SNR [−0,07524 đến +0,20678]. Tại α = 0,30, hai hiệu điểm là +0,00319 và −0,00264 dB. Trên FOCUS tại α = 0,30, các hiệu điểm là +0,00649 và −0,10744 dB. Trên đoạn α từ 0,20 đến 0,30, Multi-Mel-SNR trung bình của blend tăng 0,16720 dB trên FOCUS và 0,07158 dB trên DEV_FIT32. Với từng w dương, cả 10.000 lượt DEV_FIT32 đều có hai hiệu dương tại đầu S, còn số lượt giữ hai hiệu dương ở toàn bộ 11 nút là 0. Đây là các phép so ở α cố định.

Khi C3 giao PQ của α = 0,30 trên đủ nguồn, có thể xét ngay một trường hợp. Trên DEV_FIT32, PQ đích của E3 w = 0,25 là 7,61925 và PQ của X là 7,04944. Trên FOCUS, các số tương ứng là 7,57027 và 7,10253. Nếu PQ tại α = 0,30 bằng hoặc cao hơn PQ đích của cùng panel, đường từ α = 0,30 tới X phải chạm PQ đích ở ít nhất một α ≥ 0,30. Ở w này mọi α như vậy đều nằm ngoài miền hai hiệu fidelity dương. Nếu PQ tại α = 0,30 thấp hơn đích, vẫn cần kiểm tất cả các đoạn vì đường PQ có thể cắt đích nhiều lần. So sánh này đòi hỏi PQ của α = 0,30 được tính trên cùng các nguồn và biến thể với PQ đích. Nếu C3 giao một cohort nhỏ hơn, dùng các đường của chính cohort đó. Các hiệu tại giao và CI theo nguồn sẽ dùng lưới PQ hoàn chỉnh của C3. [Các PQ đích và hai điểm cuối theo panel](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e0-pq-support32-r1/e3_pq_support.csv)

## 2026-11-21T01:36:05Z — E3 so với blend tại cùng PQ trên 12 nguồn và tám nguồn vừa bổ sung

C3-v34-052 mở rộng phép so E3 với blend tại cùng PQ từ bốn nguồn lên 12/32 nguồn, gồm 84 cặp. Trên mask FOCUS/vocal, cũng có 12/28 nguồn đủ lưới, với 55 cặp. Ở w = 0,25, cả hai hiệu điểm và hai cận dưới CI95 có điều kiện đều dương trong hai panel này. C2 còn xét riêng tám nguồn đã có điểm trong 28 nguồn mở rộng (56/196 cặp). Tám nguồn có đủ cả 11 α và năm w, chọn theo tiến độ có điểm cho đủ bảy biến thể của từng nguồn. Bốn nguồn ban đầu đã được cố định trước đó. Mọi nguồn ở đây thuộc danh mục SonicMaster đã thấy khi huấn luyện. [Hiệu ghép do C3 giao](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/452f9246847ec13f625497141f6262cc13301092/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_paired.csv) · [Bốn nguồn ban đầu](../../../outputs/lanes/c2/devfit4_coverage_v33.json)

| Tập ở w = 0,25 | Nguồn / cặp | PQ đích của E3 | ΔMel-SSIM [CI95 có điều kiện] | ΔMulti-Mel-SNR, dB [CI95 có điều kiện] | Lượt có giao / thiếu giao |
|---|---:|---:|---:|---:|---:|
| Đủ lưới hiện tại, mọi biến thể | 12 / 84 | 7,57133 | +0,04220 [0,03046 đến 0,05848] | +0,30022 [0,09959 đến 0,75732] | 9.419 / 581 |
| FOCUS/vocal hiện đủ lưới | 12 / 55 | 7,57706 | +0,03367 [0,01634 đến 0,04492] | +0,29292 [0,02897 đến 0,64602] | 9.248 / 752 |
| Tám nguồn thuộc cohort mở rộng, mọi biến thể | 8 / 56 | 7,70292 | +0,04608 [0,03240 đến 0,06039] | +0,37211 [0,09696 đến 0,56639] | 8.440 / 1.560 |

Ở riêng tám nguồn bổ sung, α khớp PQ trên đường trung bình tại w = 0,25 là 0,04945. Phép tính ghép lại từng đoạn α trong mỗi lượt lấy mẫu theo nguồn và giữ đối chứng mạnh nhất cho từng metric. Số lượt có giao trên 10.000 ở w = 0 / 0,25 / 0,50 / 0,75 / 1 lần lượt là 6.616 / 8.440 / 9.000 / 9.089 / 9.853. Ở w = 0,50, hai CI có điều kiện còn dương. Ở w = 0,75 và 1, CI có điều kiện của Multi-Mel-SNR chứa 0. Bảng xuất gồm cả các giao điểm trên đường trung bình, toàn bộ số lượt thiếu và ID tám nguồn. [Năm mức w trên tám nguồn bổ sung](../../../outputs/lanes/c2/v34_blend_fidelity_intervals/extension_matched_pq.csv) · [Các trung bình theo nguồn của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/452f9246847ec13f625497141f6262cc13301092/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/source_arm_metric.csv)

Trên 12 nguồn ở w = 1, hiệu Mel-SSIM là +0,10071 [0,06713 đến 0,12978] và hiệu Multi-Mel-SNR là +0,35526 dB [−0,11261 đến +0,89540], với 9.999 lượt giao. Trên FOCUS 12 nguồn ở cùng w, các hiệu là +0,10910 [0,05707 đến 0,14883] và +0,38120 dB [−0,13526 đến +1,09247], với 9.779 lượt giao. Các khoảng này có điều kiện. So với pilot bốn nguồn, chiều của hiệu Multi-Mel-SNR ở w = 1 có thêm độ bất định. C2 giữ w = 0,25 là điểm đọc đầu tiên, giữ đầy đủ các w và tiếp tục đối chiếu ở các nguồn còn lại. Miền α tính trên 32 nguồn ở mục trước chỉ áp cho đường trung bình của 32 nguồn. Quyết định vòng hai vẫn mở.

## 2026-11-21T02:26:29Z — DFT0 khớp mục tiêu huấn luyện tốt hơn trên các cửa sổ TRAIN cố định

C4-v34-001 đã giao checkpoint DFT0 thực dụng `a4ab42e15c0d493ba5795bf1668b9b6c4a95bdfe0f4678b2056374de5200759d`, sau 2.000 bước trên 147 nguồn TRAIN và latent SonicMaster dự đoán. DFT0 học 78.122.626 tham số của decoder và nhận ẑ. E3 nhận X và IAD-S nhận S, mỗi adapter có 229.856 tham số học. Trên tám cửa sổ chẩn đoán, cả ba hệ khởi đầu với tổng loss trung bình 1,99603. Loss cuối là 1,31810 cho DFT0, 1,47512 cho E3 và 1,54168 cho IAD-S. C4 đang render DFT0 trên 224 cặp DEV_FIT ở vyonle. Quyết định về checkpoint và w của IAD sẽ dùng fidelity, PQ, các sai số FOCUS và vocal sau khi C3 chấm. [Kết quả DFT0 của C4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/5d7d28a562cdf848e1e04ef22dedfe6f0b09c5e2/outputs/lanes/c4/jobs/c4-v33-dft0-e3-r1/collected/c4-v33-dft0-e3-r1/result.json) · [Kết quả E3](E3_TRAINING_v33.md) · [Kết quả IAD-S](../../../outputs/lanes/c2/jobs/c2-v34-iads-train-r3/collected/iad-train/result.json)

C2 ghép một cửa sổ cho mỗi nguồn theo cùng biến thể, chunk và tọa độ. Loader lấy tám nguồn TRAIN đầu tiên theo thứ tự ID và dùng seed cố định để chọn cửa sổ. Các CI95 pointwise trong bảng mô tả 10.000 lần lấy mẫu lại tám nguồn này (seed 20261120). Loss thấp hơn nghĩa là khớp waveform sạch trên cửa sổ đó tốt hơn theo hàm mất mát huấn luyện. [Hiệu ghép, số nguồn mỗi dấu và phép bỏ từng nguồn](../../../outputs/lanes/c2/v34_practical_dft0_train/paired_train_probes.csv)

| Hiệu ở bước 2.000 | Nguồn TRAIN / cửa sổ | Δ tổng loss [CI95] | ΔL1 waveform [CI95] | ΔMR-STFT [CI95] |
|---|---:|---:|---:|---:|
| E3 trừ DFT0 | 8 / 8 | +0,15702 [0,01615 đến 0,27800] | +0,00834 [−0,00174 đến 0,01600] | +0,14869 [0,01602 đến 0,26363] |
| IAD-S trừ DFT0 | 8 / 8 | +0,22358 [0,17514 đến 0,28194] | +0,01142 [0,00566 đến 0,01821] | +0,21216 [0,16754 đến 0,26502] |
| E3 trừ IAD-S | 8 / 8 | −0,06656 [−0,17352 đến 0,02198] | −0,00309 [−0,00970 đến 0,00232] | −0,06348 [−0,16543 đến 0,02158] |

DFT0 có tổng loss thấp hơn E3 ở sáu trong tám nguồn và thấp hơn IAD-S ở cả tám. Thành phần phổ đóng góp +0,14869 trong hiệu tổng +0,15702 giữa E3 và DFT0. Khi bỏ lần lượt một nguồn, hiệu tổng trung bình ở bảy nguồn còn lại dao động từ +0,12176 đến +0,20708. Với hai adapter cùng kiến trúc, E3 có loss thấp hơn IAD-S ở bốn nguồn, cao hơn ở bốn nguồn. Phép so IAD với DFT0 đo cả ảnh hưởng của chiến lược tinh chỉnh và số tham số. Phép so IAD với IAD-S giữ hai yếu tố đó cố định. [Thiết kế các đối chứng](learn/attribution_controls.md)

Trong bốn khối liên tiếp, mỗi khối 500 bước, hiệu loss trung bình ghi trong huấn luyện (E3 trừ DFT0) là +0,10515, +0,08308, +0,06304 và +0,04789. Ở 500 bước cuối, hai trung bình lần lượt là 1,42722 và 1,37933. Mỗi dòng log là trung bình bốn microbatch trước lần cập nhật kế tiếp. Nhật ký E3 có đủ 147 nguồn trong mỗi khối. Đây là mô tả tiến trình tối ưu trên các batch thay đổi. Phép đo trên cửa sổ cố định ở bảng trên dùng mô hình đã cập nhật đến bước 2.000. [Các khối bước huấn luyện](../../../outputs/lanes/c2/v34_practical_dft0_train/online_loss_by_step.csv) · [Mã tổng hợp](../../../scripts/lanes/c2/compare_e3_training_losses.py)

C4-v34-002 bổ sung phép đo hai clip X thuộc TRAIN trên cùng một T4. C2 giữ HTDemucs làm đầu vào stem cho H-C2, với quy trình chuẩn hóa và cache đã chạy smoke. HTDemucs mất 1,61 và 1,59 giây mỗi clip khoảng 30 giây. SCNet-small mất 1,27 và 1,27 giây, là lựa chọn dự phòng. Mel-Band RoFormer KJ mất 11,98 và 12,25 giây. Mỗi checkpoint có cùng bộ tách ở TRAIN và render. C3 vẫn đánh giá riêng theo cả ba separator trên 17 nguồn vocal. Độ nhất quán giữa các phép đo này quan trọng vì HTDemucs cũng cung cấp đầu vào cho adapter. [Ghi chú và số đo của C4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b1b851777e888d74a0c8c237def62cbbb6fe394e/docs/lanes/c4/SEPARATOR_NOTE_v34.md) · [Thẻ AT2](ag_import/AT2_vocal.md)

Ở phép so blend tạm thời trên 12 nguồn của C3-v34-056, mọi lượt có giao trên toàn bộ 84 cặp chỉ có một nghiệm α ở mỗi w. Riêng 55 cặp FOCUS ở w = 0,25 có 9.223 lượt được hai đầu S/X kẹp và thêm 25 lượt chỉ giao ở nội điểm. Trong 9.248 lượt có giao, 39 lượt có ít nhất hai nghiệm α phân biệt. C2 giữ cách xét tất cả các đoạn và chọn fidelity cao nhất của đối chứng theo từng endpoint khi đủ lưới 32 nguồn. [Phân bố nghiệm trên 12 nguồn của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/62ae4a5bf295164291e19c7474d1ead1509ece55/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend12-support-r1/e3_pq_support.csv)

## 2026-11-21T02:46:17Z — Hai đối chứng tại cùng PQ trên cùng 12 nguồn DEV_FIT

Ở w = 0,25, đường trung bình E3 có giao với blend 11 nút trên 12 nguồn/84 cặp. PQ đích 7,57133 thấp hơn toàn bộ miền IAD-S của chính 12 nguồn này [7,58426 đến 7,63570]. Vì vậy hiệu điểm so với đối chứng mạnh hơn trong hai đối chứng chưa xác định. Trên đủ 32 nguồn, miền IAD-S rộng tới 7,56926 ở đầu thấp và PQ đích E3 cũng thay đổi. Mỗi phép so cần lấy E3, IAD-S và blend từ cùng một tập nguồn. [Điểm của C3 theo nguồn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/452f9246847ec13f625497141f6262cc13301092/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/source_arm_metric.csv) · [Bảng chung của C2](../../../outputs/lanes/c2/v34_blend_iads_common_pq.csv)

Mỗi nguồn góp trung bình bảy biến thể. Trong từng lượt lấy mẫu nguồn, đối với mỗi metric, C2 lấy fidelity cao nhất tại mọi giao điểm của từng đường rồi lấy hiệu nhỏ hơn giữa E3 trừ blend và E3 trừ IAD-S. Tại w = 0,25, trong 10.000 lượt có 4.089 lượt giao với cả hai, 5.330 lượt chỉ giao với blend, 409 lượt chỉ giao với IAD-S và 172 lượt thiếu cả hai. Trong 4.089 lượt giao với cả hai, có 4.088 lượt E3 cao hơn cả hai đối chứng ở cả hai fidelity. Các phân vị trên nhóm này mô tả phân bố có điều kiện khi cả hai phép ghép xác định.

| Endpoint tại w = 0,25 | Nguồn / cặp | E3 trừ blend tại α = 0,09802 [CI95 có điều kiện, 9.419 lượt] | Phân vị 2,5% đến 97,5% của hiệu nhỏ hơn trên 4.089 lượt giao cả hai |
|---|---:|---:|---:|
| Mel-SSIM | 12 / 84 | +0,04220 [0,03046 đến 0,05848] | [0,03169 đến 0,05764] |
| Multi-Mel-SNR, dB | 12 / 84 | +0,30022 [0,09959 đến 0,75732] | [0,13264 đến 0,73527] |

Số lượt có giao với cả hai ở w = 0 / 0,25 / 0,50 / 0,75 / 1 lần lượt là 7.230 / 4.089 / 2.706 / 1.415 / 464. Ở cả bốn mức dương, điểm E3 của 12 nguồn đều nằm dưới miền PQ trung bình của IAD-S. Ở w = 0, IAD-S có chính waveform đích và có thể có một giao khác với fidelity cao hơn. Bảng lưu mọi nghiệm của hai đường trung bình, số lượt theo từng trường hợp, các hiệu và n thực. [Năm mức w](../../../outputs/lanes/c2/v34_blend_iads_common_pq.csv)

Theo C1-113, các kết quả blend hiện có và hai mốc α = 0,29631 trên DEV_FIT32, α = 0,23575 trên FOCUS ở w = 0,25 thuộc lưới 11 nút. C4 đã khóa thêm năm α trước khi chấm. Với lưới 16 nút, C2 đọc `blend_alpha` trong yêu cầu C4, sắp các arm theo α và tính lại tất cả đoạn trên đúng panel có điểm. C2 sẽ đọc bảng 11 nút trên đủ nguồn khi C3 giao và dùng bảng 16 nút cùng DFT0_SONIC cố định ở w = 1 cho quyết định cùng C1. Điểm riêng của blend, điểm IAD-S trên cohort khác và các phân vị có điều kiện ở trên chưa đủ để chọn w cho G1. [Cấu hình khóa của C4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/314f0566aab60d1fef38d19a3b8d8a14ba8e7362/docs/lanes/c4/BASELINE_FREEZE_v34.md) · [Cách xử lý lưới](learn/perception_distortion.md)

## 2026-11-21T03:05:48Z — Hai đối chứng đều đạt PQ trung bình của E3 ở w = 0,25 trên hai panel đầy đủ

Trên 32 nguồn DEV_FIT, PQ đích 7,61925 nằm giữa X (7,04944) và S (7,63584), đồng thời nằm trong miền IAD-S [7,56926 đến 7,65297]. Trên FOCUS/vocal 28 nguồn, PQ đích 7,57027 cũng nằm giữa X (7,10253) và S (7,58096), trong miền IAD-S [7,52165 đến 7,59730]. Với đường blend nội suy liên tục theo α, điều này bảo đảm có ít nhất một nghiệm trên mỗi đường đối chứng cho từng panel đầy đủ. Vị trí nghiệm blend, số nghiệm và các hiệu fidelity tại nghiệm vẫn cần PQ ở nội điểm. Bảng 12 nguồn trong C2-118 dùng một PQ đích và một miền IAD-S khác. [Số liệu của hai panel](../../../outputs/lanes/c2/v34_joint_pq_support_bounds.csv) · [Miền IAD-S của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/62ae4a5bf295164291e19c7474d1ead1509ece55/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-iads-k4-r1/iad_s_k4.csv)

| Panel ở w = 0,25 | Nguồn / cặp | PQ đích E3 [CI95 theo nguồn] | Lượt S/X kẹp · IAD-S có giao | Cận dưới đến cận trên của số lượt có giao cả hai / 10.000 |
|---|---:|---:|---:|---:|
| DEV_FIT32 | 32 / 224 | 7,61925 [7,37538 đến 7,82627] | 9.032 · 8.701 | 8.175 đến 8.701 |
| FOCUS/vocal | 28 / 140 | 7,57027 [7,30212 đến 7,80341] | 7.619 · 7.586 | 5.205 đến 7.586 |

C2 lấy đúng 10.000 lượt bootstrap theo nguồn với seed 20261120. Một lượt chắc chắn có giao với cả hai nếu S/X kẹp PQ đích và đường IAD-S đạt đích trong chính lượt đó. Trên 32 nguồn, hai điều kiện này đồng thời đúng ở 8.175 lượt. Tối đa 526 lượt nữa có thể thêm giao nhờ các nội điểm blend. Ít nhất 1.299 lượt thiếu giao do IAD-S. Trên FOCUS, hai bảng công bố có số đếm biên trên cùng mẫu nguồn. Đếm theo nguyên lý bao hàm–loại trừ cho cận dưới 7.619 + 7.586 − 10.000 = 5.205. Ít nhất 2.414 lượt thiếu giao do IAD-S. Các cận đếm này áp dụng cho cả lưới 11 và 16 nút vì chúng dùng chung S và X. CI95 trong bảng áp cho PQ đích. [Nguồn PQ của từng arm](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/62ae4a5bf295164291e19c7474d1ead1509ece55/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/arm_summary.csv) · [CI của PQ đích FOCUS](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/62ae4a5bf295164291e19c7474d1ead1509ece55/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/focus_scores.csv) · [Lượt hai đầu kẹp](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/62ae4a5bf295164291e19c7474d1ead1509ece55/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e0-pq-support32-r1/e3_pq_support.csv)

Ở w = 0 và 0,50, mỗi panel đầy đủ cũng có giao trên hai đường trung bình. Ở w = 0,75 và 1, PQ trung bình của E3 nằm dưới miền IAD-S trên cả hai panel. Theo C1-114, câu hỏi quy nguyên nhân dùng hiệu nhỏ hơn của E3 so với blend và IAD-S cho từng fidelity, tại cùng PQ, trên cùng các biến thể và cùng lượt lấy mẫu. C2-119 đã yêu cầu trung bình theo nguồn đã áp mask FOCUS trong lần xuất bảng thường lệ của C3. C2 sẽ đọc mọi giao và bốn nhóm lượt theo từng lưới. G1 thực dụng dùng blend và DFT0_SONIC cố định ở w = 1. C4-v34-007 đã giao đủ 224 waveform của DFT0 cho C3. [Quy tắc và năm mức w](../../../outputs/lanes/c2/v34_joint_pq_support_bounds.csv) · [Phép so hai đối chứng](../../../scripts/lanes/c2/compare_pq_controls_v34.py)

## 2026-11-21T03:26:39Z — Fidelity của bản phối ở cùng PQ trên panel có giọng

Trên 17 nguồn có giọng của panel đã khóa (119 biến thể), E3 ở w = 0,25 đạt PQ trung bình 7,23186. IAD-S đạt mức này ở w ≈ 0,92588 trên đường nội suy. E3 có Mel-SSIM cao hơn 0,04066 và Multi-Mel-SNR cao hơn 0,59327 dB. Hai CI95 có điều kiện trên 5.225/10.000 lượt giao với IAD-S. Đây là các metric của toàn bản phối. Endpoint giọng hát dùng khoảng cách giữa các stem với sàn riêng cho từng separator. [Bảng E3 trừ IAD-S trên cả 17 nguồn](../../../outputs/lanes/c2/v34_vocal_mix_controls/iads_matched.csv) · [Endpoint vocal của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/acd625e33e9f544894a573a4b05a91854cb64fe8/docs/lanes/c3/VOCAL_ENDPOINT_v34.md)

| Đối chứng ở w E3 = 0,25 | Nguồn / cặp | ΔMel-SSIM [CI95 có điều kiện] | ΔMulti-Mel-SNR, dB [CI95 có điều kiện] | Lượt có giao / 10.000 |
|---|---:|---:|---:|---:|
| IAD-S trên toàn panel có giọng | 17 / 119 | +0,04066 [0,03282 đến 0,04658] | +0,59327 [0,42194 đến 0,74366] | 5.225 |
| Blend 11 nút trên phần đã chấm đủ | 6 / 42 | +0,04031 [0,03074 đến 0,05482] | +0,38472 [0,09161 đến 0,90677] | 9.245 |

Trên đúng sáu nguồn có đủ lưới blend, PQ của E3 ở w = 0,25 là 7,07249. Blend giao tại α ≈ 0,11322. Miền IAD-S trên sáu nguồn là [7,12734 đến 7,24186]. Điểm ghép chung chưa xác định. Có 4 lượt bootstrap giao với cả hai, 9.241 lượt chỉ blend, 755 lượt chỉ IAD-S và 0 lượt thiếu cả hai. Các hàng trên dùng đúng toàn bộ bảy biến thể của từng nguồn có giọng. [Năm mức w và các nghiệm trong cohort sáu nguồn](../../../outputs/lanes/c2/v34_vocal_mix_controls/matched_controls.csv) · [Bảng blend của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/acd625e33e9f544894a573a4b05a91854cb64fe8/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_paired.csv)

Vì chỉ có bốn lượt giao chung ở w = 0,25 trong mẫu 10.000 lượt, C2 đã duyệt đủ 6⁶ = 46.656 mẫu nguồn có thứ tự. Có 462 cách phân bổ số lần xuất hiện cho sáu nguồn. Tại w = 0,25, chỉ 13 mẫu có giao với cả hai đường, thuộc ba cách phân bổ, tương ứng 0,0279% phân bố bootstrap thực nghiệm. Cả 13 mẫu có hai hiệu fidelity dương. Số mẫu giao chung của cả năm w lần lượt là 41.080 / 13 / 0 / 7 / 0. Mỗi mẫu dùng đúng thứ tự cộng của hàm lấy trung bình trong C3. Ở w = 0 có một cách phân bổ nằm sát điểm bằng nhau, do đó thứ tự cộng có thể ảnh hưởng một phép so số thực. Tần suất trên mô tả việc tái lấy mẫu sáu nguồn đã quan sát. [Toàn bộ phân bố của số lượt có giao](../../../outputs/lanes/c2/v34_vocal_mix_controls/exact_support.csv)

Trên toàn bộ 17 nguồn, S/X kẹp PQ đích trong 8.649 lượt ở w = 0,25. Có 4.459 lượt đồng thời đạt điều kiện này và có giao IAD-S. Số lượt có giao chung cuối cùng vì vậy nằm trong [4.459, 5.225], áp cho cả hai lưới có cùng S/X. Điểm trung bình có giao với hai đường ở w = 0 và 0,25. Ở w = 0,50 / 0,75 / 1, PQ trung bình nằm dưới miền IAD-S trên chính panel có giọng. Việc chọn nhánh stem còn cần tử, mẫu và hiệu đã ghép của C3 trên giọng hát theo ba separator. [Cận trên 17 nguồn cho cả năm w](../../../outputs/lanes/c2/v34_vocal_mix_controls/support_bounds.csv)

## 2026-11-21T03:45:06Z — DeepAFx-ST có Mel-SSIM cao hơn E3 ở điểm vận hành w = 0,25 trên hai lỗi EQ đơn

Trên tám nguồn/chín biến thể xband, E3 w = 0,25 cho Multi-Mel-SNR cao hơn DeepAFx-ST 4,07102 dB và PQ cao hơn 0,18097. Sai số cosine của E3 thấp hơn EQ ở cả tám nguồn. Mel-SSIM của E3 cũng thấp hơn EQ ở cả tám nguồn. C4 dùng X làm đầu vào DeepAFx-ST và S của cùng clip làm tham chiếu phong cách. C2 ghép trung bình theo nguồn của EQ từ C3-v34-058 với điểm trên các biến thể đủ điều kiện của E3 và IAD-S từ C3-v34-046. Mỗi nguồn có cùng trọng số, gồm cả nguồn có hai biến thể. CI95 pointwise lấy từ 10.000 lượt bootstrap theo nguồn (seed 20261120). [Đối chiếu 40 hàng ở năm w](../../../outputs/lanes/c2/v34_focus_deepafx/xband_paired.csv) · [Cấu hình EQ và mask](learn/deepafx_focus.md)

| Metric, hiệu E3 trừ EQ | Nguồn / cặp | w = 0,25 [CI95] | w = 1 [CI95] |
|---|---:|---:|---:|
| Audiobox PQ | 8 / 9 | +0,18097 [0,03404 đến 0,33921] | +0,20704 [0,09695 đến 0,32164] |
| Mel-SSIM | 8 / 9 | −0,16899 [−0,21442 đến −0,11712] | −0,02872 [−0,06470 đến +0,00908] |
| Multi-Mel-SNR, dB | 8 / 9 | +4,07102 [2,54132 đến 5,25695] | +3,75463 [2,31436 đến 4,99922] |
| Sai số cosine xband | 8 / 9 | −0,11179 [−0,17575 đến −0,05157] | −0,10169 [−0,16665 đến −0,04237] |

Ở w = 0,25, IAD-S trừ EQ cho +0,18468 PQ [0,02184 đến 0,35350], −0,21844 Mel-SSIM [−0,27440 đến −0,15405], +3,61458 dB [1,92636 đến 4,98001] và −0,11522 sai số cosine [−0,17800 đến −0,05376]. E3 khép bớt khoảng cách Mel-SSIM tới EQ so với IAD-S ở cùng w. Chẩn đoán trước đó vẫn cho thấy E3 ở mức này làm tăng sai số cosine so với S ở cả tám nguồn. Tên đối chứng vì vậy phải đi cùng chiều của sai số. [Xband theo nguồn khi so với S](../../../outputs/lanes/c2/v34_xband_source_sensitivity/leave_one_source_out.csv)

PQ của điểm EQ cố định trên xband là 7,82049. Các PQ trung bình qua năm w của E3 trải từ 8,00146 đến 8,03412, của IAD-S từ 7,91219 đến 8,01274. Chênh giữa PQ nhỏ nhất trên đường E3 và PQ của EQ là +0,18097 [CI95 0,02169 đến 0,31804], lấy lại cực tiểu trong từng lượt. EQ nằm trong miền PQ của E3 ở 104/10.000 lượt và trong miền của IAD-S ở 1.411/10.000 lượt. Các hiệu trong bảng trên so điểm vận hành đã đo. [Miền PQ và số lượt theo từng đường](../../../outputs/lanes/c2/v34_focus_deepafx/xband_pq_support.csv)

Trên tám nguồn/tám cặp dark đơn, ở w = 0,25, hiệu điểm E3 trừ EQ là +0,20519 PQ, −0,17972 Mel-SSIM, +7,07249 dB Multi-Mel-SNR và −0,00505 sai số dark. C2 lấy hiệu giữa hai trung bình đã ghép với cùng S trên toàn mask dark. File dark ghi CI95 của từng hiệu so với S. Bảng E3 theo từng nguồn của riêng mask này còn thiếu để tính CI95 cho hiệu E3 trừ EQ. [Điểm của cả hai hệ và CI95 cho từng đối chiếu với S](../../../outputs/lanes/c2/v34_focus_deepafx/dark_mean_contrasts.csv)

C1-115 đặt ra câu hỏi về phần KL khi tăng w. Trên hợp FOCUS/vocal (28 nguồn/140 cặp), ở w = 0,50, KL thô E3 trừ S +0,00031154 gồm +0,00023585 E3 trừ IAD-S [CI95 0,00012268 đến 0,00035463] và +0,00007569 IAD-S trừ S [0,00002757 đến 0,00012145]. Ở w = 0,25, các hiệu thành phần là +0,00006841 [0,00001496 đến 0,00012599] và +0,00000920 [−0,00001799 đến +0,00003534]. Việc đổi tín hiệu điều kiện có liên quan đến phần lớn mức tăng trung bình ở cùng w. C2 tiếp tục đọc w = 0,25 đầu tiên. Lựa chọn H-C1 cho vòng hai vẫn cần P1 đầy đủ cùng ablation có nhãn và bỏ nhãn với cùng stem và loss. Phép so với EQ bổ sung đối chứng B2, còn G1 dùng blend và DFT0. [Các hiệu KL ghép của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b32bd11e15224e48937e42a45f9f75662e9582a4/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_paired.csv)

## 2026-11-21T04:02:23Z — DFT0 thực dụng, đối chứng sai X và miền blend trên FOCUS

C3-v34-061 đã giao DFT0_SONIC w = 1 cố định trên đủ DEV_FIT32. Trên FOCUS ở w E3 = 0,25, gần như toàn bộ hiệu Mel-SSIM so DFT0 xuất hiện trong phép so E3 với IAD-S. Với Multi-Mel-SNR, cả E3 trừ IAD-S và IAD-S trừ DFT0 đều có cận dưới dương. IAD-S học adapter và dùng đặc trưng tái mã hóa S, còn DFT0 học toàn decoder. Bảng dùng ba hiệu ghép riêng trên cùng nguồn. [Hiệu và CI95 tại cả năm w](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/def722cff7ad43bc2cec9ce668db7978340880b9/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-e0-scalar32-r1/e3_paired.csv)

| Metric ở w E3/IAD-S = 0,25 | Nguồn / cặp | E3 − DFT0 [CI95] | E3 − IAD-S [CI95] | IAD-S − DFT0 [CI95] |
|---|---:|---:|---:|---:|
| Mel-SSIM | 28 / 140 | +0,03796 [0,03013 đến 0,04562] | +0,03608 [0,02862 đến 0,04371] | +0,00189 [−0,00372 đến 0,00796] |
| Multi-Mel-SNR, dB | 28 / 140 | +1,22691 [1,04095 đến 1,41909] | +0,54164 [0,37166 đến 0,75279] | +0,68528 [0,49815 đến 0,88387] |
| Audiobox PQ | 28 / 140 | +0,08773 [−0,02695 đến 0,18534] | −0,02703 [−0,07966 đến 0,01827] | +0,11476 [0,04293 đến 0,18195] |

Trên 32 nguồn/224 cặp, E3 w = 0,25 trừ DFT0 cho +0,04279 Mel [0,03491 đến 0,05115], +1,10376 dB [0,94112 đến 1,27091] và +0,08406 PQ [−0,01573 đến 0,17067]. Ở w = 1 trên FOCUS, các hiệu E3 trừ DFT0 là +0,13564 Mel, +1,47409 dB và −0,04183 PQ [−0,21542 đến +0,12614]. SD ghép của chênh PQ ở w = 0,25 là 0,29220 trên FOCUS và 0,27517 trên 32 nguồn. [Hiệp phương sai và SD](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/def722cff7ad43bc2cec9ce668db7978340880b9/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-e0-scalar32-r1/e3_dft0_pq_covariance.csv)

C3-v34-060 đã giao shuffle đủ 32 nguồn/224 cặp. Cùng w = 0,25, shuffle trừ E3 đúng X là −0,09673 Mel [−0,11060 đến −0,08401], −0,51727 dB [−0,63836 đến −0,40514] và −0,13593 PQ [−0,22810 đến −0,04543]. Cùng w = 1, ba hiệu là −0,37338 Mel, −2,49779 dB và −0,75321 PQ. Khi lấy PQ của E3 w = 0,25 làm đích, shuffle khớp tại w ≈ 0,02716. E3 trừ shuffle tại đó đạt +0,05458 Mel [0,04545 đến 0,06544] và +0,57371 dB [0,43136 đến 0,72960]. CI95 có điều kiện trên 9.032/10.000 lượt ghép theo nguồn đích, giữ nguyên hoán vị của nguồn cho. Trên FOCUS ở cùng w E3, hiệu điểm là +0,04541 Mel và +0,58216 dB tại w shuffle ≈ 0,01139. FOCUS chỉ có đường shuffle trung bình trong lần xuất này. [Các giao điểm và năm mức w](../../../outputs/lanes/c2/v34_shuffle_matched_pq.csv) · [Cùng w](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/def722cff7ad43bc2cec9ce668db7978340880b9/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-joint11-r1/e3_paired.csv)

Trên đủ 28 nguồn/140 cặp FOCUS, C2-119 có cả hai fidelity ở 11 α và năm w. Tại w = 0,25, E3 hơn cả hai fidelity trên đường trung bình với 0 ≤ α < 0,23575. Multi-Mel-SNR hòa trước. CI95 theo nguồn của mốc đầu là [0,15167 đến 0,35371]. Ở α = 0,10, ΔMel +0,03494 [0,02829 đến 0,04184], ΔMulti-Mel-SNR +0,27563 dB [0,10367 đến 0,46788]. Ở α = 0,20, ΔMel +0,02160 [0,01630 đến 0,02661] và ΔMulti-Mel-SNR +0,05977 dB [−0,10705 đến 0,21718]. Các hiệu tại α cố định và CI cho mốc đầu đều dùng cùng các lượt bootstrap trên 28 nguồn. [Mốc cho cả năm w](../../../outputs/lanes/c2/v34_focus_source_curves/alpha_intervals.csv) · [Hai hiệu ở từng nút](../../../outputs/lanes/c2/v34_focus_source_curves/fixed_alpha_contrasts.csv)

Ở PQ của E3 w = 0,25, S/X kẹp đích và IAD-S đạt đích trong cùng 6.466 lượt. Cận số lượt có giao với cả blend và IAD-S trên FOCUS đầy đủ là 6.466–7.586/10.000. Nội điểm còn có thể bổ sung tối đa 1.120 lượt. Trên 12 nguồn/55 cặp FOCUS đã đủ PQ 11 nút, E3 có PQ 7,57706 và blend giao tại α ≈ 0,12749. Miền IAD-S là [7,58945 đến 7,63824]. Có 3.957 lượt giao cả hai, 5.291 chỉ blend, 455 chỉ IAD-S và 297 thiếu cả hai. Trên 3.957 lượt ghép cả hai, khoảng phân vị cho hiệu fidelity nhỏ hơn là [0,00810 đến 0,04140] Mel và [−0,01064 đến 0,62778] dB. Hiệu điểm chung của cohort này chưa xác định. [Cận mới trên 28 nguồn](../../../outputs/lanes/c2/v34_focus_source_curves/pq_support_bounds.csv) · [Bảng trên 12 nguồn hiện đủ lưới](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/def722cff7ad43bc2cec9ce668db7978340880b9/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-joint11-r1/e3_joint_controls.csv)

C2 giữ w = 0,25 là mức đọc đầu tiên dựa trên fidelity so với DFT0 và độ nhạy KL của C1-115. Việc chọn cấu hình còn phụ thuộc hiệu tại cùng PQ với blend trên toàn panel, thước đo riêng theo lỗi và endpoint vocal ba separator. IAD-S và shuffle giúp diễn giải vai trò của tín hiệu X.

## 2026-11-21T04:15:36Z — Tăng w từ 0,25 lên 1 trên cùng năm nguồn đã có cả điểm stem và PQ

Trên 5/17 bản phối vocal đã đủ cả bảy biến thể cho S, DFT0 và năm mức E3 ở cả ba separator (35 cặp), tăng w từ 0,25 lên 1 làm PQ của bản phối giảm 0,28057 [CI95 −0,39841 đến −0,18098]. Trong ba separator, Mel-Band RoFormer KJ có CI95 của phần phục hồi tăng thêm hoàn toàn dương. HTDemucs và SCNet-small có hiệu điểm dương và CI95 đi qua 0. C2 dùng khoảng cách stem mà C3 đã đo, cùng clean và cùng recipe trong từng cặp. Mỗi lượt dùng chung các nguồn cho cả ba separator và PQ. [Bảng đủ năm w, hai đối chiếu, tử, mẫu và nguồn](../../../outputs/lanes/c2/v34_vocal_operating_points.csv) · [Định nghĩa endpoint](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/def722cff7ad43bc2cec9ce668db7978340880b9/docs/lanes/c3/VOCAL_ENDPOINT_v34.md)

| Separator | Nguồn / cặp | R(E3 ở 0,25) [CI95], % theo C3 | R(E3 ở 1) − R(E3 ở 0,25) [CI95], điểm % | R(E3 ở 0,25) − R(DFT0) [CI95], điểm % |
|---|---:|---:|---:|---:|
| HTDemucs | 5 / 35 | 14,66 [9,26 đến 18,72] | +11,43 [−0,50 đến 24,57] | +34,42 [20,96 đến 63,57] |
| SCNet-small | 5 / 35 | 14,98 [10,11 đến 23,33] | +11,12 [−0,88 đến 20,40] | +26,79 [22,96 đến 31,07] |
| Mel-Band RoFormer KJ | 5 / 35 | 18,12 [13,46 đến 25,99] | +27,00 [10,21 đến 56,22] | +30,42 [17,94 đến 49,21] |

Với cùng một separator, hiệu hai tỷ lệ bằng mean[d(đối chứng) − d(E3)] / mean[d(S) − F] trên cùng các nguồn. Mẫu số của HTDemucs, SCNet-small và KJ lần lượt là 0,40523, 0,47539 và 0,41396, dương trong cả 10.000 lượt. Ở w = 0,25, E3 gần stem của C hơn DFT0 ở từng nguồn trong cả năm nguồn với cả ba separator. Mức giảm khoảng cách so DFT0 là 0,13946 [0,09329 đến 0,17685], 0,12735 [0,07664 đến 0,17091] và 0,12591 [0,07653 đến 0,15764]. PQ trên đúng năm nguồn lần lượt là 7,21840 cho E3 w = 0,25 và 7,41955 cho DFT0, hiệu −0,20115 [−0,62114 đến +0,07233]. Số PQ này dùng cohort năm nguồn có đủ stem. R của DFT0 trên cùng năm nguồn lần lượt là −19,76%, −11,81% và −12,29% ở ba separator.

C3-v34-064 cũng đo d(E3 đúng X) − d(IAD-S) ở w = 1 trên bốn nguồn/28 cặp có đủ đối chứng. Ba hiệu theo thứ tự separator là −0,08899 [−0,17728 đến −0,02475], −0,11717 [−0,21711 đến −0,02873] và −0,15779 [−0,23576 đến −0,08938]. Các hiệu so shuffle cũng âm ở cả ba. Năm nguồn và bốn nguồn này được xác định bởi tiến độ chấm. R là proxy phục hồi dọc toàn hệ thống theo từng separator. C2 tiếp tục ưu tiên đọc w = 0,25 và giữ ablation bỏ vocal để đo tác dụng riêng của stem nếu chạy vòng hai. [Điểm vocal của C3](https://www.kaggle.com/code/cementtttt/sc203-c3-v34-vocal-practical32-r1/output) · [Khoảng cách DFT0](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-vocal-dft0-deepafx-r1/output)

C3-v34-063 ước lượng phần bốn fidelity, có giao và PQ NI của G1 trên 12 nguồn FOCUS/55 cặp, lưới 11 nút. Với hiệu giả định +0,03 Mel, +0,5 dB và ΔPQ thật bằng 0, mô hình cho tỷ lệ qua phần này 31,28% ở n=128 và 53,07% ở n=256. Đây là kịch bản E0 có giả định. Mô phỏng đủ luật còn cần lưới 16 nút và các điều kiện chất lượng. [Bảng kịch bản](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/def722cff7ad43bc2cec9ce668db7978340880b9/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-e0-scalar32-r1/matched_power.csv)

## 2026-11-21T04:46:10Z — So stem ở cùng PQ và đối chiếu EQ theo biến thể lỗi đơn

Ở w = 0,25, E3 đúng X cho stem gần C hơn shuffle tại cùng PQ trung bình trên bốn nguồn đã hoàn tất. Mỗi nguồn có đủ bảy biến thể ở năm mức của mỗi hệ và cả ba separator. C3-v34-064 cung cấp 2.886/9.996 khoảng cách từ kernel v1. C3 đã lưu chính checkpoint khoảng cách này ở `a35330ec70`. PQ lấy từ bảng nguồn ở `def722cff7`. Trên bốn nguồn, E3 đạt PQ 7,14652, shuffle đạt đích tại w ≈ 0,13036 và miền IAD-S là [7,21664 đến 7,33876]. Trên hai nguồn có thêm đủ blend 11 nút, E3 đạt PQ 6,48617, blend đạt đích tại α ≈ 0,13794 và miền IAD-S là [6,61516 đến 6,88113]. Hai phép so dùng đúng PQ của các biến thể đã góp phần vào khoảng cách stem. [Bảng hai đối chứng đầu vào](../../../outputs/lanes/c2/v34_vocal_matched_controls/conditioning.csv) · [Bảng blend và IAD-S](../../../outputs/lanes/c2/v34_vocal_matched_controls/blend_iads.csv)

| Đối chứng có giao với đường trung bình | Nguồn / cặp | Lượt có giao / 10.000 | ΔR HTDemucs [CI95], điểm % | ΔR SCNet-small [CI95], điểm % | ΔR Mel-Band RoFormer [CI95], điểm % |
|---|---:|---:|---:|---:|---:|
| Shuffle | 4 / 28 | 9.190 | +13,48 [10,49 đến 21,05] | +16,71 [12,53 đến 30,76] | +14,53 [11,00 đến 25,61] |
| Blend 11 nút | 2 / 14 | 7.429 | +8,10 [8,10 đến 8,91] | +7,41 [7,41 đến 8,34] | +9,22 [9,16 đến 9,22] |

Các CI95 dùng các lượt có giao của từng đối chứng, giữ nguyên nguồn cho shuffle (seed 20333). Mẫu số mean[d(S) − F] dương trong cả 10.000 lượt theo nguồn cho cả ba separator trên mỗi cohort. Trên bốn nguồn, có 1.216 lượt giao cả hai, 580 chỉ IAD-S, 7.974 chỉ shuffle và 230 thiếu cả hai. Nếu liệt kê hết 256 mẫu có thứ tự, 33 mẫu ghép được cả hai. Chúng thuộc 6/35 tổ hợp nguồn khi bỏ thứ tự. Cả 33 mẫu cho khoảng cách ở E3 nhỏ hơn cả hai đối chứng theo từng separator. Khi lần lượt tăng w E3 lên 0,50, 0,75 và 1, số mẫu ghép chung còn 9, 5 và 1 trên 256. Hiệu chung tại trung bình ở w = 0,25 chưa xác định. [Mọi giao điểm, hiệu tuyệt đối và mẫu số](../../../outputs/lanes/c2/v34_vocal_matched_controls/conditioning.csv)

Trên hai nguồn, ở w = 0,25 có ba mẫu có thứ tự chỉ khớp blend và một mẫu chỉ khớp IAD-S. Cả bốn mức w dương đã đo đều có 0/4 mẫu khớp chung. Khoảng hẹp ở hàng blend phản ánh phân phối rời rạc trên hai nguồn đã có điểm. C2 dùng các số này để giới hạn câu chữ về phục hồi stem nhờ X. Kết luận cho toàn bộ 17 nguồn cần hai đường đối chứng và các stem đo trên cùng panel. [Phép ghép trên hai nguồn](../../../outputs/lanes/c2/v34_vocal_matched_controls/blend_iads.csv)

C3-v34-066 mở thêm phép đối chiếu trực tiếp với DeepAFx-ST ở cùng biến thể. Cả ba nguồn hiện ghép được đều thuộc dark đơn (3/6 nguồn, ba cặp). Với xband đơn, có 0/3 nguồn đủ mọi hệ và separator. Ở w = 0,25, d(EQ) − d(E3) trên dark là −0,18370 [−0,59942 đến +0,27675] ở HTDemucs, −0,13177 [−0,26479 đến +0,07726] ở SCNet-small và −0,08235 [−0,26911 đến +0,26093] ở Mel-Band RoFormer. Với từng bộ tách, một trong ba nguồn có stem gần C hơn khi dùng E3. Đây là đối chiếu tại w cố định trên ba biến thể. [Bảng từng loại lỗi và năm mức w](../../../outputs/lanes/c2/v34_focus_deepafx/vocal_distance.csv)

C2 tiếp tục đọc w = 0,25 trước trên DEV_FIT32. C1-118 ước tính riêng điều kiện PQ không thua kém DFT0 trên 28 nguồn FOCUS. Với ΔPQ thật bằng 0 và SD ghép 0,29220, power là 37,3% tại n = 128 và 68,5% tại n = 256. Cỡ mẫu cho 80% là 328 nguồn, với khoảng theo độ bất định của SD là 206–604. C3-v34-065 xét thêm ba giả định về phương sai theo nhóm nhãn có đại diện cho 231 nguồn đích. Tại n = 231, power riêng PQ là 63,9%, 37,0% và 15,8%. Cả hai phép tính phục vụ lập kế hoạch. Quyết định vòng hai còn cần đường blend trên đủ nguồn của từng lưới, endpoint vocal và các điều kiện chất lượng. G1 ở DRAFT_E0_REQUIRED, số lần mở bằng 0. [Kịch bản riêng cho PQ theo nhóm nhãn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/a35330ec7020da46a122c8d61f1d55cda69b05d6/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-pq-profile-power-r1/dft0_pq_power.csv)

## 2026-11-21T05:03Z — Ghép đồng thời IAD-S và shuffle trên bản phối đủ 32 nguồn

Ở w = 0,25, E3 đúng X có cả hai chỉ số fidelity cao hơn IAD-S và shuffle ở cùng PQ trung bình của bản phối. Trên DEV_FIT32, E3 đạt PQ 7,61925, IAD-S giao ở w ≈ 0,66807 và shuffle ở w ≈ 0,02716. Mỗi lượt bootstrap giữ cùng nguồn đích cho cả ba hệ và giữ nguyên hoán vị nguồn cho của shuffle (seed 20333). Mỗi chỉ số lấy mức lợi nhỏ hơn của E3 qua mọi giao điểm của cả hai đối chứng. Ở trung bình của ba panel dưới đây, IAD-S là đối chứng cho fidelity cao hơn với cả hai chỉ số. [Bảng cả năm mức w](../../../outputs/lanes/c2/v34_conditioning_joint_pq.csv)

| Panel ở w E3 = 0,25 | Nguồn / cặp | Lượt khớp cả hai | Mức lợi nhỏ hơn về Mel-SSIM [CI95] | Mức lợi nhỏ hơn về Multi-Mel-SNR [CI95], dB |
|---|---:|---:|---:|---:|
| DEV_FIT32 | 32 / 224 | 8.171/10.000 | +0,03883 [0,03228 đến 0,04746] | +0,53714 [0,41245 đến 0,66641] |
| Nguồn có giọng, đo trên bản phối | 17 / 119 | 4.667/10.000 | +0,04066 [0,03276 đến 0,04676] | +0,59327 [0,41102 đến 0,73040] |
| Hợp FOCUS, đúng mask | 28 / 140 | Chỉ có đường trung bình của shuffle | +0,03294 [chưa có CI] | +0,56102 [chưa có CI] |

Hai CI95 của mỗi panel dùng đúng các lượt ghép được cả hai. Trên 32 nguồn, ngoài 8.171 lượt khớp cả hai còn 530 chỉ IAD-S, 861 chỉ shuffle và 438 thiếu cả hai. Trên 17 nguồn, bốn số lần lượt là 4.667, 558, 4.492 và 283. E3 hơn cả hai đối chứng trên cả hai fidelity trong toàn bộ lượt khớp chung của từng panel. Trên FOCUS, PQ đích 7,57027 giao với IAD-S ở w ≈ 0,64210 và với shuffle ở w ≈ 0,01139. C3 hiện có đường shuffle trung bình trên mask đó. [Điểm và miền PQ của từng đối chứng](../../../outputs/lanes/c2/v34_conditioning_joint_pq.csv)

Số lượt có giao cùng PQ với **cả blend, IAD-S và shuffle** trên 32 nguồn nằm trong [8.170 đến 8.171]/10.000 tại w = 0,25. Cận dưới đếm các lượt đã giao hai đối chứng đầu vào và còn được S và X kẹp PQ đích. Cận trên là số lượt giao hai đối chứng đầu vào. Trên 17 nguồn vocal, cận tương ứng là [4.454 đến 4.667]/10.000. Hai lưới blend 11 và 16 nút đều dùng S và X làm đầu mút nên có cùng các cận này. Đường trung bình có giao cả ba hệ trên cả ba panel. Dấu và độ lớn hiệu fidelity của E3 so với blend trên panel đủ nguồn còn phụ thuộc vào fidelity tại mọi giao điểm của blend. [Các cận trên từng panel và w](../../../outputs/lanes/c2/v34_conditioning_joint_pq.csv)

Trên 32 nguồn, khi tăng w E3 từ 0,25 lên 0,50, 0,75 và 1, số lượt khớp đồng thời IAD-S và shuffle giảm từ 8.171 xuống 4.936, 2.140 và 621. Ở w E3 = 0, đường IAD-S có hai nghiệm trung bình, w = 0 và w ≈ 0,54094. Nghiệm sau cho fidelity cao hơn trên cả hai metric. Waveform của ba hệ trùng ở cùng w = 0. C2 giữ w = 0,25 là mức đối chiếu đầu tiên khi nhận đủ blend. G1 vẫn ở DRAFT_E0_REQUIRED, số lần mở bằng 0.

## 2026-11-21T05:16Z — ViSQOL của E3 tăng từ w = 0,25 lên 0,50 rồi giảm ở bước từ 0,75 lên 1

Trên 32 nguồn DEV_FIT, tăng E3 từ w = 0,25 lên 0,50 cho ViSQOL +0,04946 điểm MOS-LQO và Audiobox PQ −0,04886. Có 21/32 nguồn vừa tăng ViSQOL vừa giảm PQ. Ở bước cuối từ 0,75 lên 1, cả ViSQOL và PQ đều giảm trên cùng 22/32 nguồn. C2 ghép 1.120 điểm ViSQOL C3 đã chấm với ba metric bản phối đã có trên cùng nguồn và cùng biến thể. CI95 pointwise lấy lại nguồn 10.000 lượt với seed 20261120. Các hiệu trong bảng đều lấy điểm ở w sau trừ điểm ở w trước. [Bảng thay đổi của bốn chỉ số](../../../outputs/lanes/c2/v34_visqol_operating_points.csv)

| Panel | Nguồn / cặp | Thay đổi w | ΔViSQOL [CI95] | ΔAudiobox PQ [CI95] |
|---|---:|---|---:|---:|
| DEV_FIT32 | 32 / 224 | 0,25 → 0,50 | +0,04946 [0,03369 đến 0,06546] | −0,04886 [−0,08265 đến −0,01275] |
| FOCUS | 28 / 140 | 0,25 → 0,50 | +0,04436 [0,02421 đến 0,06384] | −0,03617 [−0,07536 đến 0,00480] |
| Bản phối có giọng | 17 / 119 | 0,25 → 0,50 | +0,05141 [0,03377 đến 0,06841] | −0,06915 [−0,12503 đến −0,00384] |
| DEV_FIT32 | 32 / 224 | 0,75 → 1 | −0,02253 [−0,03405 đến −0,01141] | −0,05479 [−0,07334 đến −0,03658] |
| FOCUS | 28 / 140 | 0,75 → 1 | −0,02522 [−0,03946 đến −0,01214] | −0,05649 [−0,07601 đến −0,03771] |
| Bản phối có giọng | 17 / 119 | 0,75 → 1 | −0,02893 [−0,04429 đến −0,01451] | −0,07501 [−0,10126 đến −0,04779] |

Trong FOCUS, tăng w từ 0,50 lên 0,75 cho ΔViSQOL −0,00084 [−0,01668 đến 0,01635]. Ở bước 0,75 lên 1, cả ViSQOL lẫn PQ giảm trên 19/28 nguồn. Mel-SSIM vẫn tăng +0,01524 [0,01140 đến 0,01933] và Multi-Mel-SNR thay đổi −0,04297 dB [−0,12532 đến 0,03421]. Trên toàn bộ 32 nguồn, Multi-Mel-SNR ở bước cuối giảm 0,10959 dB [−0,17727 đến −0,04283 cho hiệu]. Các kết quả này củng cố việc xem xét w = 0,25 và 0,50 khi đủ blend. C2 giữ w = 0,25 là mức đọc đầu tiên. Đánh giá điều kiện ViSQOL của G1 dùng S làm tham chiếu theo C1. [Kết quả ghép theo nguồn](../../../outputs/lanes/c2/v34_visqol_operating_points.csv) · [Biên của G1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/c7181ca5cbfcb974ff12a697dd059508a90bcd80/docs/v33/G1_RULE.md)

C3-v34-070 đã hoàn tất 210/210 khoảng cách vocal cho đối chiếu E2 giữ E(C) cố định, trên hai nguồn/14 biến thể. Ở w = 1, phần sai khác của Cv sạch vượt sàn được thu hồi là 26,99% [24,54% đến 34,43%] với HTDemucs, 27,07% [22,72% đến 43,96%] với SCNet-small và 35,54% [31,09% đến 48,53%] với Mel-Band RoFormer. Cả tử lẫn mẫu dùng Cv sạch. Hai nguồn thuộc DEV_FIT mà SonicMaster đã thấy. C2 dùng phép đo này cho câu hỏi về tầng giải mã ở cấu hình oracle. Quyết định điểm vận hành E3 dùng latent dự đoán và các panel thực dụng. [Bảng C3 cho bốn w](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e6f40417fae6f0a3430377d42ceccb6e8ea9aae0/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-oracle2-resume-r1/oracle_vocal_summary.csv)

## 2026-11-21T05:22:22Z — C3-v34-071 đã cho phép tính CI ghép với shuffle trên toàn FOCUS

Trên 28 nguồn/140 biến thể FOCUS ở w = 0,25, E3 hơn cả IAD-S và shuffle tại cùng PQ trên 6.462/10.000 lượt. Hiệu điểm nhỏ hơn so với hai đối chứng là +0,03294 Mel-SSIM [CI95 có điều kiện 0,02672 đến 0,04167] và +0,56102 dB Multi-Mel-SNR [0,37912 đến 0,74322]. Ngoài 6.462 lượt này có 1.124 chỉ giao IAD-S, 1.154 chỉ giao shuffle và 1.260 thiếu cả hai. Trong cả 6.462 lượt có giao chung, E3 hơn cả hai đối chứng ở cả hai fidelity. PQ đích trung bình là 7,57027, IAD-S khớp tại w ≈ 0,64210 và shuffle tại w ≈ 0,01139. [Phép ghép chung trên FOCUS](../../../outputs/lanes/c2/v34_focus_conditioning_joint_pq.csv)

Cả 6.462 lượt ghép được hai đối chứng đầu vào đều có PQ của S và X kẹp PQ đích. Vì vậy số lượt ghép được **cả blend, IAD-S và shuffle** trên FOCUS là đúng 6.462/10.000 cho mỗi lưới 11 và 16 nút. Các nội điểm blend có thể đổi giá trị fidelity tốt nhất của blend tại cùng PQ. Khi chỉ ghép với shuffle, có 7.616 lượt đạt đích. E3 trừ shuffle là +0,04541 Mel [0,03781 đến 0,05811] và +0,58216 dB [0,39024 đến 0,81563] trên các lượt đó. [Phép ghép chung trên FOCUS](../../../outputs/lanes/c2/v34_focus_conditioning_joint_pq.csv) · [Phép ghép riêng với shuffle](../../../outputs/lanes/c2/v34_focus_shuffle_matched_pq.csv)

C1-120 làm rõ độ phủ của phép so DFT0 trên vocal. Ở w = 0,25, ΔPQ E3 trừ DFT0 trên 5 nguồn/35 cặp đủ stem là −0,20115 [−0,62114 đến 0,07233], còn trên đủ 17 nguồn/119 cặp có giọng là +0,02827 [−0,14975 đến 0,18140]. Tại FOCUS, SD của hiệu PQ là 0,35765 cho 17 nguồn có giọng và 0,10283 cho 11 nguồn còn lại. Chênh lệch này giới hạn việc suy rộng điểm vận hành từ nhóm đã chấm xong stem. Các điểm ViSQOL, vocal oracle và shuffle FOCUS của C3 đã có ở e6f40417fa. [Điểm ViSQOL gốc](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e6f40417fae6f0a3430377d42ceccb6e8ea9aae0/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-visqol-clap32-r1/scores.jsonl) · [Bảng nguồn FOCUS](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e6f40417fae6f0a3430377d42ceccb6e8ea9aae0/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-focus-shuffle-sources-r1/focus_source_arm_metric.csv)

C3-v34-073 đã giao ViSQOL E3 trừ S ở w = 0,25 trên 32 nguồn/224 cặp (+0,08196 [CI95 0,05956 đến 0,10616]) và FOCUS 28 nguồn/140 cặp (+0,08899 [0,06384 đến 0,11397]). Với cả bảy hiệu không thua kém thực bằng 0 và lấy mẫu đều từ FIT, ước tính xác suất vượt bảy điều kiện ở n = 256 là 72,52% [CI95 Monte Carlo 71,64% đến 73,39%]. Nếu giữ ΔPQ E3 trừ DFT0 bằng 0 và đặt sáu hiệu so với S tại trung bình FIT, xác suất còn 5,60% [5,17% đến 6,07%]. Đặt riêng KL của w = 0,50 tại hiệu FIT và sáu hiệu kia bằng 0 cho 0/10.000 lượt vượt cả bảy điều kiện ở n = 128 và 256. Đây là độ nhạy theo giả định trên DEV_FIT. C2 giữ H-C1 là ưu tiên có điều kiện cho vòng hai và giữ nguyên cặp ablation cùng stem, cùng loss. Các số power toàn luật còn cần giao blend, bốn phép so fidelity và FAD. [Bảng của C3](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-e3-visqol-guard-power-r3/output)

## 2026-11-21T05:43Z — Phần lớn lợi thế của E3 so với IAD-S trên FOCUS đến từ các biến thể ngoài xband đơn

Ở PQ của E3 w = 0,25, IAD-S đạt cùng điểm trung bình trên FOCUS tại w ≈ 0,64210. Trong lợi thế +0,03294 Mel-SSIM của E3, chín biến thể xband đơn đóng góp +0,00528 và các biến thể còn lại đóng góp +0,02766. Với Multi-Mel-SNR, hai phần là +0,04279 và +0,51823 dB. C2 tính đóng góp theo chính trọng số nguồn và biến thể đã dùng cho P1. Chín biến thể xband đơn thuộc 8 nguồn. Có 131 biến thể còn lại trên 27 nguồn. Cả 28 nguồn đều tham gia tính hai phần, một nguồn không có biến thể thuộc nhóm đang xét sẽ đóng góp 0. [Bảng theo panel, w và cách ghép](../../../outputs/lanes/c2/v34_xband_panel_contribution.csv)

| Panel và chỉ số tại w E3 = 0,25 | Nguồn / biến thể | Lượt có giao | Phần xband đơn [CI95] | Phần còn lại [CI95] | Phần còn lại trừ phần xband [CI95] |
|---|---:|---:|---:|---:|---:|
| FOCUS, Mel-SSIM | 28 / 140 | 7.586/10.000 | +0,00528 [0,00161 đến 0,01041] | +0,02766 [0,01992 đến 0,03704] | +0,02238 [0,01135 đến 0,03393] |
| FOCUS, Multi-Mel-SNR (dB) | 28 / 140 | 7.586/10.000 | +0,04279 [−0,00070 đến 0,09352] | +0,51823 [0,34732 đến 0,71727] | +0,47543 [0,28026 đến 0,69022] |
| DEV_FIT32, Mel-SSIM | 32 / 224 | 8.701/10.000 | +0,00170 [0,00065 đến 0,00309] | +0,03714 [0,03038 đến 0,04555] | +0,03544 [0,02829 đến 0,04384] |
| DEV_FIT32, Multi-Mel-SNR (dB) | 32 / 224 | 8.701/10.000 | +0,01854 [0,00037 đến 0,04262] | +0,51860 [0,39567 đến 0,65432] | +0,50006 [0,37064 đến 0,63975] |

Các CI95 có điều kiện trên các lượt đạt PQ của E3 ở từng panel. Hai thành phần dùng cùng một giao điểm tối ưu cho toàn panel trong từng metric và từng lượt. Tổng trọng số của chín biến thể xband là 12,84% trên FOCUS và 4,02% trên DEV_FIT32 vì số biến thể đủ điều kiện trong từng nguồn thay đổi theo mask. Trên 17 nguồn có giọng/119 biến thể, ba biến thể xband đơn chiếm 2,52% trọng số. Phần còn lại đóng góp +0,03908 Mel và +0,57610 dB trên 5.225 lượt có giao. [Cách giữ trọng số và chọn nghiệm](learn/xband_panel_contribution.md)

Ở cùng w = 0,25 trên tám nguồn/chín cặp xband đơn, sai số cosin E3 trừ IAD-S là +0,00343 [0,00050 đến 0,00860]. So với S, hiệu là +0,00432 [0,00047 đến 0,01153]. C3-v34-073 cho thấy sai số này ảnh hưởng đến xác suất đạt các điều kiện NI theo kịch bản FIT. Nếu đường blend đủ nguồn dẫn đến vòng H-C1, C2 sẽ đọc đồng thời sai số cosin trên xband đơn và hai thành phần fidelity ở cùng PQ trong cặp có nhãn/bỏ nhãn đã chuẩn bị. Chín biến thể này cũng có lợi thế Mel dương ở E3 hiện tại. Tác dụng riêng của cổng cần kết quả huấn luyện ablation. [Sai số theo loại của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/def722cff7ad43bc2cec9ce668db7978340880b9/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_type_errors.csv)

## Vòng thiết kế thứ hai — quyết định trước khi huấn luyện trên 147 nguồn TRAIN

C2 chọn H-C1 làm phép thử chính của vòng hai. C2 đã đọc P1 của C1, lưới 11 mức đủ 32 nguồn/224 biến thể và hợp FOCUS đủ 28 nguồn/140 biến thể do C3-v34-074 giao. Tại w = 0,25 trên toàn DEV_FIT32, E3 trừ blend đạt +0,03885 Mel [CI95 có điều kiện 0,02957 đến 0,05005] và +0,27523 dB [0,10271 đến 0,57465] trên 9.123 lượt có giao. Trên FOCUS, α = 0,10532, hai hiệu là +0,03423 [−0,00551 đến 0,04456] và +0,26414 dB [−0,03210 đến 0,60376] trên 8.241 lượt. Cả bốn mức w dương đều có CI95 của SNR chứa 0 trên FOCUS. Các cận dưới dương trên 6.708 lượt còn ghép được IAD-S là kết quả có thêm điều kiện. C1-123 giữ G1 ở bản nháp. [Lưới 11 mức do C3 chấm](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-e3-blend11-full32-r1/output)

Trên 17 nguồn có giọng/119 biến thể, cùng w = 0,25, PQ đích 7,23186 khớp blend tại α = 0,11167. E3 trừ blend đạt +0,03700 Mel [0,01574 đến 0,04717] và +0,23730 dB [−0,02699 đến 0,59249] trên 9.162/10.000 lượt có giao. Khi ghép cả IAD-S, còn 4.722 lượt có cả hai, 4.440 chỉ blend, 503 chỉ IAD-S và 335 thiếu cả hai. Đây là fidelity của bản phối. [Đường blend trên 17 nguồn](../../../outputs/lanes/c2/v34_vocal_mix_controls/blend11_full_panel.csv) · [Hai đối chứng](../../../outputs/lanes/c2/v34_vocal_mix_controls/blend11_iads_full_panel.csv)

H-C1 kiểm liệu có thể giảm sai số xband trong khi giữ được lợi thế fidelity trên các biến thể khác. C3-v34-073 cho thấy KL cũng làm việc tăng w đồng loạt trở nên bất lợi. C3-v34-075 đo được trên FOCUS ở w = 0,25 hiệu E3 trừ IAD-S là +0,05897 ViSQOL [0,03490 đến 0,08418] và −0,00732 FAD-CLAP [−0,01759 đến 0,00245]. C2 giữ loss tái tạo của E3 để tách được tác dụng của nhãn và của đặc trưng vocal. [Đóng góp theo biến thể](../../../outputs/lanes/c2/v34_xband_panel_contribution.csv) · [FAD theo nguồn của C3](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-iads-e3-fad32-r1/output)

Ba cấu hình của cùng vòng là `prompt-vocal` (nhãn lỗi và stem X từ HTDemucs), `no-prompt` (vector nhãn bằng 0, cùng stem), và `no-vocal` (cùng nhãn, nhánh vocal nhận tín hiệu 0). Mỗi cấu hình dùng 459.812 tham số học, latent dự đoán, cùng 147 nguồn TRAIN, seed 20333, cùng crop, 2.000 bước và checkpoint mỗi 50 bước. Khi checkpoint đạt 2.000 bước, C2 render cùng 32 nguồn ở năm w và gửi C3 chấm. C1-123 cung cấp mốc SD của PQ ghép với DFT0 là 0,25821 ở n = 256 trong kịch bản δ thật bằng 0. Đó là tham chiếu để đọc ứng viên. Quyết định FREEZE còn cần kết quả ablation, lưới 16 và luật G1 đã khóa.

## 2026-11-21T07:05:27Z — Các lượt chỉ có giao bên trong lưới giải thích phần lớn đuôi âm trên FOCUS

Trên lưới blend 11 mức đủ 28 nguồn/140 cặp FOCUS, ở w E3 = 0,25 có 8.241 lượt giao blend. Trong số đó, 224 lượt có ΔMel-SSIM ≤ 0 và 279 lượt có ΔMulti-Mel-SNR ≤ 0. Hàng dưới giữ cùng hiệu E3 trừ blend trong cả bốn nhóm. Mỗi endpoint dùng blend mạnh nhất trong mọi nghiệm α của chính lượt đó. [Phân bố trong từng nhóm của cùng 10.000 lượt](../../../outputs/lanes/c2/v34_blend11_support_partition.csv)

| Loại giao blend | Cùng có giao IAD-S | Lượt trên 28 nguồn FOCUS | ΔMel ≤ 0 | ΔMulti-Mel-SNR ≤ 0 | Cả hai hiệu dương |
|---|---|---:|---:|---:|---:|
| Hai đầu S/X kẹp đích | Có | 6.466 | 19 | 104 | 6.358 |
| Hai đầu S/X kẹp đích | Thiếu | 1.153 | 0 | 4 | 1.149 |
| Chỉ có giao ở bên trong | Có | 242 | 21 | 25 | 210 |
| Chỉ có giao ở bên trong | Thiếu | 380 | 184 | 146 | 166 |

622 lượt chỉ có giao ở nội điểm đóng góp 205/224 hiệu Mel và 171/279 hiệu SNR không dương. Điều kiện thêm giao IAD-S loại khỏi phép so 1.533 lượt, trong đó có 380 lượt ở hàng cuối. Trên toàn bộ 8.241 lượt ghép blend, khoảng phân vị là [−0,00551 đến 0,04456] Mel và [−0,03210 đến 0,60376] dB. Giữ cả điều kiện blend, IAD-S và shuffle cho 6.462 lượt, trong đó 6.354 có E3 cao hơn cả ba trên cả hai fidelity. Mức lợi nhỏ nhất trung bình là +0,03294 Mel [0,02157 đến 0,04076] và +0,26414 dB [0,02026 đến 0,60741]. Hai khoảng sau chỉ dùng 6.462 lượt. Các nhóm ở bảng dùng lại các nguồn quan sát được và donor cố định. Số đếm mô tả phân bố bootstrap trên DEV_FIT. [Phân bố trong từng nhóm của cùng 10.000 lượt](../../../outputs/lanes/c2/v34_blend11_support_partition.csv)

Trên đủ 32 nguồn/224 cặp, cả ba đối chứng có 8.170 lượt cùng khớp tại w=0,25, trong đó 8.167 lượt dương trên cả hai fidelity. Hai hiệu điểm là +0,03883 Mel [0,02979 đến 0,04638] và +0,27523 dB [0,10705 đến 0,56747]. Trên 17 nguồn/119 biến thể vocal của bản phối, có 4.618 lượt khớp cả ba, 4.425 lượt dương ở cả hai và hiệu điểm là +0,03700 Mel [0,01965 đến 0,03706] và +0,23730 dB [−0,03063 đến 0,60097]. Lưới 16 dùng các α riêng của C4. [Phân bố trong từng nhóm của cùng 10.000 lượt](../../../outputs/lanes/c2/v34_blend11_support_partition.csv)

## 2026-11-21T07:16:13Z — Lưới blend 16 mức và lần chạy đầu của ba cấu hình

C3-v34-081/083 giao và kiểm K4 của lưới C4 khóa trước. Ở w = 0,25 trên 32 nguồn/224 biến thể, E3 trừ blend tại α = 0,09079 là +0,03849 Mel [0,02957 đến 0,04832] và +0,24981 dB [0,09602 đến 0,45670], trên 9.307/10.000 lượt. Trên FOCUS 28/140 tại α = 0,10564 là +0,03422 Mel [−0,00446 đến 0,04403] và +0,26265 dB [−0,03767 đến 0,53758], trên 8.422 lượt. Giữ cả hai đối chứng blend và IAD-S còn 6.849 lượt FOCUS. CI95 SNR khi so riêng với blend chứa 0 ở cả bốn w dương. Đây là các khoảng có điều kiện theo đúng mẫu số của từng phép so. Kết quả củng cố lựa chọn H-C1, giữ w = 0,25 là mức đọc đầu tiên của từng ứng viên. [Lưới 16, điểm C3](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-e3-blend16-full32-r1/output)

Trong 8.422 lượt FOCUS có giao blend, 803 lượt chỉ có giao ở nội điểm. 803 lượt này chứa 210/230 hiệu Mel và 173/308 hiệu SNR không dương. Trong 420 lượt chỉ giao ở nội điểm và thiếu IAD-S có 187 hiệu Mel và 148 hiệu SNR không dương. Khi thêm cả IAD-S và shuffle, chính 6.462 lượt khớp được cả ba đối chứng. Mức lợi nhỏ nhất trung bình của E3 là +0,03294 Mel [0,02151 đến 0,04069] và +0,26265 dB [0,01456 đến 0,55145]. Có 6.334/6.462 lượt dương ở cả hai fidelity. Những số này bổ sung phép so chính với toàn bộ 8.422 lượt có giao blend. [Các nhóm lượt trên lưới 16](../../../outputs/lanes/c2/v34_blend16_support_partition.csv)

Trên 17 nguồn vocal/119 biến thể của bản phối, E3 w = 0,25 đạt PQ 7,23186, khớp blend tại α ≈ 0,11227. ΔMel +0,03696 [0,01562 đến 0,04672], ΔSNR +0,23319 dB [−0,03597 đến 0,52512] trên 9.282 lượt. Khi cần cả IAD-S có 4.825 lượt, thêm cả shuffle còn 4.635. Điều kiện cả ba cho 4.417 lượt có hai hiệu dương. [So riêng blend](../../../outputs/lanes/c2/v34_vocal_mix_controls/blend16_full_panel.csv) · [Ghép thêm IAD-S](../../../outputs/lanes/c2/v34_vocal_mix_controls/blend16_iads_full_panel.csv)

Hai ref prompt-vocal r1 và r2 của sirvesta128 trả ERROR_GPU_ALLOCATION trong GPU_PREFLIGHT, device_count = 0 và 0 bước. Tại 07:15 UTC, hai đối chứng no-prompt trên doanemily và no-vocal trên hngnguynqucc ở trạng thái RUNNING. C1-124 và C3-v34-080 đã gỡ quyền wheels cho no-prompt. C2-131 xin dùng cùng tài khoản doanemily cho cấu hình đầy đủ. Giữ nguyên seed, nguồn, loss và các nhánh.

C1-126 cho phép dùng doanemily cho cả hai arm dùng HTDemucs. Hai ref r1/r2 của cấu hình đầy đủ đều dừng trước bước đầu vì không có CUDA. Kaggle đã nhận doanemily/sc203-c2-v34-r2-prompt-vocal-train-r3 v1 với cùng recipe, mã adapter và dữ liệu TRAIN. Lúc 07:27 UTC, r3 ở QUEUED, hai ablation ở RUNNING. Checkpoint vẫn nằm trên Kaggle.

C3-v34-086 đã hiệu chuẩn kiểm blend trên mô hình lấy đều 28 nguồn FOCUS, lưới 16, w = 0,25. Với ΔPQ E3 trừ DFT0 giữ tại điểm FIT +0,08773, 299/10.000 lượt hiệu chuẩn ở n = 128 mất giao. Sàn p một phía 0,029997 khiến hai phép blend không thể đồng thời qua Holm trong kịch bản đó. Ở n = 256 có 49 lượt thiếu giao, sàn p 0,0049995. Khi đặt ΔPQ thật bằng 0, cả hai bộ đều có giao trong toàn bộ lượt ở mọi n đã xét. Đây là kết quả theo giả định phục vụ C1 chọn quy tắc cổng. C2 giữ đủ các lượt thiếu giao khi đọc ablation. [Bảng C3 theo n và hiệu PQ](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-matched-null16-r1/output)

C1-128 đã chốt E0 của E3 trên FOCUS, lưới 16 và DFT0 w = 1. Trong kịch bản +0,03 Mel và +0,5 dB trước từng đối chứng, ΔPQ và các guard bằng 0, ở w = 0,25 có 1.281/10.000 lượt qua toàn luật tại n = 128 (12,81%, CI95 Monte Carlo 12,17% đến 13,48%) và 4.805/10.000 tại n = 256 (48,05%, 47,07% đến 49,03%). Cả bốn w dương đều dưới mốc 80% ở các cỡ mẫu 64–256 nguồn đã xét. C1 giữ DEV_GATE đóng cho E3 theo thiết kế này và giữ POWER_RESERVE cho CONFIRM. C2 tiếp tục vòng hai trên TRAIN/DEV_FIT và dùng E3 w = 0,25 làm mốc đối chiếu phát triển. C3 áp lại E0 khi ứng viên có đủ số liệu. [Mô phỏng toàn luật của C3](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-joint-power16-r1/output)

## 2026-11-21T07:53:20Z — Đúng X giữ lợi thế ViSQOL khi hai đối chứng đạt cùng PQ

C3-v34-089 giao đủ ViSQOL và FAD ở cùng w trên ba panel. Trên 28 nguồn/140 biến thể FOCUS, w = 0,25, shuffle trừ E3 đúng X cho ViSQOL −0,16988 [CI95 −0,20621 đến −0,13843] và FAD +0,06649 [0,03451 đến 0,11913]. Ở w = 1, hai hiệu lần lượt là −0,65613 [−0,74196 đến −0,58139] và +0,19127 [0,17777 đến 0,30197]. C3 tính lại FAD trên toàn bộ embedding của panel trong từng lượt nguồn. [Kết quả chất lượng ở cùng w](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-shuffle-quality32-r2/output)

Tại PQ của E3 w = 0,25, C2 tìm ViSQOL cao nhất riêng trong mọi nghiệm của từng đối chứng, trên cùng nguồn, biến thể và lượt lấy mẫu. Trên 32 nguồn/224 cặp, E3 trừ IAD-S là +0,03652 điểm MOS-LQO [0,01569 đến 0,06474] trong 8.701 lượt. So shuffle là +0,09012 [0,06706 đến 0,11794] trong 9.032 lượt. Mức lợi nhỏ hơn so cả hai là +0,03652 [0,01587 đến 0,06484] trong 8.171 lượt khớp chung, với hiệu dương ở 8.169 lượt. [ViSQOL tại PQ của E3 ở năm mức w](../../../outputs/lanes/c2/v34_visqol_matched_controls.csv)

Trên bản phối của 17 nguồn có giọng/119 biến thể ở w = 0,25, mức lợi nhỏ hơn của E3 là +0,04492 [0,01867 đến 0,06448] trong 4.667 lượt có giao chung, 4.666 lượt dương. Hoán vị nguồn cho giữ cố định ở seed 20333. [ViSQOL tại PQ của E3 ở năm mức w](../../../outputs/lanes/c2/v34_visqol_matched_controls.csv)

C3-v34-090 bổ sung 420 điểm ViSQOL theo nguồn sau khi áp mask FOCUS. Trên 28 nguồn/140 biến thể, PQ của E3 tại w = 0,25 là 7,57027. Trên đường trung bình, IAD-S đạt PQ này tại w = 0,64210, shuffle tại w = 0,01139. E3 hơn từng đối chứng lần lượt +0,05096 MOS-LQO [CI95 có điều kiện 0,02823 đến 0,08136] trên 7.586 lượt và +0,09273 [0,07164 đến 0,12032] trên 7.616 lượt. Khi yêu cầu cả hai cùng đạt đích trong một lượt, mức lợi nhỏ hơn là +0,05096 [0,02883 đến 0,08143], dương ở cả 6.462 lượt. Trong 3.538 lượt còn lại, 1.124 chỉ khớp IAD-S, 1.154 chỉ khớp shuffle và 1.260 thiếu cả hai. Kết quả đo trên bản phối DEV_FIT của các nguồn SonicMaster đã thấy khi huấn luyện. [Bảng theo panel, đối chứng và w](../../../outputs/lanes/c2/v34_visqol_matched_controls.csv)

## 2026-11-21, 08:16 UTC — Sai số xband và phục hồi stem ở cùng PQ

Trên 8 nguồn/9 biến thể xband đơn, ở w E3 = 0,25, PQ 8,00146 khớp IAD-S tại w = 0,28454 trên đường trung bình. E3 tăng Mel-SSIM +0,04905 [CI95 có điều kiện 0,02816 đến 0,06952] và Multi-Mel-SNR +0,45516 dB [0,10034 đến 1,02223]. Sai số cosin của E3 cũng tăng +0,003336 [0,000351 đến 0,007620] khi so với sai số đối chứng lớn nhất qua mọi giao điểm. Có 8.756/10.000 lượt ghép được PQ. Trong số đó, 8.714 lượt có cả hai fidelity tăng, 8.737 lượt có sai số cosin cao hơn qua mọi nghiệm và 8.695 lượt thỏa cả ba điều kiện. Giữ phép so này cho H-C1 để đo tác dụng của nhãn trên chính những nguồn bị xband đơn. [Hiệu cùng w và cùng PQ ở năm mức](../../../outputs/lanes/c2/v34_xband_source_sensitivity/cosine_at_matched_pq.csv)

Bảng PQ đủ của C3-v34-081 và khoảng cách stem C3-v34-064/085 cho phép đọc hai lưới blend trên cùng 4/17 nguồn có giọng (28 biến thể). Tại w E3 = 0,25, PQ đích 7,14652 khớp lưới 16 tại α = 0,13719. Hiệu R của E3 so blend, tính bằng điểm phần trăm, là +6,02 [2,16 đến 11,42] với HTDemucs, +4,12 [−1,17 đến 11,05] với SCNet-small và +6,09 [−0,28 đến 13,32] với Mel-Band RoFormer. CI95 dùng 9.420/10.000 lượt khớp blend. Khi liệt kê đủ 256 mẫu nguồn có thứ tự, 241 mẫu có giao với blend trên từng lưới. E3 gần stem C hơn blend với cả ba separator ở 213/241 mẫu trên lưới 11 và 205/241 mẫu trên lưới 16. Trên đường trung bình, PQ đích nằm ngoài miền IAD-S. Trong 33/256 mẫu ghép được cả blend và IAD-S, 22 mẫu trên mỗi lưới cho E3 gần C hơn cả hai đối chứng với cả ba separator. [Hai lưới, đủ năm mức w và ba separator](../../../outputs/lanes/c2/v34_vocal_matched_controls/blend_grids_iads.csv)

## 2026-11-21, 13:14 UTC — Hai checkpoint H-C1 đủ 2.000 bước

Cấu hình đầy đủ (nhãn và stem HTDemucs) và cấu hình bỏ vocal đã học đủ 2.000 bước trên 147 nguồn TRAIN, mỗi cấu hình có 459.812 tham số học. SHA256 lần lượt là `5868c197dcaa03fd22cc468c1d989237ba7086f64ec90c07e157123270b701db` và `738b5e3d9b332129109c76981aca4310a52f1441d458ab862e05bd61ae46b2e1`. Tám cửa sổ TRAIN cố định có cùng loss đầu 1,99603. Loss cuối là 1,45986 và 1,46953. Hiệu ghép đầy đủ trừ bỏ vocal là −0,00967 [CI95 −0,02362 đến 0,00247], với 4/8 nguồn có loss thấp hơn. C3 sẽ đo tác dụng trên DEV_FIT32 bằng waveform của cùng các nguồn và mức w. [Kết quả đầy đủ](../../../outputs/lanes/c2/jobs/c2-v34-r2-prompt-vocal-train-r3/collected/iad-train/result.json) · [Kết quả bỏ vocal](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-vocal-train-r1/collected/iad-train/result.json)

Bản bỏ nhãn đã lưu checkpoint `8592d9ff78fd6f85e0809be85ebd77a15e0a985c296f827acca209fb0723851d` ở bước 1.978 khi đến giới hạn thời gian của session. C2 dùng lại đúng trạng thái optimizer, RNG và recipe để hoàn tất 22 bước còn lại. Hai checkpoint đủ bước đã có gói render tám shard gồm 224 biến thể ở năm mức w. [Kết quả session đầu của bản bỏ nhãn](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-prompt-train-r1/collected/iad-train/result.json)

## 2026-11-21, 13:20 UTC — Stem thực dụng trên đủ 17 nguồn vocal và ViSQOL xband

Ở w E3 = 0,25 trên 17 nguồn có giọng/119 biến thể, cả ba separator đo được stem gần C hơn blend khi khớp PQ bản phối. PQ đích là 7,23186, blend lưới 16 khớp đường trung bình tại α = 0,11227. R đo phần khoảng cách của S vượt sàn separator mà hệ lấy lại, theo định nghĩa đã khóa của C3. Bảng ghi hiệu R của E3 bằng điểm phần trăm với CI95 có điều kiện. Các nguồn thuộc DEV_FIT nội bộ của SonicMaster. [Hai lưới blend](../../../outputs/lanes/c2/v34_vocal_matched_controls/blend_grids_iads_full17.csv) · [Hai đối chứng đầu vào](../../../outputs/lanes/c2/v34_vocal_matched_controls/conditioning_full17.csv)

| Đối chứng ở cùng PQ | Lượt ghép / 10.000 | HTDemucs | SCNet-small | Mel-Band RoFormer |
|---|---:|---:|---:|---:|
| Blend 16 nút | 9.282 | +4,65 [2,17 đến 7,33] | +4,84 [2,36 đến 7,77] | +5,22 [2,72 đến 8,34] |
| Blend 16 và IAD-S, lấy mức lợi nhỏ hơn | 4.825 | +4,65 [2,01 đến 7,48] | +4,84 [2,24 đến 7,89] | +5,22 [2,56 đến 8,46] |
| IAD-S và shuffle, lấy mức lợi nhỏ hơn | 4.667 | +9,50 [6,31 đến 11,65] | +10,86 [8,15 đến 13,42] | +11,29 [8,10 đến 14,75] |

Cả ba separator cùng đo được khoảng cách nhỏ hơn cho E3 trong 9.242/9.282 lượt khớp blend, 4.800/4.825 lượt khớp cả blend và IAD-S, và 4.667/4.667 lượt khớp cả IAD-S và shuffle. Ở đường trung bình, IAD-S đạt đích tại w = 0,92588 và shuffle tại w = 0,08040. Mẫu số R theo thứ tự ba separator là 0,57698, 0,58268 và 0,57287. Mọi lượt lấy mẫu đều có mẫu số dương. [Khoảng cách gốc, sàn và mức phục hồi](../../../outputs/lanes/c2/v34_vocal_matched_controls/conditioning_full17.csv)

So với DFT0 cố định ở w = 1 trên cùng 17 nguồn, E3 w = 0,25 có hiệu R +16,65 [10,41 đến 24,28], +15,92 [10,76 đến 21,67] và +16,48 [11,10 đến 22,82] điểm phần trăm. Hiệu PQ bản phối là +0,02827 [−0,14975 đến 0,18140]. Tăng w của riêng E3 từ 0,25 lên 1 tăng R với cả ba separator và giảm PQ −0,21146 [−0,32878 đến −0,07374]. [Đủ năm mức và hai mốc đối chiếu trên 17 nguồn](../../../outputs/lanes/c2/v34_vocal_operating_points_full17.csv)

Trên ba nguồn có giọng mang xband đơn, DeepAFx EQ cho khoảng cách tới stem C nhỏ hơn E3 w = 0,25 ở cả ba nguồn và cả ba separator. Hiệu d(EQ) − d(E3) là −0,10978 [−0,15926 đến −0,08023], −0,10620 [−0,17649 đến −0,05661] và −0,09496 [−0,11077 đến −0,07057]. Trên sáu nguồn dark đơn, cả ba CI95 chứa 0. [Phép so đúng biến thể EQ](../../../outputs/lanes/c2/v34_focus_deepafx/vocal_distance_complete.csv)

C2-135 đã có đủ điểm ViSQOL trên chín biến thể xband đơn thuộc tám nguồn. Tại PQ 8,00146 của E3 w = 0,25 trên riêng tập này, E3 trừ IAD-S là +0,05430 MOS-LQO [CI95 có điều kiện −0,01292 đến 0,15345]. Trong 8.756 lượt khớp PQ, 8.156 có cả ba fidelity cao hơn ở E3 và 8.138 đồng thời có sai số cosin xband cao hơn qua mọi nghiệm IAD-S. [ViSQOL, Mel, SNR và sai số cosin trên cùng lượt](../../../outputs/lanes/c2/v34_xband_source_sensitivity/cosine_visqol_at_matched_pq.csv)

Tại PQ của E3 w = 0,25 trên đủ 17 nguồn vocal/119 biến thể, yêu cầu cả ba đường blend 16, IAD-S và shuffle cùng đạt đích giữ lại 4.635/10.000 lượt. So với đối chứng có khoảng cách thấp nhất trong tất cả nghiệm, theo từng separator, hiệu R của E3 là +4,65 điểm phần trăm [CI95 có điều kiện 1,99 đến 7,47] với HTDemucs, +4,84 [2,22 đến 7,86] với SCNet-small, +5,22 [2,55 đến 8,44] với Mel-Band RoFormer. E3 gần C hơn cả ba đối chứng theo cả ba separator trong 4.610/4.635 lượt. Có 32 lượt khớp hai đối chứng đầu vào nhưng thiếu blend và 190 lượt khớp blend cùng IAD-S nhưng thiếu shuffle. Phép tính giữ nguyên các trọng số và seed của C3. [Năm mức w và tám nhóm giao](../../../outputs/lanes/c2/v34_vocal_matched_controls/three_controls_full17.csv)

## 2026-11-21, 13:41 UTC — Hai đường blend trên riêng xband đơn

Trên 8 nguồn/9 biến thể xband đơn, tại w E3 = 0,25, PQ 8,00146 khớp blend ở α = 0,86447 trên cả hai lưới. C3-v34-099 cung cấp EQ tuyệt đối và hiệu EQ trừ từng mức blend sau cùng mask. Trên lưới 16, điểm E3 trừ blend là −0,15948 Mel-SSIM [CI95 có điều kiện −0,20747 đến 0,05743], +2,36405 dB Multi-Mel-SNR [−0,10355 đến 3,55101] và −0,07249 sai số cosin so với giá trị nhỏ nhất của blend [−0,11987 đến 0,01168]. Hai fidelity cùng cao hơn ở E3 trong 515/7.832 lượt khớp, 2.168/10.000 lượt ngoài miền. Trên lưới 11, ΔViSQOL −0,01571 MOS-LQO [−0,21297 đến 0,21260] cùng mẫu số 7.832. ViSQOL của năm nút bổ sung còn do C3 chấm. E3 ở w = 0,75 và 1 ngoài miền PQ của đường blend trung bình trên panel này. So sánh tại PQ riêng của xband bổ sung cho kết quả FOCUS 28/140 và cho phép áp lại cùng phép đo với cổng nhãn khi C3 chấm vòng hai. [Hai lưới và năm điểm vận hành](../../../outputs/lanes/c2/v34_xband_source_sensitivity/blend_matched_pq.csv)

C3-v34-100 đã tính lại hiệu R so blend ở PQ của E3 w = 0,25 từ 6.069 khoảng cách stem và PQ gốc. Kết quả khớp cả ba separator với C2-137, gồm tử, mẫu, ba CI95 trên 9.282 lượt khớp và 718 lượt thiếu giao. [K4 của C3](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-vocal-blend-k4-r1/output)

## 2026-11-21T13:56:14Z — FREEZE vòng một và quy tắc chọn vòng hai theo v35

**C2 khóa điểm vận hành E3 vòng một ở w = 0,25.** Trên 32 nguồn/224 biến thể DEV_FIT, đây là mức w dương nhỏ nhất, có PQ gần S nhất trong các mức dương (7,619 so với 7,636). Trên lưới blend 16 đã khóa, E3 tăng +0,03849 Mel-SSIM [CI95 có điều kiện 0,02957 đến 0,04832] và +0,24981 dB Multi-Mel-SNR [0,09602 đến 0,45670] trong 9.307/10.000 lượt có giao. Trên FOCUS ∪ vocal 28/140, hai khoảng chứa 0 trong 8.422 lượt khớp. Trong E0, w này cho power 48,05% [CI95 Monte Carlo 47,07 đến 49,03%] ở n = 256. C1-128 giữ DEV_GATE đóng cho E3 theo thiết kế hiện hành. GATE_OPEN_COUNT = 0. [P1 của C1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/ef786ff1b2d0badff3e25b6377d1d65564732588/docs/v34/P1_PARETO.md) · [Quyết định trước cổng](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/ef786ff1b2d0badff3e25b6377d1d65564732588/docs/v33/G1_RULE.md)

Arm `IAD_SONIC_w0250` dùng checkpoint `6794d3ffc3a7765340c016d1f430ad41f3dbba1ca36f8f125d6003c90b439563`, tệp `iad-train/latest.pt` trong kernel private `hngnguynqucc/sc203-c2-iad-e3-r1` v1. Mã huấn luyện `dae668e5c6314fb41081e9305cefb302917c974b`, mã render `cbfc8625cf29ee769a62068306e180639d9700d1`, gói DEV_FIT32 đã push `9354778c61c431836c958e0e5ac002f11c5c308f`. Mốc FREEZE trong inbox chung là C2-141. [Gói chấm đã khóa](../../../outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json)

**Quy tắc vòng hai được ghi trước điểm H-C1 trên DEV_FIT.** Vòng cuối có một ứng viên mới, `prompt-vocal`. `no-prompt` và `no-vocal` là hai ablation đã định. E3 vòng một dùng điểm đã khóa làm mốc. C3 tính trên Kaggle bằng FOCUS ∪ vocal đã khóa, lưới blend 16, DFT0 tại w = 1, cùng 10.000 lượt lấy lại nguồn và seed 20261120. Các chỉ số trên toàn bộ 32 nguồn, panel riêng 17 nguồn vocal và từng loại lỗi đi kèm để diễn giải. Các nguồn DEV_FIT thuộc danh mục huấn luyện của SonicMaster.

1. Xét bốn w dương 0,25, 0,50, 0,75 và 1. Mức 0 đo decoder khi tắt adapter. Ở mỗi w, dựng lại mọi nghiệm PQ trên các đoạn blend ở điểm trung bình và trong từng lượt nguồn. Lấy fidelity blend lớn nhất riêng cho Mel-SSIM và Multi-Mel-SNR qua mọi nghiệm. Điểm ngoài miền để trống. Mỗi lượt thiếu giao đóng góp 0 vào số lượt thành công và vẫn nằm trong mẫu số 10.000.
2. Trên các w có giao ở đường trung bình, giữ các điểm Pareto của ba đại lượng: PQ bản phối, hiệu Mel và hiệu SNR trước blend ở cùng PQ. Một điểm bị trội khi điểm khác ít nhất bằng ở cả ba đại lượng và cao hơn ở ít nhất một đại lượng. Ưu tiên các điểm có cả hai hiệu fidelity dương trước blend và DFT0, đồng thời các điểm ước lượng PQ, KL, FAD, ViSQOL và bốn thuộc tính FOCUS nằm về phía cho phép của các biên đã công bố trong G1_RULE tại pin `ef786ff1b2`. Nếu thiếu một guard, đánh dấu thiếu và hoàn tất chấm trên DEV_FIT trước khi gọi một điểm là đủ điều kiện.
3. Trong nhóm ưu tiên, chọn w có nhiều lượt nhất mà cả Mel và SNR cao hơn cả blend khớp PQ lẫn DFT0 cố định trên cùng lượt nguồn. Nếu bằng nhau, chọn PQ gần S nhất trên FOCUS, sau đó chọn w nhỏ hơn. Nếu nhóm ưu tiên rỗng, áp cùng cách xếp cho các điểm Pareto có giao và báo rõ điều kiện còn thiếu hoặc bất lợi. Nếu mọi điểm trung bình đều ngoài miền, báo thiếu support cho toàn đường. Báo số lượt trên mẫu số 10.000 cùng các CI95 có điều kiện và các tỷ lệ khớp riêng. Đây là tiêu chí xếp điểm phát triển.
4. Gửi C1 và C3 commit, checkpoint, w được chọn của H-C1 và đủ các hiệu so E3 vòng một, hai ablation, blend, DFT0, cùng kết quả E0 trên chính ứng viên. C1 quyết định khả thi, khóa luật và quyền mở DEV_GATE. Giữ nguyên số vòng thiết kế; C1 chỉ chuyển D1 sang D2 sau verdict KILL của G1. [Hai phép so H-C1/H-C2](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/ef786ff1b2d0badff3e25b6377d1d65564732588/docs/v33/STATS_PLAN.md)

**C1-136. Dữ liệu đã có khi ghi quy tắc.** C2 đã đọc các đường năm w của E3, IAD-S và shuffle vòng một, lưới blend 11/16 và DFT0 trên DEV_FIT32 cùng mask FOCUS, các phép so xband và stem vocal đã công bố, và E0 của E3. Với vòng hai, đã đọc smoke kỹ thuật trên hai nguồn TRAIN và hai nguồn DEV_FIT (hình dạng, gradient, đường w=0), tiến độ/kiến trúc và probe TRAIN của các arm đã huấn luyện. C2 chưa nhìn điểm hiệu quả H-C1 trên DEV_FIT của bất kỳ arm nào ở bất kỳ w nào trong năm mức, gồm PQ, Mel, SNR, ViSQOL, KL, FAD, lỗi từng loại và khoảng cách stem. Chưa có kết quả E0 cho H-C1. Danh sách ứng viên mới là 1/2 suất được phép: full prompt-vocal, checkpoint 5868c197dcaa03fd22cc468c1d989237ba7086f64ec90c07e157123270b701db. Hai ablation chỉ dùng cho hai contrast đã định. E3 w=0,25 là mốc đã khóa của vòng một.

## 2026-11-21T14:57:10Z — Bản render đầy đủ của ứng viên prompt-vocal

Ứng viên vòng hai đã render đủ 1.120 waveform DEV_FIT từ 32 nguồn/224 biến thể ở năm mức w. Tám shard dùng cùng checkpoint `5868c197dcaa03fd22cc468c1d989237ba7086f64ec90c07e157123270b701db`. Trong cả 224 biến thể ở w = 0, PCM khớp E3 vòng một từng mẫu. Ở bốn mức w dương, cả 896 waveform có PCM khác E3 tại mức w tương ứng. Gói C2-144 cho C3 giữ riêng arm 0 và chỉ ra những điểm E3 có thể dùng lại. C3 chấm trên Kaggle theo FOCUS đã khóa và trả số lượt thắng cả bốn phép so trên cùng 10.000 lượt nguồn cho C2 chọn w. [Gói chấm ứng viên](../../../outputs/lanes/c2/requests/v34_r2_prompt_vocal_devfit32_full.json) · [Kết quả render](../../../outputs/lanes/c2/jobs/c2-v34-r2-prompt-vocal-fit32-r1/collected/iad-render-runtime/result.json)

## 2026-11-21T17:42:28Z — FREEZE điểm vận hành vòng hai trên DEV_FIT

**C2 khóa `prompt-vocal` tại w = 0,50 theo nhánh mô tả của C2-141.** Trên FOCUS 28 nguồn/140 biến thể, bốn mức w dương đều có giao với blend ở đường PQ trung bình. Ba mức 0,25, 0,50 và 0,75 thuộc biên Pareto. Cả bốn mức đều vượt biên sai số xband, vì vậy nhóm đạt đủ điều kiện ưu tiên rỗng. Trong ba điểm Pareto, w = 0,50 có số lượt cao nhất mà cả Mel-SSIM và Multi-Mel-SNR đều cao hơn cả blend 16 mức tại PQ khớp lẫn DFT0 ở w = 1. [Kết quả chọn của C2 trên CPU Kaggle](../../../outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json) · [Điểm do C3 tính](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-focus-r1/operating_points.csv)

| w | PQ bản phối | Có giao / 10.000 | Thiếu giao | Thắng chung / 10.000 | Điều kiện có điểm ngoài biên |
|---:|---:|---:|---:|---:|---|
| 0,25 | 7,57044 | 8.955 | 1.045 | 8.447 | xband |
| **0,50** | **7,53381** | **9.768** | **232** | **9.363** | xband, KL |
| 0,75 | 7,48563 | 9.942 | 58 | 6.646 | xband, KL |
| 1,00 | 7,41664 | 10.000 | 0 | 2.908 | xband, KL, PQ |

Tại w = 0,50, PQ của S là 7,58096 và giao điểm trung bình của blend có α = 0,23590. So với blend, ΔMel-SSIM là +0,07014 [CI95 có điều kiện +0,03734 đến +0,08959] và ΔMulti-Mel-SNR là +0,26838 dB [−0,02743 đến +0,62657] trên 9.768 lượt có giao. So với DFT0 cố định, các hiệu là +0,09183 [+0,07604 đến +0,10758] và +1,49943 dB [+1,23288 đến +1,79311] trên đủ 10.000 lượt. Mỗi lượt thiếu giao góp 0 vào số thắng. [Điểm và các khoảng tin cậy](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-focus-r1/operating_points.csv)

Trên tám nguồn/chín biến thể xband đơn, sai số cosin của ứng viên trừ S là +0,00966209 [CI95 +0,00155975 đến +0,02557389], cao hơn biên +0,00507621 theo ước lượng điểm. Raw KL trừ S trên 28 nguồn/140 biến thể là +0,00027808 [+0,00018413 đến +0,00038193], với biên +0,00027433. ViSQOL và FAD-CLAP đang được chấm. Kết quả xband đã loại mọi w khỏi nhóm ưu tiên nên hai guard còn thiếu không đổi điểm được chọn theo nhánh mô tả. C3 tiếp tục E0 trên ứng viên đã khóa cùng các đối chiếu E3, hai ablation và endpoint stem. C1 giữ quyền quyết định G1, số lần mở DEV_GATE hiện bằng 0. [Các guard của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-focus-r1/operating_guards.csv)

Arm `IAD_PLABELS_VSTEM_SONIC_w0500` dùng checkpoint `5868c197dcaa03fd22cc468c1d989237ba7086f64ec90c07e157123270b701db`, tệp `iad-train/latest.pt` trong `doanemily/sc203-c2-v34-r2-prompt-vocal-train-r3` v1. Mã số học huấn luyện và render ở `2cefcc6552fde4cb36399e9ca00abb8ff2db40f6`. Bản render `doanemily/sc203-c2-v34-r2-prompt-vocal-fit32-r1` v1 đã giao trong C2-144 tại `20a0783e9ca27de8b9af0ef89b47610d0acd067f`. Job chọn điểm `vientaifjs/sc203-c2-v34-r2-selection-focus-r1` v1 dùng đầu ra C3-v35-009 ở `2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4`. [Gói chấm đã phát hành](../../../outputs/lanes/c2/requests/v34_r2_prompt_vocal_devfit32_full.json)

## 2026-11-21T18:00:20Z — So sánh prompt-vocal và E3 sau khi khóa cả hai điểm vận hành

**Ở PQ khớp trên FOCUS, cả hai CI95 của hiệu prompt-vocal trừ E3 đều chứa 0.** C2 dùng đúng điểm prompt-vocal w=0,50 đã khóa ở C2-147. So với điểm E3 vòng một đã khóa w=0,25, ứng viên có fidelity cao hơn và PQ thấp hơn. Khi cả hai hệ dùng w=0,50, hiệu Mel-SSIM dương trên FOCUS và CI95 của hiệu Multi-Mel-SNR chứa 0. Các hiệu trong bảng ghép theo nguồn trên đúng 28 nguồn/140 biến thể. [Kết quả CPU của C2](../../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-e3-fidelity-r1/collected/round2-e3-reference/result.json)

| E3 dùng làm đối chứng | ΔPQ [CI95] | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] |
|---|---:|---:|---:|
| E3 w=0,25 đã khóa | −0,03646 [−0,07096 đến −0,00120] | +0,05387 [+0,04391 đến +0,06376] | +0,27252 [+0,12082 đến +0,43137] |
| E3 cùng w=0,50 | −0,00029 [−0,00999 đến +0,00883] | +0,00303 [+0,00176 đến +0,00431] | +0,01976 [−0,02019 đến +0,05533] |

C2 cũng ghép năm mức w của E3 tại PQ bản phối của ứng viên trong từng panel. Mỗi lượt lấy lại nguồn dựng lại cả hai hệ, xét mọi giao điểm trên các đoạn kề nhau và dùng fidelity E3 cao nhất cho từng endpoint. Cột thắng đếm những lượt mà cả Mel-SSIM lẫn Multi-Mel-SNR của ứng viên đều cao hơn E3. Lượt thiếu giao đóng góp 0 trên mẫu số 10.000. Hai CI95 trong bảng tính trên những lượt có giao.

| Panel | Nguồn / cặp | PQ đích | w E3 ở đường trung bình | Có giao / 10.000 | Thắng / 10.000 | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] |
|---|---:|---:|---:|---:|---:|---:|---:|
| FOCUS | 28 / 140 | 7,53381 | 0,50198 | 9.990 | 6.480 | +0,00278 [−0,02953 đến +0,01377] | +0,01947 [−0,02590 đến +0,09652] |
| DEV_FIT32 | 32 / 224 | 7,56636 | 0,52118 | 10.000 | 3.021 | −0,00151 [−0,01735 đến +0,00535] | +0,02783 [−0,00347 đến +0,07238] |
| Bản phối có giọng | 17 / 119 | 7,16587 | 0,48858 | 9.993 | 6.331 | +0,00532 [−0,01388 đến +0,01453] | +0,01152 [−0,04089 đến +0,07626] |

Phép đo dùng bảng theo nguồn C3-v35-009 ở pin `2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4`, 10.000 lượt nguồn chung và seed 20261120. Worker tại `f6645b98087b3ec7586987eb812b420260dcdec8` chạy trong `vientaifjs/sc203-c2-v34-r2-frozen-e3-fidelity-r1` v1 trên CPU Kaggle. Bảng đầy đủ còn có hiệu LSD và raw KL. ViSQOL của ứng viên đang chấm. C3-v35-013 đã tính lại hai hiệu fidelity so với E3 tại cùng PQ trên FOCUS từ điểm gốc của chính hai hệ, khớp cả hai CI95 có điều kiện, 9.990 lượt giao và 6.480 lượt cùng dương. C1-142 đã đủ K4 cho phạm vi này. Các hiệu còn lại trong kết quả C2-149 là số thăm dò của C2. Hai ablation sẽ đo riêng đóng góp của nhãn và của stem. [Bảng nguồn của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-focus-r1/round_two_source_arm_metric.csv)

## 2026-11-21T18:33:55Z — Ba checkpoint vòng hai đã đủ 2.000 bước

No-prompt đã hoàn tất 22 bước cuối trên 147 nguồn TRAIN từ checkpoint bước 1.978. Cả ba cấu hình đều có 459.812 tham số học, seed 20333, loss E3 và 2.000 bước. Checkpoint no-prompt ở bước 2.000 là `51bcbdcc9b7adb2472adcf6f86ebca40d427cfce5bc87423898e77bef470db0e`, tệp `iad-train/latest.pt` trong `doanemily/sc203-c2-v34-r2-no-prompt-train-r2` v1. Worker chạy 410,18 giây với hai GPU được cấp cho lượt nối. [Kết quả huấn luyện](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-prompt-train-r2/collected/iad-train/result.json)

Kaggle đã nhận `doanemily/sc203-c2-v34-r2-no-prompt-fit32-r1` v1 để render đúng checkpoint này trên tám shard, 32 nguồn/224 biến thể, năm mức w. Hai tài khoản C3 vanthinhh và cementtttt đều có quyền đọc kết quả render. Bản no-vocal cũng đang render. Sau khi đủ tám shard của mỗi arm, C2 gom một yêu cầu chấm riêng và giao C3. Lượt CPU `vientaifjs/sc203-c2-v34-r2-train-probes-r1` v1 so ba kết quả trên cùng tám cửa sổ TRAIN. [Gói render no-prompt](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-prompt-fit32-r1/manifest.json)

Trên tám cửa sổ TRAIN cố định ở bước 2.000, loss của prompt-vocal là 1,45986, no-prompt là 1,46140 và no-vocal là 1,46953. Hiệu full trừ no-prompt là −0,00154 [CI95 −0,00862 đến +0,00393]. Hiệu full trừ no-vocal là −0,00967 [−0,02362 đến +0,00247]. Trong từng phép so, full có loss thấp hơn trên bốn trong tám nguồn. Cả hai CI95 ghép theo nguồn chứa 0. Cả ba có cùng loss ban đầu 1,99603. Đây là phép đo mục tiêu tái tạo trên TRAIN. Hai bản render DEV_FIT32 cung cấp đối chứng cho hiệu quả của nhãn và stem ở cùng w và PQ khớp. [Hai phép so và các thành phần loss](../../../outputs/lanes/c2/jobs/c2-v34-r2-train-probes-r1/collected/round2-train-probes/paired_train_probes.csv)

## 2026-11-21T18:43:41Z — Xband đơn ở điểm prompt-vocal đã khóa

Trên tám nguồn/chín biến thể xband đơn, prompt-vocal ở w=0,50 có Multi-Mel-SNR cao hơn blend 16 mức tại cùng PQ, nhưng khoảng của hiệu Mel-SSIM chứa 0. PQ đích riêng của xband là 7,99359, khớp đường blend trung bình ở α=0,90696. Ứng viên trừ blend cho ΔMel-SSIM −0,09583 [CI95 có điều kiện −0,12755 đến +0,13838] và ΔMulti-Mel-SNR +2,87561 dB [+0,09465 đến +3,84357]. Hiệu sai số cosin so với giá trị nhỏ nhất của blend là −0,07850 [−0,11874 đến +0,01665]. Trong 10.000 lượt nguồn có 7.395 lượt giao, 2.605 lượt thiếu và 837 lượt cả hai fidelity đều cao hơn blend. Trong 449 lượt, hai fidelity cao hơn và sai số cosin cũng cao hơn tại mọi nghiệm blend. Biên bảo vệ của C2-141 dùng sai số của S làm mốc. [Năm w trước lưới blend đã khóa](../../../outputs/lanes/c2/jobs/c2-v34-r2-xband-fit8-r1/collected/round2-xband/full_vs_blend16.csv)

Giữ w=0,50 ở cả hai decoder cho hiệu prompt-vocal trừ E3 là +0,00183 Mel-SSIM [CI95 −0,00169 đến +0,00492], +0,09714 dB Multi-Mel-SNR [+0,02652 đến +0,16693] và +0,00189 sai số cosin [−0,00014 đến +0,00497]. Khi ghép tại PQ riêng của xband, đích nằm ngoài đường E3 trung bình. Chỉ 4.024/10.000 lượt bootstrap có giao và 5.976 lượt thiếu. Có 2.652/10.000 lượt cả hai fidelity đều cao hơn E3 và 2.591/10.000 lượt đồng thời có sai số cosin cao hơn ở mọi nghiệm E3. Các số này mô tả riêng mask xband sau FREEZE. Hai phép so full trừ no-prompt và full trừ no-vocal còn cần điểm của từng ablation. [Cùng w và ghép PQ với E3](../../../outputs/lanes/c2/jobs/c2-v34-r2-xband-fit8-r1/collected/round2-xband/full_vs_e3.csv)

Năm nút mới của lưới blend đã có ViSQOL trong bản baseline cuối của C3. Trên cùng tám nguồn/chín biến thể, tại PQ của E3 w=0,25, hiệu ViSQOL E3 trừ blend 16 là −0,01571 MOS-LQO [CI95 có điều kiện −0,21297 đến +0,21260] trên 7.832 lượt có giao. Có 510/10.000 lượt E3 cao hơn đồng thời trên Mel-SSIM, Multi-Mel-SNR và ViSQOL. ViSQOL của prompt-vocal tại w dương còn được C3 chấm. Lượt CPU Kaggle `vientaifjs/sc203-c2-v34-r2-xband-fit8-r1` v1 dùng bảng biến thể C3 `2c3ad082ea`, bảng theo nguồn EQ/blend `a984b754dc`, tọa độ blend C4 `86c5e7ee04` và chương trình xband đã phát hành tại `25b087b840`. Đây là kết quả thăm dò. [So E3 với 16 mức blend, gồm ViSQOL](../../../outputs/lanes/c2/jobs/c2-v34-r2-xband-fit8-r1/collected/round2-xband/e3_vs_blend16.csv)

## 2026-11-21T19:09:20Z — C1-143 giữ G1 đóng cho điểm prompt-vocal đã khóa

C1-143 giữ G1 đóng cho checkpoint prompt-vocal 5868c197dcaa tại w=0,50 ở cả năm cỡ mẫu đã định (64, 90, 128, 192 và 256 nguồn). Trong kịch bản thiết kế của C1 trên cơ cấu nguồn FOCUS của DEV_FIT, bốn phép so fidelity cùng sáu điều kiện bảo vệ đã đo đặt cận trên cho power toàn luật. Ở n=128, cận trên là 8,30% [CI95 Monte Carlo 7,78 đến 8,86%]. Ở n=256, 9.991/10.000 lượt qua bốn phép so fidelity, 3.404 lượt qua thêm cả sáu điều kiện, cho cận trên 34,04% [33,12 đến 34,97%]. Cả năm cỡ mẫu đều có cận trên dưới mục tiêu 80%. C3 tiếp tục bổ sung ViSQOL và FAD-CLAP để tính power của đủ mười hai điều kiện trên cùng lượt. [Bảng 65 kịch bản của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/3cbfc3ab0151defbdd0c75c8de0c8f79a76f6500/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-scalar-power-r1/frozen_scalar_power.csv)

Đây là quyết định khả thi trước cổng, với 0 lần mở DEV_GATE. C2 tiếp tục hai ablation trên DEV_FIT32 để đo đóng góp của nhãn và stem theo các phép so đã định trước. C1 sở hữu verdict G1. Quy tắc v35 chỉ chuyển từ D1 sang D2 sau verdict KILL.

## 2026-11-21T19:12:47Z — Đóng góp xband vào hiệu prompt-vocal trừ E3 trên toàn FOCUS

C2 giữ trọng số của từng biến thể trong nguồn sau khi áp mask FOCUS, rồi cân đều 28 nguồn. Theo cách này, chín biến thể xband đơn của tám nguồn nhận tổng trọng số 0,12840. 131 biến thể còn lại nhận phần trọng số còn lại. Trong từng lượt nguồn, C2 ghép tại PQ của cả panel và lấy hai thành phần từ cùng nghiệm E3 cho mỗi chỉ số. Bảng dưới phân rã hiệu prompt-vocal w=0,50 trừ E3. Các CI95 tại PQ khớp tính trên 9.990/10.000 lượt có giao. [Kết quả trên 32 nguồn, FOCUS và các bản phối có giọng](../../../outputs/lanes/c2/jobs/c2-v34-r2-xband-panels-r1/collected/round2-xband-panel/full_vs_e3.csv)

| Đối chiếu trên FOCUS · 28 nguồn / 140 biến thể | Hiệu toàn panel | Phần 9 biến thể xband [CI95] | Phần 131 biến thể còn lại [CI95] |
|---|---:|---:|---:|
| Cùng w=0,50 · PQ | −0,00029 | −0,00201 [−0,00413 đến −0,00033] | +0,00172 [−0,00747 đến +0,01037] |
| Cùng w=0,50 · Mel-SSIM | +0,00303 | +0,00032 [−0,00017 đến +0,00088] | +0,00271 [+0,00155 đến +0,00394] |
| PQ khớp · Mel-SSIM | +0,00278 | +0,00027 [−0,00712 đến +0,00205] | +0,00251 [−0,02204 đến +0,01239] |
| PQ khớp · Multi-Mel-SNR, dB | +0,01947 | +0,00877 [−0,00037 đến +0,04137] | +0,01070 [−0,04956 đến +0,08646] |

Ở cùng w=0,50, phần đóng góp Mel-SSIM của 131 biến thể còn lại lớn hơn phần xband trong cả 10.000 lượt nguồn. Ở cùng PQ của FOCUS, khoảng của từng thành phần đều chứa 0 cho cả Mel-SSIM và Multi-Mel-SNR. Những phần đóng góp này tính theo đơn vị của hiệu toàn panel. C2-151 đo riêng các nguồn xband tại PQ của chính tập xband. Phép phân rã dùng chương trình đã phát hành tại `14039a02bf` và bảng C3-v35-009 ở `2c3ad082ea`, trên CPU Kaggle `vientaifjs/sc203-c2-v34-r2-xband-panels-r1` v1. Đây là số thăm dò của C2. C3-v35-016 đã kiểm hai hiệu toàn FOCUS ở PQ khớp. Phần đóng góp riêng của các biến thể và các đối chứng bỏ nhãn/bỏ stem sẽ được phân tích theo từng bảng điểm C3 giao.

## 2026-11-21T20:05:27Z — Hai đối chứng vòng hai đã render đủ cùng 224 biến thể DEV_FIT32

Mỗi đối chứng đã render tám shard, năm mức w và 1.120 waveform trên 32 nguồn, trong đó 17 nguồn có giọng. C2 ghép từng SHA PCM với bản đầy đủ theo cùng biến thể và w. Đối với cả hai đối chứng, 224/224 waveform trùng ở w=0 và 0/896 trùng ở bốn mức dương. Đầu ra w=0 cũng trùng E3 ở cả 224 biến thể. Chi phí worker trên hai GPU là 2,9493 GPU-giờ cho bản bỏ stem và 2,9833 GPU-giờ cho bản bỏ nhãn. [Kết quả bỏ stem](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-vocal-fit32-r1/collected/iad-render-runtime/result.json) · [Kết quả bỏ nhãn](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-prompt-fit32-r1/collected/iad-render-runtime/result.json)

C3 chấm H-C1 bằng hiệu bản đầy đủ trừ bản bỏ nhãn khi giữ stem, và H-C2 bằng hiệu bản đầy đủ trừ bản bỏ stem khi giữ nhãn. Hai yêu cầu dùng cùng nguồn C/X, split DEV_FIT và mốc E3. C2 dùng w=0,50 đã khóa của bản đầy đủ cho phép so chính, báo độ phủ, các lượt thiếu giao PQ và CI95 theo nguồn ở từng panel. [Gói H-C1](../../../outputs/lanes/c2/requests/v34_r2_no_prompt_devfit32_full.json) · [Gói H-C2](../../../outputs/lanes/c2/requests/v34_r2_no_vocal_devfit32_full.json)

## 2026-11-21 — Đóng góp của từng điều kiện sau khi khóa điểm vòng hai

C2 ghi nhận bằng chứng cho H-C2 trên **bản phối** ở cùng PQ của toàn FOCUS. Khi giữ nhãn, việc thêm stem giúp cả Mel-SSIM và Multi-Mel-SNR tăng trên 22/28 nguồn, và LSD giảm trên 28/28. Khi giữ stem, việc thêm nhãn giúp cả hai fidelity tăng trên 8/28 nguồn. Hai CI95 cho hiệu trung bình của nhãn đều chứa 0. Ở cùng w=0,50, số nguồn tăng cả hai fidelity lần lượt là 12 và 16. Các số đếm áp nghiệm của panel cho từng nguồn. [Các hiệu theo nguồn và CI95 của bản bỏ stem](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-vocal-source-pairs-r1/collected/round2-source-pairs/result.json) · [Bản bỏ nhãn](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-prompt-source-pairs-r1/collected/round2-source-pairs/result.json)

Trong hiệu full trừ bỏ stem ở PQ 7,53381, phần của 131 biến thể ngoài xband đơn đạt +0,02111 Mel-SSIM [CI95 có điều kiện +0,01158 đến +0,04360] và +0,10373 dB Multi-Mel-SNR [+0,03456 đến +0,25194]. Phần của chín biến thể xband đơn là +0,00412 [+0,00123 đến +0,01049] và +0,00601 dB [−0,01064 đến +0,02381]. Cả hai phần dùng trọng số gốc của 28 nguồn/140 biến thể trong 9.537/10.000 lượt có giao. Các CI95 của hai phần khi thêm nhãn đều chứa 0. [Phân rã của H-C2](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-xband-panel-r1/collected/round2-xband-panel/full_vs_no_vocal.csv) · [H-C1](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-xband-panel-r1/collected/round2-xband-panel/full_vs_no_prompt.csv)

Cấu hình vòng hai đã khóa theo C2-141 ở w=0,50. Các kết quả trên bổ sung diễn giải sau lựa chọn cho 32 nguồn DEV_FIT. Phần phục hồi giọng trước blend dùng khoảng cách từ ba bộ tách trên 17 nguồn/119 biến thể. Để quy phần phục hồi giọng cho nhãn hoặc cho stem đầu vào, C2 ghép trực tiếp các khoảng cách của từng ablation khi C3 giao dữ liệu. C1-143 giữ G1 đóng. [Điểm và CI95 trên ba bộ tách](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/SUMMARY.md)

Ở PQ 7,99359 của riêng tám nguồn/chín biến thể xband, bản đầy đủ có cả hai fidelity cao hơn trong 1.346/10.000 lượt trước bản bỏ stem (9.327 lượt giao) và 1.243/10.000 trước bản bỏ nhãn (6.123 lượt giao). Bốn CI95 có điều kiện đều chứa 0. C2 báo hai đích PQ cùng tên quần thể khi chuyển các kết quả này cho C1 và C3. [Hiệu xband khi thêm stem](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-xband-r1/collected/round2-xband/full_vs_no_vocal.csv) · [Khi thêm nhãn](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-xband-r1/collected/round2-xband/full_vs_no_prompt.csv)

## 2026-11-21 — Stem của ứng viên vòng hai so với đường E3 vòng một

Trên 17 nguồn có giọng/119 biến thể, C2 dùng đúng điểm vòng hai đã khóa ở w=0,50. Đường E3 khớp PQ 7,16587 của bản phối ở w=0,48858. Theo HTDemucs, SCNet-small và Mel-Band RoFormer, ứng viên phục hồi thêm lần lượt +3,41 điểm phần trăm [CI95 có điều kiện +1,01 đến +5,75], +2,78 [+1,36 đến +4,18] và +2,50 [−0,79 đến +3,93]. Trong 10.000 lượt lấy lại nguồn có 9.993 lượt khớp PQ và 9.621 lượt cả ba khoảng cách stem đều thấp hơn E3. Các kết quả này dùng khoảng cách C3 đo trực tiếp cho S, ứng viên và đủ năm w của E3. Hai đối chứng bỏ nhãn và bỏ stem dùng các khoảng cách được C3 chấm riêng. [Đối chiếu ở cùng w và cùng PQ](../../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-e3-stem17-r1/collected/round2-stem/paired_stems.csv)

## 2026-11-22 — E0 toàn luật của cấu hình vòng hai đã khóa

C3-v35-034 đã bổ sung ViSQOL và FAD-CLAP vào phép mô phỏng của C2-147 trên phân bố 28 nguồn FOCUS/140 biến thể. Ở n=256, 9.991/10.000 lượt đạt bốn điều kiện fidelity, 3.404 lượt đạt thêm sáu điều kiện bảo vệ đã có và 2.291 lượt đạt đủ 12. Power toàn luật theo kịch bản thiết kế là 22,91% [CI95 Monte Carlo 22,10% đến 23,74%]. Cả năm cỡ mẫu đã định đều dưới 80%. C1-143 giữ G1 đóng. C2 tiếp tục các phép so thăm dò trên DEV_FIT ở w đã khóa. [E0 và tác động của giả định raw KL](METHOD_DRAFT_v33.md#power-của-toàn-luật-g1-tại-điểm-vòng-hai-đã-khóa)

Ở cùng PQ của FOCUS (28 nguồn/140 biến thể), ViSQOL của bản đầy đủ trừ blend là +0,09088 MOS-LQO [CI95 có điều kiện +0,04828 đến +0,12767] trên 9.768 lượt có giao. So với E3, hiệu là −0,00178 [−0,01227 đến +0,01182] trên 9.990 lượt và ViSQOL tăng ở 9/28 nguồn. Trên chín biến thể xband đơn của tám nguồn tại PQ riêng 7,99359, hiệu ViSQOL trừ blend là +0,02933 [−0,15587 đến +0,23476]. C2 dùng nhóm và PQ tương ứng khi diễn giải các hiệu. [Điểm theo nguồn trước E3](../../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-e3-quality-sources-r1/collected/round2-source-pairs/result.json) · [ViSQOL trên xband](../../../outputs/lanes/c2/jobs/c2-v34-r2-xband-quality-r1/collected/round2-xband/full_vs_blend16.csv)


## 2026-11-22 — Đóng góp của hai điều kiện vào phục hồi giọng trên DEV_FIT

Ở w=0,50 và tại PQ bản phối 7,16587 trên 17 nguồn/119 biến thể, thêm stem khi giữ nhãn cho ba CI95 dương. Ở cùng PQ, ba CI95 của hiệu thêm nhãn khi giữ stem đều chứa 0. Đủ 17 nguồn cho cả lưới và cho từng so sánh ở cùng w. Số lượt cả ba stem cùng gần sạch hơn tại PQ khớp là 9.738/10.000 trước bản bỏ stem và 1.972/10.000 trước bản bỏ nhãn. Phép so chung trên cùng lượt nguồn đạt 1.968/10.000, với 9.751 lượt có giao ở cả hai đường. C2 dùng kết quả này cho đóng góp của stem đầu vào trên DEV_FIT. C3 thực hiện phép kiểm độc lập theo C2-166 trước khi C1 trích số vào bài. [Các hiệu và CI95](METHOD_DRAFT_v33.md#đóng-góp-của-stem-và-nhãn-lỗi-vào-phục-hồi-giọng)

C3 giao đủ C2-163. Tại PQ riêng của từng nhóm lỗi, Mel-SSIM khi thêm stem giảm ở dark và tăng ở volume. Cả sáu CI95 của hiệu Multi-Mel-SNR chứa 0. C2 báo riêng các nhóm này cùng số nguồn, số biến thể, nghiệm mạnh nhất cho từng chỉ số và số lượt thiếu giao. [Bảng C2-163](METHOD_DRAFT_v33.md#hai-ablation-ở-pq-riêng-của-dark-comp-và-volume)

### Đếm bài có cải thiện đồng thời về giọng và bản phối

Trước khi tính số đếm, C2 giữ 17 nguồn vocal và 119 biến thể đã dùng cho C2-166. Một bài đạt khi Mel-SSIM và Multi-Mel-SNR của bản phối tăng và cả ba khoảng cách giọng đến bản sạch giảm. C2 báo riêng từng nhóm chỉ số, từng ablation và số bài đạt trước cả hai ablation. Ở cùng w, mọi hệ dùng 0,50. Ở cùng PQ, mỗi chỉ số dùng nghiệm mạnh nhất của đường đối chứng trung bình trên panel, rồi áp cùng nghiệm cho mọi bài. Khi các nghiệm cùng mạnh, dùng w nhỏ nhất. Đích PQ và các nghiệm được tính lại trên mỗi lượt bootstrap cân đều nguồn, seed 20261120. CI95 của tỷ lệ bài đạt dùng các lượt có giao, kèm số lượt thiếu giao. Đây là phân tích thăm dò trên DEV_FIT phục vụ H-C1/H-C2.

Trên 17 bài/119 biến thể ở PQ 7,16587, số bài đạt cả năm chỉ số là 14 khi thêm stem, 3 khi thêm nhãn và 2 trước cả hai đối chứng. CI95 có điều kiện của tỷ lệ tương ứng là [58,8% đến 94,1%], [0,0% đến 41,2%] và [0,0% đến 41,2%]. Khi giữ cùng w=0,50, các số đếm là 3, 6 và 2. C3-v35-040 kiểm độc lập 15 hiệu trung bình của C2-166/167. Các số đếm từng bài trong lượt này là kết quả thăm dò của C2. [Số bài và độ phủ ghép PQ](METHOD_DRAFT_v33.md#số-bài-cải-thiện-đồng-thời-về-giọng-và-bản-phối)

## 2026-11-22 — Mức thay đổi khi ghép PQ của đối chứng trên panel vocal

Trước khi tính CI95 mới, C2 giữ bản đầy đủ ở w=0,50 và 17 nguồn/119 biến thể của C2-166. Trong từng lượt nguồn, lấy hiệu ở cùng PQ trừ hiệu ở cùng w cho từng ablation. Phần chênh lệch đo thay đổi do dịch chính đối chứng dọc lưới w khi ghép PQ. Với giọng, cả hai hiệu dùng cùng khoảng cách S vượt sàn của bộ tách và cùng lượt nguồn. Với bản phối, dùng cùng Mel-SSIM và Multi-Mel-SNR. Mỗi chỉ số chọn nghiệm mạnh nhất trong lượt đó. Báo CI95 từ các hiệu ghép trên lượt có giao, cùng số lượt thiếu giao. C3-v35-042 đã khớp 12/12 hiệu theo nhóm lỗi.

Trên panel vocal, dịch bản bỏ stem đến PQ của bản đầy đủ làm lợi thế giọng tăng thêm +2,82 [+1,67 đến +5,51], +2,79 [+1,63 đến +5,43] và +3,61 [+2,17 đến +6,92] điểm phần trăm theo ba bộ tách. Bản bỏ nhãn dịch chiều ngược lại, ba mức thay đổi là −0,27, −0,14 và −0,45 điểm. C2 diễn giải các số này cùng hiệu ở cùng w và độ phủ 9.751/10.000 hoặc 10.000/10.000 lượt. [Bảng ghép trên cùng lượt nguồn](METHOD_DRAFT_v33.md#phần-thay-đổi-khi-ghép-pq-của-đối-chứng)


## 2026-11-22 — Raw KL của hai ablation tại PQ của từng panel

Trước khi đọc hiệu KL ở PQ khớp, C2 giữ điểm đầy đủ w=0,50 và ba quần thể đã dùng cho C2-158/159. Raw KL thấp hơn là thuận lợi. Mỗi lượt lấy lại nguồn chọn giá trị KL thấp nhất ở tất cả nghiệm PQ của chính lưới đối chứng rồi tính raw KL bản đầy đủ trừ giá trị đó. Báo hiệu và CI95 có điều kiện theo đơn vị KL gốc, cùng số lượt giao, số lượt thiếu giao và số nguồn giảm KL ở nghiệm của đường trung bình. So ở cùng w dùng mọi lượt nguồn khi đủ điểm. ViSQOL dùng nghiệm có ViSQOL cao nhất. FAD-CLAP dùng nguyên hiệu ghép ở w=0,50 của C3 theo từng panel. C1 giữ phép kiểm raw KL trước S ở cùng w cho G1.

Ở PQ 7,53381 trên FOCUS 28/140, full trừ bỏ stem có Δ raw KL +82,97 × 10⁻⁶ [CI95 có điều kiện +39,24 đến +199,37] trên 9.537 lượt giao, 5/28 bài giảm KL. Full trừ bỏ nhãn có hiệu −18,74 × 10⁻⁶ [−84,61 đến +223,90] trên 10.000 lượt giao, 21/28 bài giảm KL. Ba CI95 khi thêm stem đều dương trên ba panel. K4 C2-171 đã khớp cả ba tỷ lệ đạt năm chỉ số ở cùng PQ. [Bảng KL và độ phủ](METHOD_DRAFT_v33.md#raw-kl-của-bản-phối-tại-pq-khớp)


## 2026-11-22 — Phần xband đơn trong hiệu chất lượng của hai ablation

C2 giữ điểm đầy đủ w=0,50. Trước khi tính kết quả, C2 đặt hai câu hỏi cho raw KL và ViSQOL. Ở PQ của toàn FOCUS, chín biến thể xband đơn đóng góp bao nhiêu vào hiệu trên 140 biến thể của 28 bài? C2 giữ mẫu số biến thể trong từng bài, dùng cùng nghiệm w cho cả hai phần của từng chỉ số và suy khoảng từ cùng các lượt nguồn. Trên tám bài/chín biến thể xband, hiệu tại PQ riêng của nhóm là bao nhiêu? C2 lấy lại tám bài và ghép lại PQ riêng trong mỗi lượt. Dùng KL thấp nhất và ViSQOL cao nhất của từng đối chứng ở các nghiệm. Báo riêng độ phủ tại w=0,50 và độ phủ đủ lưới. Đếm ba fidelity của xband khi có đủ ViSQOL. FAD-CLAP dùng bảng phân bố theo panel do C3 công bố.

Trên FOCUS ở PQ 7,53381 khi thêm stem, Δ raw KL +82,97 × 10⁻⁶ gồm +34,62 [+3,82 đến +94,01] từ 9 biến thể xband và +48,35 [+17,68 đến +125,28] từ 131 biến thể còn lại. Khoảng của hiệu hai phần chứa 0. Khi thêm nhãn, cả hai khoảng thành phần chứa 0. Ở PQ 7,99359 của riêng xband, CI95 chứa 0 trong cả hai phép so. C2 dùng tên quần thể và đích PQ khi trình bày các số thăm dò này. [Kết quả ở từng đích PQ](METHOD_DRAFT_v33.md#đóng-góp-của-xband-tại-pq-của-toàn-focus)


## 2026-11-22 — Đáp ứng cổng theo nhãn ở checkpoint đã khóa

Trước khi đọc hệ số đã học, C2 giữ checkpoint prompt-vocal và no-prompt của C2-147/C2-150. Với từng vector nhãn của 224 biến thể DEV_FIT, C2 tính g(t)=sigmoid(Wt+b) bằng FP32. Trong cùng checkpoint đầy đủ, so g(t) với g(0) để tách đáp ứng theo nhãn khỏi bias. Đọc thêm cổng hằng của checkpoint no-prompt đã huấn luyện riêng, giữ nhánh stem. Báo độ dịch có dấu và độ dịch tuyệt đối bằng điểm phần trăm của hệ số sigmoid, theo năm tầng và trung bình năm tầng. Trung bình biến thể trong bài trước khi cân đều bài, dùng 10.000 lượt seed 20261120 trên DEV_FIT32, FOCUS và panel vocal. Với bốn lỗi đơn đã khóa, chỉ báo trung bình năm tầng. Ở w=0,50, độ dịch của hệ số đứng trước residual X bằng một nửa độ dịch g. Phép đo mô tả cổng của hai checkpoint trên nhãn đã quan sát.

C2 đã thu đủ 32 nguồn/224 biến thể. Trên 28 nguồn FOCUS/140 biến thể, đáp ứng tuyệt đối theo nhãn của checkpoint đầy đủ là 0,787 điểm phần trăm [CI95 0,742 đến 0,831]. Ở w=0,50, hệ số nhân với residual X dịch tuyệt đối 0,393 điểm [0,371 đến 0,415]. C2 dùng số này để mô tả cơ chế H-C1. Trong cả ba arm, SonicMaster dùng câu hướng dẫn của biến thể để sinh latent chung. C2 gọi đối chứng no-prompt là “bỏ nhãn ở decoder” khi trình bày các hiệu ghép PQ. Phép so chất lượng đầu ra dùng hai ablation đã huấn luyện. [Hai đối chứng cổng và độ phủ từng panel](METHOD_DRAFT_v33.md#đáp-ứng-của-năm-cổng-khi-đưa-nhãn-lỗi-vào-decoder)

## 2026-11-22 — Thay đổi của hiệu phổ khi ghép PQ đối chứng

C2 đã biết các hiệu ở cùng w và cùng PQ từ C2-173. Phép phân tích thăm dò tiếp theo đo mức thay đổi giữa hai cách so trên cùng mẫu nguồn. Giữ bản đầy đủ w=0,50 và hai lưới đối chứng đã khóa. Với từng lượt trong 10.000 lượt lấy mẫu lại theo bài, lấy hiệu tại PQ khớp trừ hiệu tại cùng w của chính lượt đó, theo đơn vị gốc của chỉ số. Chọn KL hoặc LSD thấp nhất và ViSQOL cao nhất của đối chứng trong các nghiệm PQ. Lấy hai phân vị 2,5% và 97,5% trên các lượt có giao và báo số lượt thiếu giao. Nếu đường trung bình thiếu giao, để trống ước lượng điểm và vẫn báo số lượt bootstrap có giao. Ba quần thể là DEV_FIT32, FOCUS và bản phối của các bài có giọng, mỗi quần thể dùng đích PQ của mình. C3-v35-029 hiện đủ raw KL và LSD. Khi C3 giao ViSQOL có thể dùng cùng phép tính trong lượt ghép chất lượng. FAD-CLAP dùng hiệu phân bố ở cùng w đã render.

Trên FOCUS 28/140, việc ghép PQ của đối chứng bỏ stem làm hiệu raw KL tăng thêm +75,73 × 10⁻⁶ [CI95 có điều kiện +38,59 đến +191,82] và hiệu LSD giảm thêm 0,55926 dB [0,32324 đến 1,20783], với 9.537/10.000 lượt có giao. Trước bản bỏ nhãn có đủ 10.000 lượt giao. Khi đó thay đổi raw KL là −25,08 × 10⁻⁶ [−87,63 đến +221,84] và thay đổi LSD là +0,06563 dB [+0,00830 đến +0,43911]. C2 trình bày hai hiệu chỉnh riêng vì chúng đo hai tính chất khác nhau của phổ. C3-v35-045 đã tính lại bốn hàng FOCUS theo C1-158 từ bốn batch gốc, khớp cả CI95 và số lượt giao. [Ba panel và hai đối chứng](METHOD_DRAFT_v33.md#thay-đổi-của-hiệu-phổ-khi-ghép-pq-đối-chứng)

## 2026-11-22 — ViSQOL và PQ theo bài khi bật adapter tại w đã khóa

C3-v35-035 đã phát hành các hiệu ViSQOL, PQ và FAD-CLAP của prompt-vocal so với mốc tắt adapter. C2 dùng trực tiếp các hiệu và CI95 này. Riêng trước khi đếm dấu từng bài, C2 giữ w=0,50 đã khóa và đối chiếu với w=0 của cùng cấu hình. Hai ablation và bản đầy đủ dùng chung PCM ở mốc tắt trên 224 biến thể. Trong mỗi panel, tính hiệu ViSQOL và PQ trên trung bình biến thể của từng bài. Báo số bài tăng ViSQOL và có PQ giảm, số còn lại trong nhóm tăng ViSQOL có PQ bằng hoặc tăng, cùng số bằng PQ. CI95 của mỗi tỷ lệ lấy lại bài có hoàn lại 10.000 lần, seed 20261120, trên đúng các bài có đủ cặp điểm. Nếu chỉ có một bài thì chỉ báo số đếm. Ghi riêng độ phủ của tập được đo. FAD-CLAP lấy hiệu ghép phân bố với mốc w=0 từ bảng C3 theo panel. Câu hỏi này mô tả việc bật trọn cấu hình. Hiệu của từng nhánh vẫn lấy từ full trừ đối chứng đang bật ở cùng w hoặc PQ.

Trên FOCUS 28/140, FAD-CLAP của prompt-vocal w=0,50 trừ S là −0,03703, trừ mốc tắt w=0 là +0,01490 [CI95 −0,01995 đến +0,04045]. C3 đã công bố trực tiếp w=0 trừ S là −0,05193 [−0,07717 đến −0,02179]. ViSQOL bản đầy đủ trừ mốc tắt là +0,13161 MOS-LQO [+0,09404 đến +0,16925]. C2 ghi tên waveform tham chiếu cùng mỗi hiệu. [Các mức w và ba panel](METHOD_DRAFT_v33.md#chất-lượng-khi-bật-adapter-so-với-mốc-w0)

Lượt CPU C2 ghi nhận 26/28 bài FOCUS tăng ViSQOL ở w=0,50 so với mốc tắt [CI95 của tỷ lệ 82,1% đến 100,0%]. Có 19/28 tăng ViSQOL và giảm PQ [50,0% đến 85,7%], 7/28 tăng cả hai [10,7% đến 42,9%]. Trên 17 bài có giọng, hai nhóm sau có 15/17 và 1/17 bài. Số gộp riêng từng chỉ số và số bài tăng đồng thời trả lời hai câu hỏi khác nhau. [Tỷ lệ theo từng panel](METHOD_DRAFT_v33.md#visqol-và-pq-trên-cùng-bài-khi-bật-bản-đầy-đủ)

## 2026-11-22 — ViSQOL của điểm đã khóa trước cả hai ablation ở cùng PQ

Trước khi C3 phát hành ViSQOL ở các mức w dương của hai ablation, C2 giữ w=0,50 của bản đầy đủ, hai lưới năm mức w và 10.000 lượt lấy mẫu lại theo bài của C3, seed 20261120. Trên từng lượt, tìm ViSQOL cao nhất tại mọi nghiệm PQ của từng đối chứng, rồi lấy hiệu nhỏ hơn trong hai hiệu full trừ đối chứng. CI95 của hiệu này dùng các lượt cả hai lưới cùng có giao. Đếm số lượt hiệu dương trên mẫu số 10.000, đồng thời ghi bốn trường hợp giao cả hai, chỉ bỏ nhãn, chỉ bỏ stem, thiếu cả hai. Khi đủ PQ nhưng thiếu ViSQOL, chỉ công bố độ phủ PQ và để trống hiệu chất lượng. Dùng PQ riêng của DEV_FIT32, FOCUS, panel có giọng và nhóm xband đơn khi C3 giao bảng biến thể. FAD-CLAP tiếp tục dùng hai hiệu phân bố ghép mà C3 đo tại cùng w. Phép so chung có cùng định nghĩa với đối chứng ViSQOL của E3 vòng một. [Cách ghép nhiều nghiệm](learn/visqol_matched_controls.md)

## 2026-11-22 — Độ phủ PQ chung trước khi nhận ViSQOL của hai đối chứng

Dùng riêng PQ trong bản C3-v35-029 để xác định khi nào cả hai đối chứng có thể so ở cùng PQ với prompt-vocal w=0,50. Trên DEV_FIT32, FOCUS, panel có giọng và xband đơn, mỗi tập dùng đích PQ và trung bình theo bài của chính nó. Trong 10.000 lượt lấy lại bài với seed 20261120, đếm riêng các lượt giao cả hai lưới, chỉ một lưới và thiếu cả hai. Với từng đối chứng, ghi mọi khoảng nghiệm trên đường trung bình, số lượt có một hoặc nhiều khoảng nghiệm rời nhau và CI95 có điều kiện của w nhỏ nhất và lớn nhất trong các lượt có giao. Hai đoạn chạm nhau tại một nút thuộc cùng một khoảng nghiệm. Các số này mô tả miền so sánh cho ViSQOL. Hiệu ViSQOL và FAD-CLAP của hai đối chứng sẽ dùng điểm C3 phát hành.

Trên FOCUS 28 nguồn/140 biến thể, 9.537 lượt có giao chung. Trên xband đơn 8/9, có 5.946 lượt giao chung, 177 chỉ bỏ nhãn, 3.381 chỉ bỏ stem và 496 thiếu cả hai. Hai nghiệm trung bình của bản bỏ nhãn là 0,49824 và 0,50045, của bản bỏ stem là 0,28439 và 0,58365. C2 giữ mọi nghiệm cho phép so ViSQOL ở bước sau. [Bốn panel và CI95 có điều kiện theo bài](../../../outputs/lanes/c2/jobs/c2-v34-r2-pq-support32-r1/collected/round2-pq-support/pq_support.csv)

## 2026-11-22 — ViSQOL sau khi đủ cả hai lưới đối chứng

Áp phép so đã ghi trước ở w=0,50 cho 10.000 lượt bài, seed 20261120, từ bản C3 357529f1cc. Trên 28 bài/140 biến thể FOCUS, hiệu trước đối chứng mạnh hơn là +0,00349 MOS-LQO [CI95 có điều kiện +0,00134 đến +0,00604], với 9.498 lượt thắng cả hai và 9.537 lượt giao. Trên tám bài/chín biến thể xband đơn, hiệu là +0,00088 [−0,03746 đến +0,01848], với 2.736 lượt thắng cả hai và 5.946 lượt giao. Phần so đồng thời thuộc C2 thăm dò. Sáu hiệu trước từng đối chứng trên ba panel lớn đã được C3 tính lại từ điểm gốc. [Hiệu ghép và độ phủ](METHOD_DRAFT_v33.md#visqol-của-bản-đầy-đủ-so-với-hai-đối-chứng-vòng-hai)

Theo C1-160, C3 đã tính lại hai phần thay đổi ViSQOL khi ghép PQ trên cùng lượt bài FOCUS. CI95 của phần tăng thêm trước bản bỏ stem nằm trên 0. Trước bản bỏ nhãn, CI95 của phần thay đổi chứa 0. [Hai hiệu chỉnh và bằng chứng kiểm độc lập](METHOD_DRAFT_v33.md#visqol-của-bản-đầy-đủ-so-với-hai-đối-chứng-vòng-hai)

## 2026-11-22 — FAD-CLAP của hai đối chứng tại w đã render

C2 dùng trực tiếp sáu hiệu FAD của C3-v35-047 tại d3b511db92. Trên FOCUS 28 bài/140 biến thể, ở cùng w=0,50, thêm stem làm FAD-CLAP thay đổi +0,00592 [CI95 −0,00025 đến +0,01178] và thêm nhãn làm thay đổi −0,00195 [−0,00551 đến +0,00058]. Cả hai CI95 chứa 0. Trên toàn DEV_FIT32, FAD-CLAP tăng +0,00593 [+0,00215 đến +0,01037] khi thêm stem, cùng điểm vận hành cho ViSQOL tăng +0,01693 MOS-LQO [+0,01054 đến +0,02423]. C3 đã tính lại cả sáu hiệu FAD và CI95 từ các vector gốc trên 10.000 lượt ghép theo bài. [Sáu hiệu cùng w và cách đọc dấu](METHOD_DRAFT_v33.md#fad-clap-của-hai-đối-chứng-ở-cùng-cường-độ)

## 2026-11-22, 18:56 UTC — Ưu tiên bản phối chất lượng khi có phiên GPU

Trong hai giờ kể từ bàn giao s004, C2 có thêm 0 bản phối và 0 phép đo chất lượng. Cả s005 v1 và fixture selector-dev4 v1 vẫn xếp hàng trên doanemily. Ô transfer C3 của CLAIMS_MAP hiện có 80/160 bản phối H-C1. Trên SonicMaster, gói đã chuẩn bị cho 24 bài là 168 biến thể × 3 bộ tách, đã giao 0/504. Theo C1-180, phiên hợp lệ kế tiếp chạy chính gói này trên PR5 chất lượng v1. [Gói 504 khóa](../../../outputs/lanes/c2/jobs/c2-v35-selector-val24-r1/manifest.json)

C3-VAL24-TIMING-ISSUED-R2-C2 xác nhận upstream của phép đo C1-181 đã được nộp trên cementtttt ở v1. C3 sẽ giao manifest và checksum sau khi kiểm hai T4 vật lý, hai thiết bị CUDA và hoàn tất các hàng. Nếu phép kiểm dừng trước PR5, số hàng đo là 0 và thời gian toàn bộ pipeline còn thiếu. Nguồn chấm chất lượng tiếp tục là 168 hàng đã phát hành trên vanthinhh. [Thiết kế SonicMaster VAL](../../../../research-v5-panel/docs/v35/sonic_val/README.md)
