# Từ chẩn đoán đến thiết kế: sáu case studies

Đã mở các toàn văn và phần ablation được dẫn ngày 15/11/2026. Đây là bài học về cách nghiên cứu, không là bằng chứng phương pháp sẽ cải thiện SonicMaster. Learn note: `learn/L0.md`. AudioGAR là preprint 10/2026; không gán peer review hay listening khi paper không có.

| Nguồn / phần đã đọc | Lỗi quan sát → định vị | Giả thuyết → thiết kế | Kiểm chứng trong paper; điều nhóm có thể học |
|---|---|---|---|
| [BigVGAN](https://arxiv.org/html/2206.04658v2), §3.2–3.3, §4.3, §4.7 | Periodicity/pitch và aliasing; metric periodicity, V/UV và ablation | Thiếu bias tuần hoàn; Snake + lọc anti-alias | M-STFT/PESQ, MOS **và SMOS**. Học đo fidelity cạnh naturalness; không suy mọi robotic artifact do aliasing. |
| [DAC / Improved RVQGAN](https://arxiv.org/html/2306.06546), §3.2–3.5, §4.5–4.6 | Codebook collapse, dropout làm giảm chất lượng full-rate; ablation utilization/dropout/loss | Factorized, normalized codebook; điều chỉnh dropout và spectral losses | Mel/STFT, ViSQOL, SI-SDR và MUSHRA. Học tách từng nút nghẽn; Oobleck liên tục nên không bê cơ chế codebook sang. |
| [Vocos](https://arxiv.org/html/2306.00814), §1.1, §4.1.1 | Phase có discontinuity biểu diễn; đối chứng absolute-phase head | Giữ phase trên vòng tròn, dự đoán Fourier coefficients rồi iSTFT | Periodicity/V-UV, ViSQOL, PESQ, listening; Snake không giúp Vocos. Học kiểm representation trước thay activation theo mốt. |
| [EnCodec](https://arxiv.org/html/2210.13438), §3.4, §4.5.1, A.3/Table A.4 | Gradient các loss có scale khác; sweep coefficient có/không balancer | Chuẩn hóa đóng góp gradient giúp ổn định | A.4 dùng **DiffQ**, SI-SNR/ViSQOL; toàn hệ có MUSHRA. Không gán listening toàn hệ cho riêng ablation balancer. Học ghi đúng phạm vi đối chứng. |
| [DisCoder](https://arxiv.org/html/2502.12759), §IV-A–D | Mel→DAC latent không khớp hoàn toàn; tác giả nghi mất phase; error spectrogram và target ablation | Khởi tạo từ DAC decoder rồi unfreeze; chọn quantized-continuous target | MR-STFT/MR-MEL, ViSQOL/CDPAM, MUSHRA nhạc unseen. Học so encoder-induced/generated latent; missing-phase là giải thích, không chứng minh duy nhất. |
| [AudioGAR](https://arxiv.org/html/2610.05691), §2.2–2.3, §4.3, Appendix G | Encoder/generated latent phân bố khác; LDA, Latent-FD, hooks trong decoder và reconstruction/generation gap | Perturb rồi denoise encoder latent tạo paired intermediate latents để adapt decoder | FD/FAD và ablation; **không có nghe người**. Học định vị distribution shift; không dùng nó biện minh mở lại FGD/DFT đang frozen. |

## Mẫu lặp lại: mười bước có thể sao chép

1. Đổi một mô tả mơ hồ thành lỗi đo được ở tín hiệu hoặc representation.
2. Giữ đối chứng reconstruction để biết lỗi xuất hiện trước hay sau generator.
3. Xác định cơ chế cạnh tranh; một hình đẹp chưa phân biệt được chúng.
4. Dùng ablation có cùng dữ liệu, ngân sách và runtime khi so thiết kế.
5. Chọn phép đo phù hợp cơ chế: utilization, periodicity, phase, gradient hoặc latent shift.
6. Kiểm sai số của dụng cụ bằng signal/injection có đáp án biết trước.
7. Tách fidelity với naturalness, chất lượng tập với lỗi từng đoạn.
8. Gắn mỗi khẳng định với đúng ablation; không mượn listening toàn hệ cho thành phần riêng.
9. Tìm phần paper thất bại hoặc không có bằng chứng; giữ giới hạn đó trong kết luận.
10. Sinh can thiệp nhỏ nhất từ cơ chế đã định vị, rồi mới đánh giá novelty/prior art.

Áp dụng tại v25: K1 phân biệt content drift với placement; A phân biệt codec với inference knobs; W kiểm attribution bằng Cv/V/S và nhãn tự động chỉ sau TRAIN validation. Không có người nghe. K1 đã synthesis: mean trong margin không chứng minh equivalence; CI và clip-level violations phải được báo. A/W attribution chưa kết luận; STATE.md là trạng thái mới nhất.

## Bài học16/11 từ chọn method
OA/OPD và NoLACE (links trong METHOD_CANDIDATES) khiến nhóm thu hẹp claim: điều mới cần kiểm là bảo toàn hướng edit restoration khi phục hồi codec residual, không phải residual/projection/postfilter nói chung. Cheap pilot phải có X/S frontier và M1. M05 kiểm giả định transfer C/Cv→S bằng split source; reconstruction gain đơn lẻ không đủ. v25i cho phép method pilots và small training trên TRAIN/dev trong budget, thay quy tắc cũ chỉ chẩn đoán.
