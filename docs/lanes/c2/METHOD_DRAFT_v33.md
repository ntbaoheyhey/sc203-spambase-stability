# Bản nháp kỹ thuật IAD cho C1

*We study degradation-aware input conditioning in a frozen audio decoder.* IAD kiểm tra liệu bản nhạc bị lỗi X còn giữ chi tiết giúp khôi phục bản sạch C ở cùng Audiobox PQ với phép trộn X và đầu ra SonicMaster hay không. E2 dùng latent oracle từ C. E3 dùng latent ẑ do SonicMaster dự đoán từ X. Phép đánh giá E3 ghép các hệ trên 32 nguồn DEV_FIT thuộc danh mục SonicMaster đã thấy khi huấn luyện.

## Kiến trúc và huấn luyện

IAD giữ cố định SonicMaster cùng encoder và decoder Oobleck. Sau mỗi tầng trong năm tầng tăng độ phân giải của decoder, adapter nhận trạng thái hₗ và đặc trưng eₗ(X) của encoder có cùng kích thước. Hai phép tích chập 1 × 1 đưa hai đầu vào về 32 kênh mỗi nhánh. Adapter nối chúng theo chiều kênh, áp dụng tích chập độ rộng 3 và SiLU, rồi chiếu về số kênh của tầng bằng tích chập 1 × 1. Trạng thái tiếp theo là hₗ + w Aₗ(eₗ(X), hₗ), với w trong [0, 1]. Trọng số và bias của phép chiếu cuối khởi tạo bằng 0. Cả năm adapter có tổng cộng 229.856 tham số học. Khi w = 0, mô hình gọi trực tiếp decoder gốc. [Mã adapter và decoder](../../../src/lanes/c2/iad/model.py)

Các tầng decoder lần lượt tăng độ phân giải thời gian theo hệ số 8, 8, 4, 4 và 2. Số kênh đầu ra tương ứng là 1.024, 512, 256, 128 và 128. Theo cùng thứ tự, adapter lấy đặc trưng X ở các block encoder có chỉ số 3, 2, 1, 0 và ở phép tích chập đầu tiên. StableSR, FlashSR và BaME là các tiền lệ dùng điều kiện đầu vào để bảo toàn chi tiết. Trên SonicMaster, câu hỏi thực nghiệm là các đặc trưng trước bottleneck giúp khôi phục chi tiết nào và mang lỗi nào của X trở lại bản phục hồi. [Thiết kế IAD](IAD_DESIGN.md) · [Đối chiếu với các phương pháp trước](learn/input_conditioned_prior_art.md)

E2 lấy mode của phân bố hậu nghiệm từ cửa sổ C. E3 dùng ẑ theo cấu hình SM5 PR5 của tác giả, với FP32, 10 bước Euler, guidance 1 và seed 0. Với clip stereo 30 giây ở 44,1 kHz, tensor ẑ có 2 chunk, 64 kênh và 645 frame mỗi chunk. Hai chunk bắt đầu tại mẫu 0 và 880.640, chứa lần lượt 1.320.960 và 442.360 mẫu thật. Mỗi microbatch lấy đều một nguồn, một biến thể trong nguồn, rồi một cặp (chunk, vị trí cửa sổ) trong tất cả các vị trí hợp lệ của biến thể. Cửa sổ có 96 frame latent ứng với 196.608 mẫu. Loss dùng 131.072 mẫu giữa sau khi bỏ 16 frame ở mỗi đầu. Latent E3 giữ ngữ cảnh của chunk lúc SonicMaster dự đoán, còn E2 mã hóa trực tiếp cửa sổ huấn luyện. [Cách lấy mẫu và ghép latent](../../../src/lanes/c2/iad/chunked_data.py)

Hàm mất mát là tổng của L1 trên waveform và một thành phần phổ. Ở mỗi kích thước FFT (512, 1.024, 2.048), thành phần phổ cộng spectral convergence với L1 giữa hai phổ log-magnitude, rồi lấy trung bình qua ba kích thước. Mỗi STFT dùng cửa sổ Hann, bước dịch bằng một phần tư kích thước FFT và `center=False`. Waveform giữ gain và căn thời gian gốc. Mỗi bước AdamW tích lũy gradient từ bốn microbatch cỡ một, với learning rate 10⁻⁴, weight decay bằng 0 và seed 20333. Huấn luyện dùng FP32, bật TF32 cho matmul và cuDNN, và dùng gradient checkpointing kiểu non-reentrant. E2 chạy 400 bước trên 64 nguồn TRAIN. E3 chạy 2.000 bước trên 147 nguồn, tương ứng 8.000 cửa sổ. [Hàm mất mát](../../../src/lanes/c2/iad/losses.py) · [Cấu hình E3 đã khóa](../../../outputs/lanes/c2/shared_e3_recipe_v33.json)

IAD-S là đối chứng cùng kiến trúc. Trong cả huấn luyện và suy luận, tín hiệu điều kiện của nó là bản FLOAT của S = D(ẑ), đầu ra SonicMaster được phát hành cùng latent. Hai hệ cắt X hoặc S tại cùng tọa độ và dùng cùng encoder. IAD-S có cùng 229.856 tham số học, khởi tạo, nguồn, thứ tự cửa sổ, loss và lịch AdamW như IAD nhận X. Mỗi hệ học trọng số adapter của riêng mình. Checkpoint lưu trọng số học, trạng thái optimizer/scaler, RNG, số bước, cấu hình và phép đo ban đầu trên tám nguồn TRAIN cố định. E3 hoàn tất trong một phiên (`6794d3ff`). IAD-S khôi phục từ bước 1.938, chạy tiếp 62 bước (`3620ef3b`). Loss ban đầu trên tám nguồn là 1,99603 cho cả hai hệ. Loss cuối là 1,47512 với X và 1,54168 với S. [Hồ sơ E3](E3_TRAINING_v33.md) · [Kết quả IAD-S](../../../outputs/lanes/c2/jobs/c2-v34-iads-train-r3/collected/iad-train/result.json) · [Kiểm thử checkpoint](../../../outputs/lanes/c2/iad_checkpoint_verified_v33.json)

DFT0 tinh chỉnh toàn bộ decoder từ cùng latent, giữ encoder đóng băng và tắt đường X bằng `--no-x`. DFT0 dùng cùng thứ tự lấy mẫu, số bước, learning rate, crop, loss và precision. Trong E2, cả 1.600 cửa sổ ghép trùng nguồn, biến thể và tọa độ giữa hai hệ. DFT0 học 78.122.626 tham số. Hiệu IAD trừ DFT0 đo chênh lệch giữa hai chiến lược thích nghi với số tham số khác nhau. E2 đã render 140 waveform ở năm mức w trên bốn nguồn (28 cặp). Ở w = 1, IAD oracle hơn DFT0 +0,06778 Mel-SSIM (CI95 0,05120 đến 0,08436), trong khi một số chỉ báo reverb và xband diễn biến bất lợi. [Huấn luyện E2](E2_TRAINING_v33.md) · [So sánh ghép cặp E2](E2_PAIRED_FAST_v33.md)

DFT0 thực dụng hoàn tất 2.000 bước trên cùng 147 nguồn TRAIN, checkpoint `a4ab42e1`. Trên tám cửa sổ TRAIN cố định, tổng loss cuối của DFT0 là 1,31810. So với DFT0, E3 có loss cao hơn 0,15702 [CI95 mô tả trên tám nguồn 0,01615 đến 0,27800], trong đó 0,14869 đến từ MR-STFT. DFT0 khớp mục tiêu tái tạo tốt hơn trên sáu trong tám cửa sổ này. C4 đã giao 224 waveform từ checkpoint DFT0 cho C3 để so fidelity và chất lượng cảm nhận trên đúng 32 nguồn. [Checkpoint và kết quả DFT0](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/5d7d28a562cdf848e1e04ef22dedfe6f0b09c5e2/outputs/lanes/c4/jobs/c4-v33-dft0-e3-r1/collected/c4-v33-dft0-e3-r1/result.json) · [So sánh TRAIN ghép theo nguồn](../../../outputs/lanes/c2/v34_practical_dft0_train/paired_train_probes.csv)

## Waveform và mốc tham chiếu

Renderer giải mã từng chunk, giới hạn biên độ trong [−1, 1] trước khi crossfade theo PR5 rồi cắt về 1.323.000 mẫu gốc. C3 chấm trên 1.320.960 mẫu đầu của cả hai kênh. Các chỉ báo sau clamp/crossfade dùng đoạn clip đã ghép. Hai trường `raw_chunk_peak` và `raw_chunk_clipped_fraction` đo trước clamp trên từng chunk, gồm cả overlap và padding. Trong E2, chẩn đoán độ trễ dùng bước tám mẫu trên bốn nguồn. [Quy trình render](learn/render_transport.md) · [Giới hạn của các chỉ báo E2](E2_RAW_DIAGNOSTICS_v33.md)

Renderer xuất WAV FLOAT và đọc lại PCM sau khi ghi. Trong E3, `IAD_SONIC_w0000` là đầu ra FLOAT khi giải mã lại ẑ với adapter tắt. S tham chiếu của tác giả là bản PCM16. S FLOAT là bản trước khi lượng tử hóa của cùng lần xuất S. Sai khác mẫu tuyệt đối lớn nhất giữa E3 ở w = 0 và S FLOAT là 3,10 × 10⁻⁶ trên đoạn chấm của 224 cặp. C3 báo FAD-CLAP so với S PCM16 và so với chính E3 ở w = 0 trong cùng lượt lấy mẫu theo nguồn. Mốc thứ hai giữ cố định điều kiện render và xuất file. Hai mốc codec khác là `C_ORACLE_ROUNDTRIP` = D(E(C)) và `Cv_FLOAT` = D(E(X)). [Đối chiếu waveform](../../../outputs/lanes/c2/jobs/c2-v34-w0-reference32-r1/collected/w0-reference/result.json) · [Đối chiếu FAD](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-fad-k4-r1/output)

## Đóng góp của tín hiệu X

Mỗi hệ E3 đúng X, IAD-S và IAD-shuffle dùng đủ năm mức w (0, 0,25, 0,50, 0,75 và 1) trên cùng 224 biến thể của 32 nguồn. Bốn nguồn ban đầu và 28 nguồn bổ sung đều dùng latent dự đoán. Mỗi hệ tạo 1.120 waveform. E3 đúng X và IAD-S cho biết thay tín hiệu điều kiện trong cả học và suy luận ảnh hưởng thế nào ở cùng cường độ adapter. Ở w = 0, PCM trùng nhau trên cả 224 cặp. Ở w = 1 trên 32 nguồn, hiệu E3 đúng X trừ IAD-S là +0,13725 Mel-SSIM (CI95 0,12024 đến 0,15271), +0,6364 dB Multi-Mel-SNR (0,3842 đến 0,9027) và −0,10115 Audiobox PQ (−0,22810 đến +0,02962). [Cohort E3](../../../outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json) · [Hiệu ghép theo nguồn của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/464389a27efff1e26d68d098591a48c2d2677cde/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-iads-k4-r1/iad_s_k4.csv)

IAD-shuffle giữ checkpoint đã học từ X và latent của clip đích, chỉ thay X lúc suy luận. C2 dùng seed 20333 ghép mỗi nguồn với một bài khác cùng độ dài và giữ cặp này suốt năm mức w. C3 chiếu Y_shuffle − Y_đúng lên X_cho − X_đích, chia cho năng lượng của hiệu hai X trên đoạn stereo đã chấm. Hệ số dương biểu thị thay đổi output cùng hướng với thay đổi X. Hệ số có thể vượt 1 và chỉ xác định khi mẫu số dương. C3 cũng đo hiệu MSE tới X cho và tới C đích. Ở w = 1 trên 32 nguồn, hệ số chiếu trung bình là 0,671 (CI95 0,342 đến 1,132) và MSE tới C đích tăng 0,00600 (0,00395 đến 0,00846). CI lấy mẫu lại nguồn đích, có điều kiện trên hoán vị đã dùng. [Cách ghép nguồn cho](../../../src/lanes/c2/iad/conditioning.py) · [Kết quả shuffle của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/08def8d97d58f8c795659f85e7072f94bf35a638/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-donor-r1/donor_summary.csv)

Phép ghép giữ nguyên số nhãn lỗi ở từng cặp. Có 7 cặp trùng bộ nhãn, 36 cặp trùng một phần và 181 cặp không có nhãn chung. Trong 32 cặp nguồn, 9 bài có vocal nhận X từ bài instrumental và 9 bài instrumental nhận X từ bài có vocal. C2 dùng điểm theo cặp của C3 để mô tả riêng ba nhóm nhãn, lấy trung bình biến thể trong từng nguồn đích rồi cân đều nguồn. Ở w = 1, cả bảy cặp trùng bộ nhãn (bảy nguồn) dịch gần X cho hơn theo MSE, với hiệu trung bình −0,04812 (CI95 −0,08421 đến −0,01727). Hệ số chiếu có trung vị 0,341. Hiệu MSE tới C đích trong nhóm này là +0,00389 (CI95 −0,00318 đến +0,01223). Đây là phép phân tích thăm dò trên các bản ghi khác nhau, với cường độ lỗi có thể khác nhau ngay cả khi tên lỗi trùng khớp. [Gói shuffle](../../../outputs/lanes/c2/requests/v34_shuffle_devfit32_full.json) · [Phương pháp phân nhóm](learn/attribution_controls.md) · [Kết quả theo nhóm nhãn](../../../outputs/lanes/c2/v34_shuffle_label_overlap.csv)

C3 đã chấm đủ DFT0 và shuffle trên DEV_FIT32. Trên hợp FOCUS/vocal (28 nguồn/140 cặp), E3 w = 0,25 trừ DFT0 ở cấu hình cố định cho +0,03796 Mel-SSIM [0,03013 đến 0,04562], +1,22691 dB Multi-Mel-SNR [1,04095 đến 1,41909] và +0,08773 PQ [−0,02695 đến 0,18534]. Ở cùng w, IAD-S trừ DFT0 cho +0,00189 Mel [−0,00372 đến 0,00796] và +0,68528 dB [0,49815 đến 0,88387]. Trên 32 nguồn, cùng w = 0,25, thay X đúng bằng X của bài khác làm giảm 0,09673 Mel, 0,51727 dB và 0,13593 PQ. [Ba đối chiếu decoder](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/def722cff7ad43bc2cec9ce668db7978340880b9/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-e0-scalar32-r1/e3_paired.csv) · [Điểm hoán vị](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/def722cff7ad43bc2cec9ce668db7978340880b9/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-joint11-r1/e3_paired.csv)

Để kiểm tra vai trò của X trên bản phối, chúng tôi cũng ghép đồng thời IAD-S và shuffle với cùng PQ của E3 trong từng lượt lấy mẫu nguồn. Mỗi chỉ số dùng đối chứng có fidelity cao hơn qua mọi giao điểm. Ở w = 0,25 trên 32 nguồn/224 cặp, 8.171/10.000 lượt khớp được cả hai. Mức lợi nhỏ hơn của E3 là +0,03883 Mel-SSIM [CI95 có điều kiện 0,03228 đến 0,04746] và +0,53714 dB Multi-Mel-SNR [0,41245 đến 0,66641]. Các lượt giữ cố định bài cho X trong đối chứng shuffle. [Bảng cả năm mức w](../../../outputs/lanes/c2/v34_conditioning_joint_pq.csv)

Trên 28 nguồn/140 biến thể FOCUS, 6.462/10.000 lượt đạt cùng PQ của E3 ở w = 0,25 với cả IAD-S và shuffle. Hiệu nhỏ hơn của E3 là +0,03294 Mel-SSIM [CI95 có điều kiện 0,02672 đến 0,04167] và +0,56102 dB Multi-Mel-SNR [0,37912 đến 0,74322]. Trong cả 6.462 lượt, hai đầu S và X cũng kẹp PQ đích nên blend có ít nhất một giao điểm trong mỗi lượt. [Phép ghép chung trên FOCUS](../../../outputs/lanes/c2/v34_focus_conditioning_joint_pq.csv)

Chúng tôi nội suy ViSQOL tại mọi giao điểm PQ của bản phối và giữ điểm ViSQOL cao nhất của mỗi đối chứng. Ở w E3 = 0,25 trên 32 nguồn/224 biến thể, mức lợi nhỏ hơn so IAD-S và shuffle là +0,03652 MOS-LQO [CI95 có điều kiện 0,01587 đến 0,06484] trong 8.171/10.000 lượt ghép được cả hai. Trên FOCUS 28 nguồn/140 biến thể, hiệu tương ứng là +0,05096 [0,02883 đến 0,08143], dương trong cả 6.462 lượt ghép chung. FAD của từng arm được C3 tính trên toàn panel tại cùng w. [ViSQOL tại PQ của E3 ở năm mức w](../../../outputs/lanes/c2/v34_visqol_matched_controls.csv)

## Fidelity tại cùng Audiobox PQ

C3 lấy PQ của E3 đúng X tại từng w làm đích. Với IAD-S, C3 nội suy tuyến tính theo từng đoạn nối hai w kề nhau. Bảng dưới dùng blend (1 − α)S + αX ở 11 mức α ban đầu từ 0 tới 1 với bước 0,1. C4 đã khóa thêm 0,05, 0,15, 0,25, 0,35 và 0,45 trước khi chấm năm mức đó. Trên lưới 16 nút, C2 nội suy giữa hai arm kề nhau theo tọa độ α trong yêu cầu của C4. Khi nhiều đoạn giao PQ đích, mỗi metric dùng giá trị fidelity cao nhất của đối chứng trong các giao điểm. Phép so chỉ xác định trong miền PQ đã đo. Do đó, một đoạn khác của IAD-S có thể cho fidelity cao hơn ở đúng PQ của w = 0 dù hai waveform khi tắt adapter trùng nhau. C3 tính lại PQ đích, các giao điểm và hiệu fidelity trong 10.000 lượt bootstrap ghép theo nguồn (seed 20261120). Bảng ghi số lượt có giao và số lượt thiếu giao. CI95 tính trên riêng các lượt có giao là một khoảng có điều kiện. [Yêu cầu so IAD-S](../../../outputs/lanes/c2/requests/v34_iads_devfit32_full.json) · [Quy tắc so blend](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/f5cefab457dc96eb3c3ead80a1bdd25dbd1af9ab/docs/v33/G1_RULE.md)

C3 cân đều nguồn sau khi lấy trung bình các biến thể đủ điều kiện trong mỗi nguồn. Ngoài toàn bộ DEV_FIT32, hợp FOCUS/vocal đã khóa gồm các hàng đơn lỗi đủ tiêu chí của dark, xband, comp, volume và bảy biến thể của mỗi nguồn có vocal. Mỗi hàng chỉ góp một lần, tổng cộng 140 cặp trên 28 nguồn. C3 báo thêm sai số thuộc tính theo từng lỗi, KL thô, FAD-CLAP và ViSQOL khi có điểm. [Định nghĩa FOCUS](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/0096927e2665a03bf21786d93b3a0c1c21c72ce6/docs/v34/FOCUS_v34.md)

Ở PQ của E3, hiệu E3 trừ đối chứng hiện có độ phủ khác nhau. Các khoảng dưới đây là CI95 pointwise. Với mỗi hàng có dưới 10.000 lượt giao, CI95 có điều kiện trên các lượt có giao. Ở w = 0,75 và 1, PQ trung bình của E3 nằm ngoài miền PQ trung bình của IAD-S trên DEV_FIT32 và trên hợp FOCUS/vocal đủ 28 nguồn. [Bảng IAD-S từ output gốc](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/464389a27efff1e26d68d098591a48c2d2677cde/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-iads-k4-r1/iad_s_k4.csv) · [Bảng blend của E3 thực dụng](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/524682e76635d2d71937fd7a06ec5ab2a60a5058/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_paired.csv) · [Bảng blend trên 12 nguồn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/452f9246847ec13f625497141f6262cc13301092/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_paired.csv) · [Phân tích riêng các nguồn bổ sung](../../../outputs/lanes/c2/v34_blend_fidelity_intervals/extension_matched_pq.csv)

| Đối chứng và tập nguồn | w của E3 | Nguồn / cặp | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Lượt có giao / 10.000 |
|---|---:|---:|---:|---:|---:|
| IAD-S, DEV_FIT32 | 0,25 | 32 / 224 | +0,03883 [0,03228 đến 0,04746] | +0,53714 [0,41553 đến 0,67202] | 8.701 |
| IAD-S, FOCUS/vocal | 0,25 | 28 / 140 | +0,03294 [0,02645 đến 0,04165] | +0,56102 [0,39634 đến 0,75309] | 7.586 |
| IAD-shuffle, DEV_FIT32 | 0,25 | 32 / 224 | +0,05458 [0,04545 đến 0,06544] | +0,57371 [0,43136 đến 0,72960] | 9.032 |
| Blend, bốn nguồn ban đầu | 1 | 4 / 28 | +0,08678 [0,02799 đến 0,13583] | +0,9772 [0,2823 đến 1,8864] | 10.000 |
| Blend, các nguồn hiện đủ lưới | 0,25 | 12 / 84 | +0,04220 [0,03046 đến 0,05848] | +0,30022 [0,09959 đến 0,75732] | 9.419 |
| Blend, FOCUS/vocal hiện đủ lưới | 0,25 | 12 / 55 | +0,03367 [0,01634 đến 0,04492] | +0,29292 [0,02897 đến 0,64602] | 9.248 |
| Blend, riêng các nguồn bổ sung hiện đủ lưới | 0,25 | 8 / 56 | +0,04608 [0,03240 đến 0,06039] | +0,37211 [0,09696 đến 0,56639] | 8.440 |
| Blend, các nguồn hiện đủ lưới | 1 | 12 / 84 | +0,10071 [0,06713 đến 0,12978] | +0,35526 [−0,11261 đến +0,89540] | 9.999 |

Khi cả hai đối chứng cùng dùng 12 nguồn/84 cặp đã đủ lưới 11 nút, PQ đích E3 ở w = 0,25 là 7,57133. Đường blend đạt đích ở α = 0,09802. Miền IAD-S của cùng cohort là [7,58426 đến 7,63570], nên hiệu điểm chung chưa xác định. Trong 10.000 lượt lấy mẫu ghép theo nguồn, 4.089 lượt có giao với cả hai đường và 4.088 lượt trong số đó có hai fidelity cao hơn cả hai đối chứng. Các phép so trên FOCUS/vocal sử dụng riêng các biến thể đủ điều kiện của panel đó. [Cả năm w trên cùng các nguồn](../../../outputs/lanes/c2/v34_blend_iads_common_pq.csv) · [Lưới đã khóa](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/314f0566aab60d1fef38d19a3b8d8a14ba8e7362/docs/lanes/c4/BASELINE_FREEZE_v34.md)

Trên 32 nguồn, hai đầu S và X đã kẹp PQ của E3 tại w = 0,25 trong 9.032 lượt bootstrap. Trên FOCUS/vocal, số lượt là 7.619. Đây là cận dưới cho số lượt có ít nhất một giao điểm khi đủ lưới blend. Các giá trị fidelity tại giao điểm phụ thuộc vào các nội điểm của đường blend. [Số lượt theo cả năm w](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e0-pq-support32-r1/e3_pq_support.csv)

Trên 32 nguồn và trên 28 nguồn FOCUS/vocal ở w = 0,25, cả hai đường IAD-S và blend đều đạt PQ đích trung bình. Số lượt giao chung khi đủ nội điểm nằm trong 8.175–8.701/10.000 trên 32 nguồn. Trên FOCUS, bảng sau mask cho cận 6.466–7.586. Với lưới 11 nút trên FOCUS, mốc α đầu tiên mất lợi thế ở một trong hai fidelity là 0,23575 [CI95 theo nguồn 0,15167 đến 0,35371]. Hiệu tại cùng PQ còn cần PQ từng nút. [Các mốc FOCUS](../../../outputs/lanes/c2/v34_focus_source_curves/alpha_intervals.csv) · [Cận ghép PQ trên FOCUS](../../../outputs/lanes/c2/v34_focus_source_curves/pq_support_bounds.csv) · [Cận trên 32 nguồn](../../../outputs/lanes/c2/v34_joint_pq_support_bounds.csv) · [So shuffle ở cùng PQ](../../../outputs/lanes/c2/v34_shuffle_matched_pq.csv)

Trong phân tích phụ của tám nguồn đơn lỗi xband (chín biến thể), tại PQ của E3 w = 0,25, hiệu E3 trừ IAD-S là +0,04905 Mel-SSIM và +0,45516 dB Multi-Mel-SNR. CI95 có điều kiện lần lượt là [0,02816 đến 0,06952] và [0,10034 đến 1,02223] dB trên 8.756/10.000 lượt có giao. Khi lần lượt bỏ từng nguồn, cả tám tập bảy nguồn vẫn có hai hiệu điểm dương ở mức w này. Hiệu sai số cosin xband E3 trừ S tăng ở cả tám nguồn và lớn nhất ở 1514378. [Khoảng tin cậy ghép PQ](../../../outputs/lanes/c2/v34_xband_source_sensitivity/matched_pq.csv) · [Độ nhạy theo nguồn](../../../outputs/lanes/c2/v34_xband_source_sensitivity/leave_one_source_out.csv)

DeepAFx-ST là đối chứng tham chiếu phong cách cố định trên dark và xband đơn. C4 cho bộ xử lý nhận X và dùng S của cùng clip làm tham chiếu. Trên xband (8 nguồn/9 cặp), E3 w = 0,25 trừ EQ cho +0,18097 PQ [0,03404 đến 0,33921], −0,16899 Mel-SSIM [−0,21442 đến −0,11712], +4,07102 dB Multi-Mel-SNR [2,54132 đến 5,25695] và −0,11179 sai số cosine [−0,17575 đến −0,05157]. Các hiệu dùng đúng các điểm vận hành. PQ của EQ thấp hơn mọi PQ trung bình của năm mức E3 trên tám nguồn này. [Đối chiếu theo nguồn](../../../outputs/lanes/c2/v34_focus_deepafx/xband_paired.csv) · [Miền PQ thực đo](../../../outputs/lanes/c2/v34_focus_deepafx/xband_pq_support.csv)

ViSQOL của E3 được ghép với PQ, Mel-SSIM và Multi-Mel-SNR bằng đúng mask biến thể trong từng nguồn. Trên 32 nguồn/224 cặp, tăng w từ 0,25 lên 0,50 cho ΔViSQOL +0,04946 [CI95 0,03369 đến 0,06546] và ΔPQ −0,04886 [−0,08265 đến −0,01275]. Từ 0,75 lên 1, ΔViSQOL là −0,02253 [−0,03405 đến −0,01141] và ΔPQ là −0,05479 [−0,07334 đến −0,03658]. Các hiệu giữ cùng nguồn ở hai điểm vận hành. [So sánh giữa các mức w](../../../outputs/lanes/c2/v34_visqol_operating_points.csv)

## Endpoint vocal

Các phép khoanh vùng trước đây cho thấy cả VAE và transformer đều làm thay đổi vocal vượt sàn separator. Độ bất định của so sánh giữa hai tầng vẫn bao gồm trường hợp chúng ảnh hưởng ngang nhau. Panel E3 có 17 bản phối có vocal, mỗi bản có bảy biến thể. C3 quy định tách bằng HTDemucs, SCNet-small và Mel-Band RoFormer. Với từng separator, d là khoảng cách tới vocal của C do chính separator đó tách. Sàn F của mỗi nguồn lấy giá trị lớn nhất giữa mức hiệu chuẩn TRAIN và hai khoảng cách chéo giữa các bản tách vocal của C. C3 tính trung bình bảy biến thể trong từng nguồn đủ cặp rồi báo R = mean[d(S) − d(IAD)] / mean[d(S) − F], kèm tử số, mẫu số và số nguồn. R đo phần sai khác trên sàn được thu hồi dọc toàn hệ thống. R xác định khi mẫu số dương. C3 báo CI95 của R khi có ít nhất hai nguồn và mẫu số dương ở mọi lượt lấy mẫu. Phép đối chiếu riêng cho tầng codec ở E2 dùng D(E(C)) làm mốc ở cả tử và mẫu. [Định nghĩa endpoint vocal của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/464389a27efff1e26d68d098591a48c2d2677cde/docs/lanes/c3/VOCAL_ENDPOINT_v34.md)

Với E2, phép khoanh vùng giữ E(C) cố định và so output với Cv sạch. Trên hai nguồn vocal/14 biến thể ở w = 1, R đạt 26,99% [24,54% đến 34,43%] với HTDemucs, 27,07% [22,72% đến 43,96%] với SCNet-small và 35,54% [31,09% đến 48,53%] với Mel-Band RoFormer. Điểm R ở cấu hình oracle và điểm R thực dụng của E3 dùng các mẫu số riêng theo định nghĩa của C3. [Kết quả E2 do C3 chấm](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e6f40417fae6f0a3430377d42ceccb6e8ea9aae0/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-oracle2-resume-r1/oracle_vocal_summary.csv)

Trên 17 nguồn có giọng (119 cặp), E3 w = 0,25 so với IAD-S ở cùng PQ có hiệu +0,04066 Mel-SSIM [0,03282 đến 0,04658] và +0,59327 dB Multi-Mel-SNR [0,42194 đến 0,74366], có điều kiện trên 5.225/10.000 lượt giao. Đây là phép đo trên bản phối. Trên sáu nguồn có giọng hiện đủ blend 11 mức (42 cặp), PQ của E3 ở w này nằm dưới miền IAD-S. Trong 46.656 cách lấy lại sáu nguồn có thứ tự, chỉ 13 cách có giao với cả hai đối chứng. Các phép tính trên stem được báo riêng theo từng separator. [Fidelity trên 17 nguồn](../../../outputs/lanes/c2/v34_vocal_mix_controls/iads_matched.csv) · [Độ phủ trên sáu nguồn](../../../outputs/lanes/c2/v34_vocal_mix_controls/exact_support.csv)

Trên năm nguồn/35 cặp đã có điểm ở cả ba separator, tăng w từ 0,25 lên 1 làm PQ giảm 0,28057 [−0,39841 đến −0,18098]. Mức tăng R ghép trên chính năm nguồn là 11,43 điểm phần trăm [−0,50 đến 24,57] với HTDemucs, 11,12 [−0,88 đến 20,40] với SCNet-small và 27,00 [10,21 đến 56,22] với Mel-Band RoFormer. So với DFT0 trên năm nguồn này, E3 w = 0,25 gần stem C hơn ở cả năm nguồn với từng separator. [Hiệu khoảng cách và hiệu R theo nguồn](../../../outputs/lanes/c2/v34_vocal_operating_points.csv)

Để so phục hồi giọng ở cùng chất lượng bản phối, chúng tôi lấy đúng các nguồn đủ bảy biến thể, mọi mức của các hệ đang so và cả ba separator. Trong mỗi lượt lấy mẫu lại theo nguồn, chúng tôi nội suy PQ và khoảng cách stem trên cùng đoạn của đường đối chứng. Khi có nhiều giao điểm hoặc một đoạn phẳng đạt đích, mỗi separator dùng khoảng cách đối chứng nhỏ nhất. Lợi thế của E3 so với cả hai hệ dùng hiệu nhỏ hơn trong hai hiệu khoảng cách. Hiệu tỷ lệ phục hồi chia hiệu khoảng cách cho mean[d(S) − F] của cùng lượt. Chúng tôi báo số lượt có giao, khoảng phân vị trên các lượt đó và chỉ báo khoảng của tỷ lệ khi mẫu số dương ở mọi lượt. Trên 4 nguồn/28 cặp có cả IAD-S và shuffle, ở w = 0,25 có 33/256 mẫu nguồn có thứ tự ghép được cả hai. Trên 2 nguồn/14 cặp có lưới blend 11 nút và IAD-S, cả bốn mức w dương đều có 0/4 mẫu ghép được cả hai. [Kết quả với shuffle](../../../outputs/lanes/c2/v34_vocal_matched_controls/conditioning.csv) · [Kết quả với blend](../../../outputs/lanes/c2/v34_vocal_matched_controls/blend_iads.csv)

Trên bốn nguồn vocal/28 biến thể đủ khoảng cách của cả hai lưới blend, PQ của E3 w = 0,25 khớp lưới 16 tại α = 0,13719. So với blend ở điểm này, E3 tăng R lần lượt +6,02 [CI95 có điều kiện 2,16 đến 11,42], +4,12 [−1,17 đến 11,05] và +6,09 [−0,28 đến 13,32] điểm phần trăm theo HTDemucs, SCNet-small và Mel-Band RoFormer. Có 9.420/10.000 lượt nguồn khớp được blend. [Hiệu và mẫu số trên cùng bốn nguồn](../../../outputs/lanes/c2/v34_vocal_matched_controls/blend_grids_iads.csv)

Để biết bao nhiêu lợi thế của E3 so với IAD-S đến từ xband đơn, chúng tôi lấy tổng hiệu của các biến thể xband trong từng nguồn, chia cho số biến thể của nguồn đó trong toàn panel, rồi cân đều các nguồn. Thành phần của các biến thể còn lại dùng cùng mẫu số. Khi ghép PQ, hai thành phần cùng dùng nghiệm IAD-S có fidelity cao nhất trên toàn panel cho từng metric. Trên FOCUS 28 nguồn/140 cặp ở w = 0,25, chín biến thể xband đóng góp +0,00528 Mel [CI95 có điều kiện 0,00161 đến 0,01041] và +0,04279 dB [−0,00070 đến 0,09352]. Phần còn lại đóng góp +0,02766 Mel và +0,51823 dB. [Bảng thành phần theo từng w](../../../outputs/lanes/c2/v34_xband_panel_contribution.csv)

## Điều kiện nhãn lỗi, stem giọng và điểm vận hành

Ứng viên vòng hai `prompt-vocal` dùng nhãn lỗi để điều chỉnh lượng thông tin đưa vào decoder từ bản phối X. Với mỗi biến thể, chúng tôi bật một phần tử trong vector 19 chiều cho từng loại lỗi ghi trong metadata tạo X. Ở tầng l, một lớp tuyến tính và sigmoid biến vector này thành hệ số gₗ. Nhánh thứ hai tách giọng từ toàn bộ X bằng HTDemucs, cắt stem cùng tọa độ với X rồi lấy đặc trưng bằng cùng encoder Oobleck đóng băng. Gọi rₗ và vₗ là hai phần hiệu chỉnh do adapter bản phối và adapter giọng tạo ra. Decoder cập nhật trạng thái thành hₗ + w(gₗrₗ + vₗ). Khi suy luận, hệ nhận các nhãn lỗi cùng với bản phối X. [Mã decoder](../../../src/lanes/c2/iad/model.py) · [Cách tạo nhãn và stem](../../../src/lanes/c2/iad/round2.py)

Văn bản hướng dẫn và nhãn lỗi đi vào hai vị trí khác nhau. C3 truyền câu `prompt` của từng biến thể cho flow matching của SonicMaster khi tạo ẑ từ X. Ở guidance 1, SM5 mã hóa câu này và truyền trạng thái văn bản cho transformer trong các bước Euler. Cả ba cấu hình vòng hai đọc lại cùng ẑ của biến thể trên DEV_FIT32. Cổng trong decoder nhận vector đa nhãn t từ danh sách lỗi đã biết trong metadata. Ví dụ, biến thể `1184762_deg1` có câu “Clean up the noisiness in the audio.” và nhãn `clip`. Ở `no-prompt`, t bằng 0 và ẑ vẫn đến từ lần chạy SonicMaster có câu hướng dẫn của biến thể. Phép so với bản đầy đủ ước lượng lợi ích gia tăng của việc đưa nhãn trực tiếp vào decoder khi đã có latent đó và stem. [C3 tạo latent bằng prompt của biến thể](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/a7e312045e61573150567e8eed67f1077c78f987/src/lanes/c3/latent/worker.py#L264) · [Nhánh mã hóa văn bản ở guidance 1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/a7e312045e61573150567e8eed67f1077c78f987/src/lanes/c3/latent/vendor/SM5/model.py#L389) · [C2 nạp latent và điều kiện decoder](../../../src/lanes/c2/iad/render.py#L192) · [Metadata của DEV_FIT32](../../../outputs/lanes/c2/requests/v34_r2_prompt_vocal_devfit32_full.json)

Ba cấu hình dùng cùng loss tái tạo E3, 459.812 tham số học, 147 nguồn TRAIN, seed 20333 và ngân sách 2.000 bước. Lớp cổng có 95 trọng số nối 19 nhãn với năm tầng cùng năm bias. Trong `no-prompt`, vector nhãn bằng 0 nên gradient từ dữ liệu qua 95 trọng số này bằng 0. Năm bias vẫn có thể học một mức cổng riêng cho từng tầng. Trong `no-vocal`, nhánh chính vẫn đọc bản phối X và encoder nhận waveform bằng 0 ở nhánh giọng. Adapter giọng vẫn nhận đặc trưng của đầu vào cố định đó cùng trạng thái decoder hₗ, nên vẫn có thể học hiệu chỉnh phụ thuộc hₗ. Hiệu full trừ `no-prompt` đo đóng góp của nhãn khi đã có stem. Hiệu full trừ `no-vocal` đo đóng góp của stem khi đã có nhãn. Giao thức ghép cùng biến thể cho từng phép so ở cùng w và tại PQ khớp. [Thiết kế ablation](IAD_DESIGN.md) · [Smoke trên hai nguồn TRAIN và hai nguồn DEV_FIT](../../../outputs/lanes/c2/jobs/c2-v34-round2-smoke-r1/collected/iad-round2-smoke/result.json)

Mỗi ablation có một checkpoint riêng, nên hiệu trên waveform gồm cả thay đổi do adapter học lại với đầu vào tương ứng. Ba cấu hình cho hai hiệu có điều kiện, của nhãn khi có stem và của stem khi có nhãn. Để ước lượng tương tác giữa nhãn và stem trong cùng kiến trúc cần thêm ô bỏ cả hai đầu vào với cùng ngân sách tham số. E3 vòng một dùng 229.856 tham số và làm mốc so giữa hai vòng. Phép đọc g(t) và g(0) bên dưới giữ cố định toàn bộ trọng số của bản đầy đủ.

Trong thí nghiệm D3, C4 dùng HTDemucs để đánh giá hai cách phối lại đầu ra SonicMaster trên 15 nguồn DEV_FIT có giọng (105 biến thể). So với S, hiệu Multi-Mel-SNR của giọng là +0,09050 dB [CI95 −0,39986 đến +0,52712] khi phục hồi riêng giọng và nhạc đệm rồi cộng lại. Khi chỉ thay phần giọng trong S, hiệu là −0,17638 dB [−0,96296 đến +0,43253]. Phương án thay giọng đạt ngưỡng PQ trung bình của bản phối. Cận dưới CI95 của cả hai hiệu vocal đều dưới 0 dB, nên C4 đóng D3 theo luật đã khóa. Trong H-C2, đại lượng cần ước lượng là thay đổi do đưa stem vào decoder. C2 dùng hai cấu hình đã render cùng 17 nguồn có giọng (119 biến thể). [Verdict D3 của C4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/04b29f3a2ce7f6a8623f5665591752e0c2a8ef3f/docs/lanes/c4/D3_VERDICT_v34.md) · [C3 tính lại từ điểm gốc](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/67cfa646aeca9b94049be4d943cf143b6fc8ccb8/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-joint15-k4-r1/SUMMARY.md)

Ở w=0,50 của bản đầy đủ, chúng tôi báo cả hiệu trung bình và số nguồn cải thiện đồng thời Mel-SSIM và Multi-Mel-SNR. Chúng tôi khớp PQ trung bình của panel sau khi cân đều các nguồn. Với mỗi chỉ số fidelity, mọi nguồn dùng chung nghiệm cho điểm đối chứng cao nhất trên đường PQ của panel. Hai chỉ số có thể chọn hai nghiệm khác nhau. Khoảng tin cậy của hiệu trung bình dùng các lượt lấy mẫu lại theo nguồn có giao PQ, mỗi lượt tính lại nghiệm. Bảng theo nguồn ghi số biến thể đủ điểm và mức w dùng cho từng chỉ số. [Phép ghép theo nguồn](../../../scripts/lanes/c2/round2_reference_worker.py)

E3 vòng một dùng điểm vận hành đã khóa w = 0,25. Trước khi có điểm DEV_FIT của vòng hai, chúng tôi đăng ký một ứng viên mới và bốn mức w dương để xét trên FOCUS. Mỗi điểm được mô tả bằng PQ bản phối, hiệu Mel-SSIM và hiệu Multi-Mel-SNR trước blend 16 mức ở cùng PQ. Trong các điểm Pareto có hiệu trung bình dương trước cả blend và DFT0 và có đủ chỉ số chất lượng đạt biên đã công bố, chúng tôi chọn w có nhiều lượt thắng cả bốn phép so nhất. Mỗi lượt lấy lại cùng các nguồn cho mọi hệ. Lượt thiếu giao PQ đóng góp 0 vào số thắng và vẫn thuộc mẫu số 10.000. Khi bằng nhau, ưu tiên PQ gần S nhất rồi đến w nhỏ hơn. Khi nhóm ưu tiên rỗng, chúng tôi báo điểm Pareto mô tả còn giao và điều kiện bất lợi. Khi toàn bộ đường thiếu giao ở điểm trung bình, chúng tôi báo độ phủ và để trống hiệu điểm tại PQ khớp. C3 đánh giá power trên chính ứng viên được chọn trước khi C1 quyết định mở G1. [Quy tắc chọn điểm trên DEV_FIT](DECISIONS.md)

Ở điểm E3 đã khóa w = 0,25, cả hai CI95 của hiệu trước blend tại PQ khớp đều dương trên toàn bộ DEV_FIT32. Trên FOCUS, cả hai khoảng chứa 0. Trên các bản phối có giọng, khoảng của Mel-SSIM dương và khoảng của Multi-Mel-SNR chứa 0. C3 đếm một lượt thắng chung khi cả hai chỉ số đều cao hơn cả blend tại PQ khớp lẫn DFT0 ở w = 1. [Kết quả trên DEV_FIT32 và các bản phối có giọng](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/75721af00ee96409c7fde8165050964016439bfe/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-fit-vocal-r1/operating_points.csv) · [Kết quả trên FOCUS](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/56b18cfa472a5bf6a1a439bff7d2bd9b9922f16a/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-focus-r1/operating_points.csv)

| Panel | Nguồn / biến thể | Có giao PQ | Thiếu giao | Thắng chung / 10.000 | ΔMel-SSIM trước blend [CI95] | ΔMulti-Mel-SNR trước blend, dB [CI95] |
|---|---:|---:|---:|---:|---:|---:|
| Toàn bộ DEV_FIT32 | 32 / 224 | 9.307 | 693 | 9.295 | +0,03849 [+0,02957 đến +0,04832] | +0,24981 [+0,09602 đến +0,45670] |
| FOCUS | 28 / 140 | 8.422 | 1.578 | 8.034 | +0,03422 [−0,00446 đến +0,04403] | +0,26265 [−0,03767 đến +0,53758] |
| Bản phối có giọng | 17 / 119 | 9.282 | 718 | 8.814 | +0,03696 [+0,01562 đến +0,04672] | +0,23319 [−0,03597 đến +0,52512] |

Mỗi panel có 10.000 lượt lấy lại nguồn. E3 vượt DFT0 ở cả hai chỉ số trong đủ 10.000 lượt của từng panel. Các CI95 trước blend tính trên những lượt có giao. Mọi lượt thiếu giao đóng góp 0 lượt thắng. Hàng bản phối có giọng đo fidelity của toàn bản phối. C2 dùng hàng FOCUS làm mốc vòng một khi đối chiếu với prompt-vocal.

Trên FOCUS (28 nguồn/140 biến thể), quy tắc C2-141 chọn điểm mô tả w = 0,50 cho `prompt-vocal`. Ba mức w = 0,25, 0,50 và 0,75 thuộc biên Pareto. Tại w = 0,50, PQ bản phối đạt 7,53381, khớp blend ở α = 0,23590. Ứng viên có cả Mel-SSIM và Multi-Mel-SNR cao hơn cả blend và DFT0 trong 9.363/10.000 lượt. Có 232 lượt thiếu giao, mỗi lượt đóng góp 0 lượt thắng. Hiệu trước blend là +0,07014 Mel-SSIM [CI95 có điều kiện +0,03734 đến +0,08959] và +0,26838 dB [−0,02743 đến +0,62657]. [Điểm của ứng viên](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-focus-r1/operating_points.csv)

Cả bốn mức w dương đều vượt biên sai số xband theo điểm ước lượng. Ở w = 0,50 trên tám nguồn/chín biến thể xband đơn, sai số cosin tăng +0,00966209 so với S [CI95 +0,00155975 đến +0,02557389], với biên +0,00507621. Raw KL trên FOCUS tăng +0,00027808 [+0,00018413 đến +0,00038193], với biên +0,00027433. Khi khóa ứng viên, C3 đã chấm sáu trong tám chỉ số bảo vệ. Bản E0 toàn luật sau đó bổ sung ViSQOL và FAD-CLAP. Các điều kiện đã vượt biên giải thích vì sao C2 dùng nhánh mô tả. C3 đã tính lại số lượt thắng từ điểm gốc ở cả ba panel và xác nhận sáu guard đã đo tại w = 0,50. [Guard trên FOCUS](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-focus-r1/operating_guards.csv) · [Quyết định trên Kaggle](../../../outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json) · [Kiểm độc lập của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/a984b754dca266ba3de8b162374bf0d2d71e4d9c/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-k4-r1/SUMMARY.md)

So với đường E3 vòng một tại cùng PQ trên FOCUS (28 nguồn/140 biến thể), hai CI95 của hiệu `prompt-vocal` trừ E3 đều chứa 0. PQ đích 7,53381 khớp đường E3 trung bình ở w = 0,50198. Hiệu Mel-SSIM là +0,00278 [−0,02953 đến +0,01377] và hiệu Multi-Mel-SNR là +0,01947 dB [−0,02590 đến +0,09652]. Hai khoảng dùng 9.990 lượt có giao. Ứng viên cao hơn E3 ở cả hai chỉ số trong 6.480/10.000 lượt. C3 tính lại từ bản ghi điểm gốc của hai hệ với cùng lượt lấy mẫu nguồn. [Phép tính độc lập của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/a984b754dca266ba3de8b162374bf0d2d71e4d9c/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-e3-reference-k4-r1/frozen_e3_reference_k4.csv)

Chúng tôi cũng đã thử kỹ thuật feature matching bằng loss L1 giữa các đặc trưng mà một critic đóng băng trích từ bản phục hồi và bản sạch. Smoke dùng critic 132.915 tham số, hai bước học critic và hai bước học adapter trên hai nguồn TRAIN, với kiểm tra đường suy luận trên hai nguồn DEV_FIT. [Thiết kế loss](learn/perceptual_loss_v34.md) · [Kết quả smoke của critic](../../../outputs/lanes/c2/jobs/c2-v34-feature-smoke-r1/collected/iad-feature-smoke/result.json)

Ở w=0,50, C3 đo thêm khoảng cách phổ log (LSD) của bản phối. Trong mỗi lượt lấy mẫu lại theo nguồn, C3 lấy LSD thấp nhất của đối chứng trong tất cả các nghiệm khớp PQ. Bảng ghi LSD của `prompt-vocal` trừ LSD của đối chứng, tính bằng dB. Số âm cho biết phổ của ứng viên gần bản sạch hơn theo thước đo này. Các CI95 dùng những lượt có giao. C3 đã xác nhận độc lập cả sáu hiệu. [LSD, các nghiệm PQ và độ phủ](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/97387e63d2caf4352ecff190544d224ba4f35fd0/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-pq-profile-r1/matched_lsd_visqol.csv)

| Panel (nguồn / biến thể) | ΔLSD so với blend [CI95] | Lượt giao blend / 10.000 | ΔLSD so với E3 [CI95] | Lượt giao E3 / 10.000 |
|---|---:|---:|---:|---:|
| DEV_FIT32 (32 / 224) | −3,05148 [−3,88293 đến −2,21071] | 9.973 | +0,02572 [−0,11056 đến +0,36467] | 10.000 |
| FOCUS (28 / 140) | −2,54535 [−3,40535 đến −1,54606] | 9.768 | −0,02332 [−0,27530 đến +0,65172] | 9.990 |
| Bản phối có giọng (17 / 119) | −3,21775 [−4,29902 đến −1,96259] | 9.950 | −0,08885 [−0,27115 đến +0,37082] | 9.993 |

Trên cả ba panel, ứng viên có LSD thấp hơn blend ở mọi lượt có giao. Cả ba CI95 của hiệu so với E3 đều chứa 0. Trên FOCUS, khi cân đều 28 nguồn, PQ bản phối của ứng viên trừ PQ của DFT0 cố định ở w=1 là +0,05127 điểm [CI95 −0,08226 đến +0,17339]. [Kết quả C3-v35-027](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/97387e63d2caf4352ecff190544d224ba4f35fd0/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-pq-profile-r1/SUMMARY.md)

C3-v35-044 cung cấp đường tuyệt đối của bản đầy đủ ở năm mức w cho từng panel. Ở w=0,50, đích Audiobox PQ trên FOCUS (28 bài/140 biến thể) là 7,53381 [CI95 7,26398 đến 7,77427]. Trên panel vocal (17 bài/119 biến thể), đích là 7,16587 [6,82973 đến 7,45405]. Các phép ghép tính lại đích trên những bài được lấy trong từng lượt bootstrap. [Đường PQ, Mel-SSIM và Multi-Mel-SNR trên hai panel](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/c298f51d7cf60381c65ecf90cd4b7fcca92c6b96/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-panel-scores-r1/focus_scores.csv)

### Đáp ứng của năm cổng khi đưa nhãn lỗi vào decoder

Trên FOCUS, đưa nhãn lỗi thật vào checkpoint đầy đủ làm hệ số sigmoid dịch trung bình +0,265 điểm phần trăm. Độ dịch tuyệt đối trung bình là 0,787 điểm. Chúng tôi so hai lần tính trên cùng checkpoint, g(t) với nhãn của biến thể và g(0) với vector bằng 0. Cột cuối so g(t) với năm mức cổng hằng mà bản bỏ nhãn đã học trong lần huấn luyện riêng. Mỗi hiệu tuyệt đối được lấy ở từng tầng trên từng biến thể trước khi tính trung bình. Bảng dùng trọng số bằng nhau cho năm tầng và cho từng bài trong panel. CI95 lấy từ 10.000 lượt lấy mẫu lại theo bài, seed 20261120.

| Tập DEV_FIT | Nguồn / biến thể | Dịch có dấu trong bản đầy đủ [CI95] | Dịch tuyệt đối trong bản đầy đủ [CI95] | Chênh lệch tuyệt đối với cổng của bản bỏ nhãn [CI95] |
|---|---:|---:|---:|---:|
| Toàn bộ | 32 / 224 | +0,231 [0,152 đến 0,303] | 0,871 [0,838 đến 0,904] | 0,864 [0,831 đến 0,897] |
| FOCUS | 28 / 140 | +0,265 [0,186 đến 0,332] | 0,787 [0,742 đến 0,831] | 0,776 [0,730 đến 0,822] |
| Các bài có giọng | 17 / 119 | +0,161 [0,064 đến 0,242] | 0,827 [0,787 đến 0,869] | 0,821 [0,780 đến 0,863] |

Ở điểm đã khóa w=0,50, hệ số nhân với residual từ X là 0,50g. Trên 28 bài FOCUS, độ dịch tuyệt đối của hệ số này là 0,393 điểm phần trăm [CI95 0,371 đến 0,415]. Khi đặt nhãn bằng 0 ở cả hai checkpoint, chênh lệch tuyệt đối trung bình giữa năm mức nền là 0,041 điểm phần trăm. Cổng của bản bỏ nhãn có cùng giá trị cho cả 224 biến thể ở từng tầng. [Hệ số theo từng tầng và CI95](../../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-label-gates32-r1/collected/round2-gates/gate_response.csv) · [So sánh các mức nền và hai checkpoint](../../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-label-gates32-r1/collected/round2-gates/result.json)

Trong từng nhóm lỗi đơn, mọi biến thể có cùng vector nhãn, nên các lượt lấy mẫu lại theo bài cho cùng đáp ứng cổng. Độ dịch tuyệt đối trung bình là 1,013 điểm phần trăm cho dark (8 bài/8 biến thể), 0,880 cho xband (8/9), 0,636 cho comp (5/7) và 0,558 cho volume (17/18). Tác động lên âm thanh được đo riêng bằng các ablation trên waveform. [Đóng góp của nhãn và stem trên FOCUS](#đóng-góp-của-stem-đầu-vào-và-nhãn-lỗi-trên-focus) · [Phục hồi giọng ở cùng PQ](#đóng-góp-của-stem-và-nhãn-lỗi-vào-phục-hồi-giọng)

### Chất lượng và ViSQOL của cấu hình đầy đủ tại w=0,50

Trên FOCUS 28 nguồn/140 biến thể, cả hai chỉ số bảo vệ mới đều đạt biên điểm trước S. ViSQOL của bản phối tăng +0,13156 MOS-LQO [CI95 +0,09398 đến +0,16919], với biên dưới −0,02. Hiệu FAD-CLAP là −0,03703 [−0,08114 đến +0,00178], với biên trên +0,02. C3 đã tính lại hai hiệu và các khoảng. Sáu trong tám chỉ số bảo vệ đạt biên điểm ở cấu hình đã khóa. Hai chỉ số vượt biên là raw KL và sai số cosin xband. [Hai phép kiểm chất lượng của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/a7e312045e61573150567e8eed67f1077c78f987/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/frozen_quality_k4.csv) · [Tám biên điểm tại w=0,50](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/a7e312045e61573150567e8eed67f1077c78f987/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/operating_guards.csv)

Ở PQ trung bình của từng panel, ViSQOL bản phối của ứng viên cao hơn blend trong tất cả các lượt có giao ở cả ba panel. Trước E3, hiệu trung bình âm trên DEV_FIT32 và CI95 nằm dưới 0. Trên FOCUS và bản phối có giọng, hai CI95 chứa 0. Mỗi lượt dùng nghiệm cho ViSQOL đối chứng cao nhất. Bảng ghi hiệu ứng viên trừ đối chứng theo MOS-LQO. Các số đếm dùng cùng mẫu số 10.000 lượt theo nguồn. [Giá trị tại các nghiệm, CI95 có điều kiện và độ phủ](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/a7e312045e61573150567e8eed67f1077c78f987/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/matched_lsd_visqol.csv)

| Panel (nguồn / biến thể) | ΔViSQOL so blend [CI95] | Có giao / hiệu dương | ΔViSQOL so E3 [CI95] | Có giao / hiệu dương |
|---|---:|---:|---:|---:|
| DEV_FIT32 (32 / 224) | +0,09670 [+0,06854 đến +0,12482] | 9.973 / 9.973 | −0,01115 [−0,02308 đến −0,00128] | 10.000 / 139 |
| FOCUS (28 / 140) | +0,09088 [+0,04828 đến +0,12767] | 9.768 / 9.768 | −0,00178 [−0,01227 đến +0,01182] | 9.990 / 4.880 |
| Bản phối có giọng (17 / 119) | +0,10067 [+0,06351 đến +0,13437] | 9.950 / 9.950 | −0,00061 [−0,01480 đến +0,01360] | 9.993 / 4.860 |

Khi so riêng với E3, ViSQOL bản phối của ứng viên cao hơn trên 9/28 nguồn FOCUS ở cùng PQ của panel và 8/17 nguồn có giọng ở PQ riêng của panel đó. Các số đếm bên dưới dùng w đối chứng tại nghiệm của đường PQ trung bình trên mỗi panel. Với từng nguồn, C2 lấy trung bình các biến thể đủ điều kiện của nguồn đó. Cột cuối yêu cầu cùng một nguồn tăng cả Mel-SSIM và Multi-Mel-SNR. [Hiệu của từng nguồn trước E3](../../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-e3-quality-sources-r1/collected/round2-source-pairs/paired_sources.csv)

| Panel (nguồn / biến thể) | ViSQOL tăng ở cùng w | ViSQOL tăng ở cùng PQ | LSD giảm ở cùng PQ | Cả hai fidelity chính tăng ở cùng PQ |
|---|---:|---:|---:|---:|
| DEV_FIT32 (32 / 224) | 9/32 | 11/32 | 10/32 | 7/32 |
| FOCUS (28 / 140) | 9/28 | 9/28 | 19/28 | 14/28 |
| Bản phối có giọng (17 / 119) | 6/17 | 8/17 | 15/17 | 11/17 |

FAD-CLAP đo khoảng cách phân bố embedding tới bản sạch. Giá trị thấp hơn là thuận lợi. Ở cùng w=0,50, bản đầy đủ có FAD-CLAP cao hơn E3 trên cả ba panel. Mỗi lượt lấy lại nguồn giữ cặp biến thể giữa hai hệ và cân đều nguồn. [Hiệu FAD-CLAP trên cùng biến thể](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/a7e312045e61573150567e8eed67f1077c78f987/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/fad32.csv)

| Panel (nguồn / biến thể) | ΔFAD-CLAP so S [CI95] | ΔFAD-CLAP so E3 ở w=0,50 [CI95] |
|---|---:|---:|
| DEV_FIT32 (32 / 224) | −0,02697 [−0,04946 đến +0,00004] | +0,01062 [+0,00702 đến +0,01388] |
| FOCUS (28 / 140) | −0,03703 [−0,08114 đến +0,00178] | +0,01100 [+0,00494 đến +0,01644] |
| Bản phối có giọng (17 / 119) | −0,00994 [−0,03528 đến +0,02606] | +0,00811 [+0,00331 đến +0,01381] |

### Chất lượng khi bật adapter so với mốc w=0

Bật bản đầy đủ ở w=0,50 làm ViSQOL trên FOCUS tăng +0,13161 MOS-LQO [CI95 +0,09404 đến +0,16925] so với chính decoder khi tắt adapter. FAD-CLAP tăng +0,01490 [−0,01995 đến +0,04045]. C3 đã chấm mốc w=0 trên đủ 224 biến thể DEV_FIT thuộc danh mục SonicMaster đã thấy khi huấn luyện. Bản đầy đủ, bản bỏ stem và bản bỏ nhãn cho cùng PCM của E3 tại mốc này. Bảng đo tác động của việc bật toàn bộ cấu hình ở các mức w đã định. Phép so full với từng ablation đang bật đo đóng góp có điều kiện của từng đầu vào. [Waveform bỏ nhãn](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-prompt-fit32-r1/collected/iad-render-runtime/result.json) · [Waveform bỏ stem](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-vocal-fit32-r1/collected/iad-render-runtime/result.json)

| Tập (bài / biến thể) | w của bản đầy đủ | ΔPQ [CI95] | ΔViSQOL (MOS-LQO) [CI95] | ΔFAD-CLAP [CI95] |
|---|---:|---:|---:|---:|
| FOCUS (28 / 140) | 0,25 | −0,01051 [−0,03425 đến +0,01270] | +0,08486 [+0,06074 đến +0,10852] | +0,00046 [−0,03346 đến +0,02321] |
| FOCUS (28 / 140) | 0,50 | −0,04714 [−0,10573 đến +0,01462] | +0,13161 [+0,09404 đến +0,16925] | +0,01490 [−0,01995 đến +0,04045] |
| FOCUS (28 / 140) | 0,75 | −0,09531 [−0,18602 đến +0,00023] | +0,12683 [+0,08225 đến +0,17283] | +0,03515 [+0,00554 đến +0,06296] |
| FOCUS (28 / 140) | 1,00 | −0,16431 [−0,27201 đến −0,05114] | +0,09089 [+0,03841 đến +0,14482] | +0,06673 [+0,02170 đến +0,11133] |
| DEV_FIT32 (32 / 224) | 0,50 | −0,06946 [−0,11864 đến −0,01696] | +0,12076 [+0,08550 đến +0,15599] | +0,02434 [+0,01036 đến +0,04257] |
| Bản phối có giọng (17 / 119) | 0,50 | −0,09116 [−0,17529 đến +0,00546] | +0,13563 [+0,09270 đến +0,17669] | +0,02885 [+0,00413 đến +0,05706] |

Mỗi hàng dùng các giá trị ở w được ghi trừ giá trị ở w=0 trên cùng nguồn và biến thể. C3 lấy lại nguồn 10.000 lần cho từng CI95. So với w=0, bốn CI95 của hiệu ViSQOL trên FOCUS đều nằm trên 0. Ở w=0,75 và 1, cả hai CI95 của hiệu FAD-CLAP so với mốc tắt cũng nằm trên 0. [Hiệu PQ và ViSQOL ghép theo nguồn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/a7e312045e61573150567e8eed67f1077c78f987/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/e3_paired.csv) · [Hiệu FAD-CLAP của cả phân bố trong từng lượt nguồn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/a7e312045e61573150567e8eed67f1077c78f987/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/fad32.csv)

Mốc tham chiếu giải thích sự đổi dấu của ước lượng FAD-CLAP trên FOCUS. C3 đo được w=0 trừ S là −0,05193 [CI95 −0,07717 đến −0,02179]. Cộng hiệu này với +0,01490 của bản đầy đủ trừ w=0 thu được −0,03703 của bản đầy đủ trừ S. S là bản PCM16 của tác giả, còn mốc tắt giữ cùng đường giải mã lại và định dạng FLOAT với ứng viên. [Ba hiệu FAD ghép trực tiếp](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/a7e312045e61573150567e8eed67f1077c78f987/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/fad32.csv) · [Định nghĩa hai mốc waveform](#waveform-và-mốc-tham-chiếu)

#### ViSQOL và PQ trên cùng bài khi bật bản đầy đủ

Trên FOCUS, ViSQOL tăng trên 26/28 bài khi chuyển từ w=0 sang w=0,50. Trong số đó, 19 bài có Audiobox PQ giảm và bảy bài có PQ tăng. Trên 17 bài có giọng, 16 bài tăng ViSQOL, trong đó 15 bài có PQ giảm và một bài có PQ tăng.

| Tập (bài / biến thể) | ViSQOL tăng | ViSQOL tăng và PQ giảm | ViSQOL tăng và PQ giữ hoặc tăng |
|---|---:|---:|---:|
| FOCUS (28 / 140) | 26/28 (92,9% [82,1 đến 100,0]) | 19/28 (67,9% [50,0 đến 85,7]) | 7/28 (25,0% [10,7 đến 42,9]) |
| DEV_FIT32 (32 / 224) | 28/32 (87,5% [75,0 đến 96,9]) | 23/32 (71,9% [56,3 đến 87,5]) | 5/32 (15,6% [3,1 đến 28,1]) |
| Bản phối có giọng (17 / 119) | 16/17 (94,1% [82,4 đến 100,0]) | 15/17 (88,2% [70,6 đến 100,0]) | 1/17 (5,9% [0,0 đến 17,6]) |

C2 lấy điểm trung bình trên các biến thể của mỗi bài trong từng panel rồi mới so dấu. Tập biến thể của cùng một bài có thể khác giữa FOCUS và toàn DEV_FIT32. Mẫu số của mỗi tỷ lệ là toàn bộ số bài có đủ cặp ViSQOL và PQ trong panel đó. Các khoảng trong bảng là CI95 của tỷ lệ phần trăm từ 10.000 lượt lấy mẫu lại theo bài, seed 20261120. Ở cả ba panel, số bài tăng ViSQOL và có PQ bằng đúng mốc tắt là 0. Ở hai ablation, C3-v35-029 đã có PQ cho mọi bài. Số bài có đủ cặp ViSQOL giữa w=0,50 và w=0 của từng ablation hiện là 0. [Tỷ lệ, CI95 và số bài đủ từng chỉ số](../../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-off-quality32-r1/collected/round2-quality/off_quality.csv) · [Hiệu theo từng bài](../../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-off-quality32-r1/collected/round2-quality/off_quality_sources.csv)

### Power của toàn luật G1 tại điểm vòng hai đã khóa

C3 mô phỏng đủ 12 điều kiện cho `prompt-vocal` w=0,50 trên phân bố 28 nguồn FOCUS/140 biến thể của DEV_FIT. Trong kịch bản thiết kế của C1, power tăng từ 0,09% ở n=64 lên 22,91% ở n=256. Mục tiêu trước cổng là 80%. Mô phỏng giả định ứng viên hơn blend khớp PQ và DFT0 w=1 ở cả hai fidelity. Hiệu giả định trước mỗi đối chứng là +0,03 Mel-SSIM và +0,5 dB Multi-Mel-SNR. Hiệu PQ trước DFT0 và các hiệu bảo vệ bằng 0. C3 dùng 10.000 lượt hiệu chuẩn và 10.000 lượt thử độc lập ở mỗi cỡ mẫu. Khoảng Wilson lượng hóa sai số Monte Carlo khi giữ cố định phân bố FIT và bộ hiệu chuẩn. [Toàn bộ 65 kịch bản](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7c4599e5663e9ea40e91b3094f046db092800b81/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-power-r1/joint_power.csv)

| n nguồn mô phỏng | Qua bốn kiểm fidelity / 10.000 | Qua mười điều kiện / 10.000 | Qua đủ mười hai / 10.000 | Power toàn luật [CI95 Monte Carlo] |
|---:|---:|---:|---:|---:|
| 64 | 8.396 | 56 | 9 | 0,09% [0,05% đến 0,17%] |
| 90 | 9.154 | 162 | 47 | 0,47% [0,35% đến 0,62%] |
| 128 | 9.642 | 830 | 277 | 2,77% [2,47% đến 3,11%] |
| 192 | 9.923 | 1.982 | 1.055 | 10,55% [9,96% đến 11,17%] |
| 256 | 9.991 | 3.404 | 2.291 | 22,91% [22,10% đến 23,74%] |

Cột mười điều kiện thêm PQ, raw KL và bốn sai số thuộc tính vào bốn kiểm fidelity. Cột cuối thêm ViSQOL và FAD-CLAP trên cùng lượt nguồn. Ở n=256, cận trên trước đây là 3.404/10.000 lượt. Có 2.291 lượt đạt thêm cả hai điều kiện chất lượng. Nếu giữ nguyên các giả định khác và dùng riêng hiệu raw KL quan sát trên FOCUS (+0,00027808), số lượt qua mười điều kiện giảm còn 29, số lượt qua đủ mười hai còn 26/10.000, tức 0,26% [CI95 Monte Carlo 0,18% đến 0,38%]. C1-143 giữ G1 đóng. Số lần mở và số điểm DEV_GATE đều bằng 0. [Giả định và tử số của từng kịch bản](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7c4599e5663e9ea40e91b3094f046db092800b81/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-power-r1/joint_power.csv)

C3 đã tính lại độc lập các tử số và khoảng Wilson cho cả năm cỡ mẫu trong kịch bản thiết kế. [Kết quả kiểm chứng E0](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/129e4ef274ded929f785a4046df82febfa5ebdbe/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-full-design-k4-r1/frozen_full_design_k4.csv)

## Chi phí render trên DEV_FIT32

C4 đo thời gian HTDemucs là 1,61 và 1,59 giây cho hai clip X TRAIN dài khoảng 30 giây, với FP32 trên một T4. SCNet-small là phương án dự phòng cho nhánh đầu vào. [Phép đo thời gian và các bộ tách](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b1b851777e888d74a0c8c237def62cbbb6fe394e/docs/lanes/c4/SEPARATOR_NOTE_v34.md)

Để tạo 1.120 waveform từ 224 clip dài 30 giây ở năm mức w, hai worker E3 dùng tổng cộng 7.080,77 giây, tương ứng 3,934 GPU-giờ theo số thiết bị được cấp. Worker shuffle dùng 6.897,97 giây cho cùng lưới, tương ứng 3,832 GPU-giờ. IAD-S dùng hai T4 xử lý song song các nhóm nguồn độc lập và hoàn tất trong 3.803,07 giây (2,113 GPU-giờ). [Bảng run C2](../../../outputs/lanes/c2/RUNS.csv)

Cả ba cấu hình vòng hai học 2.000 bước trên 147 nguồn TRAIN. Mỗi cấu hình render 1.120 waveform trong một lượt trên hai T4, dùng cùng 32 nguồn DEV_FIT, 224 biến thể và năm mức w. Cột cuối chia thời gian worker cho 6.720 giây nhạc đầu vào, tính mỗi biến thể 30 giây một lần. Phép đo bao gồm nạp dữ liệu, xử lý và xuất tệp cho cả năm mức. [Quy ước tính thời lượng](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/63b51e85e49076489c0c0f8698db7ee55ed872d1/docs/v33/BASELINE_REVIEW.md#thời-gian-xử-lý-của-hai-lượt-render)

| Cấu hình | Huấn luyện (GPU-giờ) | Render (giây worker) | Render (GPU-giờ) | Giây worker / giây nhạc | Kết quả render |
|---|---:|---:|---:|---:|---|
| Nhãn lỗi và stem giọng | 7,562 | 5.597,85 | 3,110 | 0,8330 | [Bản đầy đủ](../../../outputs/lanes/c2/jobs/c2-v34-r2-prompt-vocal-fit32-r1/collected/iad-render-runtime/result.json) |
| Bỏ nhãn lỗi | 8,130 | 5.369,99 | 2,983 | 0,7991 | [No-prompt](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-prompt-fit32-r1/collected/iad-render-runtime/result.json) |
| Bỏ stem giọng | 7,203 | 5.308,74 | 2,949 | 0,7900 | [No-vocal](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-vocal-fit32-r1/collected/iad-render-runtime/result.json) |

Bản bỏ nhãn dùng 7,901735 GPU-giờ tới bước 1.978 và 0,227875 GPU-giờ để hoàn tất 22 bước cuối. Hai lần khởi động bản đầy đủ gặp lỗi cấp GPU ghi nhận 0 GPU-giờ. C3 đã tính lại cả 10 lượt của ba cấu hình IAD và D3 từ đầu ra worker. Số GPU-giờ khớp sổ chạy khi làm tròn đến sáu chữ số thập phân. Mỗi hàng trong bảng IAD có một lượt render. Đo tốc độ ở riêng w=0,50 cần cùng cách phân lịch giữa các hệ. [Chi phí từng lượt huấn luyện](../../../outputs/lanes/c2/RUNS.csv) · [Bảng chi phí được C3 kiểm độc lập](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/67cfa646aeca9b94049be4d943cf143b6fc8ccb8/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-round2-d3-cost-k4-r1/SUMMARY.md)

Lưới 11 mức đủ toàn bộ 32 nguồn/224 cặp cho E3 w = 0,25 trừ blend +0,03885 Mel-SSIM [0,02957 đến 0,05005] và +0,27523 dB Multi-Mel-SNR [0,10271 đến 0,57465] trên 9.123/10.000 lượt có giao. Trên FOCUS 28 nguồn/140 cặp, hai hiệu là +0,03423 [−0,00551 đến 0,04456] và +0,26414 dB [−0,03210 đến 0,60376] trên 8.241 lượt. Vòng thiết kế thứ hai so cổng nhãn với ablation bỏ nhãn ở cùng stem, và so stem HTDemucs với nhánh vocal nhận tín hiệu 0 ở cùng cổng. [Kết quả 11 nút](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-e3-blend11-full32-r1/output)

Trên FOCUS ở w = 0,25, 622/8.241 lượt ghép được blend 11 mức chỉ đạt đích PQ nhờ các nút bên trong. Các lượt này chứa 205/224 hiệu Mel-SSIM và 171/279 hiệu Multi-Mel-SNR E3 trừ blend không dương. Chúng tôi giữ các giao đó trong phép so blend và dùng mẫu số riêng khi thêm điều kiện IAD-S hay shuffle. [Phân bố trong từng nhóm của cùng 10.000 lượt](../../../outputs/lanes/c2/v34_blend11_support_partition.csv)

## Phục hồi stem ở PQ khớp trên toàn bộ panel có giọng

Trên 17 nguồn có giọng/119 biến thể đã chấm đủ, tại cùng PQ của E3 w = 0,25, E3 tăng phần phục hồi R so với blend 16 mức. Hiệu lần lượt là +4,65 điểm phần trăm [CI95 có điều kiện 2,17 đến 7,33] theo HTDemucs, +4,84 [2,36 đến 7,77] theo SCNet-small và +5,22 [2,72 đến 8,34] theo Mel-Band RoFormer. Có 9.282/10.000 lượt nguồn khớp được PQ bản phối. Khi so đồng thời với IAD-S và shuffle, mức lợi nhỏ hơn của E3 lần lượt là +9,50 [6,31 đến 11,65], +10,86 [8,15 đến 13,42] và +11,29 [8,10 đến 14,75] điểm phần trăm trên 4.667 lượt có cả hai giao điểm. Các phép so dùng separator cố định để đo khoảng cách stem tới bản sạch trên DEV_FIT. [Blend ở PQ khớp](../../../outputs/lanes/c2/v34_vocal_matched_controls/blend_grids_iads_full17.csv) · [Hai đối chứng đầu vào](../../../outputs/lanes/c2/v34_vocal_matched_controls/conditioning_full17.csv)

Trên cùng 17 nguồn/119 biến thể, E3 ở w = 0,25 có **8.812/10.000 lượt bootstrap** đồng thời cải thiện bản phối và stem giọng. Ở các lượt này, cả Mel-SSIM và Multi-Mel-SNR của bản phối đều cao hơn cả blend tại PQ khớp lẫn DFT0 tại w = 1. Đồng thời, stem E3 gần stem sạch hơn blend tại PQ khớp theo cả ba bộ tách. Có hai lượt chỉ đạt tiêu chí bản phối, 430 lượt chỉ đạt tiêu chí stem và 756 lượt trượt cả hai, gồm 718 lượt thiếu giao PQ. C3 đã tính lại phép ghép từ điểm gốc của từng biến thể. [Kết quả độc lập trên cùng lượt lấy mẫu nguồn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/04cc7ec01e129a8fcadae9855d0ac9ffbb073529/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-mix-vocal-joint17-k4-r1/mix_vocal_joint_k4.csv)

Ở PQ bản phối của ứng viên vòng hai đã khóa tại w=0,50, blend X/S thu hẹp 7,84% đến 9,74% phần sai khác giọng của S vượt sàn bộ tách. Phép đo dùng đủ 17 nguồn có giọng, mỗi nguồn có bảy biến thể. PQ đích trên panel này là 7,16587. Đường blend 16 mức có một nghiệm trên đường trung bình ở α=0,24284. [Điểm của đối chứng theo từng bộ tách](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/ac58ca8f8656bbdc2b3ed354d8f1f3f8036827ca/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-vocal-blend-control17-r1/frozen_vocal_controls.csv)

| Bộ tách (17 nguồn / 119 biến thể) | Khoảng cách từ stem của blend đến stem sạch | Phần sai khác vượt sàn của S mà blend thu hẹp [CI95 có điều kiện] |
|---|---:|---:|
| HTDemucs | 0,97143 | 7,84% [1,96% đến 13,70%] |
| SCNet-small | 0,96437 | 9,29% [3,37% đến 15,86%] |
| Mel-Band RoFormer | 0,95552 | 9,74% [3,79% đến 16,58%] |

Trên cùng 17 nguồn và 119 biến thể, ứng viên phục hồi thêm 9,80 đến 12,19 điểm phần trăm lỗi giọng so với blend ở cùng PQ bản phối. Phục hồi thêm bằng [d(blend,C) − d(ứng viên,C)] / [d(S,C) − F], với F là sàn của bộ tách. Trong từng lượt lấy lại nguồn, mỗi bộ tách dùng nghiệm PQ cho khoảng cách của blend đến stem sạch nhỏ nhất. CI95 của ứng viên dùng đủ 10.000 lượt, CI95 của hiệu dùng 9.950 lượt có giao. [Kết quả được C3 tính lại từ khoảng cách gốc](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/frozen_vocal_paired.csv)

| Bộ tách | Phần lỗi vượt sàn mà ứng viên phục hồi, % [CI95] | Phục hồi thêm so với blend, điểm phần trăm [CI95] |
|---|---:|---:|
| HTDemucs | 19,51 [13,94 đến 27,11] | +11,67 [+8,79 đến +16,25] |
| SCNet-small | 19,09 [13,95 đến 25,20] | +9,80 [+6,62 đến +13,58] |
| Mel-Band RoFormer | 21,93 [15,85 đến 29,69] | +12,19 [+9,82 đến +15,44] |

Stem ứng viên gần bản sạch hơn blend theo cả ba bộ tách trong toàn bộ 9.950 lượt có giao. Trong 10.000 lượt, 8.880 lượt đồng thời đạt tiêu chí giọng và tiêu chí bản phối, 1.070 lượt chỉ đạt tiêu chí giọng và 50 lượt thiếu giao. Tiêu chí bản phối yêu cầu cả Mel-SSIM và Multi-Mel-SNR cao hơn cả blend ở cùng PQ và DFT0 cố định. [Số lượt ghép hai tiêu chí](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/frozen_mix_vocal_joint.csv)

### Phục hồi giọng của cấu hình vòng hai so với E3 vòng một

Tại PQ bản phối 7,16587 của 17 nguồn có giọng/119 biến thể, cấu hình đầy đủ vòng hai phục hồi thêm lỗi giọng so với E3 vòng một theo HTDemucs và SCNet-small. Với Mel-Band RoFormer, ước lượng điểm dương và CI95 chứa 0. E3 vòng một có 229.856 tham số học, khóa ở w=0,25. Cấu hình đầy đủ vòng hai có 459.812 tham số học, khóa ở w=0,50. Trong mỗi lượt, chúng tôi lấy trung bình các biến thể trong từng nguồn rồi cân đều các nguồn để tính cả tử số và mẫu số. Hiệu phục hồi bằng 100 × [d(E3,C) − d(ứng viên,C)] / [d(S,C) − F], tính bằng điểm phần trăm, với F là sàn của từng bộ tách. [Hiệu ở cùng w do C3 phát hành](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-hc1-prompt32-r1/vocal_paired.csv) · [So sánh ghép theo nguồn trên CPU Kaggle](../../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-e3-stem17-r1/collected/round2-stem/paired_stems.csv)

| Bộ tách | Phục hồi thêm ở cùng w=0,50 [CI95] | Phục hồi thêm ở cùng PQ=7,16587 [CI95 có điều kiện] |
|---|---:|---:|
| HTDemucs | +3,09 [+1,36 đến +5,76] | +3,41 [+1,01 đến +5,75] |
| SCNet-small | +2,49 [+1,41 đến +3,91] | +2,78 [+1,36 đến +4,18] |
| Mel-Band RoFormer | +2,10 [+1,16 đến +3,39] | +2,50 [−0,79 đến +3,93] |

Ở cùng w=0,50, PQ trung bình của E3 là 7,16271. Hiệu PQ của ứng viên trừ E3 là +0,00316 [CI95 −0,01200 đến +0,01710]. Khi ghép PQ, đường E3 trung bình có một nghiệm ở w=0,48858. Trong từng lượt lấy lại nguồn, mỗi bộ tách dùng khoảng cách E3 nhỏ nhất trong tất cả nghiệm PQ. Mẫu số phục hồi dương ở cả ba bộ tách. Các khoảng ghép PQ dùng 9.993 lượt có giao trong 10.000 lượt, seed 20261120. [PQ và miền khớp E3 của cùng panel](../../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-e3-fidelity-r1/collected/round2-e3-reference/result.json)

Ở cùng w, ứng viên gần stem sạch hơn E3 theo cả ba bộ tách trong 10.000/10.000 lượt. Ở cùng PQ, số tương ứng là 9.621/10.000, với bảy lượt thiếu giao. C3 đã tính lại cả sáu hiệu cùng w và cùng PQ từ điểm từng biến thể cho C1-153. Các hiệu, khoảng tin cậy, số lượt có giao và số lượt cả ba stem gần sạch hơn đều khớp. [K4 độc lập của C3](https://www.kaggle.com/code/vanthinhh/sc203-c3-v34-hc1-e3-stems17-k4-r1/output)

C2 tính phép so thăm dò này từ khoảng cách C3 đo trên các nguồn thuộc danh mục huấn luyện của SonicMaster. Hiệu đo thay đổi của toàn bộ cấu hình vòng hai so với vòng một. Để ước lượng phần phục hồi do nhãn lỗi và do stem đầu vào, C2 dùng hai ablation cùng kiến trúc và ngân sách huấn luyện. [Độ phủ và số lượt theo từng phép so](../../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-e3-stem17-r1/collected/round2-stem/paired_stems.csv)

### Đóng góp của stem và nhãn lỗi vào phục hồi giọng

Ở PQ bản phối 7,16587 trên 17 nguồn DEV_FIT có giọng, thêm stem vào mô hình đã có nhãn lỗi giúp phục hồi thêm 3,92 đến 5,15 điểm phần trăm theo ba bộ tách. Khi thêm nhãn vào mô hình đã có stem, cả ba CI95 chứa 0. Mỗi phép so dùng cùng bản đầy đủ đã khóa ở w=0,50. Mẫu số của phần phục hồi là khoảng cách từ S đến giọng sạch vượt sàn của từng bộ tách. Bảng ghi hiệu ghép theo nguồn, bằng điểm phần trăm. [Giữ nhãn và thêm stem](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-vocal-stem17-r1/collected/round2-stem/paired_stems.csv) · [Giữ stem và thêm nhãn](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-prompt-stem17-r1/collected/round2-stem/paired_stems.csv)

| Thành phần thêm vào | Phép so trên 17 nguồn / 119 biến thể | HTDemucs [CI95] | SCNet-small [CI95] | Mel-Band RoFormer [CI95] | Lượt tính được / cả ba dương trên 10.000 lượt |
|---|---|---:|---:|---:|---:|
| Stem đầu vào | Cùng PQ, w đối chứng 0,40423 | +5,15 [+2,81 đến +9,27] | +3,92 [+2,43 đến +6,73] | +4,75 [+3,02 đến +8,23] | 9.751 / 9.738 |
| Nhãn lỗi | Cùng PQ, w đối chứng 0,52385 | −0,11 [−0,99 đến +0,20] | +0,04 [−0,33 đến +0,34] | −0,09 [−1,66 đến +0,33] | 10.000 / 1.972 |
| Stem đầu vào | Cùng w=0,50 | +2,34 [+0,60 đến +5,20] | +1,13 [+0,33 đến +2,38] | +1,15 [+0,35 đến +2,51] | 10.000 / 9.989 |
| Nhãn lỗi | Cùng w=0,50 | +0,15 [−0,12 đến +0,42] | +0,18 [−0,05 đến +0,43] | +0,36 [+0,16 đến +0,62] | 10.000 / 8.188 |

C3 đo trực tiếp đủ 17/17 nguồn và 119/119 biến thể ở w=0,50 cũng như ở cả năm mức w của từng đối chứng. Tại cùng w, PQ của bản bỏ stem là 7,13271 và của bản bỏ nhãn là 7,17326. Khi ghép PQ, mỗi bộ tách dùng nghiệm cho khoảng cách của đối chứng đến giọng sạch nhỏ nhất trong từng lượt lấy lại nguồn, với seed 20261120. CI95 dùng các lượt có giao. Khi thêm stem, 249 lượt thiếu giao đóng góp 0 vào số lượt cả ba hiệu dương. Các mẫu số phục hồi dương ở mọi lượt có giao. SonicMaster đã thấy các nguồn DEV_FIT khi huấn luyện. [Khoảng cách C3 đã phát hành](https://www.kaggle.com/code/cementtttt/sc203-c3-v34-vocal-ablations32-r1/output) · [Độ phủ khi bỏ stem](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-vocal-stem17-r1/collected/round2-stem/result.json) · [Độ phủ khi bỏ nhãn](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-prompt-stem17-r1/collected/round2-stem/result.json)

Trên cùng 17 nguồn và 119 biến thể, có 9.751 lượt ghép được cả hai đường ablation. Trong 249 lượt còn lại chỉ đường của bản bỏ nhãn đạt PQ đích. Ứng viên gần giọng sạch hơn cả hai đối chứng theo cả ba bộ tách trong 1.968/10.000 lượt. Với từng bộ tách, nếu lấy đối chứng có khoảng cách nhỏ nhất ở cùng PQ trong mỗi lượt, phần phục hồi thêm lần lượt là −0,11 [CI95 có điều kiện −0,73 đến +0,20], +0,04 [−0,27 đến +0,33] và −0,09 [−1,15 đến +0,33] điểm phần trăm. [Hiệu trên cùng lượt nguồn](../../../outputs/lanes/c2/jobs/c2-v34-r2-joint-ablation-stem17-r1/collected/round2-stem/paired_stems.csv) · [Số lượt có giao chung](../../../outputs/lanes/c2/jobs/c2-v34-r2-joint-ablation-stem17-r1/collected/round2-stem/result.json)

C3 đã tính lại các hiệu ở cùng w và cùng PQ từ khoảng cách của từng biến thể và điểm PQ. Cả 12 hiệu trước từng ablation và ba hiệu trước đối chứng mạnh hơn đều khớp, kể cả CI95, số lượt có giao và số lượt cả ba bộ tách cùng cải thiện. [Kết quả kiểm độc lập của C3 trên 17 nguồn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/bb68a8f6ebaa67de949c29fc410229b24afaab5f/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-stems17-k4-r1/SUMMARY.md)

### Phần thay đổi khi ghép PQ của đối chứng

Trên 17 bài có giọng và 119 biến thể, bản bỏ stem ở w=0,50 có PQ 7,13271. Để so với bản đầy đủ ở PQ 7,16587, nghiệm trên đường trung bình của bản bỏ stem là w=0,40423. Việc dịch đối chứng tới nghiệm này làm lợi thế phục hồi giọng của bản đầy đủ tăng thêm 2,79 đến 3,61 điểm phần trăm, tùy bộ tách. Bản bỏ nhãn ở w=0,50 có PQ 7,17326 và khớp ở w=0,52385. Bảng ghi hiệu tại PQ khớp trừ hiệu ở cùng w, giữ nguyên bản đầy đủ trong cả hai phép so. [Các hiệu ở cùng w, ở cùng PQ và phần thay đổi](../../../outputs/lanes/c2/jobs/c2-v34-r2-vocal-pq-adjust17-r1/collected/vocal-pq-adjustment/paired_adjustments.csv)

| Chỉ số trên 17 bài / 119 biến thể | Phần thay đổi khi ghép PQ của bản bỏ stem [CI95] | Phần thay đổi khi ghép PQ của bản bỏ nhãn [CI95] |
|---|---:|---:|
| Mel-SSIM bản phối | +0,02157 [+0,01359 đến +0,04295] | −0,00291 [−0,01663 đến −0,00050] |
| Multi-Mel-SNR bản phối, dB | +0,09526 [+0,05194 đến +0,17029] | +0,00414 [−0,00375 đến +0,05734] |
| Phục hồi giọng theo HTDemucs, điểm phần trăm | +2,82 [+1,67 đến +5,51] | −0,27 [−1,13 đến −0,05] |
| Phục hồi giọng theo SCNet-small, điểm phần trăm | +2,79 [+1,63 đến +5,43] | −0,14 [−0,46 đến +0,02] |
| Phục hồi giọng theo Mel-Band RoFormer, điểm phần trăm | +3,61 [+2,17 đến +6,92] | −0,45 [−1,95 đến −0,09] |

Ví dụ, khi thêm stem, hiệu Multi-Mel-SNR đổi từ −0,03102 dB ở cùng w thành +0,06424 dB ở cùng PQ. Cả ba hiệu giọng đã dương ở cùng w. Khi thêm nhãn, ba CI95 của hiệu giọng tại PQ khớp đều chứa 0. C2 tính phần thay đổi trên cùng lượt nguồn, với cùng mẫu số phục hồi của bộ tách, rồi lấy phân vị 2,5% và 97,5%. Cột bỏ stem dùng 9.751/10.000 lượt có giao, cột bỏ nhãn dùng đủ 10.000 lượt. Đây là kết quả thăm dò về ảnh hưởng của cách ghép đối chứng trên DEV_FIT.

### Số bài cải thiện đồng thời về giọng và bản phối

Ở PQ 7,16587 trên 17 bài DEV_FIT có giọng, khi bổ sung stem đầu vào cho hệ đã có nhãn, 16 bài gần giọng sạch hơn theo cả ba bộ tách. Cả 14 bài tăng đồng thời Mel-SSIM và Multi-Mel-SNR cũng thuộc nhóm này. Khi thêm nhãn vào hệ đã có stem, 3 bài cải thiện cả năm chỉ số. Bản đầy đủ cải thiện cả năm chỉ số trước cả hai đối chứng trên 2 bài. [Các hiệu và nghiệm áp cho từng bài](../../../outputs/lanes/c2/jobs/c2-v34-r2-vocal-mix-sources17-r1/collected/vocal-mix-sources/paired_songs.csv)

| Phép so trên 17 bài / 119 biến thể | Đối chứng | Hai fidelity bản phối tăng | Cả ba khoảng cách giọng giảm | Cả năm cải thiện | Tỷ lệ bài đạt cả năm [CI95] | Lượt đủ điểm / 10.000 |
|---|---|---:|---:|---:|---:|---:|
| Cùng PQ | Bỏ stem | 14 | 16 | 14 | 82,4% [58,8% đến 94,1%] | 9.751 |
| Cùng PQ | Bỏ nhãn | 7 | 6 | 3 | 17,6% [0,0% đến 41,2%] | 10.000 |
| Cùng PQ | Cả hai | 4 | 5 | 2 | 11,8% [0,0% đến 41,2%] | 9.751 |
| Cùng w=0,50 | Bỏ stem | 4 | 14 | 3 | 17,6% [0,0% đến 35,3%] | 10.000 |
| Cùng w=0,50 | Bỏ nhãn | 10 | 9 | 6 | 35,3% [11,8% đến 58,8%] | 10.000 |
| Cùng w=0,50 | Cả hai | 4 | 8 | 2 | 11,8% [0,0% đến 29,4%] | 10.000 |

Bảng theo bài ghi hai hiệu fidelity bằng điểm bản đầy đủ trừ điểm đối chứng và ba hiệu giọng bằng khoảng cách đối chứng trừ khoảng cách bản đầy đủ. Giá trị dương biểu thị cải thiện ở cả năm cột. Mỗi bài quan sát được đếm một lần. Để ước lượng CI95 của tỷ lệ, C2 lấy lại nguồn có hoàn lại 10.000 lần, seed 20261120. Trong từng lượt, mỗi chỉ số dùng nghiệm PQ mạnh nhất của đối chứng trên panel lấy mẫu và áp cùng nghiệm cho mọi bài trong lượt đó. CI95 ghép PQ dùng các lượt có giao. Bản bỏ stem thiếu giao ở 249 lượt, bản bỏ nhãn có giao ở toàn bộ 10.000 lượt. C3-v35-043 đã tính lại độc lập ba hàng đạt cả năm chỉ số ở cùng PQ theo C2-171. Số đếm, tỷ lệ, CI95, độ phủ và cờ đạt của từng bài đều khớp. Hai bài đạt trước cả hai ablation có mã nguồn 1707899 và 1810489. [Ba hàng kiểm độc lập và cờ của từng nguồn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/6e3a20d6d456d11a2d91c7023edba4c9d47e21c1/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-mix-sources17-k4-r1/frozen_vocal_mix_source_counts_k4.csv) · [Tỷ lệ và CI95 cho từng nhóm chỉ số](../../../outputs/lanes/c2/jobs/c2-v34-r2-vocal-mix-sources17-r1/collected/vocal-mix-sources/source_counts.csv)

## Đóng góp của stem đầu vào và nhãn lỗi trên FOCUS

Ở PQ 7,53381 của cấu hình đầy đủ tại w=0,50, thêm stem khi giữ nhãn làm tăng cả hai fidelity của bản phối trên 28 nguồn/140 biến thể. Khi giữ stem và thêm nhãn, cả hai CI95 đều chứa 0. Mỗi hàng dưới đây là bản đầy đủ trừ đối chứng. Hai fidelity dùng nghiệm mạnh nhất riêng cho mỗi chỉ số trên đường trung bình và trên từng lượt lấy lại nguồn. CI95 tại PQ khớp dùng những lượt có giao. Số lượt cả hai hiệu dương dùng mẫu số 10.000, kể cả lượt thiếu giao. [Sáu hiệu C3 đã tính lại từ bốn batch gốc](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablations-k4-r1/frozen_ablation_k4.csv)

| Đối chứng | w đối chứng tại PQ đích | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Lượt có giao / lượt cả hai hiệu dương |
|---|---:|---:|---:|---:|
| Bỏ stem, giữ nhãn | 0,39662 | +0,02523 [+0,01511 đến +0,05184] | +0,10974 [+0,03850 đến +0,25929] | 9.537 / 9.515 |
| Bỏ nhãn, giữ stem | 0,52448 | −0,00042 [−0,01849 đến +0,00260] | +0,00608 [−0,00670 đến +0,03222] | 10.000 / 4.405 |

Khi cố định w=0,50 cho cả hai hệ, thêm stem làm PQ tăng 0,01983 còn thêm nhãn làm PQ giảm 0,00445. Bảng sau dùng cùng 28 nguồn/140 biến thể. Ở PQ khớp, LSD của bản đầy đủ giảm 0,58431 dB trước đối chứng bỏ stem [CI95 có điều kiện −1,23462 đến −0,34629 cho hiệu có dấu] và tăng 0,04986 dB trước đối chứng bỏ nhãn [−0,01220 đến +0,42087]. LSD thấp hơn nghĩa là phổ gần bản sạch hơn. [Hiệu ở cùng w](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-paired32-r2/e3_paired.csv) · [LSD ở cùng PQ](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-paired32-r2/matched_lsd_visqol.csv)

| Đối chứng tại w=0,50 | ΔPQ [CI95] | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] |
|---|---:|---:|---:|
| Bỏ stem, giữ nhãn | +0,01983 [+0,01032 đến +0,02991] | +0,00377 [+0,00257 đến +0,00502] | −0,00047 [−0,02748 đến +0,02510] |
| Bỏ nhãn, giữ stem | −0,00445 [−0,00944 đến −0,00056] | +0,00279 [+0,00217 đến +0,00344] | +0,00738 [+0,00016 đến +0,01543] |

Với ViSQOL, trên mỗi lượt lấy lại bài ở PQ đích của panel, chúng tôi lấy điểm cao nhất của từng đối chứng trên các nghiệm rồi so bản đầy đủ với đối chứng mạnh hơn. CI95 của phép so đồng thời dùng những lượt cả hai lưới đều có giao. Với FAD-CLAP, ba hệ dùng waveform đã render ở cùng w=0,50. Mỗi bài có cùng trọng số và các biến thể của bài chia đều trọng số đó. Trong từng lượt, C3 tính khoảng cách từ phân bố embedding của mỗi hệ tới cùng phân bố bản sạch, rồi lấy FAD của bản đầy đủ trừ FAD của từng đối chứng. Hai phân vị của các hiệu ghép này cho CI95. [Cách ghép ViSQOL](../../../scripts/lanes/c2/joint_quality_v35.py) · [Trọng số của bài và biến thể trong FAD](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/35e8c2dfa56f318a8f9e3537f9259cb55a008eb1/src/lanes/c3/devfit32_fad_v34.py#L33) · [Phép so FAD của ba hệ đã khóa](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/35e8c2dfa56f318a8f9e3537f9259cb55a008eb1/src/lanes/c3/frozen_operating_k4_v35.py#L527)

### Miền PQ chung của hai đối chứng

Ở PQ của bản đầy đủ đã khóa, hai đối chứng cùng có nghiệm trong 9.537/10.000 lượt lấy lại 28 bài FOCUS, và trong 5.946/10.000 lượt lấy lại tám bài có lỗi xband đơn. Đây là số lượt dùng để tính CI95 của hiệu ViSQOL đồng thời trên chính các bài và biến thể đã đo. Mỗi lượt dùng cùng mẫu bài cho ba hệ. Bảng ghi mọi nghiệm trên đường PQ trung bình của từng panel và chia đủ 10.000 lượt theo đối chứng đạt PQ đích. [Độ phủ, số lượt đa nghiệm và các CI95 theo bài](../../../outputs/lanes/c2/jobs/c2-v34-r2-pq-support32-r1/collected/round2-pq-support/pq_support.csv)

| Panel (bài / biến thể) | PQ đích | w bỏ nhãn | w bỏ stem | Cả hai | Chỉ bỏ nhãn | Chỉ bỏ stem | Thiếu cả hai |
|---|---:|---|---|---:|---:|---:|---:|
| DEV_FIT32 (32 / 224) | 7,56636 | 0,52132 | 0,43067 | 9.966 | 34 | 0 | 0 |
| FOCUS (28 / 140) | 7,53381 | 0,52448 | 0,39662 | 9.537 | 463 | 0 | 0 |
| Bản phối có giọng (17 / 119) | 7,16587 | 0,52385 | 0,40423 | 9.751 | 249 | 0 | 0 |
| Xband đơn (8 / 9) | 7,99359 | 0,49824 và 0,50045 | 0,28439 và 0,58365 | 5.946 | 177 | 3.381 | 496 |

Trên xband đơn, lưới bỏ nhãn có nhiều nghiệm rời nhau trong 4.611/10.000 lượt và lưới bỏ stem trong 7.875/10.000 lượt. Với lưới bỏ stem, CI95 của w nhỏ nhất có giao là [0,02712 đến 0,65634] và của w lớn nhất là [0,19498 đến 0,94128], trên 9.327 lượt có giao của lưới này. Trên FOCUS, số lượt có nhiều nghiệm lần lượt là 618 và 155. Phép so ViSQOL lấy giá trị cao nhất của đối chứng trên tất cả các nghiệm trong từng lượt.

### ViSQOL của bản đầy đủ so với hai đối chứng vòng hai

Ở PQ 7,53381 trên 28 bài FOCUS, thêm stem khi giữ nhãn làm ViSQOL bản phối tăng 0,03635 MOS-LQO. Thêm nhãn decoder khi giữ stem và latent đã sinh theo văn bản làm ViSQOL tăng 0,00349 MOS-LQO. Cả ba cấu hình đã khóa dùng cùng năm mức w và cùng biến thể. Bảng dùng bản đầy đủ ở w=0,50 trừ từng đối chứng. Lượt ghép PQ tìm ViSQOL cao nhất của đối chứng trên mọi nghiệm của lượt đó. Mỗi CI95 ghép PQ dùng các lượt có giao, còn số lượt hiệu dương dùng mẫu số 10.000. C3 đã tính lại độc lập sáu hiệu ghép PQ trên ba panel. Các bản ghi DEV_FIT thuộc danh mục SonicMaster đã thấy khi huấn luyện. [Điểm và CI95 ở cùng w](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/357529f1ccbf6da3f54518373d5cbb63dfc33f84/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-visqol32-r1/e3_paired.csv) · [Hiệu ViSQOL ở PQ riêng từng panel và các nghiệm](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/357529f1ccbf6da3f54518373d5cbb63dfc33f84/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-visqol32-r1/matched_lsd_visqol.csv)

| Panel (bài / biến thể) | Đầu vào thêm vào decoder | ΔViSQOL ở w=0,50 [CI95] | ΔViSQOL ở cùng PQ [CI95 có điều kiện] | Lượt có giao / thiếu giao / hiệu dương |
|---|---|---:|---:|---:|
| FOCUS (28 / 140) | Stem, giữ nhãn | +0,02020 [+0,01338 đến +0,02828] | +0,03635 [+0,02380 đến +0,06000] | 9.537 / 463 / 9.537 |
| FOCUS (28 / 140) | Nhãn, giữ stem | +0,00319 [+0,00064 đến +0,00570] | +0,00349 [+0,00114 đến +0,00673] | 10.000 / 0 / 9.913 |
| DEV_FIT32 (32 / 224) | Stem, giữ nhãn | +0,01693 [+0,01054 đến +0,02423] | +0,02759 [+0,01768 đến +0,04129] | 9.966 / 34 / 9.966 |
| DEV_FIT32 (32 / 224) | Nhãn, giữ stem | +0,00447 [+0,00270 đến +0,00622] | +0,00481 [+0,00295 đến +0,00698] | 10.000 / 0 / 9.997 |
| Bản phối có giọng (17 / 119) | Stem, giữ nhãn | +0,02423 [+0,01550 đến +0,03501] | +0,03987 [+0,02900 đến +0,05688] | 9.751 / 249 / 9.751 |
| Bản phối có giọng (17 / 119) | Nhãn, giữ stem | +0,00401 [+0,00177 đến +0,00625] | +0,00456 [+0,00205 đến +0,00833] | 10.000 / 0 / 9.986 |

Trên FOCUS (28 bài/140 biến thể), giữ bản đầy đủ ở w=0,50 và ghép đối chứng tại PQ 7,53381. Hạ w của bản bỏ stem từ 0,50 xuống 0,39662 làm lợi thế ViSQOL của bản đầy đủ tăng thêm 0,01615 MOS-LQO [CI95 có điều kiện +0,00711 đến +0,03668], với 9.537/10.000 lượt có giao. Nâng w của bản bỏ nhãn lên 0,52448 làm lợi thế thay đổi +0,00031 [−0,00234 đến +0,00384], với 10.000/10.000 lượt có giao. Theo C1-160, C3 đã tính lại cả hai hiệu chỉnh từ điểm gốc. Trong mỗi lượt lấy lại bài có giao, C3 lấy hiệu ở PQ khớp trừ hiệu ở cùng w của chính lượt đó để tính CI95. [Hai hiệu chỉnh ViSQOL, nghiệm w và số lượt có giao](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/91038bc8a75d6e2c729accd7dd0f046a4db64960/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-visqol-pq-adjust-focus-k4-r1/frozen_visqol_pq_adjust_k4.csv)

Ở PQ đích của FOCUS, C2 đếm được 25/28 bài có ViSQOL cao hơn bản bỏ stem và 22/28 bài cao hơn bản bỏ nhãn. [Số bài theo đối chứng](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-quality32-r1/collected/round2-quality/panel_quality.csv)

Trong phép so đồng thời, C2 lấy ViSQOL của bản đầy đủ trừ điểm đối chứng cao hơn ngay trong từng lượt lấy lại bài. Bản bỏ nhãn cho điểm đối chứng cao hơn trên đường trung bình ở cả bốn panel. CI95 dưới đây dùng những lượt cả hai lưới có giao. Trên FOCUS, bản đầy đủ cao hơn cả hai ở 9.498/10.000 lượt. Trên tám bài xband đơn, CI95 chứa 0 và có 2.736/10.000 lượt cao hơn cả hai. Phép so đồng thời là kết quả thăm dò của C2. [Hiệu đồng thời và phân hoạch các lượt có giao](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-quality32-r1/collected/round2-quality/joint_visqol.csv)

| Panel (bài / biến thể) | PQ đích | ΔViSQOL trước đối chứng mạnh hơn [CI95 có điều kiện] | Lượt có giao chung / 10.000 | Lượt cao hơn cả hai / 10.000 |
|---|---:|---:|---:|---:|
| FOCUS (28 / 140) | 7,53381 | +0,00349 [+0,00134 đến +0,00604] | 9.537 | 9.498 |
| DEV_FIT32 (32 / 224) | 7,56636 | +0,00481 [+0,00295 đến +0,00696] | 9.966 | 9.963 |
| Bản phối có giọng (17 / 119) | 7,16587 | +0,00456 [+0,00206 đến +0,00757] | 9.751 | 9.741 |
| Xband đơn (8 / 9) | 7,99359 | +0,00088 [−0,03746 đến +0,01848] | 5.946 | 2.736 |

Riêng xband, thêm stem ở PQ 7,99359 cho ΔViSQOL +0,01485 [CI95 −0,01801 đến +0,07056] trong 9.327 lượt có giao. Thêm nhãn cho +0,00088 [−0,03842 đến +0,03998] trong 6.123 lượt có giao. [Hai đối chứng tại PQ riêng của xband](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-quality32-r1/collected/round2-quality/xband_joint.csv)

### FAD-CLAP của hai đối chứng ở cùng cường độ

Trên FOCUS (28 bài/140 biến thể), cả hai CI95 của hiệu FAD-CLAP đều chứa 0. Ba hệ dùng cùng w=0,50. Mỗi hiệu lấy FAD của bản đầy đủ trừ FAD của đối chứng trên cùng bản sạch. Giá trị dương nghĩa là phân bố embedding CLAP của bản đầy đủ xa phân bố bản sạch hơn. C3 cân đều các bài, chia đều trọng số của mỗi bài cho các biến thể và tính CI95 từ 10.000 lượt lấy lại cùng bài cho hai hệ, seed 20261120. C3 đã tính lại sáu hiệu và CI95 từ vector gốc bằng SVD. Cả sáu hàng đều đủ panel và được xác nhận `MATCH`. [Hiệu FAD ghép trên từng panel](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/d3b511db9223a105c7266989f4c50bb0c4487eee/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-quality-paired32-r1/fad32.csv) · [Kiểm chứng độc lập từ embedding gốc](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/d3b511db9223a105c7266989f4c50bb0c4487eee/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-quality-paired32-r1/frozen_ablation_fad_k4.csv)

| Panel (bài / biến thể) | ΔFAD-CLAP khi thêm stem, giữ nhãn [CI95] | ΔFAD-CLAP khi thêm nhãn, giữ stem [CI95] |
|---|---:|---:|
| FOCUS (28 / 140) | +0,00592 [−0,00025 đến +0,01178] | −0,00195 [−0,00551 đến +0,00058] |
| DEV_FIT32 (32 / 224) | +0,00593 [+0,00215 đến +0,01037] | −0,00094 [−0,00277 đến +0,00076] |
| Bản phối có giọng (17 / 119) | +0,00376 [−0,00287 đến +0,01143] | −0,00260 [−0,00551 đến +0,00038] |

Trên toàn DEV_FIT32, thêm stem làm FAD-CLAP tăng +0,00593 [CI95 +0,00215 đến +0,01037]. Ở cùng w trên đúng 32 bài, thêm stem làm ViSQOL tăng +0,01693 MOS-LQO [+0,01054 đến +0,02423]. ViSQOL ghi nhận bản phối gần waveform sạch hơn theo chỉ số này. FAD-CLAP ghi nhận khoảng cách lớn hơn ở mức phân bố của cả panel. Các bản ghi DEV_FIT thuộc danh mục SonicMaster đã thấy khi huấn luyện.

### Hiệu trên từng nguồn nhạc

Ở PQ 7,53381 của toàn FOCUS, 22/28 nguồn tăng cả Mel-SSIM lẫn Multi-Mel-SNR khi thêm stem vào mô hình có nhãn. Khi thêm nhãn vào mô hình có stem, số tương ứng là 8/28. Để tính từng hiệu, chúng tôi lấy w đối chứng tại giao điểm của đường PQ trung bình của panel rồi áp w đó cho từng nguồn. Mỗi nguồn đóng góp một hiệu, sau khi lấy trung bình các biến thể đủ điều kiện của chính nguồn đó. Các số đếm dưới đây mô tả nguồn nhạc thực tế. Hai phép so có đủ điểm chính và LSD trên cả ba panel. C3 đã tính lại bốn số đếm ở PQ của toàn FOCUS từ điểm gốc. Dấu của các hiệu khớp trên từng bài. [K4 đếm nguồn của C1-151](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e9a30ef0139d4ff05372f34f7ac4cd3cde511f94/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-source-counts-k4-r1/frozen_ablation_source_counts.csv) · [Hiệu theo nguồn khi thêm stem](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-vocal-source-pairs-r1/collected/round2-source-pairs/paired_sources.csv) · [Hiệu theo nguồn khi thêm nhãn](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-prompt-source-pairs-r1/collected/round2-source-pairs/paired_sources.csv)

| Panel (nguồn / biến thể) | Đối chứng | Nguồn tăng cả hai fidelity ở w=0,50 | Nguồn tăng cả hai fidelity ở cùng PQ panel | Nguồn giảm LSD ở cùng PQ panel |
|---|---|---:|---:|---:|
| DEV_FIT32 (32 / 224) | Bỏ stem | 14/32 | 25/32 | 32/32 |
| DEV_FIT32 (32 / 224) | Bỏ nhãn | 17/32 | 17/32 | 1/32 |
| FOCUS (28 / 140) | Bỏ stem | 12/28 | 22/28 | 28/28 |
| FOCUS (28 / 140) | Bỏ nhãn | 16/28 | 8/28 | 1/28 |
| Bản phối có giọng (17 / 119) | Bỏ stem | 4/17 | 14/17 | 17/17 |
| Bản phối có giọng (17 / 119) | Bỏ nhãn | 10/17 | 7/17 | 0/17 |

Trên 17 nguồn có giọng, hiệu Multi-Mel-SNR của **bản phối** khi thêm stem đổi dấu theo phép so. Ở cùng w=0,50, hiệu là −0,03102 dB [CI95 −0,06343 đến −0,00223]. Ở cùng PQ của panel này, đối chứng khớp ở w=0,40423 và hiệu là +0,06424 dB [+0,00749 đến +0,13831] trên 9.751 lượt có giao. Hai bảng theo nguồn cũng ghi độ phủ ViSQOL. Tại bản phát hành này, số nguồn có cặp ViSQOL ở w đã khóa bằng 0 cho cả hai đối chứng. [Hiệu, CI95 và độ phủ cho bản bỏ stem](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-vocal-source-pairs-r1/collected/round2-source-pairs/result.json) · [Bản bỏ nhãn](../../../outputs/lanes/c2/jobs/c2-v34-r2-no-prompt-source-pairs-r1/collected/round2-source-pairs/result.json)

### Phần đóng góp của nguồn có giọng và nguồn nhạc cụ

Khi giữ nhãn và thêm stem đầu vào, cả 17 nguồn có giọng lẫn 11 nguồn nhạc cụ đều đóng góp dương vào hiệu Mel-SSIM và Multi-Mel-SNR của bản phối trên FOCUS. C3 giữ PQ chung 7,53381 của 28 nguồn/140 biến thể. Cả bảy biến thể của mỗi nguồn có giọng đều vào FOCUS. Các nguồn nhạc cụ chỉ góp 21 biến thể đơn đủ điều kiện, nên hai nhóm khác nhau cả về giọng lẫn cơ cấu lỗi. Sau khi lấy trung bình trong từng nguồn, mỗi nguồn có cùng trọng số. Trong mỗi lượt bootstrap, C3 dùng cùng một giao điểm cho hai nhóm đối với từng chỉ số. Trọng số của mỗi nhóm bằng tỷ lệ nguồn thuộc nhóm trong lượt đó. Hai thành phần cộng thành hiệu toàn FOCUS trước khi làm tròn. [Bảng theo nhãn nguồn và các khoảng tin cậy của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/0fff7b354b4eb3437cecbc85daff151dd5ed5079/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-vocal-strata-r1/ablation_vocal_strata.csv)

| Đối chứng ở PQ toàn FOCUS | Chỉ số | Đóng góp của 17 nguồn có giọng / 119 biến thể [CI95] | Đóng góp của 11 nguồn nhạc cụ / 21 biến thể [CI95] |
|---|---|---:|---:|
| Bỏ stem | Mel-SSIM | +0,01664 [+0,00893 đến +0,03339] | +0,00860 [+0,00323 đến +0,02169] |
| Bỏ stem | Multi-Mel-SNR, dB | +0,04360 [+0,00570 đến +0,10176] | +0,06615 [+0,01142 đến +0,18182] |
| Bỏ nhãn | Mel-SSIM | −0,00018 [−0,00958 đến +0,00150] | −0,00024 [−0,00882 đến +0,00125] |
| Bỏ nhãn | Multi-Mel-SNR, dB | +0,00566 [−0,00149 đến +0,04081] | +0,00042 [−0,02264 đến +0,01028] |

Trước bản bỏ stem, hiệu Multi-Mel-SNR trung bình *trong nhóm* là +0,07181 dB [CI95 +0,01006 đến +0,17053] ở các nguồn có giọng và +0,16837 dB [+0,03473 đến +0,43668] ở nguồn nhạc cụ. Cả hai vẫn dùng nghiệm PQ của toàn FOCUS. CI95 của các hiệu trước bản bỏ stem dùng 9.537/10.000 lượt có giao. Khi giữ stem và thêm nhãn, cả 10.000 lượt có giao và cả bốn CI95 của đóng góp đều chứa 0. Phép so stem giọng với blend trên 17 nguồn dùng PQ riêng 7,16587 của panel có giọng. [Endpoint giọng của ứng viên tại PQ riêng của panel](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/SUMMARY.md)

### Raw KL của bản phối ở cùng w

Trên FOCUS, raw KL của cấu hình đầy đủ tại w=0,50 cao hơn S. Hiệu trước từng ablation nhỏ hơn, và cả hai CI95 đều chứa 0. Raw KL đo độ lệch của phân bố phổ mel so với bản sạch theo công thức SonicMaster. Giá trị thấp hơn là thuận lợi. Cột đầu so cấu hình đầy đủ với S. Hai cột sau giữ w=0,50 ở cả hai mô hình và lần lượt đo tác dụng của stem khi đã có nhãn, hoặc của nhãn khi đã có stem. Mọi giá trị và CI95 trong bảng dùng đơn vị **10⁻⁶ raw KL**. Mỗi khoảng lấy riêng 10.000 lượt bootstrap theo nguồn. [Các hiệu ghép của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-paired32-r2/e3_paired.csv)

| Panel hoặc loại lỗi | Nguồn / biến thể | Đầy đủ trừ S [CI95] | Đầy đủ trừ bỏ stem [CI95] | Đầy đủ trừ bỏ nhãn [CI95] |
|---|---:|---:|---:|---:|
| DEV_FIT32 | 32 / 224 | +238,30 [+181,11 đến +296,94] | −1,17 [−17,31 đến +16,53] | +6,09 [−9,70 đến +16,97] |
| FOCUS | 28 / 140 | +278,08 [+184,13 đến +381,93] | +7,24 [−16,24 đến +32,51] | +6,34 [−11,50 đến +19,52] |
| Bản phối có giọng | 17 / 119 | +279,19 [+220,69 đến +339,88] | +0,12 [−24,27 đến +28,28] | +9,66 [+0,06 đến +18,12] |
| comp đơn | 5 / 7 | +27,95 [−20,26 đến +74,32] | −8,67 [−44,60 đến +36,63] | −9,43 [−18,03 đến −0,82] |
| dark đơn | 8 / 8 | +97,11 [−86,19 đến +256,49] | +51,99 [−12,67 đến +120,63] | −0,50 [−17,23 đến +15,28] |
| volume đơn | 17 / 18 | +16,93 [−55,71 đến +83,42] | −23,77 [−40,03 đến −7,72] | −3,12 [−24,88 đến +11,08] |
| xband đơn | 8 / 9 | +823,10 [+362,74 đến +1274,10] | +65,58 [−9,22 đến +150,05] | +25,17 [−46,00 đến +76,71] |

Trên FOCUS 28 nguồn/140 biến thể, C1 áp biên trên +274,33 × 10⁻⁶ cho hiệu so với S. Ước lượng điểm +278,08 × 10⁻⁶ vượt biên và CI95 bao trùm biên. Hai phép so với ablation ở cùng w còn chịu chênh lệch PQ giữa các mô hình. Trên tám nguồn/chín biến thể xband đơn, hiệu so với S đạt +823,10 × 10⁻⁶, còn hai CI95 của hiệu ablation đều chứa 0. [Biên và đối chứng đã khóa trên FOCUS](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-focus-r1/operating_guards.csv)

### Raw KL của bản phối tại PQ khớp

Khi giữ nhãn lỗi và thêm stem, raw KL trung bình của bản đầy đủ cao hơn đối chứng ở cùng PQ trên cả ba panel DEV_FIT. Trên FOCUS, bản đầy đủ có Mel-SSIM và Multi-Mel-SNR cao hơn bản bỏ stem, đồng thời có phân bố phổ mel lệch bản sạch hơn theo raw KL. Ở cùng w=0,50, CI95 của hiệu KL trước bản bỏ stem trên FOCUS chứa 0. Bảng sau ghi raw KL bản đầy đủ trừ đối chứng tại PQ riêng của từng panel, theo đơn vị 10⁻⁶. Giá trị âm thuận lợi. [Các hiệu cùng w, cùng PQ và độ phủ](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablation-kl-pq32-r1/collected/round2-quality/panel_quality.csv)

| Panel (nguồn / biến thể) | PQ đích | Đối chứng | w đối chứng | Δ raw KL × 10⁶ [CI95 có điều kiện] | Số nguồn giảm KL | Lượt giao / thiếu giao |
|---|---:|---|---:|---:|---:|---:|
| DEV_FIT32 (32 / 224) | 7,56636 | Bỏ stem | 0,43067 | +36,87 [+14,75 đến +74,83] | 9 / 32 | 9.966 / 34 |
| DEV_FIT32 (32 / 224) | 7,56636 | Bỏ nhãn | 0,52132 | −12,58 [−55,20 đến +7,17] | 20 / 32 | 10.000 / 0 |
| FOCUS (28 / 140) | 7,53381 | Bỏ stem | 0,39662 | +82,97 [+39,24 đến +199,37] | 5 / 28 | 9.537 / 463 |
| FOCUS (28 / 140) | 7,53381 | Bỏ nhãn | 0,52448 | −18,74 [−84,61 đến +223,90] | 21 / 28 | 10.000 / 0 |
| Vocal (17 / 119) | 7,16587 | Bỏ stem | 0,40423 | +62,19 [+31,49 đến +138,49] | 2 / 17 | 9.751 / 249 |
| Vocal (17 / 119) | 7,16587 | Bỏ nhãn | 0,52385 | −13,09 [−78,70 đến +146,51] | 11 / 17 | 10.000 / 0 |

Trong mỗi lượt lấy lại nguồn, C2 chọn raw KL thấp nhất của đối chứng trong tất cả nghiệm PQ. Khoảng tin cậy lấy trên các lượt có giao trong 10.000 lượt, seed 20261120. Số nguồn giảm KL dùng chung nghiệm của đường trung bình trên panel. Trên FOCUS, full có KL thấp hơn trong 19/10.000 lượt trước bỏ stem và 8.008/10.000 lượt trước bỏ nhãn. C3 đã kiểm hai hiệu trước ablation ở cùng w trên FOCUS. Các hiệu KL ghép PQ ở đây là phân tích thăm dò của C2. [Hiệu của từng nguồn](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablation-kl-pq32-r1/collected/round2-quality/paired_sources.csv)

### Thay đổi của hiệu phổ khi ghép PQ đối chứng

Trên FOCUS, hiệu raw KL của bản đầy đủ trừ bản bỏ stem tăng từ +7,24 lên +82,97 (10⁻⁶) khi dịch đối chứng từ w=0,50 tới w=0,39662 tại PQ 7,53381. Phần tăng là +75,73 × 10⁻⁶ [CI95 +38,59 đến +191,82]. Cùng phép dịch làm hiệu LSD giảm từ −0,02505 xuống −0,58431 dB, tức giảm thêm 0,55926 dB. Cả hai thước đo phổ đều có chiều thuận là thấp hơn. Ở cùng PQ, lợi thế của bản đầy đủ về LSD lớn hơn, đồng thời bất lợi về raw KL cũng lớn hơn.

Raw KL của SonicMaster lấy trung bình hai kênh, tính phổ công suất trên 128 dải mel và đổi sang dB theo cực đại riêng của mỗi clip. Bộ chấm lấy trung bình theo thời gian ở từng dải rồi chuẩn hóa vector theo tổng các dải trước khi tính KL từ bản phục hồi tới bản sạch. LSD giữ riêng hai kênh. Trong từng frame, bộ chấm lấy căn trung bình bình phương của sai lệch biên độ phổ tính theo dB trên các bin tần số, rồi lấy trung bình theo frame và kênh. Cả hai phép đo dùng FFT 2.048 mẫu và bước nhảy 512 mẫu. [Chuẩn bị phổ log-mel](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/scripts/v16/upstream_runtime.py#L25) · [Công thức raw KL](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/vendor/sonicmaster/evaluation/extract_kl_ssim_mass.py#L18) · [Công thức LSD stereo](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/src/lanes/c3/eval/lsd.py#L9)

Trong mỗi lượt lấy mẫu lại theo bài, chúng tôi dựng lại đường đối chứng, tìm mọi nghiệm PQ của bản đầy đủ, rồi lấy giá trị thấp nhất của đối chứng cho từng chỉ số KL và LSD. Chúng tôi lấy hiệu tại PQ khớp trừ hiệu tại w đối chứng bằng 0,50 ngay trong lượt đó. Điểm của bản đầy đủ xuất hiện ở cả hai hiệu và triệt tiêu. CI95 lấy hai phân vị trên các lượt có giao của đúng panel. Hai chỉ số có cùng nghiệm trên đường trung bình trong sáu phép so dưới đây.

| Tập (nguồn / biến thể) | Đối chứng | PQ đích | w ghép | Thay đổi raw KL (10⁻⁶) [CI95] | Thay đổi LSD (dB) [CI95] | Lượt giao / thiếu trên 10.000 |
|---|---|---:|---:|---:|---:|---:|
| FOCUS (28 / 140) | Bỏ stem | 7,53381 | 0,39662 | +75,73 [+38,59 đến +191,82] | −0,55926 [−1,20783 đến −0,32324] | 9.537 / 463 |
| FOCUS (28 / 140) | Bỏ nhãn | 7,53381 | 0,52448 | −25,08 [−87,63 đến +221,84] | +0,06563 [+0,00830 đến +0,43911] | 10.000 / 0 |
| DEV_FIT32 (32 / 224) | Bỏ stem | 7,56636 | 0,43067 | +38,03 [+20,00 đến +77,40] | −0,37494 [−0,70120 đến −0,21839] | 9.966 / 34 |
| DEV_FIT32 (32 / 224) | Bỏ nhãn | 7,56636 | 0,52132 | −18,67 [−55,49 đến −5,75] | +0,05674 [+0,01850 đến +0,17410] | 10.000 / 0 |
| Bản phối có giọng (17 / 119) | Bỏ stem | 7,16587 | 0,40423 | +62,06 [+35,28 đến +145,55] | −0,53765 [−1,07554 đến −0,32853] | 9.751 / 249 |
| Bản phối có giọng (17 / 119) | Bỏ nhãn | 7,16587 | 0,52385 | −22,75 [−82,72 đến +148,08] | +0,06477 [+0,01089 đến +0,37843] | 10.000 / 0 |

Theo C1-158, C3 đã tính lại bốn hàng FOCUS từ bốn batch PQ/fast gốc. Các hiệu ở cùng w, tại PQ khớp và phần thay đổi trong cùng lượt đều khớp, gồm CI95 và số lượt có giao. [Bốn hàng kiểm độc lập](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/6e49ead21ed17b9dc25150bd244938da8429f055/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-spectral-pq-adjust-focus-k4-r1/frozen_spectral_pq_adjust_k4.csv)

Trước bản bỏ nhãn trên FOCUS, CI95 của phần thay đổi raw KL chứa 0. Phần thay đổi LSD là +0,06563 dB [CI95 +0,00830 đến +0,43911]. C3-v35-029 cung cấp dữ liệu theo bài cho cả hai phép đo. Trong bản phát hành này có 0/28 nguồn FOCUS đủ ViSQOL trên toàn lưới của từng ablation. FAD-CLAP dùng phép so phân bố ở cùng w trong bảng riêng của C3. [Hiệu ở từng cách so, thay đổi ghép cặp và số lượt thiếu giao](../../../outputs/lanes/c2/jobs/c2-v34-r2-spectral-pq-adjust32-r1/collected/round2-quality/panel_quality.csv) · [Hai lưới đối chứng và phiên bản dữ liệu](../../../outputs/lanes/c2/jobs/c2-v34-r2-spectral-pq-adjust32-r1/collected/round2-quality/result.json)

### Sai số theo loại lỗi ở cùng cường độ

Trên biến thể chỉ có một loại lỗi, thêm nhãn khi có stem làm tăng sai số nén và sai số cosin xband ở w=0,50. Bảng ghi hiệu sai số của cấu hình đầy đủ trừ từng đối chứng. Giá trị dương nghĩa là còn nhiều sai số hơn theo thước đo của loại lỗi đó. Mỗi CI95 được tính riêng theo nguồn. C3 đã tính lại từ ba batch gốc cả tám hiệu sai số thuộc tính dưới đây cùng hai hiệu raw KL trên toàn FOCUS. Cả mười hiệu và CI95 đều khớp. [K4 của C1-150](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/0fff7b354b4eb3437cecbc85daff151dd5ed5079/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-attribute-ablations-k4-r1/frozen_ablation_attributes_k4.csv) · [Sai số theo loại lỗi, các hàng `locked_single`](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-paired32-r2/e3_type_errors.csv)

| Loại lỗi đơn | Nguồn / biến thể | Δsai số so với bỏ stem [CI95] | Δsai số so với bỏ nhãn [CI95] |
|---|---:|---:|---:|
| comp | 5 / 7 | −0,00021 [−0,00115 đến +0,00057] | +0,00049 [+0,00035 đến +0,00064] |
| dark | 8 / 8 | −0,00009 [−0,00058 đến +0,00042] | +0,00015 [−0,00051 đến +0,00078] |
| volume | 17 / 18 | +0,00088 [−0,00029 đến +0,00225] | +0,00031 [−0,00019 đến +0,00080] |
| xband (sai số cosin) | 8 / 9 | +0,00046 [−0,00045 đến +0,00151] | +0,00049 [+0,00009 đến +0,00117] |

Trên năm nguồn/bảy biến thể chỉ bị nén (`comp`), Mel-SSIM và Multi-Mel-SNR của bản đầy đủ đều tăng ở w=0,50. So với bản bỏ stem, hai hiệu là +0,00912 [CI95 +0,00519 đến +0,01268] và +0,09492 dB [+0,07225 đến +0,11759]. So với bản bỏ nhãn, hai hiệu là +0,00647 [+0,00526 đến +0,00769] và +0,01579 dB [+0,01020 đến +0,02093]. Với `dark` và `xband` đơn, CI95 của hiệu Multi-Mel-SNR ở cùng w chứa 0 trước cả hai đối chứng. [Các hiệu fidelity theo loại đơn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-paired32-r2/e3_paired.csv)

### So với blend ở PQ riêng của bốn loại lỗi đơn

Trên tám biến thể chỉ mang lỗi `dark` của tám nguồn, cấu hình đầy đủ w=0,50 có Multi-Mel-SNR thấp hơn blend ở cùng PQ. Trên chín biến thể `xband` đơn của tám nguồn, hiệu Multi-Mel-SNR mang dấu dương. Mỗi hàng dùng mặt nạ lỗi đơn đã khóa của C1, loại các biến thể có clipping ẩn, rồi ghép lưới blend 16 mức tại PQ của ứng viên trong chính nhóm đó. Hiệu lấy điểm ứng viên trừ đối chứng mạnh nhất tại các nghiệm PQ, riêng cho mỗi chỉ số. Các CI95 chỉ dùng lượt có giao. [Hiệu ghép theo loại đơn của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-paired32-r2/e3_paired.csv)

| Lỗi đơn | Nguồn / biến thể | PQ đích | ΔMel-SSIM [CI95 có điều kiện] | ΔMulti-Mel-SNR, dB [CI95 có điều kiện] | Có giao / 10.000 lượt |
|---|---:|---:|---:|---:|---:|
| dark | 8 / 8 | 7,92003 | −0,08358 [−0,11341 đến +0,02283] | −8,04725 [−10,01130 đến −3,51957] | 8.428 |
| xband | 8 / 9 | 7,99359 | −0,09583 [−0,12755 đến +0,13838] | +2,87561 [+0,09465 đến +3,84357] | 7.395 |
| comp | 5 / 7 | 7,98377 | — [−0,02496 đến +0,05120] | — [+2,01329 đến +9,83707] | 1.259 |
| volume | 17 / 18 | 7,76187 | +0,01134 [−0,07489 đến +0,02362] | −0,18979 [−14,64587 đến +0,40858] | 8.121 |

Ở `comp`, PQ đích 7,98377 cao hơn mức lớn nhất 7,91480 trên đường blend trung bình. Dấu — biểu thị hiệu điểm chưa xác định. Các khoảng của hàng này mô tả riêng 1.259 lượt bootstrap có giao. Ở `volume`, cả hai khoảng chứa 0 trên 8.121 lượt có giao. Các phép so theo loại sử dụng cùng điểm vận hành của ứng viên đã khóa trên toàn FOCUS.

### Hai ablation ở PQ riêng của dark, comp và volume

Khi giữ nhãn lỗi và thêm stem, Mel-SSIM trung bình giảm trong nhóm `dark` đơn (8 nguồn) và tăng trong nhóm `volume` đơn (17 nguồn). Khi giữ stem và thêm nhãn, Mel-SSIM trung bình giảm trong nhóm `volume`. Sáu CI95 của hiệu Multi-Mel-SNR chứa 0. Trên năm nguồn có lỗi `comp` đơn, cả hai đường ablation đều đạt PQ trung bình 7,98377. Cả bốn CI95 trên nhóm này chứa 0. [Bảng C3 cho C2-163](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/5620143f62a9d1845afec9fe7ce766b3247f8d39/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-matched-types-r1/ablation_matched_types.csv)

| Lỗi đơn (nguồn / biến thể) | PQ nhóm | Thành phần thêm vào | ΔMel-SSIM [CI95 có điều kiện] | ΔMulti-Mel-SNR, dB [CI95 có điều kiện] | Có giao / thiếu giao | Cả hai dương / 10.000 |
|---|---:|---|---:|---:|---:|---:|
| dark (8 / 8) | 7,92003 | Stem | −0,05253 [−0,06248 đến −0,00619] | −0,22856 [−0,53556 đến +0,00748] | 8.784 / 1.216 | 19 |
| dark (8 / 8) | 7,92003 | Nhãn | −0,05176 [−0,06327 đến +0,00447] | +0,04005 [−0,34055 đến +0,07945] | 9.928 / 72 | 1.159 |
| comp (5 / 7) | 7,98377 | Stem | −0,01050 [−0,09145 đến +0,00168] | −0,01412 [−0,64613 đến +0,08918] | 9.579 / 421 | 749 |
| comp (5 / 7) | 7,98377 | Nhãn | −0,00136 [−0,09820 đến +0,00231] | −0,02887 [−0,79417 đến +0,00661] | 9.832 / 168 | 1.337 |
| volume (17 / 18) | 7,76187 | Stem | +0,00325 [+0,00006 đến +0,01355] | +0,02460 [−0,02531 đến +0,31473] | 8.413 / 1.587 | 6.954 |
| volume (17 / 18) | 7,76187 | Nhãn | −0,00489 [−0,02963 đến −0,00041] | −0,07697 [−0,34033 đến +0,00934] | 9.996 / 4 | 187 |

C3 giữ bản đầy đủ ở w=0,50 và xét mọi giao điểm trên từng lưới đối chứng trong 10.000 lượt lấy lại nguồn, seed 20261120. Trên nhóm `dark`, bản bỏ nhãn có hai giao điểm trung bình. Mel-SSIM của đối chứng cao nhất ở w=0,84998 và Multi-Mel-SNR cao nhất ở w=0,49801. C3-v35-042 đã kiểm lại từ bốn batch PQ/fast gốc. Cả 12 hiệu và CI95, nghiệm mạnh nhất theo chỉ số, số lượt giao và số lượt hai fidelity cùng dương đều khớp. [Bảng kiểm độc lập C1-154](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/242c08c826b9bae2935773eca138c822ba78c648/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-matched-types-k4-r1/frozen_ablation_types_k4.csv)

### Đóng góp của xband tại PQ của toàn FOCUS

Phần lớn mức tăng fidelity khi thêm stem xuất hiện ở 131 biến thể ngoài nhóm xband đơn. Để phân rã hiệu ở PQ 7,53381 của toàn FOCUS, chúng tôi giữ nguyên mẫu số biến thể trong từng nguồn, cân đều 28 nguồn và dùng cùng nghiệm đối chứng cho hai phần của mỗi chỉ số. Chín biến thể xband đơn thuộc tám nguồn chiếm 12,84% trọng số. 131 biến thể còn lại thuộc 27 nguồn và gồm cả các biến thể nhiều lỗi. Hai phần cộng thành hiệu toàn panel trước khi làm tròn. [Phân rã theo từng panel và w so với bản bỏ stem](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-xband-panel-r1/collected/round2-xband-panel/full_vs_no_vocal.csv) · [Bản bỏ nhãn](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-xband-panel-r1/collected/round2-xband-panel/full_vs_no_prompt.csv)

| Đối chứng tại PQ 7,53381 | Chỉ số | Đóng góp của 9 biến thể xband đơn [CI95] | Đóng góp của 131 biến thể còn lại [CI95] | Lượt có giao / 10.000 |
|---|---|---:|---:|---:|
| Bỏ stem | Mel-SSIM | +0,00412 [+0,00123 đến +0,01049] | +0,02111 [+0,01158 đến +0,04360] | 9.537 |
| Bỏ stem | Multi-Mel-SNR, dB | +0,00601 [−0,01064 đến +0,02381] | +0,10373 [+0,03456 đến +0,25194] | 9.537 |
| Bỏ nhãn | Mel-SSIM | −0,00017 [−0,00425 đến +0,00053] | −0,00026 [−0,01432 đến +0,00218] | 10.000 |
| Bỏ nhãn | Multi-Mel-SNR, dB | +0,00082 [−0,00202 đến +0,01314] | +0,00526 [−0,00961 đến +0,02142] | 10.000 |

Trước đối chứng bỏ stem, phần còn lại trừ phần xband đạt +0,01699 Mel-SSIM [CI95 có điều kiện +0,00708 đến +0,03758] và +0,09771 dB Multi-Mel-SNR [+0,02771 đến +0,24617]. Khi giữ w=0,50 ở cả hai hệ, hai phần của hiệu SNR mang dấu ngược nhau. Xband đóng góp +0,00597 dB [+0,00071 đến +0,01221] và phần còn lại −0,00644 dB [−0,03249 đến +0,01822], cho hiệu toàn panel −0,00047 dB. [Hai cách so ở điểm đã khóa](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-xband-panel-r1/collected/round2-xband-panel/full_vs_no_vocal.csv)

Khi thêm stem đầu vào, cả hai phần của mức tăng raw KL trên FOCUS đều có CI95 dương. Chín biến thể xband đơn của tám bài có 12,84% trọng số nguồn và đóng góp +34,62 × 10⁻⁶. 131 biến thể còn lại của 27 bài đóng góp +48,35 × 10⁻⁶. Một bài có thể có biến thể ở cả hai nhóm. Bảng dùng PQ 7,53381 của toàn FOCUS và hệ số w cho KL thấp nhất của đối chứng tại các nghiệm. Mỗi lượt lấy lại nguồn dùng chung nghiệm cho cả hai phần. [Đóng góp vào raw KL và CI95 ghép theo nguồn](../../../outputs/lanes/c2/jobs/c2-v34-r2-xband-kl-split-r1/collected/round2-quality/xband_quality.csv)

| Đối chứng tại PQ 7,53381 (28 bài / 140 biến thể) | Δ raw KL toàn FOCUS | Phần xband [CI95] | Phần còn lại [CI95] | Phần còn lại trừ phần xband [CI95] | Có giao / thiếu giao |
|---|---:|---:|---:|---:|---:|
| Bỏ stem | +82,97 | +34,62 [+3,82 đến +94,01] | +48,35 [+17,68 đến +125,28] | +13,73 [−38,64 đến +79,63] | 9.537 / 463 |
| Bỏ nhãn | −18,74 | −7,30 [−36,42 đến +71,84] | −11,44 [−50,53 đến +148,20] | −4,14 [−25,71 đến +70,46] | 10.000 / 0 |

Các số trong bảng tính theo đơn vị 10⁻⁶ raw KL. Khoảng của chênh lệch giữa hai phần chứa 0 ở cả hai phép so. Đây là phân tích thăm dò trên DEV_FIT của C2.

### Xband đơn tại PQ riêng của tám nguồn

Nếu chỉ xét chín biến thể xband đơn của tám nguồn, PQ đích của cấu hình đầy đủ là **7,99359** tại w=0,50. Cả hai đường đối chứng trung bình có hai nghiệm. Trong từng lượt, mỗi fidelity dùng nghiệm cho đối chứng mạnh nhất theo chỉ số đó. CI95 của cả hai hiệu đều chứa 0 trước mỗi đối chứng. Hiệu trên tám nguồn có trọng số đều trong tập con này. [Đối chứng bỏ stem](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-xband-r1/collected/round2-xband/full_vs_no_vocal.csv) · [Đối chứng bỏ nhãn](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-xband-r1/collected/round2-xband/full_vs_no_prompt.csv)

| Đối chứng (8 nguồn / 9 biến thể) | Hai w ở PQ riêng của xband | ΔMel-SSIM [CI95 có điều kiện] | ΔMulti-Mel-SNR, dB [CI95 có điều kiện] | Có giao / cả hai hiệu dương, trên 10.000 lượt |
|---|---|---:|---:|---:|
| Bỏ stem | 0,28439 và 0,58365 | −0,01273 [−0,06874 đến +0,09582] | +0,09620 [−0,02106 đến +0,49002] | 9.327 / 1.346 |
| Bỏ nhãn | 0,49824 và 0,50045 | +0,00385 [−0,07418 đến +0,03758] | −0,00655 [−0,04051 đến +0,30884] | 6.123 / 1.243 |

Trong 1.216 lượt trước bản bỏ stem và 1.105 lượt trước bản bỏ nhãn, bản đầy đủ tăng cả hai fidelity đồng thời có sai số cosin cao hơn tại mọi nghiệm đối chứng. Mỗi số dùng mẫu số 10.000 lượt theo nguồn. Cả phép phân rã tại PQ toàn FOCUS và phép so tại PQ riêng của xband đều là kết quả thăm dò sau khi khóa ứng viên. [Số lượt theo từng đối chứng](../../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-xband-r1/collected/round2-xband/result.json)

Trên tám bài và chín biến thể xband đơn, bản đầy đủ w=0,50 có PQ 7,99359. Ghép lưới đối chứng tại đích này cho Δ raw KL +592,48 × 10⁻⁶ [CI95 có điều kiện −529,37 đến +1.008,90] trước bản bỏ stem, với w=0,28439 và 9.327/10.000 lượt có giao. Trước bản bỏ nhãn, hiệu là +29,63 × 10⁻⁶ [−1.379,38 đến +1.019,99], với w=0,49824 và 6.123 lượt có giao. Hai CI95 đều chứa 0. Ở cùng w=0,50, các hiệu tương ứng là +65,58 [−9,22 đến +150,05] và +25,17 [−46,00 đến +76,71]. [Các hiệu tại PQ riêng của xband](../../../outputs/lanes/c2/jobs/c2-v34-r2-xband-kl-split-r1/collected/round2-quality/xband_quality.csv)

Trên cùng tám nguồn/chín biến thể xband, ViSQOL của ứng viên trừ blend 16 mức tại PQ riêng 7,99359 là +0,02933 MOS-LQO [CI95 có điều kiện −0,15587 đến +0,23476]. Đường blend trung bình khớp tại α=0,90696. Trong 10.000 lượt theo nguồn, 7.395 lượt có giao, 837 lượt ứng viên tăng cả Mel-SSIM và Multi-Mel-SNR, và 650 lượt tăng thêm cả ViSQOL. Trong 449 lượt, ba fidelity đều tăng và sai số cosin cao hơn ở mọi nghiệm blend. [ViSQOL và ba fidelity trước blend trên xband](../../../outputs/lanes/c2/jobs/c2-v34-r2-xband-quality-r1/collected/round2-xband/full_vs_blend16.csv)

Đích PQ 7,99359 thấp hơn mức nhỏ nhất 8,00146 của đường E3 trung bình trên xband. Có 4.024/10.000 lượt bootstrap khớp được E3. Khoảng phân vị của hiệu ViSQOL trên các lượt đó là [−0,04007 đến +0,07524] MOS-LQO. Có 2.589/10.000 lượt mà cả ba fidelity của ứng viên cao hơn E3 tại PQ khớp. Nếu giữ cả hai hệ ở w=0,50, hiệu ViSQOL là +0,00079 [CI95 −0,02224 đến +0,02661]. [Đường E3, độ phủ và các số đếm](../../../outputs/lanes/c2/jobs/c2-v34-r2-xband-quality-r1/collected/round2-xband/full_vs_e3.csv)
