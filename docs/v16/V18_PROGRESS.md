# v18 progress

| Checked UTC | Step | Count / rate / ETA | Errors or blockers |
|---|---|---|---|
| 2026-11-09T23:10:10Z | Retention recovery running | 8/72 retained at 23:09:40Z; rate not stable enough for a reliable ETA | No new failure; wrapper/controller/worker alive and registered; prereg committed, freeze pending, test blinded. |
| 2026-11-09T23:06:39Z | Preregistration committed; retention repair ready | 150/150 final indexes; 0/72 retained; original 21524 intents / 21521 results unchanged | Missing collection parent diagnosed; 3 generated-audio controls PASS after portable-fixture correction. One retention-recovery launch next; test remains blinded. |
| 2026-11-09T23:02:51Z | Steps 2–4 complete; selection report committed; retention running | 150/150 final indexes = 147 EVALUATED + 3 UNAVAILABLE; 148 COMPLETE + 2 FAIL; no work remaining in final comparison | Resource-report-only failure diagnosed and completion attested without repeat scoring; 6 controls PASS. Compression audit complete: real effect under locked metric, C* exploratory. Retention/prereg/freeze next. Timestamp corrected from manually entered 23:06Z using launch receipt. |
| 2026-11-09T22:27Z | Step 2 continuation ready | 124/150 indexes; all 150 original slots resolved; 8 adapter tests PASS | Approved 3 UNAVAILABLE; live preflight passed; no new metric call yet. |
| 2026-11-09T22:01:40.396268+00:00 | Before step 1 | Not measured; ETA unavailable | Root `STOP` exists; research halted under v18 §2.7. No restart or B1 test access. Watcher recorded PID 87838 not alive. |
| 2026-11-09T22:11:42.274398+00:00 | Re-submission, before step 1 | Not measured; ETA unavailable | Same §2.7 STOP condition; no restart or test access. Awaiting explicit clearance. |
| 2026-11-09T22:20:15.572757+00:00 | Step 1 audit complete; continuation gated | 150 slots = 148 COMPLETE + 2 FAIL; final 124/150 = 122 EVALUATED + 2 UNAVAILABLE; rate 0, ETA pending | Third lost request from historical STOP; preserve no-repeat rule and request coverage amendment before restart. |
| 2026-11-09T22:30:19.735542+00:00 | Step 2 running; step 3 controls | 125/150 indexes at direct check; rate/ETA not yet stable | No new error; canonical worker alive; synthetic compression controls PASS. |
| 2026-11-09T22:36:57.221608+00:00 | Step 2 running; 3b mechanism complete | 132/150 indexes; mechanism 28/28; 26/26 reconstructed selected hashes match | No controller error. One diagnostic provenance assertion corrected; no metric repeats. |
| 2026-11-09T22:51Z | Step 2 running; reporting and locks prepared | Watcher at 22:42Z: 137/150; 9 indexes per 10 min; about 15 min from that tick, estimate only | No new scientific/controller failure; three scratch quoting errors disclosed in handoff. Fixed-B1 test metrics remain blinded. |
