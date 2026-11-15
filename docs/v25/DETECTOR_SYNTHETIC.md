# T5 — kiểm định detector bằng artifact đã biết

Trạng thái: **IN PROGRESS**. E9/E10 qua unit pilot; chưa detector nào được chấp nhận cho human validation. Chưa có ROC-AUC40C+40Cv, chưa có threshold fire. E1–E8 chưa triển khai.

## Pilot E9/E10 trên Kaggle CPU

Giả thuyết H-T5p9/H-T5p10 đăng ký trước r1; sửa Hann H-T5p10-r2 đăng ký trước r2. Job `sirvesta128/sc203-v25-t5-seam-pilot-r2` COMPLETE,7/7tests PASS, worker4.808270748s, GPU0h. Collector đã kiểm7 artifact hashes và source hashes trùng manifest; registry thêm1 dòng CLI, tổng1597.

| Kiểm tra | Kết quả | Giới hạn |
|---|---|---|
| Echo46ms, α=.15/.5/.8 | Định vị±1sample, score tăng theo strength; medium>.1 | Noise synthetic, chưa phải nhạc |
| Gain .2×, opposite-phase stereo, silence | Tất cả đối chứng PASS | Không thay cross-artifact false-positive audit |
| Delay cố định80samples | Offset80, slope gần0, cả xcorr/GCC | Không chứng minh drift trên fullsong |
| Resample1001/1000,6s noise8kHz | Hann xcorr/GCC slope8.0, expected7.992008±.6; bound hits0 | Chỉ một seed và timebase |
| CLI44.1kHz, delayed copy2040samples, α=.5 |3/3windows peak2040; target excess0.2445685652 | Chưa có ngưỡng phân loại |

R1 thất bại drift (6/7PASS), slope5.485714; không xóa hoặc đổi kết luận đó. R2 giữ fixture/seed/tolerance, thêm Hann và giữ untapered. Raw xcorr lags=[5,13,19,26,38,43]; raw GCC=[0,15,17,31,1,44]. Hann cả hai=[4,12,20,28,36,44]. Đây là bằng chứng sửa dụng cụ trên fixture, không đủ quy toàn bộ sai lệch cho biên hoặc xác nhận E10 trên âm nhạc.

Bằng chứng: `outputs/v25/jobs/t5-seam-pilot-r2/collected/t5-seam/{result.json,drift-diagnostic.json,unit-tests.log,cli.json,RUN_REGISTRY.csv}`; manifest chứa SHA256. Audio synthetic giữ remote.

## Phần còn thiếu trước DONE

Khóa40 nguồn train, tạo C/Cv FP32 và injections3strengths; triển khai E1–E8, sham/control và coverage; báo AUC theo detector×strength×C/Cv với bootstrap nguồn. Medium AUC≥.85 mới chuyển sang kiểm người nghe; human AUC≥.75 là cổng riêng. Không suy AUC hoặc hiệu lực perceptual từ7unit tests.
