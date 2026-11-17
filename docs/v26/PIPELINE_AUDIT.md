# Audit inference SonicMaster — bảng bằng chứng

Đã kiểm và giả định được tách trong từng hàng. Chưa có verdict v26 mới; INCONCLUSIVE dưới đây là trạng thái bằng chứng hiện tại, không phải kết quả chạy âm tính.

| Finding | Code evidence | Cơ chế / phép thử | Verdict | Hiệu ứng và CI95 | Runtime |
|---|---|---|---|---|---|
| K1 đã có: chunk dư | `outputs/v25/provenance/upstream/infer_single.py:113–124` | TRAIN12, paired S_on/S_off, tail20–30s | INCONCLUSIVE theo gate tổng cũ; hai metric có CI khác0 | S_off−S_on: PQ−0,2931 [−0,4689;−0,1402]; ViSQOL−0,1660 [−0,2269;−0,1127]. Kế thừa `docs/v25/K1_SKIPCHUNK.md`, không chạy lại | Xem trace K1; replication v26 chưa chạy |
| K4 microscope | `scripts/v26/k4_contract.py`, scorer ghim trong `k4_worker.py` | Archived TRAIN16, native/context/NA, 2048 grid, raw/aligned | INCONCLUSIVE — mới khóa/prereg | Chưa có số; không coi context10s là native1s/block score | Chưa có |
| K1+ replication/long proxy | engine `core.py:64–111` | Fresh64 sau T6; official/fix/single; proxy vì thiếu contiguous intervals | INCONCLUSIVE — fresh64 đã khóa, pilot16 đang staging | Không suy gain full-song từ proxy cũ | Chưa có |
| K6 pooled reference | upstream `official_model.py:421–430,524–531` | Zero/oracle/input/self-ref; TRAIN-only | INCONCLUSIVE — cohort riêng64 đã khóa, oracle pilot16 đang staging | Zero có trong training; headroom chưa đo | Chưa có |
| K2 clamp | upstream `infer_single.py:165–170` | Đếm over-range trước clamp/carry; hard/scale/soft | INCONCLUSIVE — chưa triển khai | Chưa có | Chưa có |
| K3 decode support | upstream `infer_single.py:129–163`; trace K1 | Pad tới multiple2048; tail0,5s | INCONCLUSIVE — chưa triển khai | Shortfall2040 đã kiểm; lợi ích pad chưa đo | Chưa có |
| K5 entrypoints/conditioning | upstream `inference_ptload_batch.py:277–292`; `official_model.py:389` | Empty text/100steps; verified mismatches trước test | INCONCLUSIVE — chưa thử | Comment timestep sai không chứng minh Euler thiếu update; không mở test từ suy luận đó | Chưa có |
| K7 stitching | engine `core.py:81–111` | Sau K1+: waveform/latent overlap, carry | INCONCLUSIVE — chưa triển khai | Chưa có | Chưa có |

Tất cả nhãn tự động; không human listening. F8 chưa được duyệt; official test/panel192 không dùng để chọn phương pháp. Các gate WIN/KILL xác nhận theo REQUEST §5.1 giữ nguyên.
