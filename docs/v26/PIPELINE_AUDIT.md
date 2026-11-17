# Audit inference SonicMaster — bảng bằng chứng

Đã kiểm và giả định được tách trong từng hàng. Chưa có verdict v26 mới; INCONCLUSIVE dưới đây là trạng thái bằng chứng hiện tại, không phải kết quả chạy âm tính.

| Finding | Code evidence | Cơ chế / phép thử | Verdict | Hiệu ứng và CI95 | Runtime |
|---|---|---|---|---|---|
| K1 đã có: chunk dư | `outputs/v25/provenance/upstream/infer_single.py:113–124` | TRAIN12, paired S_on/S_off, tail20–30s | INCONCLUSIVE theo gate tổng cũ; hai metric có CI khác0 | S_off−S_on: PQ−0,2931 [−0,4689;−0,1402]; ViSQOL−0,1660 [−0,2269;−0,1127]. Kế thừa `docs/v25/K1_SKIPCHUNK.md`, không chạy lại | Xem trace K1; replication v26 chưa chạy |
| K4 microscope | `scripts/v26/k4_contract.py`, scorer ghim trong `k4_worker.py` | Archived TRAIN16, native/context/NA, 2048 grid, raw/aligned | INCONCLUSIVE — bốn CPU scorer đang chạy | Chưa có số; không coi context10s là native1s/block score | Chưa có |
| K1+ replication/long proxy | engine `core.py:64–111` | Fresh64 đã khóa; pilot16 và proxy90s16 inference COMPLETE, metadata hash PASS | INCONCLUSIVE — đang chấm | Không suy gain full-song từ proxy; chưa có pilot gate; scale/FAD merge fixtures17/17 Kaggle PASS | Pilot worker242,294s; long worker602,039s, gồm setup; chưa CI runtime |
| K6 pooled reference | upstream `official_model.py:421–430,524–531` | Oracle pilot16/64 arms COMPLETE; identity hai GPU PASS; deployable gate fixtures8/8 Kaggle PASS | INCONCLUSIVE — đang chấm oracle; chưa input/self-ref | Zero có trong training; headroom chưa scored | Worker311,605s, gồm setup; chưa CI runtime |
| K2 clamp | upstream `infer_single.py:165–170` | Pilot16/128 arms COMPLETE,153 metadata hashes PASS, hard identity single/loop trên hai GPU maxdiff0 | INCONCLUSIVE — bốn CPU packages chuẩn bị, chưa scorer result | E3/E5 mô tả không phải validated crackle label; chưa gate | Worker759,670s, gồm setup/checks/carry diagnostics; chưa CI runtime |
| K3 decode support | upstream `infer_single.py:129–163`; trace K1 | Pad8 zero/reflect; common/full support, primary full last3s context | INCONCLUSIVE — pilot16 COMPLETE, identity/shape PASS; scorers PREPARED | Pad8→646→1323008 đã đo trên hai GPU; lợi ích chất lượng chưa scored | Chưa có |
| K5 timestep mesh | upstream `official_model.py:444–497,563–586`; `official_utils.py:15–47` | Uniform10 so với train-density quantiles và mirror, cùng10NFE; tám numerical fixtures Kaggle PASS,3 metadata hashes PASS | INCONCLUSIVE — chưa inference; batch2 C-stage p0 có127/128 eligible, T6p2 đã submit, C-stage p3 đang chạy | Uniform fixture bitwise PASS; batch2 T6 p0/p1 COMPLETE và hash verified; GPU identity chưa chạy. Khác phân bố không tự chứng minh defect; không thêm Euler update tại0 | Fixture0,278s CPU; chưa runtime inference |
| K7 stitching | engine `core.py:81–111` | Sau K1+: waveform/latent overlap, carry | INCONCLUSIVE — learn note đã đọc code/paper, chưa cohort/inference | Latent grid cần matched waveform control vì stride không chia hết2048 | Chưa có |

Tất cả nhãn tự động; không human listening. F8 chưa được duyệt; official test/panel192 không dùng để chọn phương pháp. Các gate WIN/KILL xác nhận theo REQUEST §5.1 giữ nguyên.
