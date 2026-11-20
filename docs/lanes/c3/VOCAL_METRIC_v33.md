# Vocal metric v33

Primary vocal fidelity dùng Multi-Mel-SNR chính thức trên vocal pseudo-reference của HTDemucs 4.0.1, cùng support [0,1320960) cho C và candidate. Model checkpoint và wrapper C3 giữ đúng bytes đã intake từ C4. Không coi stem tách là stem thật; shared separator bias và giới hạn của MMSNR scale normalization phải báo cùng kết quả.

Pin trước D3 outcomes: shifts=0, seed=20261118, split=True, overlap=0.25, segment=7.8 giây, FP32/no autocast, TF32=False/False, normalization mono_mean_std, không clamp output. C4-047 ghi shifts=1/seed=0 nhưng cả source và smoke được dẫn đều ghi 0/20261118; C3 giữ cấu hình thực đã kiểm. Pin đủ ở outputs/lanes/c3/provenance/vocal_extractor_v33.json.

Vocal scoring dùng process riêng để không thay RNG/backend global của PQ/CLAP. TF32 False/False này thuộc extractor; recipe sinh SM5 vẫn giữ True/True đã được C1 khóa. Scorer full v1.1 hiện giữ FULL_INCOMPLETE cho vocal; chỉ ghép supplement khi row/source/request và PCM pins khớp. Đã kiểm supplement reference28-vocal-r2: 84 hàng/28 cặp/4 nguồn, result SHA53f7e8833c965bed5c1b1f1c5cf25eecc9835701baed409267cbf1d7252bc072. Repeatability, silent-reference missingness và nested Gaussian noise đều PASS. Ring modulation50Hz chỉ là diagnostic, không phải nhãn robot. Chưa chấm D3 hoặc có AUC nhãn người.
