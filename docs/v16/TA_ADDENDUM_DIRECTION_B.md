# Phụ lục TA: Direction B

Snapshot UTC: 2026-11-08T19:05:20.581415+00:00. Chưa phải Final Z.

SC203 / PHỤ LỤC CHO TA / 09.11.2026 / D1

## SonicMaster: tái lập và hướng B

**Kết luận:** đã có tái lập bằng checkpoint trên 1.400 mẫu, với KL, mel-SSIM và PQ gần số paper. Chưa tái lập đầy đủ paper và **chưa có bằng chứng B1 tốt hơn SonicMaster**. Hai chốt kỹ thuật chưa đạt nên B1 chưa được chấm.

### 1. Kết quả chính đã xác minh

run1400: Kaggle T4 của teammate, 200 nguồn official-test × 7 biến thể; 5.600/5.600 WAV khớp SHA256. Euler 10 bước, guidance 1, seed 0, float32, VAE mode, clamp rồi PCM16. Số baseline được đọc từ bảng gốc, không thay bằng phép chấm mới.

| Phép đo / All | Paper: SonicMaster | run1400: SonicMaster [CI95%] |
| --- | --- | --- |
| KL ×1000 (thấp tốt) | 0.888 | 0.8868 [0.8247; 0.9504] |
| mel-SSIM (cao tốt) | 0.609 | 0.6114 [0.6028; 0.6202] |
| Audiobox PQ (cao tốt) | 7.705 | 7.6938 [7.6210; 7.7620] |
| FAD-CLAP (thấp tốt) | 0.073 | 0.109114; xem giới hạn phía dưới |

CI scalar: 1.000 bootstrap theo 200 nguồn, giữ các biến thể cùng nguồn, seed 20261108. Số gần paper chưa phải kiểm định tương đương. PQ clean: 7.8910 (paper 7.886). PQ là dự đoán mô hình, chưa phải điểm người nghe.

### 2. R2-alt là đối chiếu pipeline trên Mac

R2-alt dùng MPS suy luận / CPU chấm trên 474 nguồn official-test. Có 98 cặp (source, variant) trùng run1400. Sai khác dưới đây là Mac - GPU, còn trộn yếu tố thiết bị, định dạng, độ dài và bộ chấm; không gọi là hiệu ứng nhân quả riêng của MPS.

| SonicMaster / 98 nguồn | Chênh trung bình [CI95% theo nguồn] |
| --- | --- |
| mel-SSIM | -0.0000203 [-0.0000340; -0.0000074] |
| PQ | -0.0000201 [-0.0002516; +0.0002023] |
| KL ×1000 | -0.0006877 [-0.0013159; -0.0000934] |

### 3. Clipping và FAD: phần còn chưa khớp

**Clipping đã thống nhất:** hai implementation cho cùng số trên cùng WAV khi khớp dtype và support. 11 input trùng nhãn clip có chênh đúng 0. Chênh khoảng 14× giữa toàn hai cohort không chứng minh lỗi công thức; thành phần mẫu khác nhau. Giữ metric upstream (proxy spectral flatness, không phải tỷ lệ sample bị clip); mức tuyệt đối của paper vẫn chưa tái lập.

**FAD theo cỡ tập:** 5 subset theo nguồn ở n thực 98/203/399/700/1001/1400. Ngoại suy tuyến tính theo 1/n cho SonicMaster intercept 0.119921 (R² 0.8643), không thu hẹp gap tới 0.073. Đây là phân tích nhạy cảm, không phải FAD đã sửa bias. Bootstrap FAD bị bias/rank: khoảng percentile [0.12875; 0.15091] không bao point 0.10911; không dùng nó như CI tổng thể đã hiệu chỉnh.

Phạm vi chưa hoàn tất: các baseline khác của paper, full-song, 7.000 mẫu, huấn luyện lại từ đầu và nghe có người. Nguồn chi tiết: OVERLAP_1400_vs_474.md; CLIP_EVALUATOR_UNIFIED.md; FAD_SAMPLE_SIZE.md; baseline-analysis/scalar_bootstrap.csv.

BẰNG CHỨNG CƠ CHẾ / KHÔNG PHẢI KẾT QUẢ B1

## Codec mất gì, restoration lấy lại gì?

Ký hiệu: X = input; V = VAE encode→decode của X; S = SonicMaster; C = clean. Bảng dùng mel-SSIM với C từ các baseline gốc. Các chênh cộng lại được, nhưng không phải phân rã nhân quả độc lập.

| Nhóm / mẫu-nguồn | X / V / S | V - X [CI95%] | S - V [CI95%] |
| --- | --- | --- | --- |
| All / 1400-200 | 0.7793 / 0.5475 / 0.6114 | -0.2318 [-0.2407; -0.2235] | +0.0638 [+0.0598; +0.0681] |
| Single / 800-200 | 0.8427 / 0.5772 / 0.6276 | -0.2655 [-0.2762; -0.2555] | +0.0504 [+0.0463; +0.0553] |
| Double / 400-200 | 0.7308 / 0.5247 / 0.5992 | -0.2062 [-0.2177; -0.1961] | +0.0746 [+0.0679; +0.0812] |
| Triple / 200-200 | 0.6228 / 0.4743 / 0.5704 | -0.1485 [-0.1614; -0.1370] | +0.0961 [+0.0868; +0.1058] |

Đủ 19 loại suy giảm có bảng riêng trong FIDELITY_BUDGET.md; không bỏ loại khó. Trên support chung, mel-SSIM(S,V)=0.704738, mel-SSIM(S,X)=0.558255; chênh +0.146483, CI95% [+0.141654; +0.151297]. Điều này ủng hộ việc điều tra đóng góp codec, chưa chứng minh sai số triệt tiêu bằng phép chia.

### 4. B1 cố định đã đăng ký trước, chưa chấm

**B1-0:** magnitude(Y) = magnitude(X) × magnitude(S) / magnitude(V), giữ phase X. **B1-C:** Y = X × (S/V) trong STFT phức. Hann 2048, hop 512, clamp ratio [1/30; 30], eps = 1e-8 × max magnitude(V), riêng L/R. Không sửa hằng số sau khi thấy kết quả.

| Hạng mục | Trạng thái xác minh |
| --- | --- |
| Prereg trước metric | 11b652c; amendment support 1acbc21; chưa có metric B1. |
| VAE và định dạng | AutoencoderOobleck / SAO; 64 kênh latent, 21.533 Hz. mode lặp lại seed 0/0/1 khớp trên 1 file val/MPS. V/S ngắn 2.040 frames; đã khóa support 1.320.960 frames. |
| Alignment: FAIL | 387/1400 có cờ lag, trần 14. Dịch chung L/R clean-free vẫn 142 cờ; không áp dụng. Trên val: 12/64 cờ; 192/192 control delay đạt. Chưa phân biệt hết delay với biến đổi phase. |
| Evaluator parity: FAIL | 50 mẫu: SSIM/attributes khớp; KL CPU Kaggle lỗi 139/150, max |Δ KL×1000| 0.00018346. Thử Haswell/scalar vẫn lỗi 137/150. Giữ dung sai relative 1e-6. |
| B1-0, B1-C và đối chứng | CHƯA CHẤM. Chưa có CI, Holm, Pareto hay kết luận thắng/thua cho B1. |

Các đối chứng đã khóa: X, V, S, blend 0.5, blend α=0.1, VRG residual λ=0.25/1; oracle-best-of chỉ là upper bound. Đây là thí nghiệm đang bị chặn kỹ thuật, chưa phải kết quả âm về hiệu quả B1.

### 5. Vì sao cần vượt đối chứng residual?

Pilot của teammate trên val40 nguồn: residual λ=1 tăng SSIM +0.072626 nhưng guard lỗi mục tiêu 0.097522 vượt trần 0.02; PQ nhánh này chưa đo. Blend α=0.1 trên confirmation20 nguồn: ΔSSIM +0.012463, CI [+0.009064; +0.016280]; ΔPQ -0.013567, CI [-0.030014; +0.000863]. Đây là pilot riêng, không phải B1 hay bằng chứng chất lượng nghe tăng.

15 NGUỒN MỚI ĐỌC TOÀN VĂN / 11 NGUỒN KHỞI ĐĂNG 2024-2026

## Hướng nghiên cứu và giới hạn novelty

LIT_REVIEW_v16.md và NOVELTY_AND_DIRECTION_DECISION.md đã commit tại f71e0f59: mở gate đọc G-R. Không mở thay gate alignment hoặc parity. Bảng dưới là **dự kiến**; chưa phải mức tăng đo được hoặc lời hứa bài A/A*.

| Hướng | Fidelity / rủi ro PQ | Novelty / rủi ro chính | T4-h mới / câu chuyện bài |
| --- | --- | --- | --- |
| B1: quotient cố định | Có thể giúp EQ/gain; PQ rủi ro vừa-cao | Mask đã có tiền lệ; riêng cặp S/V cần kiểm. Lag, phase, ratio không ổn định. | 0 suy luận với cache; chứng minh giữ edit và chi tiết. 14/21. |
| B1-learned | Chưa đo; PQ/domain mismatch cao | Mask nhỏ không tự là mới; cần ràng buộc codec và kiểm real-S. | Pilot ≤2 đã cho phép, chưa chạy; cần hơn residual/B1. 13/21. |
| B2: decoder có input skip | Trần tiềm năng cao; dễ copy lỗi X | Tiền lệ trực tiếp Asymmetric VQGAN; cần giải pháp edit-aware/stereo. | 0 cho thiết kế; train chưa ước lượng chắc. 12/21. |
| C: parametric hybrid | Oracle cao nếu khả nghịch; ước lượng sai gây lỗi | DDSP/inverse effects đã có; thứ tự hiệu ứng, clipping không khả nghịch. | 0 CPU oracle val; oracle không là method. 13/21. |
| D: guidance khi sampling | Có thể giảm drift; decoder vẫn giới hạn | Guidance có tiền lệ; cần sửa flow và chọn trên val. | Chưa ước lượng; không chạy quy mô. 9/21. |
| E: phân tích tái lập | Không tạo gain; không thêm rủi ro audio | Có giá trị đo lường; chưa đáp ứng mục tiêu cải tiến method. | 0 GPU; 17/21 là tính khả thi, không phải A* readiness. |
| F: tái cấu trúc latent | Chưa đo; rủi ro tương thích cao | Re-Bottleneck đã có; có thể phải train lại downstream. | Chi phí T4 chưa xác minh; ưu tiên thấp. 8/21. |

### Khuyến nghị hiện tại: giữ B1 là giả thuyết cần kiểm

B1 được 14/21, **chưa đạt ngưỡng 15/21**. Không nâng điểm để hợp thức hóa hướng. Tiếp tục giải quyết hai chốt và phép kiểm B1 đã được cho phép; C chỉ oracle trên val, B2 chỉ thiết kế khi B1 đang chờ. Chưa khuyến nghị train B1-learned trước khi giải quyết tính khả thi và domain mismatch.

**Claim có thể hướng tới, chưa được chứng minh:** cặp restored/roundtrip của một codec âm nhạc cố định ước lượng được thay đổi cần áp vào input, giữ chi tiết mà không hoàn tác sửa lỗi, vượt residual và blend theo các guard đã khóa. Không nhận generative masks, giữ phase input, decoder skip hoặc FAD∞ là ý tưởng mới.

### Các tiền lệ gần nhất phải trích dẫn

Bando et al., ICASSP 2018 (arXiv:1710.11439): VAE→Wiener mask. Liu et al., AudioSR 2023 (2309.07314), §3.2: thay lại dải input đã xác minh. Zhu et al., 2023 (2306.04632): Asymmetric VQGAN. Evans et al., Stable Audio Open 2024 (2407.14358): codec controls/decoder training. Wang et al., Back to Ear 2025 (2509.14912): fidelity/phase của VAE audio. Bralios et al., 2025 (2507.07867): Re-Bottleneck. Peladeau-Peeters, ICASSP 2024 (2310.11781) và Moliner et al., 2025 (2504.04751): inverse effects. Trích dẫn đầy đủ, URL, mục đã đọc và novelty audit nằm trong LIT_REVIEW_v16.md.

TIẾP TỤC ĐẾN 20:00 VN 09.11 / KHÔNG PHẢI FINAL Z

## Protocol, kế hoạch và câu hỏi cho TA

### 6. Chọn trên validation, test đúng một lần

Toàn bộ cohort474 và run1400 đều official-test; 247/82/83/62 của v11 chỉ là chia nội bộ test. **P1-full329 chỉ mô tả/thăm dò.** Không chọn threshold, route hoặc checkpoint trên bất kỳ nguồn test nào. Val64 mới đã xác minh 256 WAV, không trùng nguồn run1400; chưa chọn B1.

Sau Step0/parity đạt: B1-0/C cố định được kiểm theo prereg. WS5 chỉ chọn trên official-val, tối đa 150 trials/5 seeds, CV 5-fold theo nguồn; fANOVA + PED-ANOVA trên tham số đã thử. Commit FROZEN_SELECTION_v16.json trước khi chấm cấu hình chọn duy nhất trên test một lần. Hiện chưa có selection, importance hay freeze.

### Tiêu chí thắng đã khóa: phải đạt đồng thời

1) CI95% Δmel-SSIM(B-S) có cận dưới >0. 2) ΔPQ ≥-0.10, kèm CI. 3) KL(B) ≤1.05×KL(S). 4) Vượt cả X và blend0.5 ở mel-SSIM/MR-STFT/LSD có CI. 5) Báo All và mọi loại suy giảm đã đăng ký. 6) Guard hoàn tác edit: trung bình ≤0.02, mỗi thuộc tính đủ ≥10 mẫu/≥5 nguồn ≤0.05; nhóm nhỏ vẫn báo. Clipping chỉ đưa vào khi evaluator đã thống nhất. 7) Vượt residual λ=1 về SSIM hoặc guard, không thua chỉ tiêu còn lại. Bootstrap theo nguồn, Holm cho các so sánh đã đăng ký. Không nhận “beat SonicMaster” chỉ từ SSIM tăng.

### 7. Lộ trình có điều kiện và ngân sách

| Mốc dự kiến | Công việc / điều kiện | Ngân sách |
| --- | --- | --- |
| 09/11, trước 07:30 VN | D1 này: MD + PDF 4 trang, kiểm từng trang và push. | 0 T4-h |
| 09/11, tới 20:00 VN | Ưu tiên gỡ parity/alignment, sau đó B1 core và WS5. Nếu còn chặn: hoàn thiện oracle val, B2 design, paper sections/handoff. | Cache hiện hữu; metric CPU |
| Sau core / dự kiến 10-16/11 | B1-learned chỉ sau quyết định hợp lệ: official train, pilot real-S val, đo runtime trước; B2 train còn cần pilot learned vượt B1. | F4 ≤2 T4-h lquangnhtt; gate58 |
| Sau bằng chứng hiệu quả | Nghe có người, ablation, quy mô test đủ, protocol đóng băng; chốt lịch paper với TA. | Chưa cam kết ngân sách scale |

Ledger bảo thủ: 24.034733 trước v16 + 10.460788 reservation run1400 + 1.000000 WS4 = 35.495520 T4-h, dưới gate58/cap60. WS4 đã hoàn tất; upper runtime estimate 0.742789 T4-h, vẫn giữ reservation1h vì chưa có billed exact. Không đếm Mac/CPU thành T4-h.

**Venue mục tiêu:** ICML 2027, mục tiêu A* có điều kiện về đóng góp, chưa đủ bằng chứng để nộp. Đã kiểm trang chính thức 08/11/2026 UTC: lịch họp 31/07-06/08/2027; deadline submission **UNVERIFIED / chưa công bố**. ICLR2027 đã đóng: abstract18/09 và paper25/09/2026 AoE; không đưa làm hạn nộp tương lai.

### Năm câu hỏi để TA quyết định

1. run1400 có đủ yêu cầu tái lập của tuần này, với các giới hạn nêu trên?
2. Bộ tiêu chí thắng đã khóa có đủ cho hướng A/A*, và đóng góp mới cần mạnh thêm ở đâu?
3. Protocol official-val-only / freeze / one-shot test có chấp nhận được?
4. Cần bao nhiêu người nghe và thủ tục đạo đức nào? Người dùng tự tuyển; chưa có dữ liệu nghe B1.
5. Chốt ngân sách, quy mô và lịch sau pilot như thế nào?

Nguồn chính thức: https://icml.cc/ ; https://icml.cc/Conferences/2027/Dates ; https://iclr.cc/Conferences/2027/CallForPapers . Nguồn nội bộ: docs/v16/ và outputs/v16_20261108T162135Z/. Mọi “gain”, hiệu quả B2/learned và lịch sau core là dự kiến, không phải kết quả xác minh. Các phụ lục v14/v15 được giữ nguyên.
