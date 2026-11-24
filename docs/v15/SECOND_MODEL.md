# Mô hình thứ hai - kết quả v15

## Verified

Lựa chọn theo PREREG trước inference/metric. Bốn cột điểm lần lượt là giấy phép, checkpoint, khả thi và khớp tác vụ; mỗi cột từ 0 đến 2. Điểm khả thi CPU là giả định ban đầu, không đổi sau quan sát runtime. Giữ cả lựa chọn lẫn bằng chứng bác bỏ giả định đó.

| Ứng viên | Điểm đã khóa | Tổng |
|---|---|---:|
| Apollo | 2 / 2 / 2 / 1 | 7 |
| AudioSR | 2 / 2 / 1 / 1 | 6 |
| BABE-2 | 2 / 1 / 0 / 2 | 5 |
| VoiceFixer | 2 / 2 / 2 / 0 | 6 |
| Loudness_DSP | 2 / 2 / 2 / 2 | 8 |

Nguồn gốc đã mở trước lựa chọn:

- https://github.com/JusperLee/Apollo
- https://huggingface.co/JusperLee/Apollo
- https://github.com/haoheliu/versatile_audio_super_resolution
- https://github.com/eloimoliner/BABE2-music-restoration
- https://github.com/haoheliu/voicefixer
- https://www.itu.int/rec/R-REC-BS.1770
- https://github.com/csteinmetz1/pyloudnorm

Chọn Apollo (neural) và Loudness_DSP. Apollo CC-BY-SA-4.0, tác vụ codec restoration chuyển miền sang EQ/dynamics; config/checkpoint giữ nguyên. DSP BS.1770 ở -14 LUFS, peak -1 dBFS, gain toàn clip, không tune. Các điều kiện metric chưa cân loudness như bộ nghe.

Apollo đã đủ cùng tập nguồn, suy luận T4 và chấm metric trên CPU; không đạt gate cải thiện Pareto. Copy thường thắng các metric tham chiếu, còn PQ của Apollo cao hơn Copy nhưng chưa đạt mức cải thiện thực tiễn đã khóa. Bảng đầy đủ ở SECOND_MODEL.md.

Apollo CPU chỉ có một nguồn hoàn tất, 2634,080739 giây; dừng đường CPU trước GPU vì không khả thi đủ 64 nguồn trong thời hạn. Giữ mẫu này riêng, không trộn vào bảng T4 hoặc dùng để chọn mô hình/config. Lượt GPU đầu bị OOM trước output; lượt chỉ sửa allocator sau được khóa ở ca2f3cd. Thu output/manifest và đối soát hai lượt; tổng WS4 0.341193288531 T4-giờ, dưới trần 2. Chi tiết: gpu-attempt-a1/collected-hostfix và outputs/v15_20261107T234821Z/second-model/gpu-attempt-a2/reconcile-20261108T015805Z.

| Hệ thống | mel-SSIM lên | MR-STFT xuống | LSD xuống | SI-SDR lên | PQ lên | FAD-CLAPv2 xuống |
|---|---:|---:|---:|---:|---:|---:|
| Copy | 0.924205 | 0.675901 | 8.715469 | 7.435398 | 7.688461 | 0.097017 |
| SonicMaster | 0.631433 | 0.886066 | 14.554448 | 2.334597 | 7.780757 | 0.362357 |
| Loudness_DSP | 0.924205 | 0.816249 | 9.408859 | 7.435398 | 7.663269 | 0.121654 |
| Apollo_T4 | 0.861542 | 1.227670 | 21.716013 | 5.096875 | 7.731605 | 0.466482 |

Cùng 64 nguồn validation tái sử dụng, không phải test độc lập. CPU scoring/CLAP v2 theo khóa; bootstrap nguồn 10000 lần/seed 15007, CI 95%; Holm 10 đối chiếu mỗi mô hình, không tuyên bố kiểm định xác nhận giữa nhiều mô hình. Bảng đầy đủ: `outputs/v15_20261107T234821Z/statistics-second-t4-complete/summary.csv`, `comparisons.csv`, `noop.csv`, `pareto.csv`; receipt `outputs/v15_20261107T234821Z/statistics-second-t4-complete/result.json`.

| Mô hình so với Copy | Metric | Số nguồn Copy thắng | Chênh trung bình có hướng thuận Copy | CI 95% |
|---|---|---:|---:|---|
| Loudness_DSP | mel_ssim | 22/64 | -5.38281e-09 | [-8.89037e-09, -1.78133e-09] |
| Loudness_DSP | mr_stft | 47/64 | +0.140347 | [+0.0498543, +0.270562] |
| Loudness_DSP | lsd | 44/64 | +0.69339 | [+0.314606, +1.16498] |
| Loudness_DSP | si_sdr | 26/64 | +3.02031e-09 | [-7.09336e-10, +1.01597e-08] |
| Loudness_DSP | pq | 28/64 | +0.0251923 | [+0.000533654, +0.0679917] |
| Apollo_T4 | mel_ssim | 64/64 | +0.0626636 | [+0.0563066, +0.0688601] |
| Apollo_T4 | mr_stft | 64/64 | +0.551769 | [+0.497527, +0.603879] |
| Apollo_T4 | lsd | 63/64 | +13.0005 | [+11.5542, +14.3905] |
| Apollo_T4 | si_sdr | 60/64 | +2.33852 | [+0.97024, +4.66124] |
| Apollo_T4 | pq | 11/64 | -0.043144 | [-0.0568823, -0.031078] |

Dấu âm ở cột chênh có nghĩa mô hình tốt hơn Copy trên metric đó. Số nguồn thắng dựa đúng dấu số học; với DSP, mel-SSIM và SI-SDR gần bất biến theo gain nên chênh cực nhỏ không phải lợi ích thực tế. PQ và reference metric không cùng thứ hạng; chưa có phán đoán người nghe để diễn giải thành sở thích.

Kiểm FAD bằng embedding từ implementation độc lập trên 7 nguồn mỗi mô hình: `[{"method": "Loudness_DSP", "sources": 7, "fad_difference": 1.3718714242383356e-07, "tolerance": 0.0001, "pass": true}, {"method": "Apollo_T4", "sources": 7, "fad_difference": 1.0405682870917587e-08, "tolerance": 0.0001, "pass": true}]`. Cùng checkpoint, tolerance prospective không đổi.

Gate cải thiện đã khóa: `{"Loudness_DSP": {"Copy": false, "SonicMaster": false}, "Apollo_T4": {"Copy": false, "SonicMaster": false}}`. Không chọn lại M3,F1,alpha hoặc metric. Raw mean frontier trong pareto.csv chỉ mô tả, không đồng nghĩa improvement. DSP mel/SI gần bất biến theo gain; các chênh lệch cỡ floating point và số win/tie theo dấu được giữ để audit, không diễn giải thành lợi ích thực tế.

## Assumed

Khả năng chuyển miền của Apollo ngoài các source thật đã hoàn tất, khái quát lên R2 và cảm nhận chưa được chứng minh. DSP không thay bằng chứng về mô hình neural thứ hai. Thiếu output không phải kết quả chất lượng âm tính; phải phân biệt lỗi runtime với điểm metric thấp.
