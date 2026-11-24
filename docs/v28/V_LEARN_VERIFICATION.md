# Đọc quyết định cho V — phiên mới

Đã mở các phần nguồn dưới đây trong phiên mới ngày 17/11/2026. Đây là bằng chứng bổ sung để tích hợp vào LEARNING_v28; không coi nội dung tự kiểm của Antigravity là xác nhận. Không có phép nghe hoặc phép đo audio cục bộ.

## V-L1 — Separator, artifacts và quyền dùng weights

1. [HTDemucs, arXiv2211.08553v1](https://arxiv.org/abs/2211.08553): abstract mô tả kiến trúc kết hợp waveform/spectrogram và Transformer liên miền. Kết quả benchmark phụ thuộc dữ liệu thêm và fine-tuning; không chuyển thứ hạng đó thành bảo đảm trên EQ/Reverb của SC203.
2. [BS-RoFormer, arXiv2309.02612v2](https://arxiv.org/abs/2309.02612v2): abstract mô tả masking theo subband, Transformer và RoPE. Đây là một đối thủ có bằng chứng benchmark mạnh; chưa có căn cứ từ các nguồn đã đọc để tuyên bố một checkpoint là tốt nhất cho mọi vocal bị degradation hiện nay. [LICENSE implementation lucidrains](https://raw.githubusercontent.com/lucidrains/BS-RoFormer/main/LICENSE) là MIT cho code, không tự cấp phép mọi weights cộng đồng.
3. [Demucs README](https://raw.githubusercontent.com/facebookresearch/demucs/main/README.md), Separating tracks, Memory requirements, License: export có thể đổi level; phải lấy raw stems trước export. Code MIT. [Maintainer trả lời issue327, comment1134828611](https://github.com/facebookresearch/demucs/issues/327#issuecomment-1134828611) nói weights dành cho mục đích khoa học, không thuộc MIT. V0 là nghiên cứu private nên phù hợp phạm vi được nêu; không gắn nhãn weights MIT hoặc phân phối lại weights.
4. [SJTU MSR, arXiv2602.09042v1](https://arxiv.org/html/2602.09042v1), §2.2–2.3: nhóm dùng denoise trước separation vì noise ảnh hưởng bước sau, và dereverb vocal sau cùng. Điều này hỗ trợ kiểm degradation riêng; chưa chứng minh response cụ thể với EQ/compression của separator đã chọn.
5. Đã kiểm `outputs/v25/jobs/t6-vocals-train198-r1/collected/v25-vocals/environment.json`: htdemucs/Demucs4.0.1 đã chạy Tesla T4, checkpoint `955717e8-8726e21a.th`, SHA256 `8726e21a993978c7ba086d3872e7608d7d5bfca646ca4aca459ffda844faa8b4`. Đây là căn cứ feasibility của lựa chọn, không phải so sánh chất lượng giữa separators.
6. Thay đổi thiết kế: giữ một separator frozen; ghi leakage, native-resum error và level thay vì giả định stem sạch. Câu hỏi mở: separator/extractor khác có đảo kết luận trên cùng nguồn không? Chỉ mở nhánh đó bằng prereg mới nếu V0 có headroom.

## V-L2 — Separate, process và re-sum đã có prior art

1. [SJTU MSR](https://arxiv.org/html/2602.09042v1), Figure1 và §2.3: chuỗi denoise → separate → vocal dereverb đã được công bố; không claim ý tưởng tách rồi xử lý là mới. Bypass dereverb khi level sụt mạnh minh họa rủi ro xóa backing vocals. SC203 không sao chép threshold đó sau khi xem kết quả.
2. [RESTORE, arXiv2609.28683v1](https://arxiv.org/html/2609.28683v1), abstract và §2: backbone HTDemucs được huấn luyện thêm để tách content/degradation/residual và điều khiển remix; có mục tiêu mixture consistency. Đây là hệ học lại, không phải phép lắp hai model frozen tương đương V0.
3. [SSE, arXiv2609.29169v1](https://arxiv.org/html/2609.29169v1), §2–2.1: model generative remix dùng SkipDACVAE với skip connections được học. Tên “Separate” không chứng minh một pipeline waveform tách/xử lý/cộng lại thông thường.
4. [CPJKU README](https://raw.githubusercontent.com/CPJKU/music-source-restoration/main/README.md), Project layout/Restoration: repo chứa BS-RoFormer separation và các restorer GAN/diffusion, có loader SonicMasterDataset. Đây là prior art gần về thành phần; README chưa đủ chứng minh mọi thành phần chạy thành một chain hoặc một claim hiệu quả cụ thể.
5. Suy luận thiết kế, chưa là kết quả: lỗi leakage, lệch phase/lag và gain từng stem có thể cộng hoặc triệt khi re-sum. Vì F phi tuyến, F(v)+F(a) không mặc nhiên bằng F(v+a). V0 giữ cả native-sum và residual decomposition, cùng clock và không gain fitting; codec-after-resum kiểm ảnh hưởng của input thay đổi.
6. Câu hỏi mở: lợi ích V có vượt lỗi separator và tác động phi tuyến codec trên mix không? Chỉ paired diagnostic mới trả lời trong scope đã khóa; không suy novelty/hiệu quả từ sơ đồ pipeline.

## V-L3 — Codec trên vocal đơn và mix: điều đã biết và chưa biết

1. [DAC, arXiv2306.06546v2](https://arxiv.org/html/2306.06546v2), abstract/Introduction: thảo luận tonal, pitch/periodicity và high-frequency artifacts, codebook collapse, quantizer dropout, loss và inductive bias. Không thấy phép đối chứng solo-vocal so với chính mixture tương ứng trong phần đã đọc; không kết luận sparsity là nguyên nhân duy nhất.
2. [Stable Audio Open, arXiv2407.14358v1](https://arxiv.org/html/2407.14358v1), §2.1, §3.1, §4.1 và Tables3–4: autoencoder có bottleneck VAE liên tục, mục tiêu STFT/adversarial/KL; bảng tái tạo chia sound và instrumental music, không phải solo vocal đối với mix. RVQ/codebook explanation của DAC không tự áp dụng cho Oobleck.
3. [DACVAE README](https://github.com/facebookresearch/dacvae), Usage/Watermarking: thay latent rời rạc bằng latent liên tục, decoder còn có watermarking. Nguồn này không xác nhận claim của AGR16 rằng dense mix che artifacts do masking.
4. [X-Codec README](https://raw.githubusercontent.com/zhenye234/xcodec/main/README.md), Paper/Highlight: nhấn mạnh thiếu ngữ nghĩa trong codec và kết hợp semantic/acoustic representations. Không hỗ trợ claim cụ thể “metallic/robotic do phase misalignment” mà A gán cho nó.
5. Suy luận thiết kế: có nhiều cơ chế khả dĩ (reconstruction, loss, phase, bandwidth, distribution shift), chưa có causal attribution cho lời mô tả robotic. V0 đo headroom của encode từng stem và tổng sau codec, có separation-only/codec-only; không gọi proxy-vocal gain là giảm robotic đã validated.
6. Câu hỏi mở: lỗi codec của cùng vocal tăng khi trộn accompaniment, hay lỗi tách/extractor chi phối? Cần controlled diagnostic; nguồn đã đọc chưa giải quyết câu hỏi này cho checkpoint Oobleck của SC203.

## Kiểm các bản sửa của A

- D1: hai claim licence code PASS. Claim phải kiểm weights được củng cố bằng maintainer Demucs; nhận phần đã kiểm, không nhận ranking/compute chưa có.
- D2: không gộp hai repo. [CPJKU/music-source-restoration](https://github.com/CPJKU/music-source-restoration) README nêu Karystinaios và Morocutti, module GAN/diffusion. [theMoro/music_source_restoration](https://github.com/theMoro/music_source_restoration) README mô tả ba model mixture Apollo → BS-RoFormer → Apollo từng stem. Không gán hai repo này cho Zang chỉ vì cùng tên Music Source Restoration. Gán tác giả C. Zhang cho MSNet qua NMLAB8/Mamba-S-Net không được README hỗ trợ: FAIL_UNSUPPORTED. Đã hết một vòng sửa D2; bỏ phần còn sai.
- AGR16: ba claim nhân quả/vocal-vs-mix đều FAIL_UNSUPPORTED bởi các phần nguồn được trích. Không biến thiếu bằng chứng thành chứng minh các giả thuyết sai. Chỉ cho phép một vòng sửa nếu có nguồn đối chứng trực tiếp.
- D3: đã mở SCImago TISMIR; phải ghi năm và category, không dùng Q1 chung cho mọi category. CORE portal chưa truy cập được tại lần mở; claim ranking conference chưa được xác nhận trong phiên này. Qualis không thay thế CORE của mục tiêu người dùng.
