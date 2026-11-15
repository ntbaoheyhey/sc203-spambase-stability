# Trạng thái SonicMaster v25
Cập nhật UTC: 2026-11-15T12:08:17.088179+00:00
Trạng thái: IN_PROGRESS
## Tiếp tục v25d 20261115T120814Z
1. Đã rà47 tracked changes;29 log/snapshot cũ chuyển nguyên vẹn tới .qa/v25_unreviewed_20261115T120814Z/; legacy science giữ nguyên.
2. CPU design-checks-r1 có4 output hash đúng: FAD10/16PASS, maxdiff5.080985e−5; ngoại suy A22.044816T4-h (chưa pilot).
3. Báo cáo A và16 registryrows khớp kết quả: commit; không tính ngoại suy là inference đã chạy.
4. Sửa adapter FAD và gói r2 PREPARED giữ để hoàn tất; chưa submit, chưa tuyên bốPASS.
5. REQUEST thay nguyên văn v25d; kế thừa DONE, không chạy lại; pull và S1–S3 tiếp theo.
STOP đã lưu tại BLOCKED.md và gỡ: resolved by user 2026-11-15 14:05.
T0 DONE: parity 32/32 PASS, throughput 200/mode; pinned precision64 COMPLETE; EXACT vẫn mặc định.
Inventory rerun có kết quả trong provenance; COLLABORATION API HTTP 500, PROFILE/MY fallback có đếm owner/shared.
Không mở nội dung dataset ngoài SC203; không truy cập thư mục ZAIC; không dùng tài khoản ngoài tám tên.
Nhánh: research-v5-panel; S1 supersede v24 commit 2264b01fb2; S1–S3/WP2/source push cb2168611c.
Đã kiểm repo private, pull --ff-only up-to-date, không STOP ở root SC203/worktree.
Disk: 143066677248bytes free; audit mới; không xóa/audio download.
Download audio/model trên Mac tiếp tục khóa; tổng download cũ toàn dự án chưa xác minh <60 GB.
Đã kế thừa metadata 1000 clean/7000 items và rule vocal docs/v24/VOCAL_LABELS.md.
T6: test1000 DONE; train198 đã thu/hash-checked:119vocal/57no_vocal/22ambiguous; đủ K1/A.
Đã tìm hai notebook SpeedUp tại Downloads/SonicMaster_SkipChunk_Study; worker src/v25/engine/upstream_boost.py.
Đã đọc quota tám tài khoản; provenance/*_inventory.json. Quota phải đọc lại trước GPU.
Registry1829rows; thêm198T6 train+18K0; tất cả stems/audio private Kaggle.
L0: DONE, six files pushed; 21 literature sources, six case studies, 12 initial ideas; R3 examples pending.
T0: EXACT 2.755072 s/item; APPROX 0.926122 s/item; ΔViSQOL −0.049055 [−0.106971,−0.005363].
K0: K0_PROVENANCE.md có source/settings của ba bộ; chưa nối tới Table 1/~100 clip nghe.
Ưu tiên v25d: K0 → K1 kit → T8/T5/FAD → A pilot và full sweep32T4-h → W/R.
Tái dùng Phase R, fgd-dev, run1400; không train/tune restoration; FGD/DFT/F0/F1 FROZEN.
R1/R2/R3; giả định 30 phút/người/ngày; kit chưa phát, chưa cần nhãn.
CSV sau này: /Users/bao/Documents/ChatGPT/sc203/labels_v24/v25/.
Inventory: 8 PROFILE/MY + explicit shared attempts; COLLABORATION HTTP500, shared dataset owner counts 0.
T1/T2/T3: DONE synthetic acceptance 15/15 tests; lag sai số 0; pinned identical Mel-SSIM=1; TOOLKIT.md.
T7: helper nhập manifest đã dùng cho 1000 run; fixture CPU t7-registry-r1 PASS; T7 DONE.
K1: cohort12train/24clips đã khóa SHA416abaa9;6vocal/6no_vocal; stageCPU COMPLETE/hash; inference4arms QUEUED/private; scoringCPU đã viết.
T4 r4 ERROR ở locator form sau offline/audio checks; private ZIP+checklist LISTENING_KIT.md, chờ R1~5phút; không r5.
K0:5600header/hash+scorerinputs đã nối;20/20CPU staged;mnh5 COMPLETE corrEXACTmin.999999996;lq4 COMPLETE;2owner QUEUED; Table1 UNRESOLVED.
Train staging r3 COMPLETE:198eligible/200;T6 COMPLETE và nhập198registryrows;không fallback.
T5: pilot7/7PASS; khóa40vocaltrain độc lậpK1; Cv/stems FP32 đã đóng gói; assetsr1 ERROR bootstrapexecv/mkdir;r2 sửa;5/5featurefixtures PASS; AUC chưa chạy.
T8 parity50 QUEUED/private, cap1800s; pinned vẫn mặc định.
A:learn/H-A1–7/cohort64 khóa(32vocal/32no_vocal); CPU staging RUNNING/private; 22OFAT+40joint đã khóa; CPU cost/FAD COMPLETE;ước tính22.045T4-h;user duyệt32T4-h,pilot trước sweep.
