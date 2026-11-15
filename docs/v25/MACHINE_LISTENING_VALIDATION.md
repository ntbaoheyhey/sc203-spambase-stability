# Validation machine-listening — chưa đủ điều kiện sử dụng

Ngày 15/11/2026. **Chưa có ear nào được adopted; chưa có nhãn W2.** Không có human listening.

| Lớp kiểm | Kết quả đã quan sát trên Kaggle | Giới hạn |
|---|---|---|
| Schema, canonical direction, swapped slots | 3/3 fixtures PASS | Không có waveform/model calls |
| AUC tie/source-bootstrap, đủ40C/Cv, negative controls, swap thiếu/sai, self false alarms | 5/5 fixtures PASS | Chỉ kiểm logic; không chứng minh ear nhận diện artifact |
| Qwen pilot4source | Chưa chạy; chờ T5 assets | Không được adopt từ pilot |
| E9 cepstrum2040,3strengths,40C+40Cv | Synthetic gate PASS; AUC1,0; swap1,0; selfFA0 | Cv harmlessFA29,5%; chưa independent agreement/adoption |
| E1/audioLLM/quality/combined | E1pilot4 RUNNING; các ears khác chưa đủ validation | Không suy từE9 sangcode khác |
| Agreement khác feature family trên192 | Chưa chạy | Không công bố presence hoặc3nhóm lỗi |

Bằng chứng: `outputs/v25/jobs/machine-calibration-tests-r1/collected/machine-calibration/{result.json,tests.log}`; private job `lquangnhtt/sc203-v25-machine-calibration-tests-r1`. Python3.13.16, numpy2.1.3; 8tests,0failures,0errors; worker0,476310554sCPU,0GPU,0modelcalls,0audiocalls. Ba metadata files khớp SHA trong manifest. Một registry row đã nhập, total2542.

Gate chưa thay đổi: per code/ear AUCmedium≥0,85, swap≥0,90, identical falsealarms≤10%; đủ40paired sources trêncảC/Cv và đủTRAINharmlesscontrols. Combined phải tựvalidate. Agreementκ≥0,40 hoặcSpearman≥0,50 giữa hai families độclập, không coi haiF0trackers là độclập. Bảngaudio-validation sẽ ghi từngcode/strength/substrate, nvalid, CI, hit@10%FPR, confusion, failure/drop; không thayNA bằng0.

E9 evidence: `t5-focus-e9-validation-r1/collected/focused-detector/validation.json`; xem `DETECTOR_SYNTHETIC.md` cho threshold vàlimitation. Không có nhãnW2 mới.
