# Validation machine-listening — chưa có adopted pair

16/11/2026: Qwen pilot COMPLETE80calls/4sources,0/80validJSON; memory feasible nhưng schema FAIL, không chạy full và không adopted. Evidence: machine-listener-pilot-r1/collected/machine-listener/result.json, raw verdicts và manifest hashes. Các rows v2 phía dưới vẫn chờ slot CPU.

Cập nhật 2026-11-16T01:16:40.389261+00:00. Đã kiểm các kết quả dưới đây; full v2 chưa chạy. Không có human listening.

| Code | Ear / version | Substrate | n paired | AUC medium [CI95] | Swap | Self FA | Harmless FA | Verdict / thiếu |
|---|---|---|---:|---|---:|---:|---:|---|
| E1 | pYIN_microvariation v1 | C | 4 | 0.8750 [0.75, 1.0] | 1.0000 | 0.0000 | 0.0556 | UNVALIDATED — pilot4/controls thiếu |
| E1 | pYIN_microvariation v1 | Cv | 4 | 0.8125 [0.75, 1.0] | 1.0000 | 0.0000 | 0.0556 | UNVALIDATED — pilot4/controls thiếu |
| E9 | cepstrum_2040 v1 | C | 40 | 1.0000 [1.0, 1.0] | 1.0000 | 0.0000 | 0.0500 | UNVALIDATED — synthetic gate PASS; chưa independent pair/confusion |
| E9 | cepstrum_2040 v1 | Cv | 40 | 1.0000 [1.0, 1.0] | 1.0000 | 0.0000 | 0.2950 | UNVALIDATED — synthetic gate PASS; chưa independent pair/confusion |
| E1 | primary_DSP v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E1 | primary_DSP v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E1 | ViSQOL_shared_headroom v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E1 | ViSQOL_shared_headroom v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E2 | primary_DSP v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E2 | primary_DSP v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E2 | ViSQOL_shared_headroom v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E2 | ViSQOL_shared_headroom v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E3 | primary_DSP v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E3 | primary_DSP v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E3 | ViSQOL_shared_headroom v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E3 | ViSQOL_shared_headroom v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E4 | primary_DSP v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E4 | primary_DSP v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E4 | ViSQOL_shared_headroom v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E4 | ViSQOL_shared_headroom v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E5 | primary_DSP v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E5 | primary_DSP v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E5 | ViSQOL_shared_headroom v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E5 | ViSQOL_shared_headroom v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E6 | primary_DSP v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E6 | primary_DSP v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E6 | ViSQOL_shared_headroom v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E6 | ViSQOL_shared_headroom v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E7 | primary_DSP v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E7 | primary_DSP v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E7 | ViSQOL_shared_headroom v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E7 | ViSQOL_shared_headroom v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E8 | primary_DSP v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E8 | primary_DSP v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E8 | ViSQOL_shared_headroom v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E8 | ViSQOL_shared_headroom v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E9 | primary_DSP v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E9 | primary_DSP v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E9 | ViSQOL_shared_headroom v2 | C | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |
| E9 | ViSQOL_shared_headroom v2 | Cv | 0 observed /40 planned | pending | pending | pending | pending | UNVALIDATED — package PREPARED |

**Adopted ears/pairs: chưa có.** E7 không ghép ViSQOL mono thành pair spatial. Intelligibility, muted-instrument subcode, E10 music validation còn thiếu; không suy E5click sang buzz/clipping.
E1v1 evidence: outputs/v25/jobs/t5-focus-e1-pilot-r1/collected/focused-detector; E9v1 evidence: t5-focus-e9-validation-r1. Fixtures8PASS chỉ kiểm logic, không xác nhận tai.
Protocolv2: MACHINE_LISTENING_PROTOCOL_v2.md; learn/EARS_V2.md. Gate giữ nguyên AUC≥.85,swap≥.90,selfFA≤.10 và≥40validpaired sources cảC/Cv; threshold C-harmless95%. Full table phải báo hit@10%FPR/confusion vànvalid trướcadoption.
SauTRAIN, W2 còn cầnagreement khácfamily κ≥.40 hoặcSpearman≥.50; noadoptedpair→presentNA. Cv-only firing chỉgáncodec khihaiadoptedears đồngý; không thayτ từCv hoặcTEST.
