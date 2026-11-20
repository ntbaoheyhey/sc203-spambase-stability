# Học C2-v33

C2 tự nghiên cứu vì Antigravity không khả dụng. Sáu ghi chú nền ở learn/: oobleck.md, cfw.md, audio_decoder_adaptation.md, audio_losses.md, perception_distortion.md, kaggle_training.md; bổ sung render_transport.md, input_conditioned_prior_art.md và fad_small_cohort.md.

Đã tự kiểm CFW StableSR khác SFT CodeFormer; SonicMaster dùng mode, không có latent scaling ảnh. AudioGAR giữ generator cố định, train lại decoder bằng reconstruction/adversarial/feature matching; source train và loss đã đọc/hash tại sources_training.json. VoiceBridge post-train cả bridge/decoder và có rủi ro overfit metric; chưa xác minh được source training chính chủ. Không thay bằng repo trùng tên.

VAE config/weights đã kiểm từ mount Kaggle và numerical mechanics, khắc phục giới hạn HTTP401 lúc đọc HF. Source/hash ở outputs/lanes/c2/literature/v33/; C2 không tuyên bố loss waveform L1+MR-STFT là reproduction codec loss. NCT consumer đã kiểm toàn147 TRAIN file/PCM/tensor/native crop trên Kaggle, không biến validation thành quality result.

G0 của C1 là DIFFERENTIATE. FlashSR đã có decoder nhận input waveform đa tầng và đánh giá music; BaME dùng degraded phase. Không claim first input-aware/music decoder hoặc novelty riêng của multilevel injection. Giả thuyết cần kiểm là frozen SonicMaster/Oobleck adapter cho đa lỗi và frontier ở PQ khớp, kèm metric bắt sao chép lỗi X; prompt/vocal chỉ sau GO.

Matched E2/E3 vòng1 giữ FP32/no-autocast/TF32TrueTrue/LR1e-4, không đổi loss hay crop sau outcome. Real full-checkpoint render nay đã VERIFIED140waveforms/28pairs/4sources; C3 đã có fast summary 1600 ô, CI theo nguồn trên pilot n4/28; full quality và actual GPU resume còn cần kiểm. Các proxy reverb/xband bất lợi nhắc rằng fidelity tổng hợp không chứng minh không chép lỗi X. Học không chặn pipeline đã được cấp quyền.
