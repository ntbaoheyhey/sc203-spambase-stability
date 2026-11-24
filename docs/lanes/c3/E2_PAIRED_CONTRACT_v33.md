# Hợp đồng tổng hợp E2 nhanh

Bảng sáu arm giữ nguyên hai request IAD140 và DFT028, đồng thời kiểm đúng cohort 336 dòng BLEND/M1. C2-079/081 yêu cầu paired contrasts theo named reference; worker cũ chỉ so với S nên không áp dụng nguyên dạng.

Canonical request ghép SHA e307a4c7c13282a40e82d680d4410adc4107ce4d95163fbff8e33c5c5e50497d có 28 cặp/4 nguồn. Mỗi arm có original request hash, result hash, source hashes và scorer binding. IAD bốn mức và DFT0 so với C_ORACLE_ROUNDTRIP; bốn mức IAD còn so với DFT0. Oracle tự so là control delta0. Không đổi waveform, không chọn w, không gọi full/Pareto.

Kiểm C/X bằng file SHA và decoded PCM SHA, sample rate44100, stereo, native1323000 và support[0,1320960). BLEND dùng locator c3-v33-latents còn E2 dùng c3-v33-waveforms; E2 không lặp các trường geometry tùy chọn trong pin. File SHA và PCM SHA giống hệt; các trường geometry hiện diện phải đúng giá trị canonical. Worker giữ cả hai pin nguyên bản, ghi đủ khác biệt transport, không sửa provenance để ép equality. Sai PCM/geometry phải fail. S baseline giữ native1323000/common support; không dùng S làm reference E2.

Ước lượng pairwise finite trên cùng variant: mean variant trong nguồn, mean đều nguồn. Chỉ số nguồn draw dùng chung cho mọi endpoint/contrast có cùng membership. Bootstrap10000, seed20261120, CI95 percentile; dưới hai nguồn không xuất CI, thiếu giữ nguyên danh sách. n_pairs, n_sources, eligible và missing phải đối chiếu đầy đủ. Numerical controls và mọi thống kê chạy trên Kaggle CPU; Mac chỉ kiểm JSON/hash/coverage và định dạng số có sẵn. Bốn metadata tests bảo vệ request riêng, canonical mismatch, duplicate và transport alias.

Phương pháp và ba nguồn học được ghi trong learn/D4_power.md. Bảng theo group/type/vocal_label không thay thế metric stem vocal. PQ, full endpoints, whole-functional FAD, matched-PQ và joint-GO chưa có trong bảng nhanh.
