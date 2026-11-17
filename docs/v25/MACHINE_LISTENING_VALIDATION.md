# Validation machine-listening — bảng hiện hành

Cập nhật 2026-11-17T01:14:38.896964+00:00. Đã kiểm từ manifest/hash; không có human listening. V1 dưới đây là lịch sử, không dùng làm ngưỡng W2 v2.

Ô “chưa có tổng hợp” nghĩa là chưa có thống kê validation đầy đủ đã kiểm hash; không phải số lượng raw records hoặc checkpoint đã thu. Kết quả continuation từng phần chưa đủ để xét adoption.

| Domain | Code | Ear / version | Substrate | n paired | AUC medium [CI95] | Swap | Self FA | Harmless FA | Verdict / thiếu |
|---|---|---|---|---:|---|---:|---:|---:|---|
| vocal | E1 | pYIN_microvariation v1 | C | 4 | 0.8750 [0.75, 1.0] | 1.0000 | 0.0000 | 0.0556 | UNVALIDATED — pilot4/controls thiếu |
| vocal | E1 | pYIN_microvariation v1 | Cv | 4 | 0.8125 [0.75, 1.0] | 1.0000 | 0.0000 | 0.0556 | UNVALIDATED — pilot4/controls thiếu |
| vocal | E9 | cepstrum_2040 v1 | C | 40 | 1.0000 [1.0, 1.0] | 1.0000 | 0.0000 | 0.0500 | UNVALIDATED — synthetic gate PASS; chưa independent pair/confusion |
| vocal | E9 | cepstrum_2040 v1 | Cv | 40 | 1.0000 [1.0, 1.0] | 1.0000 | 0.0000 | 0.2950 | UNVALIDATED — synthetic gate PASS; chưa independent pair/confusion |
| vocal | E1 | primary_DSP v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E1 | primary_DSP v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E1 | ViSQOL_shared_headroom v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E1 | ViSQOL_shared_headroom v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E2 | primary_DSP v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E2 | primary_DSP v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E2 | ViSQOL_shared_headroom v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E2 | ViSQOL_shared_headroom v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E3 | primary_DSP v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E3 | primary_DSP v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E3 | ViSQOL_shared_headroom v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E3 | ViSQOL_shared_headroom v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E4 | primary_DSP v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E4 | primary_DSP v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E4 | ViSQOL_shared_headroom v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E4 | ViSQOL_shared_headroom v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E5 | primary_DSP v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E5 | primary_DSP v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E5 | ViSQOL_shared_headroom v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E5 | ViSQOL_shared_headroom v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E6 | primary_DSP v2 | C | 40 | 1.0000 [1.0000, 1.0000] | 1.0000 | 0.0000 | 0.0500 | FAILED — Cv:harmless_false_alarm_rate_outside_locked_gate |
| vocal | E6 | primary_DSP v2 | Cv | 40 | 0.8894 [0.8313, 0.9531] | 1.0000 | 0.0000 | 0.1100 | FAILED — Cv:harmless_false_alarm_rate_outside_locked_gate |
| vocal | E6 | ViSQOL_shared_headroom v2 | C | 40 | 1.0000 [1.0000, 1.0000] | 1.0000 | 0.0000 | 0.0500 | FAILED — worker_TRAIN_gate_not_passed; Cv:auc_outside_locked_gate |
| vocal | E6 | ViSQOL_shared_headroom v2 | Cv | 40 | 0.5825 [0.5400, 0.6375] | 1.0000 | 0.0000 | 0.0800 | FAILED — worker_TRAIN_gate_not_passed; Cv:auc_outside_locked_gate |
| vocal | E7 | primary_DSP v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E7 | primary_DSP v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E7 | ViSQOL_shared_headroom v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E7 | ViSQOL_shared_headroom v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — CANCEL_ACKNOWLEDGED |
| vocal | E8 | primary_DSP v2 | C | 40 | 1.0000 [1.0000, 1.0000] | 1.0000 | 0.0000 | 0.0500 | ADOPTED — TRAIN gate PASS; chưa W2 agreement |
| vocal | E8 | primary_DSP v2 | Cv | 40 | 1.0000 [1.0000, 1.0000] | 1.0000 | 0.0000 | 0.0900 | ADOPTED — TRAIN gate PASS; chưa W2 agreement |
| vocal | E8 | ViSQOL_shared_headroom v2 | C | 40 | 1.0000 [1.0000, 1.0000] | 1.0000 | 0.0000 | 0.0500 | FAILED — worker_TRAIN_gate_not_passed; Cv:auc_outside_locked_gate |
| vocal | E8 | ViSQOL_shared_headroom v2 | Cv | 40 | 0.4894 [0.4713, 0.4875] | 1.0000 | 0.0000 | 0.0800 | FAILED — worker_TRAIN_gate_not_passed; Cv:auc_outside_locked_gate |
| vocal | E9 | primary_DSP v2 | C | 40 | 1.0000 [1.0000, 1.0000] | 1.0000 | 0.0000 | 0.0500 | ADOPTED — TRAIN gate PASS; chưa W2 agreement |
| vocal | E9 | primary_DSP v2 | Cv | 40 | 1.0000 [1.0000, 1.0000] | 1.0000 | 0.0000 | 0.0650 | ADOPTED — TRAIN gate PASS; chưa W2 agreement |
| vocal | E9 | ViSQOL_shared_headroom v2 | C | 40 | 1.0000 [1.0000, 1.0000] | 1.0000 | 0.0000 | 0.0500 | FAILED — worker_TRAIN_gate_not_passed; Cv:auc_outside_locked_gate |
| vocal | E9 | ViSQOL_shared_headroom v2 | Cv | 40 | 0.8163 [0.7619, 0.8831] | 1.0000 | 0.0000 | 0.0800 | FAILED — worker_TRAIN_gate_not_passed; Cv:auc_outside_locked_gate |
| no_vocal | E2 | primary_DSP v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E2 | primary_DSP v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E2 | ViSQOL_shared_headroom v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E2 | ViSQOL_shared_headroom v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E3 | primary_DSP v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E3 | primary_DSP v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E3 | ViSQOL_shared_headroom v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E3 | ViSQOL_shared_headroom v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E4 | primary_DSP v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E4 | primary_DSP v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E4 | ViSQOL_shared_headroom v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E4 | ViSQOL_shared_headroom v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E5 | primary_DSP v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E5 | primary_DSP v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E5 | ViSQOL_shared_headroom v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E5 | ViSQOL_shared_headroom v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E6 | primary_DSP v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E6 | primary_DSP v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E6 | ViSQOL_shared_headroom v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E6 | ViSQOL_shared_headroom v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E7 | primary_DSP v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E7 | primary_DSP v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E7 | ViSQOL_shared_headroom v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E7 | ViSQOL_shared_headroom v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E8 | primary_DSP v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E8 | primary_DSP v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E8 | ViSQOL_shared_headroom v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E8 | ViSQOL_shared_headroom v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E9 | primary_DSP v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E9 | primary_DSP v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E9 | ViSQOL_shared_headroom v2 | C | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| no_vocal | E9 | ViSQOL_shared_headroom v2 | Cv | chưa có tổng hợp /40 dự kiến | pending | pending | pending | pending | UNVALIDATED — NOT_PACKAGED |
| vocal | EINT | Whisper_CER v2 | C | 4 | 1.0000 [1.0000, 1.0000] | 0.9792 | 0.0000 | 0.0000 | UNVALIDATED — pilot_is_not_full_validation; worker_TRAIN_gate_not_passed; incomplete_TRAIN_harmless_calibration; C:fewer_than_40_valid_sources; Cv:fewer_than_40_valid_sources; Cv:auc_outside_locked_gate; Cv:order_swap_consistency_outside_locked_gate; Cv:harmless_false_alarm_rate_outside_locked_gate |
| vocal | EINT | Whisper_CER v2 | Cv | 2 | 0.5000 [0.0000, 1.0000] | 0.6731 | 0.0000 | 0.2000 | UNVALIDATED — pilot_is_not_full_validation; worker_TRAIN_gate_not_passed; incomplete_TRAIN_harmless_calibration; C:fewer_than_40_valid_sources; Cv:fewer_than_40_valid_sources; Cv:auc_outside_locked_gate; Cv:order_swap_consistency_outside_locked_gate; Cv:harmless_false_alarm_rate_outside_locked_gate |
| vocal | EINT | ViSQOL_shared_headroom v2 | C | 4 | 1.0000 [1.0000, 1.0000] | 1.0000 | 0.0000 | 0.0500 | UNVALIDATED — pilot_is_not_full_validation; worker_TRAIN_gate_not_passed; incomplete_TRAIN_harmless_calibration; C:fewer_than_40_valid_sources; Cv:fewer_than_40_valid_sources; Cv:auc_outside_locked_gate |
| vocal | EINT | ViSQOL_shared_headroom v2 | Cv | 4 | 0.6875 [0.6875, 1.0000] | 1.0000 | 0.0000 | 0.1000 | UNVALIDATED — pilot_is_not_full_validation; worker_TRAIN_gate_not_passed; incomplete_TRAIN_harmless_calibration; C:fewer_than_40_valid_sources; Cv:fewer_than_40_valid_sources; Cv:auc_outside_locked_gate |
| vocal | E2m | primary_DSP v2 | C | 40 | 1.0000 [1.0000, 1.0000] | 1.0000 | 0.0000 | 0.0500 | ADOPTED — TRAIN gate PASS; chưa W2 agreement |
| vocal | E2m | primary_DSP v2 | Cv | 40 | 0.9487 [0.8850, 0.9944] | 1.0000 | 0.0000 | 0.0950 | ADOPTED — TRAIN gate PASS; chưa W2 agreement |
| vocal | E2m | ViSQOL_shared_headroom v2 | C | 40 | 1.0000 [1.0000, 1.0000] | 1.0000 | 0.0000 | 0.0500 | FAILED — worker_TRAIN_gate_not_passed; Cv:auc_outside_locked_gate |
| vocal | E2m | ViSQOL_shared_headroom v2 | Cv | 40 | 0.6181 [0.5725, 0.6787] | 1.0000 | 0.0000 | 0.0800 | FAILED — worker_TRAIN_gate_not_passed; Cv:auc_outside_locked_gate |
| not validated | E10 | drift family | C | 0/40 | pending | pending | pending | pending | UNVALIDATED — chỉ fixtures, chưa music validation |
| not validated | E10 | drift family | Cv | 0/40 | pending | pending | pending | pending | UNVALIDATED — chỉ fixtures, chưa music validation |

**Tai qua TRAIN gate:** {"E8": ["primary_DSP"], "E9": ["primary_DSP"], "E2m": ["primary_DSP"]}
**Cặp đủ điều kiện chuyển W2 trên vocal-source domain:** chưa có.
**Cặp đủ điều kiện chuyển W2 trên no-vocal:** chưa có.
Không suy cohort vocal sang no-vocal. E1 không áp dụng cho no-vocal; E7 không ghép mono ViSQOL thành pair spatial.

E2m full: giữ 280 pilot records; 36 nguồn còn lại theo 6 shards. Trạng thái hiện hành: {'COMPLETE': 6}. Chỉ aggregate đủ 40 nguồn đã COMPLETE và kiểm hash mới xét adoption; không gộp AUC/ngưỡng theo shard.

Qwen pilot COMPLETE: 80 calls/4 sources, 0 JSON hợp lệ; không chạy full hoặc sửa prompt. Evidence: `machine-listener-pilot-r1/collected/machine-listener/`.
ASR pilot có 200 keys; corrected EOS analysis có 4/4 fixtures PASS, 164/200 CER hợp lệ và 36 capped. Chưa đủ feasibility/full40; không tăng cap hoặc thay nguồn. Giữ raw records/validation.
Gate v25k: AUC medium ≥ 0,85; swap ≥ 0,90; identical và harmless FA ≤ 10%, ít nhất 40 paired sources trên cả C/Cv và đủ controls. Worker verdict gốc được giữ; review adoption kiểm thêm điều kiện harmless đã nêu trong v25k. Không đổi ngưỡng hoặc phép đo.
W2 dùng ngưỡng percentile 95 của C harmless đã khóa; agreement khác family κ ≥ 0,40 hoặc Spearman ≥ 0,50. Cv-only presence chỉ gán codec khi hai tai adopted cùng đồng ý; còn lại NA.
Nguồn: `MACHINE_LISTENING_PROTOCOL_v2.md`, `learn/EARS_V2.md`; per-job hashes trong manifest. Bảng chi tiết: `outputs/v25/ear_validation_table.json`.
