# L0 — 12 câu tự kiểm có bằng chứng

Đã trả lời bằng source/tài liệu ngày 15/11/2026. Đây là kiểm hiểu pipeline; không phải kết quả inference mới. `U/` = `outputs/v25/provenance/upstream/`.

1. **Một clip 30 s bị pad/cắt ở đâu?** `U/infer_single.py:118–125` tạo chunk 20–50 s từ 10 s thật + 20 s zero; bản gốc không trim cuối. `official_utils.py:56–91` có loader khác cắt/pad theo duration. v25 export về T nhưng giữ số frame thật để scorer không tính pad.

2. **Vì sao có 1,320,960 thay vì 1,323,000 frame?** Latent cố định 645, downsampling 2,048; decoded length 645×2048 đã được reference đội assert tại `scripts/v16/val64_kernel.py:128`. Thiếu 2,040 mẫu ≈46.26 ms. Ghép hai chunk bằng đuôi decoded cho 2,200,920 frame (`U/infer_single.py:172–183`), không đặt chunk 2 đúng clock input.

3. **`audio_cond` nhận gì khi train và infer?** Train: 215 frame đầu clean latent, mask giữ 25%; infer first chunk None→pooled zeros, chunk sau encode 10 s cuối output. Bằng chứng `U/official_model.py:420–430,524–531`, `U/infer_single.py:169–170`. Không gọi đây là cùng phân bố condition.

4. **E1 robotic chứng minh codec lượng tử hóa pitch không?** Không. Oobleck ở đây có posterior liên tục; source không có semitone quantizer. Nếu E1 có trong Cv thì ủng hộ lỗi ở đường codec; nếu chỉ có ở S thì xem generator/wrapper. Phải loại lỗi F0 tracker/separation bằng synthetic injection, đối chứng stem C và người nghe. Bằng chứng: `PIPELINE_MAP.md`, [SonicMaster A.10](https://arxiv.org/html/2508.03448v5#A10) chỉ nêu bottleneck khả dĩ và nhu cầu kiểm thêm.

5. **Guidance 1 và empty prompt có tương đương không?** Không. Guidance 1 vẫn encode prompt, nhưng không CFG; empty thay nội dung text. `U/official_model.py:390–413`; `inference_ptload_batch.py:277–293` vừa xóa prompt vừa dùng 100 bước. So script đó với reference 10 bước là đổi hai yếu tố.

6. **Có thể mặc định seed 0–4 tạo noise floor dương không?** Không. `U/official_model.py:373–378` reset seed nhưng dòng Gaussian 452 đã comment; inference bắt đầu từ degraded latent. `mode()` và eval có thể không còn nguồn ngẫu nhiên. Phase A đo trực tiếp; nếu floor=0 thì dùng tolerance tuyệt đối/CI, không chia cho zero.

7. **EXACT/APPROX khác gì?** Cùng persistent/split 2 GPU/skip, nhưng APPROX thêm VAE FP16 + transformer autocast; T5 vẫn FP32. Không thể half→float lại cùng VAE rồi gọi đó là EXACT vì trọng số đã làm tròn. Bằng chứng `src/v25/engine/core.py:35–49` và nhánh `copy.deepcopy(self.vae32).half()`. T0 đang chạy, chưa có equivalence claim.

8. **MUSHRA, ABX và BS.1116 khác nhau thế nào?** MUSHRA chấm nhiều điều kiện với reference/anchor; ABX xác định X là A hay B, kiểm khả năng phân biệt chứ không đo thích hơn. BS.1116 là đánh giá suy giảm nhỏ với hidden reference, không đồng nghĩa ABX. v25 dùng ABX cho K1d, MUSHRA-lite cho chất lượng tương đối và ghi rõ không chứng nhận tuân thủ ITU đầy đủ. Nguồn đã mở: [BS.1116-3](https://www.itu.int/rec/R-REC-BS.1116-3-201502-I/en), [BS.1534-3](https://www.itu.int/rec/R-REC-BS.1534-3-201510-I/en), [webMUSHRA implementation/docs](https://github.com/audiolabs/webMUSHRA/blob/master/doc/experimenter.md). PDF BS.1534 timeout; không giả vờ đã đọc toàn văn đó.

9. **Vì sao FAD trên khoảng 50 clip dễ gây hiểu sai?** Ước lượng phân bố phụ thuộc số mẫu, embedding và reference; CI bootstrap không tự loại bias. Phải giữ số nguồn và reference giống nhau, báo set-level với CI/source bootstrap và giới hạn; không dùng FAD một cửa sổ 1 s làm chất lượng tuyệt đối. Nguồn: [Gui et al., ICASSP 2024](https://arxiv.org/abs/2311.01616v2).

10. **Mel-SSIM nhạy lag đến mức nào trong bằng chứng của nhóm?** Sweep cũ trên 40 nguồn: shift 1/5/20 ms cho Δ −0.002040/−0.045104/−0.362352; aligned SSIM gần như không đổi. Nhưng H3 100 nguồn không đạt effect threshold: mean aligned-minus-original −0.000681. Hai kết quả không mâu thuẫn: sensitivity của metric không chứng minh timing là nguyên nhân codec loss. `docs/v22/METRIC_VALIDITY_FINDINGS.md:41–47`, `docs/v22/PHASE_R_FINAL.md:15`.

11. **Vì sao không chỉ dùng PQ hoặc SI-SDR?** PQ không có reference, có thể đánh giá production quality mà bỏ fidelity; SI-SDR đo waveform và nhạy sai lệch thời gian. B1 cũ tăng Mel-SSIM nhưng hạ PQ (REQUEST §1d). Mentor yêu cầu FAD/KL/Mel-SSIM/PQ, thêm ViSQOL để đối chiếu; chỉ báo detector được validation. [ViSQOL README](https://github.com/google/visqol) yêu cầu audio mode 48 kHz, downmix mono và khuyên tổng hợp nhiều mẫu: nó không đo lỗi stereo đầy đủ.

12. **Phép thử nào tách lỗi chunk 2 khỏi lỗi stitch?** Cùng input/seed/precision: S_on, S_off, S_fix và chunk-2-alone; lưu từng chunk trước blend. Nếu S_fix vẫn kém và chunk-2-alone lệch C tail, alignment chưa giải thích đủ. Nếu chỉ S_off có peak E9/lag kép, nghiêng về wrapper. Đây là dự đoán K1, chưa có kết quả; không suy từ điểm toàn clip. Bằng chứng thiết kế: REQUEST §5 K1; đoạn stitch `U/infer_single.py:172–183`.

Không câu nào cho phép tuyên bố Codex đã nghe âm thanh. R1/R2/R3 mới cung cấp kết luận nghe mù.
