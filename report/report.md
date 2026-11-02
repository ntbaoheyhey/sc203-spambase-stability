# Khi nào phục hồi giúp hay hại trong Music Source Restoration

SC203 Scientific Methods · Bảo, Thảo Anh, Nhật · 2 tháng 11 năm 2026

## Tóm tắt

Pilot dùng checkpoint có sẵn trên CPU, không huấn luyện. Validation có trung bình full−base = −1,30 dB SI-SDR, chỉ 4/12 clip tăng; ca xấu nhất 215_DT0 giảm −11,4 dB. Test tăng +0,136 dB, là mức tăng nhỏ; endpoint H2 non-blind +0,178 dB chưa đạt ngưỡng thực dụng +0,5 dB. Chỉ 4 clip mỗi điều kiện nên kết quả là thăm dò. Khoảng 95% trên proxy validation toàn tập là [−3,376411; +0,017283] dB, chứa 0: không phân biệt được hiệu ứng ở cấp proxy. Chưa có mapping bài hát để suy luận ở cấp bài. Demo xuất tám tệp nhưng keyboards gần im lặng. Nghiên cứu mở rộng ở trạng thái CHƯA DONE; chưa mở test xác nhận, chưa chạy GPU notebook. Nguồn: paired_differences.csv và statistics.csv trong results/v2/pilot-reanalysis, tạo từ hai scores.csv pilot gốc.

Lượt bổ sung đã chạy ba đồ thị đảo trên đúng 12 clip validation, kiểm tra official song metadata và positive control keyboards; đây vẫn là thăm dò, không phải test xác nhận.

## Giới thiệu và câu hỏi nghiên cứu

Music Source Restoration ước lượng các nguồn thô từ một bản phối đã qua xử lý hoặc suy hao [1]. Quá trình xử lý có mất thông tin, vì vậy không thể bảo đảm khôi phục chính xác từng tệp ban đầu. Hệ thống X-LANCE cung cấp chuỗi khử nhiễu, tách nguồn và khử vang vocals [2]; cách tổ chức mô-đun cũng là động cơ của Restore Separate Restore [3]. Chúng tôi hỏi điều kiện nào khiến phục hồi trước hoặc sau tách nguồn có ích, theo loại nhiễu, mức vang, nhạc cụ và SNR đầu vào.

Đóng góp của nhóm là thiết kế đối chứng, kiểm tra tính tái lập và phân tích thất bại. Kiến trúc và checkpoint thuộc tác giả nguồn. MSRBench [4] và challenge [5] không phải cùng một giao thức đánh giá; không so trực tiếp điểm dưới đây với leaderboard. U-Former chỉ là phân tích phụ vì khác cả kiến trúc lẫn dữ liệu học. Các hệ thống liên quan gồm Band-Split RoPE Transformer [7], Hybrid Demucs [8] và dữ liệu MoisesDB [9].

## Giả thuyết và trạng thái

- H1: pre−base giúp nhiều hơn ở DT4 so với DT6. Không kết luận được ở cấp bài hát; chưa có CI bài cho tương tác. Không coi ba điều kiện của một source clip là ba bài độc lập.
- H2: full−base cải thiện có ích ít nhất +0,5 dB. Pilot non-blind không đạt ngưỡng theo trung bình +0,178211 dB; CI proxy [ +0,039558; +0,374437 ] dB không thay thế xác nhận ở cấp bài. Trạng thái xác nhận: không kết luận được, chưa chạy test mới.
- H3: một gate chọn trên validation tránh giảm chất lượng so với luôn full mà không kém base. Chưa chọn gate, chưa có CI hoặc test xác nhận; không kết luận được.

Đăng ký trước nghiên cứu mới đã được commit tại 08a689b trước mọi xác nhận. Điểm pilot đã được xem trước mốc đó; các phân tích lại pilot là hồi cứu. Ablation mới là validation thăm dò theo bổ sung đã commit trước suy luận. Không trình bày lại pilot như một thí nghiệm đã đăng ký trước. PREREGISTRATION.md khóa lưới gate dựa trên LSD giữa mixture và đầu ra denoise; gate không được xem target khi áp dụng. Kế hoạch này chưa được kiểm thử bằng dữ liệu xác nhận.

## Phương pháp

Giữ nguyên các nhánh base chỉ tách nguồn, pre thêm denoise trước tách, post thêm dereverb vocals sau tách, full gồm cả hai. Giữ checkpoint đã pin, stereo 44.100 Hz, CPU fp32, chunk 5 giây và overlap 50%. Quy tắc bỏ dereverb nếu RMS giảm hơn 10 dB của tác giả giữ nguyên. Target inactive được loại theo quy tắc có sẵn; không loại ca xấu. Ba clip streaming có phần đuôi chênh 256 mẫu ở 48 kHz; cắt prefix chung trong giới hạn 10 ms, không dịch thời gian theo target.

SI-SDR zero-mean dùng một hệ số chiếu chung cho stereo [6]; metric bổ sung là SNR và LSD. SI-SDR bất biến theo gain và nhạy với pha/căn chỉnh, nên thay đổi SI-SDR không chứng minh thay đổi cảm nhận. Không dùng SNR của vocals so với mixture làm SNR nhiễu. Chưa có RT60/SNR riêng để phân tích định lượng các moderator này.

Validation gồm bốn source clip lặp qua DT0, DT4, DT6. Test gồm bốn non-blind và bốn streaming. Thống kê mới tính chênh lệch từng clip, trung bình trong proxy group, rồi bootstrap cả group 10.000 lần [10]. Các seed 203, 1203, 2203 chỉ kiểm độ nhạy Monte Carlo, không phải ba lần suy luận. Wilcoxon hai phía trên trung bình nhóm [11], Holm trên toàn family 28 contrast hồi cứu [12], triển khai với SciPy [13]. Mean/median dB, paired dz, rank-biserial, tỷ lệ tăng và leave-one-proxy-group-out đều có trong statistics.csv. Không gọi các phép này là CI hay leave-one-song-out khi chưa xác minh ID bài.

Pilot hiện chỉ có hai trục ablation denoise/dereverb. Trục vị trí đảo đã chạy trong bổ sung validation bên dưới; moderator nhạc cụ chưa chạy. Phân tích công suất trước test cần các bài độc lập và chưa thực hiện; không thay bằng observed power từ test đã xem.

## Kết quả thăm dò

Bảng 1. Chênh lệch full−base, SI-SDR đơn vị dB. CI percentile 95% theo proxy group, seed 203. P Holm là của family hồi cứu, không dùng xác nhận hiệu ứng bài hát. Nguồn: results/v2/pilot-reanalysis/statistics.csv.

| Tập và điều kiện | Trung bình dB | CI proxy 95% dB | P Holm |
|---|---:|---|---:|
| validation ALL | -1.300534 | [-3.376411, +0.017283] | 1.000000 |
| validation DT0 | -3.098615 | [-8.585760, +0.071088] | 1.000000 |
| validation DT4 | +0.018712 | [-0.006732, +0.044156] | 1.000000 |
| validation DT6 | -0.821700 | [-1.606681, -0.036719] | 1.000000 |
| test ALL | +0.135995 | [+0.055504, +0.245294] | 0.656250 |
| test non-blind | +0.178211 | [+0.039558, +0.374437] | 1.000000 |
| test streaming | +0.093779 | [+0.032708, +0.150407] | 1.000000 |

Khoảng validation toàn tập chứa 0, nên không phân biệt được hiệu ứng trên proxy. CI proxy của test toàn tập dương nhưng rất nhỏ và không chứng minh lợi ích ở cấp bài; H2 chưa đạt +0,5 dB. Không chọn lại seed hoặc nhóm để làm CI đẹp hơn. Khi loại từng proxy group, trung bình validation nằm trong [−1,747729; −0,234139] dB; test nằm trong [+0,087659; +0,156119] dB. Các phạm vi này chỉ là chẩn đoán, không phải leave-one-song-out. Nguồn: statistics.csv, condition ALL, contrast full-base, seed 203.

![Chênh lệch từng clip validation](../results/v2/pilot-reanalysis/validation_paired.png)

Hình 1. Mọi clip validation, gồm ca xấu nhất. Trục ngang là full−base SI-SDR dB, trục dọc là ID clip; đường chấm là ngưỡng thực dụng +0,5 dB. Nguồn: paired_differences.csv.

![Chênh lệch từng clip test](../results/v2/pilot-reanalysis/test_paired.png)

Hình 2. Test pilot có bảy trong tám clip tăng nhưng độ lớn nhỏ. Không bỏ clip giảm. Trục và đường ngưỡng cùng quy ước Hình 1. Nguồn: paired_differences.csv.

## Phân tích thất bại

Chỉ một ca full−base giảm hơn 3 dB trong pilot: 215_DT0, −11,445084 dB. Trường hợp này được giữ nguyên, không sửa âm thanh. Welch PSD đo từ ba WAV target/base/full đã lưu dùng chung trục và đơn vị dBFS/Hz; hash tệp đầu vào ghi trong failure-audit/provenance.json. Phổ full suy giảm ở nhiều vùng so với target, đặc biệt các vùng ngoài dải trung. Đây là bằng chứng về thay đổi phổ, không đủ để phân biệt mất thành phần hữu ích, sai pha, khác căn chỉnh hay tác động riêng của denoise/dereverb. Phần bổ sung đối chiếu các nhánh và chỉ ra bước dereverb đi cùng mức giảm; cơ chế âm học sâu hơn chưa được xác nhận.

![Phổ của ca giảm mạnh nhất](../results/v2/pilot-reanalysis/215_DT0_spectrum.png)

Hình 3. Phổ Welch trung bình hai kênh, trục ngang Hz dạng log, trục dọc dBFS/Hz; cùng giới hạn đồ thị cho target, base và full. Nguồn: results/v2/failure-audit/spectra.csv, đo bằng scripts/extract_failure_spectra.py từ WAV pilot, không chạy lại mô hình.

Demo chỉ có một bản phối thật, chưa đủ ba bản phối theo rubric E1. Tám tệp có 441.000 mẫu ở 44.100 Hz, hữu hạn và đồng bộ. Keyboards RMS −102,309422 dBFS, peak 0,0001263186, thất bại ngưỡng QA không im lặng −80 dBFS. Mapping key_mss khớp upstream; replay CPU trước migration cho cùng mẫu PCM, không phải cùng hash toàn tệp WAV. Tương quan keyboards với mixture trừ bảy nguồn khác khoảng −0,080286; chưa có bằng chứng đủ để gọi là sao chép phần dư. Thiếu reference keyboards nên chưa phân biệt vắng nguồn với lỗi bỏ sót. Không tăng gain, thay stem hoặc lọc để che lỗi. Nguồn mới: demo_stems.csv và demo_correlations.csv; audit replay trước đó: docs/KEYBOARDS_AUDIT.md. Drums peak vượt 1 được giữ trong WAV float; playback có thể clip, không normalize mẫu nghiên cứu.

## Hạn chế

Mẫu chỉ 4 clip mỗi điều kiện. Metadata challenge không có song_id; validation ID cũng chưa xác minh bài gốc. Audit nguồn công khai tìm được 125 vocals non-blind và chỉ 16 vocals streaming có target. Vì vậy chưa đạt 30 clip và 15 bài mỗi điều kiện hay chứng minh không rò bài giữa hai split. RawStems có tên bài nhưng X-LANCE công bố đã học RawStems; chưa có danh sách đầy đủ để kiểm contamination. Dùng một tập RawStems mới với suy hao tổng hợp là nghiên cứu khác và phải công khai phạm vi trước khi chạy.

Pilot và ablation đảo tiếp theo chạy CPU; GPU notebook chưa chạy. Không huấn luyện hoặc đổi checkpoint. Tests integration dùng FakeStore để kiểm logic, không chứng minh chất lượng mạng. make reproduce tạo lại bảng và hình từ điểm CSV và phổ đã đo; chưa tái chạy toàn pipeline từ raw audio/checkpoint nên A2 còn FAIL. Các giới hạn này không thể khắc phục bằng thêm bootstrap hay nhân bản clip. Chưa chạy gate, power theo bài, đánh giá nhạc cụ mở rộng hoặc nghiên cứu nghe có hệ thống; thứ tự đảo đã chạy ở bổ sung validation.

## Bổ sung kiểm tra ID và nguồn dữ liệu

Lượt tiếp tục đã trích ID từ thư mục Artist|Title của RawStems và official roster MSRKit, không suy từ hash audio. Sáu archive hiện có 489 thư mục bài chứa 3889 raw vocal tracks; roster ghi 444 train và 49 test, archive đối chiếu được 440 train và đủ 49 test, không trùng ID chính thức. Tuy nhiên 20 dòng pilot vẫn chưa ánh xạ về bài gốc. Kiểm tra disjoint trả FAIL vì missing IDs, không báo hai tập rỗng là không trùng. Test xác nhận chưa mở. Nguồn: results/v2/song-ids-20261102/pilot_clip_to_song.csv và rawstems_vocal_tracks.csv; docs/SONG_IDS.md ghi URL và lệnh.

Nguồn mở rộng đã kiểm kê gồm 3.250 cặp MSRBench vocals (250 source clips qua 13 điều kiện); 141 challenge vocals có target; 1.000 synthetic vocals pairs trong RawStems; 489 bài RawStems gốc; 235 UUID vocals MoisesDB từ benchmark chính thức; 150 tracks MUSDB18-HQ theo release; 64 vocal songs MedleyDB V1 và 29 V2 theo metadata/roster; 149 metadata vocals MUSDB25. Không cộng các nguồn trùng bài và không coi processed MSS stems là dry MSR ground truth. License/khả năng truy cập/giới hạn từng nguồn ở docs/VOCAL_SOURCES.md và source-catalog-20261102/vocal_song_catalog.csv. Chưa đủ 15 bài xác minh cho cohort hiện tại. Power mô phỏng theo bài chưa chạy; với tối đa 4 bài của pilot non-blind, p nhỏ nhất của Wilcoxon exact hai phía là 0,125 nên không thể đạt alpha 0,05 ngay cả trước Holm. Đây là giới hạn độ phân giải kiểm định, không phải N_power được ước lượng từ test.

## Bổ sung ablation đảo thứ tự đã chạy

Đã chạy 36 output CPU mới trên đủ 12 validation clips: D(S(x)), S(R(x)), D(S(R(x))). Đối chứng base/pre/post/full dùng 48 WAV pilot đã lưu, tính lại SI-SDR khớp số cũ trong 1e-6. Commit giao thức trước inference là 20bd693; checkpoint, chunk 5 s, overlap 50%, fp32, 4 threads và guard 10 dB giữ nguyên. R trên mixture là stress test ngoài phân phối của dereverb vocals. Không chạy test, không chọn nhánh theo điểm để thay cấu hình xác nhận.

Bảng 2. Chênh lệch SI-SDR của mọi contrast đã khai báo, đơn vị dB; mean theo 12 clip, không phải 12 bài. Source: order-validation-20261102/analysis/summary.csv.

| Contrast | Mean dB | Clip tăng | Min đến max dB |
|---|---:|---:|---|
| denoise_after-pre | -0.011322 | 3/12 | [-0.070210, +0.017906] |
| dereverb_before-post | +0.105257 | 2/12 | [-0.789914, +3.822802] |
| reverse_full-full | +0.093641 | 4/12 | [-0.826360, +3.795057] |
| denoise_after-base | -0.003991 | 4/12 | [-0.014335, +0.004103] |
| dereverb_before-base | -1.202471 | 0/12 | [-7.636108, +0.000000] |
| reverse_full-base | -1.206893 | 2/12 | [-7.650027, +0.004103] |

![Ablation đảo thứ tự](../results/v2/order-validation-20261102/analysis/order_changes.png)

Hình 4. Ba contrast thứ tự trên từng clip validation; trục ngang Δ SI-SDR dB, trục dọc ID clip. Không suy luận significance theo bài khi IDs chưa xác minh. Nguồn: analysis/paired_deltas.csv.

Reverse_full so với full có mean +0,093641 dB nhưng median −0,026464 dB và chỉ 4/12 clip tăng; so với base vẫn −1,206893 dB, chỉ 2/12 tăng. Không coi đây là cải tiến tổng quát. Guard kích hoạt ở cả bốn DT4 trong nhánh R trước tách; post/full gốc cũng bật guard trên bốn DT4. R bị bỏ qua, nên điểm bằng nhau không chứng minh hai thứ tự tương đương khi dereverb thực sự chạy. Nguồn: timings.csv và scores.csv của validation.

## Bổ sung nguyên nhân ca xấu và kiểm tra keyboards

Phân rã 215_DT0: pre−base chỉ −0,006648 dB, post−base−11,458911 dB, full−pre−11,438436 dB. Với clip này, mức giảm đi cùng dereverb sau tách, không phải denoise trước tách. Zero-lag correlation giảm 0,150355→0,040688; năng lượng chiếu target giảm 241,689→3,186 mạnh hơn phần dư 10449,404→1921,092. SNR tăng 4,901932 dB và LSD giảm 0,140430 dB, nên không diễn giải thành chất lượng nghe giảm tương ứng. RMS giảm 7,447543 dB dưới guard 10 dB nên guard không kích hoạt. Dải 2–8 kHz và 8–22,05 kHz bị suy giảm công suất/tương quan pha. Đây là bằng chứng về module và waveform, chưa phân biệt chắc mất backing vocals với thay đổi room/phase; không shift tín hiệu hoặc sửa metric. Nguồn: failure-diagnostics-20261102/contrasts.csv, metrics.csv, bands.csv.

Upstream hỗ trợ keyboards: ans.py chọn key_mss, config target_stem Kbs và code chuyển head index 5. Positive control validation chọn trước filename đầu tiên, Keyboards/target/0.flac, có tín hiệu. Đã chạy trực tiếp key_mss và denoise→key_mss, không thay file demo.

Bảng 3. Keyboard control validation, SI-SDR dB và RMS dBFS; target tự so với nó chỉ là mốc phép đo, không phải model. Source: keyboards-control-20261102/measurements.csv.

| Control | RMS dBFS | SI-SDR dB | Peak |
|---|---:|---:|---:|
| target | -28.600192 | Không áp dụng | 0.28411630 |
| direct_key | -23.467943 | -5.242081 | 0.48927611 |
| denoise_then_key | -23.476236 | -5.233779 | 0.48920405 |

Mẫu đối chứng tạo output không im lặng, nhưng SI-SDR trực tiếp −5,242081 dB và sau denoise −5,233779 dB vẫn âm. Điều này chứng minh adapter không luôn trả im lặng; không chứng minh chất lượng phục hồi đã đạt.

Chưa có reference keyboards được xác minh cho chính demo nb_Vocals_054. Kiểm 189 keyboard-mixture LFS entries không tìm thấy encoded file trùng input; chỉ dùng cho exact-file lookup, không suy song ID. Không loại trừ cùng PCM khác encoding. Control không chứng minh keyboards vắng mặt hay phục hồi đúng trong demo. Keyboards demo vẫn −102,309422 dBFS và giới hạn này chưa giải quyết.

## Trạng thái thực hiện sau bổ sung

ĐÃ CHẠY: đối chiếu metadata/roster/license, 12 clip đảo thứ tự CPU, diagnostic 215_DT0 và keyboard validation control, tests/lint/coverage, cập nhật bảng/hình. BỊ CHẶN: song identity của cohort hiện tại và xác nhận không trùng bài; test xác nhận chỉ được mở khi mục này PASS cùng các điều kiện prereg. CHƯA CHẠY: test xác nhận, gate fit/eval theo bài, power mô phỏng theo bài, GPU notebook, train/fine-tune, ba demo và nghiên cứu nghe. Không tuyên bố DONE khi final_check còn FAIL.

## Kết luận

Validation full−base trung bình −1,30 dB, chỉ 4/12 clip tăng; 215_DT0 giảm −11,4 dB. Test +0,136 dB là nhỏ, H2 non-blind +0,178 dB chưa đạt ngưỡng +0,5 dB. Với 4 clip mỗi điều kiện và thiếu song ID, kết quả chỉ thăm dò; không thể khẳng định bật phục hồi luôn có ích. Keyboards gần im lặng vẫn là giới hạn chưa giải quyết. Nghiên cứu mở rộng CHƯA DONE theo rubric; bảo toàn kết quả âm và dừng trước test chưa đủ điều kiện là kết quả kiểm tra, không phải hoàn thành nghiên cứu.

## Tái lập và thời gian thực thi

Chạy make test để kiểm số học, ràng buộc dữ liệu, pipeline bằng mocks, coverage/lint và hồi quy. Chạy make reproduce để dựng lại các bảng số/hình rồi so với bản lưu; scripts/final_check.sh in PASS/FAIL cho A1 đến G2 và commit thật, trả lỗi nếu chưa đạt. environment.lock đóng băng môi trường; manifest hash dữ liệu/checkpoint và audit bảo toàn nằm trong results/v2/integrity. Danh mục file thay đổi và toàn bộ file Spambase cũ được nêu trong PR và docs/MIGRATION_INVENTORY.md.

runtime_original.csv lưu thời gian từng nhánh/clip từ pilot gốc; các nhánh chia sẻ công đoạn nên không cộng các dòng thành wall time toàn thí nghiệm. Wall time tổng pilot gốc không được ghi đủ để báo chính xác. Thời gian audit metadata, trích phổ và phân tích mới lấy từ execution_times.csv; đây là phép đo thật của công việc tương ứng, không phải thời gian train. Việc chưa chạy không có số thời gian giả.

## Tài liệu tham khảo

[1] Music Source Restoration. https://arxiv.org/abs/2505.21827

[2] The SJTU X-LANCE Lab System for MSR Challenge 2025. https://arxiv.org/abs/2602.09042

[3] Restore, Separate, Restore: A Modular Framework for Music Source Restoration. https://arxiv.org/abs/2610.08284

[4] MSRBench: A Benchmarking Dataset for Music Source Restoration. https://arxiv.org/abs/2510.10995

[5] Summary of The Inaugural Music Source Restoration Challenge. https://arxiv.org/abs/2601.04343

[6] SDR - half-baked or well done?. https://arxiv.org/abs/1811.02508

[7] Music Source Separation with Band-Split RoPE Transformer. https://arxiv.org/abs/2309.02612

[8] Hybrid Transformers for Music Source Separation. https://arxiv.org/abs/2211.08553

[9] Moisesdb: A dataset for source separation beyond 4-stems. https://arxiv.org/abs/2307.15913

[10] Bootstrap Methods: Another Look at the Jackknife. https://doi.org/10.1214/aos/1176344552

[11] Individual Comparisons by Ranking Methods. https://doi.org/10.2307/3001968

[12] A Simple Sequentially Rejective Multiple Test Procedure. https://www.jstor.org/stable/4615733

[13] SciPy 1.0: fundamental algorithms for scientific computing in Python. https://doi.org/10.1038/s41592-019-0686-2
