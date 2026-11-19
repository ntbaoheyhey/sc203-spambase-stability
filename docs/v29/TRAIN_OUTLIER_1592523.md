# Chẩn đoán TRAIN1592523 từ output có sẵn

Đã kiểm 2026-11-19T06:02:50.524228+00:00. Job `lquangnhtt/sc203-v29-train-outlier1592523-r2` COMPLETE; model_calls=0, không đọc test và không loại nguồn. R1 lỗi import trước waveform; r2 chỉ sửa loader.

Kết luận có bằng chứng: gate native resum đã trượt trên **C không clipping tại ngưỡng kiểm**. Residual của native sum trên C chủ yếu là DC offset. Dữ liệu phù hợp với tác động của phép denormalization cộng mean vào từng trong bốn stems, nhưng chưa phân rã nhân quả hoàn toàn phần lỗi model. Không xác nhận giả thuyết limiter là nguyên nhân gate C thất bại.

| Model | Input | Tín hiệu | Peak | Số mẫu abs≥0,999 | Energy / energy mixture |
|---|---|---|---:|---:|---:|
| htdemucs | C | mixture | 0.339508057 | 0 | 1.000000000 |
| htdemucs | C | vocal | 0.263077170 | 0 | 0.358972508 |
| htdemucs | C | accompaniment | 0.312857628 | 0 | 1.207800603 |
| htdemucs | C | native_sum | 0.372536950 | 0 | 2.015316718 |
| htdemucs | X | mixture | 1.000000000 | 121727 | 1.000000000 |
| htdemucs | X | vocal | 1.342549443 | 6193 | 0.293790413 |
| htdemucs | X | accompaniment | 1.396652579 | 7103 | 0.618240811 |
| htdemucs | X | native_sum | 1.097315878 | 46745 | 0.976471093 |
| scnet_small | C | mixture | 0.339508057 | 0 | 1.000000000 |
| scnet_small | C | vocal | 0.257473230 | 0 | 0.385487823 |
| scnet_small | C | accompaniment | 0.299317151 | 0 | 1.166727865 |
| scnet_small | C | native_sum | 0.377472714 | 0 | 1.993127054 |
| scnet_small | X | mixture | 1.000000000 | 121727 | 1.000000000 |
| scnet_small | X | vocal | 1.448917985 | 8651 | 0.298546548 |
| scnet_small | X | accompaniment | 1.497779965 | 10802 | 0.660807105 |
| scnet_small | X | native_sum | 1.311307024 | 42769 | 0.983173208 |

Mỗi tín hiệu có 2.641.920 channel-samples, support1320960 stereo44,1kHz. Native accompaniment là **tổng** ba stems không-vocal. Ba stems riêng không được screen lưu: NOT_SAVED; không thể khôi phục peak/energy từng stem từ tổng và không rerun model để điền số.

| Model trên C | Native resum d cũ | Mean(resum−C) | RMS(resum−C) | Tỷ phần năng lượng DC | 3×mean(C), dự báo từ phép cộng mean4 lần |
|---|---:|---:|---:|---:|---:|
| htdemucs | 0.650959497 | -0.043107633 | 0.043225112 | 0.994571733 | -0.041996679 |
| scnet_small | 0.637129091 | -0.042117711 | 0.042150788 | 0.998431128 | -0.041996679 |

Kiểm code `scripts/v29/separator_adapters.py`: chuẩn hóa mono mean/std rồi `stems = stems * std + mean` trên4 stems. Khi resum, phần mean được cộng4 lần. C ở nguồn này có mean−0,013998893; X có peak1,0 và121727 samples gần biên, nhưng gate đã dùng C nên không được nhầm hai phiên bản. Không sửa native vocal, precision, checkpoint hoặc gate khác sau chẩn đoán. Residual mode đã được ruling trước khi có diagnostic này; consistency/leakage f_s và test60 giữ nguyên.

Bằng chứng: [result](../../outputs/v25/jobs/v29-train-outlier1592523-r2/collected/v29-train-outlier/result.json), SHA256 `5ddee24761c44c1b98796b46d98a6e18a6be774ff8637890ffbb00d01e784231`; [receipt](../../outputs/v29/provenance/v29-train-outlier1592523-r2_verified.json). Result chứa SHA từng waveform đọc trên Kaggle, package versions và source code hash. Mac chỉ kiểm metadata/hash và dựng bảng.
