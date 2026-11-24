# Học v27

Chỉ đánh dấu đã học khi thực sự mở phần nguồn đã nêu. Không coi tóm tắt của Antigravity là bằng chứng.
C1–C9 đã có ghi chú với phạm vi nguồn thực sự đọc; các câu hỏi mở vẫn chưa được giải quyết. Riêng báo cáo seam tiếng Trung chưa có nguồn đủ kiểm chứng. Không chặn scorer đã PREPARED.

## C1 — Paired experiments nhanh và đủ tin cậy (17/11)
1. Đã đọc [Engstrom et al., ICLR 2020](https://arxiv.org/abs/2005.12729), abstract: chi tiết implementation có thể thay đổi cả hiệu quả và cơ chế; không quy gain cho tên thuật toán.
2. Đã đọc [repo chính thức](https://github.com/implementation-matters/code-for-paper), README phần ablation và PARAMS: toggle rõ từng thành phần, cấu hình tái tạo và bảng kết quả là sản phẩm chính.
3. Đã đọc [SciPy bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html), paired/method/rng: dùng cùng chỉ số resample cho các arm; ghim method và seed, không đổi CI theo kết quả.
4. Áp dụng SC203: tối thiểu kiểm cohort/arm identity, hash kết quả, completeness, evaluator binding và đúng gate prereg; baseline equality trước hook inference là kiểm tra có ích.
5. Fixture cần khi có nguy cơ sai clock/shape/identity/quyết định; code đã có fixture PASS và byte không đổi chỉ cần đối chiếu hash, không viết lại fixture tương đương.
6. Thu terminal → aggregate trên Kaggle → verdict ngay; heatmap và mở rộng literature không chặn scorer hoặc pilot gate đã sẵn sàng.
7. Đây là quy tắc vận hành suy ra cho SC203, không phải tuyên bố mọi lab dùng một checklist này. Câu hỏi mở: scorer position chiếm bao nhiêu phần thời gian so với chỉ số quyết định?

## C2 — Thống kê cho quyết định (17/11)
1. Đã đọc [SciPy bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html), paired và percentile: resample nguồn cùng chỉ số giữa arms; nhiều cửa sổ trong một nguồn không thành nhiều mẫu độc lập.
2. Đã đọc [Lakens 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5502906/), abstract và phần dẫn nhập/TOST: p không nhỏ không chứng minh tương đương; TOST cần cả hai giới hạn được định trước.
3. Đã đọc [statsmodels ttost_paired](https://www.statsmodels.org/stable/generated/statsmodels.stats.weightstats.ttost_paired.html), giả thuyết/đầu ra: kiểm mean paired difference nằm giữa low và upp; non-inferiority chỉ là một hướng, không gọi là equivalence.
4. Đã đọc [multipletests](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html), methods/notes: Holm kiểm family-wise error; BH/BY kiểm FDR với giả định phụ thuộc khác nhau, không đổi family sau khi thấy p.
5. Đã đọc [TTestPower.solve_power](https://www.statsmodels.org/stable/generated/statsmodels.stats.power.TTestPower.solve_power.html), paired/effect_size/nobs: n là số cặp nguồn, hiệu ứng chuẩn hóa là mean delta chia SD delta, không dùng SD từng arm.
6. Áp dụng: giữ nguyên percentile CI95/10.000 draws/seed20261117 đã khóa; lựa chọn first8, xác nhận second8; scale dùng56 ngoài selection theo prereg. Pilot chưa là WIN.
7. K4 pointwise windows chỉ khám phá. Tuyên bố tổng hợp qua nhiều K cần family và Holm được ghi trước phân tích xác nhận; chưa gán các CI chưa hiệu chỉnh là family-wise.
8. Báo raw delta và CI theo đơn vị PQ/ViSQOL trước standardized effect; power từ pilot chỉ là dự báo với effect/variance không chắc chắn, không là phép hợp thức hóa post-hoc.
9. Câu hỏi mở: n64 có đủ cho CI non-inferiority FAD không? Chỉ tính trên Kaggle từ pilot và nhiều effect giả định; không tự nới margin hoặc chọn tăng n sau mỗi lần nhìn p.

Bổ sung C2 đã kiểm: [implementation ttost_paired](https://www.statsmodels.org/stable/_modules/statsmodels/stats/weightstats.html#ttost_paired) trừ x1−x2, thực hiện hai t-test một phía và lấy max p. Đã mở thân hàm, không chỉ docstring có chữ “independent” chép nhầm ở mô tả tham số.

## C3 — Flow matching, lưới bước và CFG (17/11)
1. Đã đọc [Flow Matching](https://arxiv.org/html/2210.02747v2), §3, Eq.5 và §6.2: loss hồi quy vector field là bài toán huấn luyện; sampling là giải ODE. Phân bố thời gian trong loss không tự quyết định lưới tích phân tốt nhất.
2. §6.2 so sai số của solver ít NFE với nghiệm nhiều NFE và so chất lượng/cost; đường OT dễ tích phân hơn trong thí nghiệm ảnh của paper. Không chuyển bảo đảm đó thành kết quả restoration audio hoặc giả định nhiều bước luôn tăng PQ.
3. Đã đọc [AYS quickstart](https://research.nvidia.com/labs/toronto-ai/AlignYourSteps/howto.html), custom timesteps, sigma schedules và bảng model: thay mesh là cải tiến không retrain có thể thử, nhưng phải ghép đúng solver/model/thang thời gian. Lưới quantile K5 không phải lưới AYS đã tối ưu.
4. Đã đọc [SonicMaster model ghim](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d/model.py#L444-L497), dòng 444–497 và 563–586; sampler [utils](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d/utils.py#L15-L47) dòng 15–47. u trộn X→C, model nhận1−u; inference t giảm nhưng dt dương vì target là C−X.
5. CFG trong implementation phối hợp vận tốc `v_uncond + s*(v_cond-v_uncond)`. Thay guidance đổi vector field; đây không phải phép hiệu chỉnh solver và không có bảo đảm tăng fidelity hoặc PQ.
6. Áp dụng: K5 giữ 10 NFE, cùng endpoints/conditioning, dt theo interval; uniform adapter đã identity PASS trên hai GPU. Không thêm lần gọi ở t=0, không chọn lại mesh từ pilot confirmation 8.
7. Câu hỏi mở: mesh theo density có giảm sai số tích phân hay chỉ thay đổi trade-off metric của field đã học? Pilot paired quality/runtime mới trả lời phần thực nghiệm; chưa có kết quả scorer.

## C4 — Chunking, overlap và continuation (17/11)
1. Đã đọc [SciPy check_COLA](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.check_COLA.html), Notes/Examples: COLA cho tổng trọng số hằng; các hàm inverse STFT hiện tại chỉ cần NOLA khi có normalization. Không đồng nhất mọi crossfade waveform với điều kiện STFT.
2. Áp dụng suy ra: với cùng tín hiệu trong hai chunks, blend tuyến tính có tổng weights1 giữ gain; equal-power giữ tổng bình phương, có thể tăng gain khi hai tín hiệu tương quan. K7 giữ arm/peak trace đã khóa, không gọi equal-power tốt hơn trước đo.
3. Đã đọc [Stable Audio 3 workflow](https://github.com/Stability-AI/stable-audio-3/blob/main/docs/workflows/inference.md), Inpainting/Continuation và Chunked Decoding: context conditioning và final autoencoder chunking là hai công đoạn khác; doc cảnh báo overlap decode quá nhỏ có stitching artifacts, tắt chunked decode cần đủ VRAM.
4. Latent fusion mỗi bước và waveform crossfade sau decode không tương đương vì decoder phi tuyến; K7b cần cùng frame-aligned starts và waveform control. Reference/carry phải tách khỏi vị trí start và luật blend.
5. Đã đọc [SonicMaster PR5](https://github.com/AMAAI-Lab/SonicMaster/pull/5), metadata/diff/helper ở head `cdf43061f2474e54ec91bd0b4903eb3e5d15a229`: tác giả đã đề xuất VAE-native main 645/carry 215 và stride 880640 từ 24/08/2026. PR đang open, chưa merged tại lần đọc; không nhận kết quả validation của tác giả là measurement SC203.
6. Helper PR5 vẫn lặp `while start < total`, không có break khi end đã phủ total; sửa clock và dừng chunk dư là hai cơ chế cần phân biệt. Chỉ đọc code, không chạy lại inference hoặc đổi arm prereg.
7. Đã đọc [Stable Audio issue196](https://github.com/Stability-AI/stable-audio-tools/issues/196#issuecomment-2889245204): người dùng kể normalization khoảng −3 dB có vẻ giúp dữ liệu loud; đây là anecdote về training, không là paired proof sửa seam hoặc clipping khi inference.
8. Đã tìm Zhihu/Bilibili/CSDN bằng truy vấn Stable Audio/TangoFlux + 拼接/长音频/分块解码; chưa xác minh báo cáo seam tiếng Trung đủ nguồn gốc. Hai URL trong COMMUNITY_FINDINGS không truy cập được; không dùng làm chứng cứ. AGR14 cho đúng một vòng sửa.
9. Câu hỏi mở: sau khi loại clock drift, overlap/carry nào còn cải thiện raw metric ở các seam proxy đã khóa? K7 vẫn chờ K1+ long diagnostics; không suy natural-song quality.

## C5 — Biên VAE, receptive field và độ dài (17/11)
1. Đã đọc [PyTorch Conv1d](https://docs.pytorch.org/docs/2.15/generated/torch.nn.Conv1d.html), padding_mode và Shape: `floor((L+2p-d(k-1)-1)/s+1)`, không có luật floor(L/hop) phổ quát cho mọi codec.
2. Đã đọc [Diffusers Oobleck implementation](https://github.com/huggingface/diffusers/blob/main/src/diffusers/models/autoencoders/autoencoder_oobleck.py), OobleckEncoderBlock/DecoderBlock/residual units; bản đọc lưu `outputs/v27/provenance/reading/oobleck_diffusers.py`. Với strides chẵn, k=2s,p=s/2,d=1 ở downsample, mỗi block cho floor(L/s); chuỗi ratios ghim [2,4,4,8,8] giải thích hop 2048.
3. Decoder dùng ConvTranspose1d với k/stride/padding tương ứng; residual conv padding mặc định zero. Thêm reflect 8 vào waveform không biến toàn bộ convolution thành reflect padding.
4. Đã đọc [Araujo et al., Distill 2019](https://distill.pub/2019/computing-receptive-fields/), Single-path networks và receptive-field region: stride/kernel quyết định vùng ảnh hưởng; ở biên vùng đó có thể gồm padding. Receptive-field size khác vị trí/offset và khác lỗi chất lượng thực đo.
5. Áp dụng: phân biệt shortfall 2040 samples với intrinsic phase delay; K3 giữ common/full support và ID từng arm. GPU đã xác nhận pad 8→646 frames→1323008 samples; chất lượng vẫn chờ scorer và confirmation 8.
6. Không gọi padding là khôi phục tín hiệu đúng hoặc giả định checkpoint đã được train với 646 frames. Raw last0,5s PQ và context≥3s ViSQOL phải giữ nhãn khác nhau.
7. Câu hỏi mở: lỗi biên đến từ support thiếu, padding bên trong decoder hay nội dung field? K3 chỉ cô lập can thiệp đã khóa; không suy hết nguyên nhân từ một curve K4.

## C6 — Clipping, loudness và true peak (17/11)
1. Đã đọc [ITU-R BS.1770-5](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I/en), Annex 1 bốn stages và Annex 2 Summary: loudness qua K-weighting/mean-square/channel weights/gating khác peak; true peak có thể vượt sample peak, guideline dùng oversampling/filtering. Đây là tiêu chuẩn đo, không phải thuật toán mastering bảo đảm chất lượng.
2. Đã đọc [iZotope true peak limiter](https://www.izotope.com/community/blog/true-peak-limiter), What are true peaks/What is a true peak limiter: estimator có thể oversample sidechain; limiting có thể tạo overs mới nên output cũng cần kiểm. Không coi clamp mẫu ±1 là chứng nhận true-peak ceiling.
3. Đã đọc [FFmpeg alimiter implementation](https://github.com/FFmpeg/FFmpeg/blob/master/libavfilter/af_alimiter.c), options và config_input; bản đọc lưu trong provenance/reading. Attack quyết định buffer lookahead; auto level mặc định bật, latency compensation mặc định tắt. Không thay các option này trong K2 sau dữ liệu.
4. Hard clamp cắt trực tiếp biên độ; soft knee/saturation làm chuyển tiếp mềm hơn; lookahead limiter là luật gain có bộ nhớ attack/release, không đồng nhất với hàm soft clip tức thời. Peak-scale thay gain cả clip khi có over-range nên có trade-off riêng.
5. Áp dụng: giữ raw decoded, over-range, export và carry trace; đối chiếu delay/trim để không quy gain metric cho dịch thời gian. Existing fixtures đủ cho đường chạy đã khóa, không thêm fixture tương đương.
6. PQ/ViSQOL có thể phản ứng với thay đổi spectrum, envelope và gain theo cách khác nhau; chưa có bằng chứng monotonic theo tỷ lệ mẫu clipped. Claim cải thiện phải từ paired K2 selection 8/confirmation 8, không từ meter hoặc anecdote−3dB trong issue196.
7. Câu hỏi mở: lợi ích nếu có nằm ở over-range lớn hay từ thay đổi gain/carry ngoài vùng đó? Dùng phân tích mô tả đã prereg, không chọn lại subgroup sau dữ liệu để gọi WIN.

## C7 — Metric trên cửa sổ ngắn (17/11)
1. Đã đọc [ViSQOL README](https://github.com/google/visqol/blob/master/README.md), Usage/Troubleshooting: audio mode 48 kHz, hướng dẫn clip khoảng 8–10 s và khuyến nghị 3–10 s có hoạt động khi quá nhiều silence. Đây không phải validation native 0,5 s; SC203 giữ NA dưới 3 s theo prereg.
2. Đã đọc [Audiobox aesthetics inference](https://github.com/facebookresearch/audiobox-aesthetics/blob/main/src/audiobox_aesthetics/infer.py), make_inference_batch/audio_resample_mono/forward: mono 16 kHz, cửa sổ 10 s, zero pad phần thiếu, mask theo mẫu thật và weight theo độ dài. API chạy được 1 s không chứng minh PQ 1 s có validity ngang 10 s.
3. Đã đọc [Gui et al. FAD](https://arxiv.org/abs/2311.01616v2), abstract: sample-size bias, embedding và reference set ảnh hưởng FAD; tác giả đề xuất extrapolation và toolkit. Không tự áp correction mới vào pinned gate hoặc gọi FAD cohort là score độc lập mỗi nguồn.
4. Đã đọc [skimage structural_similarity](https://scikit-image.org/docs/stable/api/skimage.metrics.html#skimage.metrics.structural_similarity), win_size/data_range: window size và dải giá trị là một phần recipe. Pinned Mel-SSIM cần 7 time bins; block 2048 không đủ nên NA, không tự giảm window để lấp bảng.
5. Đã đọc lại `src/v25/toolkit/evaluate.py:38–52`: CLAP ghim resample 48 kHz, ba crops 480000 samples với zero padding rồi mean embeddings. Cửa sổ ngắn thay tỷ lệ padding/context; phải báo recipe và scope, không coi điểm context là điểm native.
6. Áp dụng: ghi support/missingness và n nguồn cho mỗi region, raw/aligned song song; bootstrap nguồn sau khi gộp các cửa sổ trong nguồn. Context windows chồng lấn và hàng pointwise không là independent replicates.
7. FAD pilot/K4 chỉ point mô tả; scale WIN vẫn cần CI whole theo prereg. So sample size khác nhau không được quy chênh lệch FAD hoàn toàn cho fix; không sửa pinned estimator từ literature sau khi thấy số.
8. Câu hỏi mở: thứ hạng PQ native edge và PQ context có ổn định không? Đây là sensitivity mô tả, không thay primary hoặc gộp NA thành 0; không có human listening để xác nhận.

## C8 — Bằng chứng cho bài audit/reproducibility (17/11)
1. Đã đọc [Clean-FID project](https://www.cs.cmu.edu/~clean-fid/), abstract/aliased resizing/JPEG/leaderboard/citation: paper CVPR 2022 gắn cơ chế preprocessing với thay đổi metric qua nhiều hệ thống và phát hành implementation tham chiếu. Không dùng nhầm arXiv2108.11248 (paper vật lý).
2. Đã đọc [Implementation Matters](https://arxiv.org/abs/2005.12729), abstract, cùng [code-for-paper](https://github.com/implementation-matters/code-for-paper) README ablation đã đọc ở C1: bóc tách code-level toggles giúp quy gain đúng cơ chế; không chỉ thống kê số lỗi code.
3. Đã đọc [rliable project](https://agarwl.github.io/rliable/), methodology/library/citation và introduction/formalism của blog tác giả ở phiên trước: uncertainty và công cụ tái lập là phần đóng góp, không chỉ một point estimate tốt hơn. Đây là paper NeurIPS 2021 theo nguồn tác giả, không suy SC203 sẽ được nhận.
4. Suy ra cho SC203: cần defect→mechanism→paired fix→CI/NI/runtime, kết quả âm, replication nguồn mới, evaluator có thể tái lập; chỉ có fixture PASS hoặc bảy checklist mục chưa đủ sức nặng khoa học.
5. Đã kiểm thêm [upstream PR5](https://github.com/AMAAI-Lab/SonicMaster/pull/5): clock drift/VAE geometry đã được đề xuất trước. Phải dẫn nguồn và giới hạn novelty ở phần bằng chứng/causal separation thực sự mới; không claim phát hiện đầu tiên của shortfall/clock fix.
6. Hiện có K1+ pilot thuận lợi, chưa WIN 64; K4 exploratory; chưa generality trên model thứ hai, chưa natural long-form. Sản phẩm có thể tái lập và mọi K verdict vẫn thiếu trước quyết định venue/paper.
7. Câu hỏi mở: một họ lỗi được xác nhận ở model thứ hai với cùng phép sửa có bổ sung kiến thức tổng quát đủ mạnh không? Chỉ mở test rẻ sau ít nhất một K WIN theo v27; không đổi hướng từ literature đơn lẻ.

## C9 — Yêu cầu đọc có thể kiểm chứng (17/11)
1. Đã đọc [FActScore](https://arxiv.org/abs/2305.14251), abstract: một đoạn có thể trộn fact đúng và sai, nên đơn vị kiểm là claim nguyên tử, không phải nhãn đúng/sai toàn file.
2. Đã đọc [ALCE](https://arxiv.org/abs/2305.14627), abstract: tính đúng của nội dung và mức citation hỗ trợ là hai khía cạnh riêng; có URL không tự chứng minh câu viết được hỗ trợ.
3. Đã đọc [FActScore implementation](https://github.com/shmsw25/FActScore), README phần CLI/evaluate: gắn topic, knowledge source và facts; cached facts chỉ dùng lại khi đúng dữ liệu gốc.
4. Áp dụng AGR-12 trở đi: một hàng/claim, commit/version, file:line hoặc phần/trang, trích ngắn đúng nguồn, phân loại code fact / báo cáo người dùng / giả thuyết / kết quả SC203.
5. File nhập giữ SHA; lấy ba claim ngẫu nhiên có seed ghi receipt, kiểm thêm claim quyết định hướng nếu cần. Ba PASS không chứng minh phần còn lại đúng.
6. Tối đa một vòng sửa mỗi file; claim vẫn FAIL bị loại. Không nâng abstract thành đã đọc toàn paper, không mở chuỗi AGR sửa vô hạn.
7. Câu hỏi mở: tỷ lệ lỗi citation có giảm khi giới hạn mỗi file mười claim có dẫn chứng ngắn? Chưa đo trên Antigravity.
