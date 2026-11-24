# T5 — kiểm định detector bằng artifact đã biết

Trạng thái: **IN PROGRESS**. E9/E10 qua unit pilot; chưa detector nào được chấp nhận để gán nhãn. Chưa có ROC-AUC40C+40Cv hoặc threshold fire. E1–E8 đã có implementation/fixtures; chưa validation trên nhạc.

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

Khóa40 nguồn train, tạo C/Cv FP32 và injections3strengths; triển khai E1–E8, sham/control và coverage; báo AUC theo detector×strength×C/Cv với bootstrap nguồn. Theo v25i/v25g: medium AUC≥.85 mới chuyển sang independent-detector agreement; không có human listening trong phiên. Không suy AUC hoặc hiệu lực perceptual từ7unit tests.

## Thiết kế khóa trước full validation (15/11)

40 nguồn vocal train mới, không trùng K1, SHA cohort387dac02; C và Cv cùng nguồn. Điều kiện E1/E2 đo trên vocal/drum estimates có hash; validation dùng stem đã biết của injection, còn ảnh hưởng tách nguồn trên nhạc lỗi thật cần independent validation; human study chỉ là future work. Không ngoại suy AUC sang no-vocal. Primary score luôn so C, kể cả Cv; giữ baseline Cv−C, không trừ để che codec deficit. ROC có40 source pairs/substrate/strength nếu đủ coverage, bootstrap theo source (seed20261115,2000 draws). Không thay nguồn/đổi dấu score sau kết quả. Medium gate≥.85 trên cả C/Cv; báo số missing thật. Cross-artifact audit giữ scores E3–E10 ở medium; E1/E2 cần đúng stem nên không giả định đầy đủ ma trận10×10.

| Detector | Score chính tăng theo artifact | Low / medium / high injection |
|---|---|---|
| E1 | 1−ratio SD F0 increments; kèm vibrato/HNR/LPC | WORLD blend F0→median510ms+grid1semitone: .25/.65/1; negative=original-F0 WORLD sham |
| E2 | 1−ratio onset-strength p95 trên drum | envelope smoothing60ms, wet .25/.6/.9; kèm attack10–90% |
| E3 | mean(1−correlation) của8 envelopes >2kHz | smooth high-band envelope200ms, wet .2/.5/.85 |
| E4 | Δlate/early energy dB quanh peaks C | IR T60=.6s, wet .1/.3/.6; early0–50ms/late50–250ms |
| E5 | Δderivative>8RMS counts/s +100ΔHF-flatness quiet |4 clicks/s, amplitudes4/12/24×RMS; soft-clipping không được suy là đã validate |
| E6 | RMS gain-centered 1/3-octave difference | high-shelf2kHz,+2/+6/+12dB |
| E7 | abs Δside/mid dB | side gain .8/.5/.1 |
| E8 | abs ΔRMSdB +abs Δshort-term LUFS std | gain .8/.5/.25; dynamics compression chưa validate |
| E9 | median excess cepstrum at2040±44samples | delayed-copy wet .15/.35/.5; .5 là maximum equal-mix comb |
| E10 | abs slope lag/time ms/s | resample10001/10000,10005/10000,10010/10000; SR tag giữ nguyên |

Negatives E2–E10: cùng substrate qua −0.1dB +PCM16 roundtrip, không chỉ so identical. Controls thêm pure gain−3dB; E8 phải phản ứng, E3/E6/E7/E9/E10 dự kiến không. Không xem5 fixture unit tests mới là validation80 clips; hiện chưa chạy. Full validation sẽ giữ cả lỗi/null thay vì ép score0.

Kết quả fixture mới: `sirvesta128/sc203-v25-t5-features-pilot-r1` COMPLETE,5/5 PASS,32.721564s workerCPU; half-amplitude/half-side6.0205999dB, identity/gain invariance, silence unavailable, vibrato-removal direction đều qua assertions. Kèm log/hash trong manifest. Music AUC vẫn chưa có. Assets-r1 fail trước model do bootstrap execv→mkdir lặp; R2 sửa đúng vị trí khởi tạo, cùng cohort40 và FP32.

## Assets đã kiểm 16/11 VN

`t5-assets-r2` COMPLETE:40TRAIN sources C/Cv/stems, common valid1320960frames, worker386,430532445s, GPU-hours0,21468362913611114. Năm metadata hashes hợp lệ;40registry rows nhập. Đây chưa là AUC hoặc adoption. Worker validation cũ thiếu đủ controls v25g; không launch bản đó để gán nhãn. E9 dùng đủ harmless/self/swap gate; E1 bắt đầu bằng4-source feasibility/coverage pilot.

## E9 focused validation — 16/11 VN

Đã kiểm `t5-focus-e9-validation-r1` COMPLETE:40TRAIN vocal sources×C/Cv,1.520 ordered pairs;worker720,046126255sCPU,0GPU;6metadata hashes đúng,1.520registry rows nhập. Cả3strengths ởC/Cv đềuAUC1,0,CI95%[1,0;1,0],hit@train10%FPR1,0; selfFA0/40 mỗi substrate; canonical swap consistency1,0. Medium gate PASS trênC vàCv.

Ngưỡng hiện diện khóa từ200harmlessC controls là2,0630723950559598e−6; harmlessFA C=5%, **Cv=29,5%**. Đây là giới hạn specificity/transport quan trọng; AUC perfect trênechoinjection không chứng minh detector đặc hiệu cho lỗi comb trong output thực. Không thay ngưỡng sau kếtquả. `adopted_ears=[]`: còn thiếu agreement với featurefamily độc lập trên192, chưa hợp lệ để gán taxonomy hoặc dùngE9 làmendpoint method. Swap ởđây kiểm routing/repeatability của reference-metric, không hai ears độc lập. No-vocal và phảnứng với artifacts khác chưavalidated.
