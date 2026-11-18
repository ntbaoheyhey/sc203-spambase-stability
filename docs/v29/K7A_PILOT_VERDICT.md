# K7a waveform pilot — chọn N10, mở scale theo point gate

Đã kiểm 2026-11-18T11:53:47.410623+00:00: `tietietie/sc203-v26-k7-aggregate-pilot-r1` COMPLETE, đủ 16 nguồn pilot; 9 output hashes và 7 result file pins PASS. Decision là **INCONCLUSIVE_PILOT / SCALE_TO_64**; top-level result ghi INCONCLUSIVE, không WIN. Selection 8 chọn N10 theo ViSQOL rồi PQ và thứ tự tie đã khóa. Trên confirmation 8, PQ point dương nên được scale, dù cả hai CI cắt 0 và ViSQOL point âm. Không đổi sang L5 theo số confirmation của L5. [Receipt độc lập](../../outputs/v29/provenance/k7_pilot_aggregate_verified.json).

## Arm, target và phạm vi

N10 là corrected stopping, true-start normalized linear overlap 10 s, carry OFF; baseline L10 cùng policy nhưng carry ON. N10 vẫn trả overhead encode carry của engine như implementation đã khóa; đây không phải phép bỏ toàn bộ bước encode để đo speedup. Giữ EXACT FP32, Euler 10 NFE, guidance 1, seed 0, mode VAE và clamp mỗi chunk. [Prereg](../v26/prereg/K7.md), [implementation](../v26/prereg/K7_WAVEFORM_IMPLEMENTATION.md).

Primary là mean chín cửa sổ blend trong mỗi nguồn, raw; bootstrap ghép cặp theo nguồn, 10.000 draws, seed 20261117. Support 3.966.960 samples. Ba degraded variants của cùng excerpt được ghép làm proxy, không phải nhạc 90 s liên tục tự nhiên. Hai splice nhân tạo bị loại khỏi target theo geometry trước outcome, nhưng vẫn ở whole. Không dùng window như nguồn độc lập.

| Tập | Metric, N10−L10 | n | Delta [CI95] |
|---|---|---:|---|
| Selection 8 | visqol | 8 | +0.005735004 [-0.008793811; +0.026587357] |
| Selection 8 | pq | 8 | +0.001831479 [-0.012958906; +0.017737408] |
| Confirmation 8: pilot gate | visqol | 8 | -0.002735404 [-0.006069583; +0.000471003] |
| Confirmation 8: pilot gate | pq | 8 | +0.005624188 [-0.008067034; +0.019423789] |
| All 16 mô tả | visqol | 16 | +0.001499800 [-0.005990214; +0.012578908] |
| All 16 mô tả | pq | 16 | +0.003727833 [-0.006516703; +0.013949796] |
| All 16 aligned mô tả | pq | 16 | +0.001315001 [-0.008991912; +0.012440819] |
| All 16 aligned mô tả | visqol | 16 | +0.001919538 [-0.005431158; +0.012805055] |

FAD whole all 16 chỉ có points: raw -0.000507190, aligned -0.000712194; CI chưa có, không suy superiority hoặc NI. Secondary target-mean rows chưa được định nghĩa ngoài PQ/ViSQOL giữ NA, không coi là số 0; các bảng per-window và whole giữ nguyên. Profile decision bỏ microscope và phase diagnostics trước scorer đầu tiên; phase NOT_RUN_DECISION_PROFILE không phải kết quả âm.

Runtime N10−L10 all 16 là -0.061547173 [-0.419679286; +0.479086753] s/source; CI cắt 0, không speedup claim. Inference gồm chunk IO và export; assembly/model load báo riêng. [Runtime](../../outputs/v25/jobs/v26-k7-aggregate-pilot-r1/collected/stitch-aggregate/inference-runtime.json), [mọi contrasts](../../outputs/v25/jobs/v26-k7-aggregate-pilot-r1/collected/stitch-aggregate/mechanism-contrasts.jsonl), [FAD points](../../outputs/v25/jobs/v26-k7-aggregate-pilot-r1/collected/stitch-aggregate/fad-points.json).

## Tiếp tục theo gate đã khóa

Chỉ N10 và L10 cho 48 nguồn còn lại; tái dùng ba shared stages COMPLETE trên tietietie, không stage lại hoặc chọn arm mới. Confirmation 56 loại selection 8; all 64 chỉ mô tả. CI pointwise chưa hiệu chuẩn có điều kiện trên pilot continuation. Giữ estimator, seed, whole NI và FAD contract; aggregate cùng owner sau đủ score 64. K7b có gate/contrast riêng, không gộp hai nhánh thành một claim family-wise. Không tạo transport hoặc parity mới.

Result SHA256 `cbad000925ed217ca7ef9ab2241777d64527733bac33f7e4d3f6c14b98c19a95`; submission commit `d74e6d6a0477e81c78eae6513dfa3f160d9e9d35`. Không có claim gain cảm nhận, robotic hoặc generality full-song. V29 test 60 vẫn đóng theo TRAIN_SELECTION_INSUFFICIENT, F8 trống; AudioSR quality park.
