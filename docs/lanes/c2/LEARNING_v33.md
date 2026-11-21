# Học C2-v33

C2 tự nghiên cứu vì Antigravity không khả dụng. Sáu ghi chú nền ở learn/: oobleck.md, cfw.md, audio_decoder_adaptation.md, audio_losses.md, perception_distortion.md, kaggle_training.md; bổ sung render_transport.md, input_conditioned_prior_art.md và fad_small_cohort.md.

Đã tự kiểm CFW StableSR khác SFT CodeFormer; SonicMaster dùng mode, không có latent scaling ảnh. AudioGAR giữ generator cố định, train lại decoder bằng reconstruction/adversarial/feature matching; source train và loss đã đọc/hash tại sources_training.json. VoiceBridge post-train cả bridge/decoder và có rủi ro overfit metric; chưa xác minh được source training chính chủ. Không thay bằng repo trùng tên.

VAE config/weights đã kiểm từ mount Kaggle và numerical mechanics, khắc phục giới hạn HTTP401 lúc đọc HF. Source/hash ở outputs/lanes/c2/literature/v33/; C2 không tuyên bố loss waveform L1+MR-STFT là reproduction codec loss. NCT consumer đã kiểm toàn147 TRAIN file/PCM/tensor/native crop trên Kaggle, không biến validation thành quality result.

G0 của C1 là DIFFERENTIATE. FlashSR đã có decoder nhận input waveform đa tầng và đánh giá music; BaME dùng degraded phase. Không claim first input-aware/music decoder hoặc novelty riêng của multilevel injection. Giả thuyết cần kiểm là frozen SonicMaster/Oobleck adapter cho đa lỗi và frontier ở PQ khớp, kèm metric bắt sao chép lỗi X; prompt/vocal chỉ sau GO.

Matched E2/E3 vòng1 giữ FP32/no-autocast/TF32TrueTrue/LR1e-4, không đổi loss hay crop sau outcome. Real full-checkpoint render nay đã VERIFIED140waveforms/28pairs/4sources; C3 đã có fast summary 1600 ô, CI theo nguồn trên pilot n4/28; full quality và actual GPU resume còn cần kiểm. Các proxy reverb/xband bất lợi nhắc rằng fidelity tổng hợp không chứng minh không chép lỗi X. Học không chặn pipeline đã được cấp quyền.

## V34, ngày 21/11 theo giờ Việt Nam

Bản S_FLOAT trong release của C3 cho phép đổi duy nhất tín hiệu ở encoder của adapter. Cả IAD và IAD-S dùng cùng tọa độ native và cùng lượng tính toán mỗi bước. Với IAD-shuffle, một cặp nguồn cố định làm đơn vị diễn giải cho cả năm w. Độ hại lên clip đích và mức dịch về phía nguồn cho là hai đại lượng riêng. [Ghi chú đối chứng](learn/attribution_controls.md)

Smoke H-C1/H-C2 đã chạy được ba arm cùng 459.812 tham số trên 2 nguồn TRAIN và 2 nguồn DEV_FIT. Chi phí tạo bốn cache HTDemucs trên CPU là 136,32 giây tính cả I/O. Có thể dùng lại cache giữa các ablation và giữ nguyên crop, đồng thời đo vocal bằng ba separator của C3. [Ghi chú vocal](learn/vocal_features.md)

## V34 · Đọc đường chất lượng của decoder có điều kiện

Cùng hệ số w bảo toàn cường độ adapter, còn cùng Audiobox PQ mới trả lời câu hỏi hệ nào giữ fidelity tốt hơn ở chất lượng cảm nhận tương đương. Trên 32 nguồn E3, w = 1 tăng Mel-SSIM so với cả S và M1, nhưng Multi-Mel-SNR chỉ tăng so với S và giảm so với M1. Trên bốn nguồn có đủ lưới blend, hai hiệu fidelity tại cùng PQ đều dương. Vì vậy cần giữ cả hai fidelity, mỗi cỡ mẫu thực và hai đối chứng. Để đọc FAD, đối chiếu thêm với w = 0 vì điểm gốc đã khác S trong không gian embedding dù sai khác PCM rất nhỏ. [Số và CI95 trong quyết định](DECISIONS.md) · [Phép so điều kiện](learn/attribution_controls.md)

Trên panel vocal, C3 đo PQ của bản phối và khoảng cách stem so với C trên hai tín hiệu khác nhau. Ghép hai đại lượng bằng cùng tập biến thể và cùng lượt lấy mẫu nguồn. Bốn nguồn đã đủ hai đối chứng đầu vào chỉ cho sáu tổ hợp nguồn đạt đồng thời hai đường ở w = 0,25. Với chín biến thể vocal dark/xband của EQ, tính khoảng cách trực tiếp trên từng row_id của C4. [Ghi chú ghép PQ](learn/vocal_matched_pq.md) · [Phép so EQ](learn/deepafx_focus.md)

Trên cùng nguồn đích, thành công của hai phép ghép PQ riêng rẽ có thể rơi vào những lượt khác nhau. Ở w = 0,25 trên 32 nguồn, IAD-S khớp trong 8.701 lượt và shuffle trong 9.032 lượt. Chỉ 8.171 lượt ghép được cả hai. Hai đầu blend kẹp được PQ đích ở 8.170 lượt trong số này. [Ghi chú và phép thử](learn/conditioning_joint_pq.md)

Trên các nguồn FOCUS, C3-v34-071 cho thấy cả 6.462 lượt ghép được IAD-S và shuffle ở w = 0,25 đều được S/X kẹp đích. Trên 32 nguồn, khi tăng w E3 từ 0,75 lên 1, cả ViSQOL và PQ giảm trên cùng 22 nguồn dù Mel-SSIM trung bình tăng. [Ghi chú về điểm vận hành](learn/visqol_operating_points.md) · [Ghi chú quy lợi ích cho X](learn/conditioning_joint_pq.md)

Khi một loại lỗi làm giảm độ tin cậy của một điểm vận hành, tính phần đóng góp của nó vào hiệu fidelity theo trọng số nguồn của panel. Trên FOCUS, chín biến thể xband đơn chiếm 12,84% trọng số, trong khi phần lợi thế E3 còn lại vẫn dương ở cả hai fidelity tại PQ của w = 0,25. [Cách tính và phép thử](learn/xband_panel_contribution.md)

Để đo phần lợi ViSQOL của đúng X, tìm lại các giao điểm PQ trên cùng lượt lấy mẫu nguồn của cả ba đường. Ở w E3 = 0,25, đúng X hơn cả hai đối chứng trong 8.169/8.171 lượt khớp chung trên 32 nguồn DEV_FIT và 6.462/6.462 lượt khớp chung trên 28 nguồn FOCUS. [Ghi chú phép so](learn/visqol_matched_controls.md)

Trên xband đơn, lấy cả sai số cosin nhỏ nhất và lớn nhất trong các nghiệm PQ giúp nhận ra khi mọi nghiệm đều có cùng đánh đổi. Khi đánh giá stem, thêm điểm vào lưới blend có thể đổi cả khoảng hiệu R dù số mẫu khớp giữ nguyên. [Sai số xband ở PQ khớp](learn/xband_matched_error.md) · [Hai lưới blend trên cùng nguồn có giọng](learn/vocal_matched_pq.md)
