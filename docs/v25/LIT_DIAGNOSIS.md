# Tài liệu về cách tìm và đo lỗi

Đã mở ngày 15/11/2026; 21 nguồn bên dưới, trong đó nguồn 13 là documentation triển khai pYIN, 15–16 chỉ đọc trang khuyến nghị ITU. Learn note: `learn/L0.md`. Các cách tái dùng là quyết định thiết kế v25, chưa là kết quả thực nghiệm.

1. **[SonicMaster v5](https://arxiv.org/html/2508.03448v5), A.9–A.10.**
   Kỹ thuật: ablation solver/conditioning và mô tả hạn chế latent.
   Tái dùng: đối chứng Cv/V/S, kiểm stage trước sửa model.
   Giới hạn: nhận định bottleneck chưa định vị từng lỗi; mã wrapper cần kiểm riêng.

2. **[Stable Audio Open](https://arxiv.org/html/2407.14358), §2.1.**
   Kỹ thuật: tách autoencoder waveform khỏi latent generator; latent liên tục 64 chiều.
   Tái dùng: trace encoder/decoder, đo reconstruction riêng.
   Giới hạn: không có semitone quantizer để mặc định giải thích robotic voice.

3. **[High-Fidelity Audio Compression with Improved RVQGAN — DAC](https://arxiv.org/html/2306.06546), §3–4.**
   Kỹ thuật: ablation codebook/dropout và loss ở nhiều thang thời gian.
   Tái dùng: đo transient lẫn harmonic, kiểm từng thành phần.
   Giới hạn: RVQ khác VAE; kết quả DAC không xác nhận cơ chế Oobleck.

4. **[High Fidelity Neural Audio Compression — EnCodec](https://arxiv.org/html/2210.13438), §3.4/A.3.**
   Kỹ thuật: sweep loss scale có/không balancer, ViSQOL/SI-SNR.
   Tái dùng: đối chứng và sensitivity table.
   Giới hạn: A.4 dùng DiffQ; không nhầm với mọi cấu hình RVQ.

5. **[BigVGAN](https://arxiv.org/html/2206.04658v2), §3.2–3.3/4.3.**
   Kỹ thuật: periodicity/V-UV và SMOS bên cạnh MOS.
   Tái dùng: so fidelity với naturalness, harmonic với HF artifacts.
   Giới hạn: nghe tự nhiên không bảo đảm giữ danh tính/chi tiết reference.

6. **[Vocos](https://arxiv.org/html/2306.00814), §1.1/4.1.1.**
   Kỹ thuật: ablation biểu diễn phase; periodicity và perceptual metrics.
   Tái dùng: kiểm phase/lag trước quy lỗi cho magnitude.
   Giới hạn: không đồng nhất phase wrap với lệch clock do stitch.

7. **[Flow Matching for Generative Modeling](https://arxiv.org/html/2210.02747), §6.2.**
   Kỹ thuật: so quỹ đạo và chất lượng theo chi phí giải ODE.
   Tái dùng: steps/solver phải đi kèm số lần gọi mạng và runtime.
   Giới hạn: thí nghiệm ảnh không chứng minh tăng bước giảm robotic vocals.

8. **[Flow Straight and Fast / Rectified Flow](https://arxiv.org/html/2209.03003), §2/5.**
   Kỹ thuật: đo độ thẳng và sai số khi Euler ít bước.
   Tái dùng: A kiểm hội tụ và saturation theo steps.
   Giới hạn: không reflow/distill trong v25; một bước tốt ở model khác không chuyển trực tiếp.

9. **[Adapting Fréchet Audio Distance for Generative Music Evaluation](https://arxiv.org/html/2311.01616v2), §3–4.**
   Kỹ thuật: acoustic perturbation, embedding/reference comparison, sample-size bias.
   Tái dùng: FAD set-level, matched n/source bootstrap, báo rõ embedding.
   Giới hạn: bootstrap CI không tự chữa bias; n≈50 không thích hợp để kết luận nhỏ chắc chắn.

10. **[ViSQOL v3](https://arxiv.org/html/2004.09584), §III-C–D.**
    Kỹ thuật: fine alignment bằng waveform correlation, xử lý silence và patch similarity.
    Tái dùng: raw/aligned đối chiếu; kiểm đoạn có silence.
    Giới hạn: quá ngắn hoặc khác domain có thể sai; ≥3 s là floor v25, không bảo đảm validity.

11. **[ViSQOL implementation guidelines](https://github.com/google/visqol#guidelines).**
    Kỹ thuật: audio mode 48 kHz, downmix mono; hướng dẫn khoảng 8–10 s.
    Tái dùng: ghim resampler/mode/model; giữ metric stereo riêng.
    Giới hạn: không diễn giải ViSQOL như kiểm chứng mọi lỗi stereo hay PQ.

12. **[Meta Audiobox Aesthetics](https://arxiv.org/html/2502.05139), §2.1–2.2/4.**
    Kỹ thuật: tách PQ/PC/CE/CU, loudness normalization, nhiều rater.
    Tái dùng: dùng đúng PQ và lưu phân bố từng mẫu.
    Giới hạn: predictor không nhận C; PQ cao không tự chứng minh phục hồi trung thành.

13. **[librosa pYIN 0.11 documentation](https://librosa.org/doc/0.11.0/generated/librosa.pyin.html).**
    Kỹ thuật: pitch candidates/probabilities rồi Viterbi và voicing flags.
    Tái dùng: chỉ so F0 trên vùng voiced có confidence; khóa hop/fmin/fmax.
    Giới hạn: smoothing/octave errors có thể giả vibrato loss; kiểm injection và C-stem trước.

14. **[CREPE](https://arxiv.org/html/1802.06182), §2–3.**
    Kỹ thuật: pitch tracker monophonic, noise/instrument evaluation.
    Tái dùng: đối chiếu tracker khi E1 nghi do pYIN.
    Giới hạn: full mix polyphonic không là input bảo đảm; separation cũng có sai số.

15. **[ITU-R BS.1116-3](https://www.itu.int/rec/R-REC-BS.1116-3-201502-I/en).**
    Kỹ thuật: khuyến nghị cho suy giảm nhỏ; trang xác nhận phiên bản/phạm vi.
    Tái dùng: chọn protocol theo mức lỗi; không gọi ABX là BS.1116.
    Giới hạn: chưa đọc toàn PDF trong phiên này, không tuyên bố kit tuân thủ chuẩn.

16. **[ITU-R BS.1534-3](https://www.itu.int/rec/R-REC-BS.1534-3-201510-I/en).**
    Kỹ thuật: khuyến nghị đánh giá chất lượng trung gian.
    Tái dùng: MUSHRA-lite có reference/anchor qua implementation bên dưới.
    Giới hạn: trang khuyến nghị không đủ kiểm toàn bộ điều kiện phòng/người nghe; ghi chữ “lite”.

17. **[webMUSHRA experimenter documentation](https://github.com/audiolabs/webMUSHRA/blob/master/doc/experimenter.md).**
    Kỹ thuật: random order, loop, condition names, reference/anchor; lỗi length phải dừng.
    Tái dùng: T4 cùng loop/time position, blind key ngoài kit, CSV offline.
    Giới hạn: v25 không sao chép backend server; dry-run trình duyệt cần thực hiện riêng.

18. **[pyloudnorm meter.py](https://github.com/csteinmetz1/pyloudnorm/blob/master/pyloudnorm/meter.py).**
    Kỹ thuật: K-weighting, gating theo BS.1770, block mặc định 400 ms.
    Tái dùng: cân integrated −23 LUFS, lưu gain; xử lý silence/nonfinite tường minh.
    Giới hạn: integrated trên từng cửa sổ không tự là short-term LUFS chuẩn; T2 cần đúng phép đo 3 s.

19. **[Hybrid Transformers for Music Source Separation](https://arxiv.org/html/2211.08553), §3/5.**
    Kỹ thuật: spectral/temporal branches và SDR theo stem.
    Tái dùng: HTDemucs ghim model/cache, label vocal bằng rule đã khóa.
    Giới hạn: stem ước lượng không là ground truth; phải kiểm leakage ở detector.

20. **[DisCoder](https://arxiv.org/html/2502.12759), §IV-A–D.**
    Kỹ thuật: mel error maps và latent-target ablation, MUSHRA unseen music.
    Tái dùng: so trung gian trước/qua decoder để định vị mất chi tiết.
    Giới hạn: tác giả nghi missing phase; không biến suy luận ấy thành bằng chứng SonicMaster.

21. **[AudioGAR](https://arxiv.org/html/2610.05691), §2.2/Appendix B/G.**
    Kỹ thuật: LDA/Latent-FD và hooks nhiều tầng decoder.
    Tái dùng: kiểm mismatch với source split để tránh classifier nhớ nguồn.
    Giới hạn: paper tự nêu không listening; không mở lại decoder training đã frozen.

## Độ tin cậy và bằng chứng nội bộ

[Cohen kappa documentation](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html) đã mở để chuẩn bị W4; phải đọc API/formula chi tiết trong learn/W4 trước triển khai. Báo confusion table, prevalence và observed agreement cạnh kappa; round-robin ba người không tạo một cặp cố định trên mọi item. Đây là yêu cầu thiết kế, chưa có kappa được tính.

Mel-SSIM lag sensitivity kế thừa `docs/v22/METRIC_VALIDITY_FINDINGS.md` và `PHASE_R_FINAL.md`: không chạy lại; xem câu 10 `L0_QUIZ.md`. Biết metric nhạy lag không đủ kết luận codec loss do timing. B1 là cảnh báo không chọn phương pháp từ một metric.

Truy cập chưa thành công: PDF pYIN ở QMUL trả 502 (không tính là paper đã đọc); OpenReview bị browser challenge (không tính là nội dung đã đọc). Điểm review 3/3/4 và quyết định accept chỉ **kế thừa xác minh Claude trong REQUEST §1d**, không tự nhận đã xác minh mới. Phần chuẩn ITU chỉ đọc landing pages, không giấu giới hạn này.
