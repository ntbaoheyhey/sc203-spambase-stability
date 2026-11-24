# Bổ sung prospective — chấm R2-alt và P1 trên train+validation

## Verified — phạm vi trước tính metric mới

MPS equivalence đã đạt8/8 trong `outputs/v15_20261107T234821Z/mps-equivalence8/result.json`, theo bổ sung24f6001. s2 đang inference, chưa có metric cohort từ đầu ra này. Bổ sung này được commit trước scoring; không thay khóa v8/v11/v12/v15, cohort474, split247/82/83 và62quarantine, practical thresholds hay phép chọn. **DEVICE DEVIATION** được ghi riêng cho inferenceMPS và metricCPU; không gọi là KaggleR2.

Căn cứ đã mở lại: [PyTorch2.8 numerical accuracy](https://docs.pytorch.org/docs/2.8/notes/numerical_accuracy.html), mục floating point và batching: CPU/GPU không được bảo đảm bitwise-equivalent. [SonicMaster](https://arxiv.org/html/2508.03448v1), phần Objective evaluation/Results, phân biệt phép đo tái lập với lựa chọn phương pháp. Nguồn không xác nhận tolerance của dự án và không chứng minh nguyên nhânP13. Implementation được đọc trực tiếp từ các file đã pin.

## Tập được phép chấm

Inference dùng nguyên474. Khi chưa có trả lời làm rõ xung đột WS2/D.8 hoặc freeze hợp lệ, scoring chỉ dùng329 nguồn có `v11_split` là train/val trong split-finalSHA2567ea91bab684e62cedd53aaba3063a2f6aeb0ab69b3bdc9395e72e3a783f7b022. Không load target hoặc chấm metric của83test và62quarantine trong P1. Một kiểm thử phải chứng minh roster scorer loại các nguồn này trước khi mở audio. Chưa có đủ474metric thì verdict reproduction toàn474 là unavailable; không tính391/329 rồi gắn nhãn474, không đổi cohort. Việc làm rõ này đang hỏi người dùng, không coi thời gian chờ là đồng ý.

Sau khi cả hai shard inference đã hoàn tất/kiểm hash, P1 dùng đủ329train+val như WS2 và PREREGv12; không chờ số test để chọn. Điều kiện chờ đủ2shard là điều kiện dữ liệu waveform, không tạo freeze giả để mở metric test. Không mở M3full nếu gate chưa đạt. Không dùng số test/consumed để chọn, fit, tuning hoặc quyết định gate.

## Recipe và provenance giữ nguyên

Input/target native FLAC: adapterv8 duplicate mono sang L/R không gain,44100Hz,30s; chung prefix1320960. MPS waveformfloat32 đã clamp[-1,1], giữ originalhash. Scalar và attribute/KL dùng nguyên `src/sonic_v8/metrics.py`, pairedmetric `src/sonic_panel/metrics.py`; bản khóa không sửa. Không căn chỉnh theo target.

PQ dùng đúng checkpointAudiobox và `scripts/v12/independent_learned.py::load_pq` đã kiểm ởv12/v15: CPUfloat32, mono mean, soxr_hq44100→48000, pinned torchaudio resampler→16000, chunk160000 cùng mask và weighted aggregation; không autocast. CLAPv2 dùng cùngHTSAT-base checkpointfae3e9c087f2909c28a09dc31c8dfcdacbc42ba44c70e972b58c1bd1caf6dedd, audio/projection strict, crop3×480000,pad0,quantizationint16 và batch3 nguyênv15. Torch2.8.0, numpy1.26.4, scipy1.14.1, librosa0.11.0, transformers4.44.0;torch2threads, BLAS1, seed15007. Mỗi nguồn tăng theo source_id, từng role có receipt/embeddinghash. Đây là **FAD-CLAPv2 CPU áp dụng cùng định nghĩa lên cohort mới**, không biếnT4v5 hoặc originalHTSATtiny thànhv2.

Original paperCLAP HTSATtiny giữ checkpoint/preprocess/seed8203 theo workerV8; nếu chưa thể chạy/kiểm đúng trênCPU thì ghi missing, không thay bằngbase hoặcMFCC. Không cấp verdict cho bảng thiếu metric bắt buộc. FADv2 báo sensitivity cạnh metric khóa; không dùng đổi tolerance bảng tái lập.

## P1-full329 và oracle

Sáu scalar blend alpha{0,.25,.5,.75,1,1.25}: `input + float32(alpha)*(model-input)`, không clamp bổ sung, cùng prefix. Copy và model là endpoint cùng transform đã khóa. Compute pairedmetric/PQ và CLAPv2; cache exacthash, không refitM3pilot. Target chỉ dùng reference. Oracle theo từng metric lấy best trong sáu alpha, tiealpha nhỏ; oracle không phải mô hình triển khai.

BandK{4,8,16}: tái sử dụng nguyên `scripts/v15/band_oracle.py::transform` đã đăng ký ởv15: Hann2048/hop512/reflect, triangularERBpartition, gridalpha, STFT-MSE target-dependent, smoothing5frame. Không tìm grid/K mới. Báo pairedmetric/PQ/CLAPv2 và headroom với cảCopy/Model, cũng như per-source-best; đây là bound dùngtarget, không claim một phương pháp. Dùng loss-scalar kiểm>=5%band/frame nhưv15; waveform/mixing check và hash được giữ.

Thống kê giữ practicalthreshold và gatev12. Bootstrap10000 theo nguồn, pairedseed15007, percentile95; các nguồn train/val báo riêng và chung329 rõ ràng. CIs thăm dò headroom, không bằng chứng test. Pareto rawmean riêng với gate cóngưỡng; gate cần vượtthreshold trên>=1reference vàPQ không giảm>.10 so cảbaseline. Finalmethod improvement vẫn yêu cầu độc lậpreference **vàPQ**,CI vàHolm theov12. Không chọnK hoặc mô hình chỉ vì một bảng đẹp.

## Kiểm độc lập và giới hạn thực thi

Khóa trước theo SHA256(source_id+"v15-full-independent"):17/329nguồn(>=5%). Kiểm waveform/algebra/pairedmetric bằng đường đã kiểm độc lậpv12; CLAP bằngTransformers cùngcheckpoint, tolerance1e-4; FADGram/cov1e-7; aggregate1e-10. Không đổi mẫu/ngưỡng nếu fail; lưu kết quả và chặn nhánh phụ thuộc. Một process/type, tối đa2heavyCPU, không scoring nặng khi MPS giữ2slot. Resume chỉ reuse output cóhash/identityđúng; intentdở dừng để đối soát, không replay.

## Assumed

Chưa biết headroom/Pareto329 hay tính khả thi M3full. Không suy từ validation64 hoặc8equivalence rằng toàn474đạt. Không có dữ liệu nghe mới. Quyết định về scoring83 đang chờ; mặc định hiện tại là không chấm.
