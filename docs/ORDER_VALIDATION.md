# Ablation thứ tự phục hồi trên validation

Giao thức bổ sung tại commit20bd693, trước inference mới. Chỉ dùng đúng12
clip validation cũ, không đổi checkpoint, metric hoặc ngưỡng. Cấu hình:
CPU fp32,4threads,5s chunks,50% overlap; D=denoise,R=dereverb có guard10dB,
S=tách vocals. S(R(x)) là stress test vì dereverb được học cho vocals.

| Nhánh | Đồ thị | Nguồn output |
|---|---|---|
| base | S(x) | WAV pilot, metric đối chiếu lại sai khác≤1e-6 |
| pre | S(D(x)) | WAV pilot, không suy luận lại |
| post | R(S(x)) | WAV pilot, không suy luận lại |
| full | R(S(D(x))) | WAV pilot, không suy luận lại |
| denoise_after | D(S(x)) | Suy luận CPU mới |
| dereverb_before | S(R(x)) | Suy luận CPU mới |
| reverse_full | D(S(R(x))) | Suy luận CPU mới |

Không chọn nhánh tốt nhất để công bố. Báo mọi clip và sáu contrast đã định
trong script; ba contrast thứ tự là D(S)−S(D),S(R)−R(S),D(S(R))−R(S(D)).
Dùng bốn nhóm source clip cho mô tả; chưa có song ID nên không coi đây là
thí nghiệm xác nhận hay suy luận cấp bài. Timing là từng stage chạy thực,
không cộng thời gian nhánh chia sẻ.

Lệnh: `python scripts/run_order_validation.py --pilot-root <original-pilot> --config configs/order_validation.json`.
Sau khi run.json completed=true: `python scripts/analyze_order_validation.py`.
CSV điểm mới và reused_hashes.csv trong results/v2/order-validation-20261102;
WAV output mới giữ cục bộ trong audio/, không đưa hàng trăm MB vào Git.


## Kết quả đầy đủ đã chạy

Đủ 12/12 clip, 36 output mới, 48 waveform đối chứng cũ đã kiểm lại metric.
Wall time 986,526690 giây (16 phút 26,53 giây), gồm nạp mô hình và ghi kết quả.

| Contrast | Mean dB | Median dB | Tăng | Min dB | Max dB |
|---|---:|---:|---:|---:|---:|
| denoise_after-pre | -0.011322 | -0.002731 | 3/12 | -0.070210 | +0.017906 |
| dereverb_before-post | +0.105257 | -0.000607 | 2/12 | -0.789914 | +3.822802 |
| reverse_full-full | +0.093641 | -0.026464 | 4/12 | -0.826360 | +3.795057 |
| denoise_after-base | -0.003991 | -0.003942 | 4/12 | -0.014335 | +0.004103 |
| dereverb_before-base | -1.202471 | -0.343963 | 0/12 | -7.636108 | +0.000000 |
| reverse_full-base | -1.206893 | -0.348572 | 2/12 | -7.650027 | +0.004103 |

Reverse_full so với full có mean +0,093641 dB nhưng median −0,026464 dB,
chỉ 4/12 clip tăng. So với base vẫn −1,206893 dB, chỉ 2/12 tăng. Không coi
đảo thứ tự là cải tiến tổng quát; phân phối lệch và số nhóm nhỏ.

Guard trước tách kích hoạt trên cả bốn DT4: 65_DT4, 169_DT4, 215_DT4,
223_DT4. R bị bỏ qua ở các ca đó, nên dereverb_before bằng base; các nhánh
post/full gốc cũng bật guard trên bốn DT4. Không diễn giải các điểm bằng
nhau như bằng chứng hai thứ tự có hiệu quả tương đương khi R thực sự chạy.
Đây là kết quả của pipeline bao gồm guard cố định, không chỉnh guard sau đo.

Nguồn: [summary.csv](../results/v2/order-validation-20261102/analysis/summary.csv),
[paired_deltas.csv](../results/v2/order-validation-20261102/analysis/paired_deltas.csv),
[timings.csv](../results/v2/order-validation-20261102/timings.csv).
