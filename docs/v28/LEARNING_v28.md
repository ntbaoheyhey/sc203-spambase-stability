# Học cho Track V — v28

Phân biệt đã đọc nguồn với giả định thiết kế. Không nghe audio, không dùng E1 làm nhãn robotic đã validated. V-L1–V-L5 có ghi chú theo phần thực đọc; các câu hỏi thực nghiệm còn mở. Không coi SELF_CHECK của A là bằng chứng.

v28b: đã đọc nguồn và viết [N1 numerical reproducibility, N2 cohort có hai profile scorer](NUMERICAL_REPRODUCIBILITY.md); mỗi mục có ít nhất3 nguồn, cách áp dụng và câu hỏi mở. Không chạy thêm parity hoặc comparator.

## V-L1 — Separator và lựa chọn runtime
1. Đã đọc [HTDemucs](https://arxiv.org/abs/2211.08553), abstract: mô hình hybrid dùng attention liên miền; kết quả phụ thuộc dữ liệu bổ sung và fine-tuning. Không gán mọi số benchmark trong paper cho checkpoint htdemucs thường.
2. Đã đọc [BS-RoFormer](https://arxiv.org/abs/2309.02612v2), abstract: band-split, attention và mask phổ; đứng đầu một challenge cụ thể không chứng minh dẫn đầu mọi dữ liệu degraded hoặc năm 2026. Chưa lập ranking SOTA hiện tại đáng tin.
3. Đã đọc [Demucs README](https://github.com/facebookresearch/demucs#separating-tracks), Separating tracks/Memory requirements: CLI có thể rescale từng stem, ảnh hưởng mức tương đối; two-stems vẫn chạy full separation. V0 lấy tensor trước export, giữ raw sum và residual control.
4. Đã đọc [LICENSE code](https://github.com/facebookresearch/demucs/blob/main/LICENSE) và [tuyên bố tác giả về weights](https://github.com/facebookresearch/demucs/issues/327#issuecomment-1134828611): code MIT; weights được cung cấp cho mục đích khoa học, không tự kế thừa MIT. Nghiên cứu SC203 dùng đúng phạm vi này; receipt `outputs/v28/provenance/demucs_weights_permission.json`.
5. Khả thi T4 đã đo ở `outputs/v25/jobs/t6-vocals-train198-r1/collected/v25-vocals/environment.json`: htdemucs4.0.1, checkpoint 955717e8-8726e21a.th, FP32, shifts0, overlap0.25; V0 chưa đo runtime riêng. Chọn checkpoint có sẵn và đã ghim, không thử nhiều separator theo kết quả.
6. EQ/reverb/compression/noise có thể đổi phân bố đầu vào; các nguồn trên không cung cấp paired Oobleck-vocal study trên từng degradation SC203. Leakage, mức stem và error resumming phải đo trên chính cohort, không lấy anecdote làm mức lỗi.
7. Áp dụng: frozen HTDemucs cho cả decomposition và extractor, giữ C/X, separation-only và raw four-stem sum. Không trộn licence code BS-RoFormer với licence weights bên thứ ba.
8. Câu hỏi mở: kết quả có bền với một extractor độc lập và true vocal references không? V0 chỉ screen tuyến đã khóa; chưa dùng câu trả lời giả định để mở thêm model.

## V-L2 — Separate, process và remix có prior art
1. Đã đọc [Zang et al.](https://arxiv.org/abs/2505.21827v1), abstract: Music Source Restoration coi production/degradation và mục tiêu nguồn chưa xử lý là phần bài toán, với RawStems và U-Former baseline. Không đồng nhất bài này với repository của Morocutti.
2. Đã đọc [Restore, Separate, Restore](https://arxiv.org/html/2610.08284v1), §1–2.2: ba stage mixture restoration → separation → experts theo stem, có fine-tuning trên artifact thật từ separator; tác giả nêu mismatch của input separation. Đây là prior art trực tiếp cho xử lý từng stem, không phải phương pháp training-free giống V0.
3. Đã đọc [implementation](https://github.com/theMoro/music_source_restoration), README pipeline và Getting started: mixture Apollo, BS-RoFormer và Apollo theo stem được train riêng. Không suy rằng cộng lại outputs chắc giữ phase/gain hoặc tái tạo mix; paper nhắm stem restoration.
4. Đã đọc Demucs README phần auto-rescale; code `src/v25/toolkit/stems.py:88–99` khôi phục mean/std trên từng stem. Vì sum có thể lệch waveform ban đầu, V0 lưu native sum, F(native sum), split-native và residual decomposition riêng.
5. Suy ra thiết kế: F(v)+F(a)−F(v+a) kiểm tính phi tuyến codec trên cùng decomposition; F(v)+F(W−v)−F(W) giữ đúng mix đầu vào nhưng vẫn có error separator trong stems. Không gọi residual sum identity là separator hoàn hảo.
6. Áp dụng: candidate chính split_residual khóa trước dữ liệu; native/control chỉ giải thích. V1 nếu được GO mới thêm official SonicMaster baseline trên nguồn mới, không claim novelty chỉ vì “tách rồi phục hồi”.
7. Câu hỏi mở: một pretrained mixture-restoration model có tổng quát sang solo stems mà không fine-tune không? Các hệ thống được đọc không trả lời điều này cho SonicMaster.

## V-L3 — Codec đơn nguồn và mixture: chưa có câu trả lời nhân quả
1. Đã đọc [Improved RVQGAN](https://arxiv.org/html/2306.06546v1), §1–2: paper mô tả tonal/pitch/periodicity/high-frequency artifacts và các lựa chọn architecture/loss/quantization; không trình bày paired solo-vocal versus dense-mix Oobleck contrast trong phần đã đọc.
2. Đã đọc [Stable Audio Open](https://arxiv.org/html/2407.14358v2), §2.1 và §3.1: convolutional VAE liên tục, decoder transposed convolution, tránh tanh cuối vì harmonic distortion; không chuyển vấn đề codebook của DAC thành cơ chế đã chứng minh cho Oobleck.
3. Đã đọc [Diffusers Oobleck docs](https://huggingface.co/docs/diffusers/api/models/autoencoder_oobleck), định nghĩa VAE/KL/encode/decode; implementation đã lưu `outputs/v27/provenance/reading/oobleck_diffusers.py`. V0 dùng posterior mode và checkpoint ghim, không sampling hoặc đổi padding theo outcome.
4. Đã đọc [X-Codec](https://arxiv.org/abs/2408.17175v3), abstract, và repo README: semantic representation/RVQ giúp WER và generation. Không có hỗ trợ trong các phần này cho câu của A rằng phase misalignment gây metallic vocal trong SonicMaster.
5. Đã đọc [DACVAE README](https://github.com/facebookresearch/dacvae): latent liên tục và watermarking; không có dense-mix masking comparison trong phần được dẫn. Không dùng claim sparsity/masking của AGR16 như kết quả đã kiểm.
6. Áp dụng: câu hỏi “mixture bottleneck hay separator thêm lỗi” còn mở; đo V0 với codec-only và separation-only trước, cùng C/X và pseudo-reference cố định. Không định nghĩa robotic từ E1 hoặc từ tên metric.
7. Câu hỏi mở: lợi ích split nếu có đến từ giảm tương tác codec hay do thay distribution/gain? Controls đã khóa nhằm phân biệt phần đo được; không thay thế true-stem hoặc human validation.

## V-L4 — Đo chất lượng vocal không nghe bằng người
1. Đã đọc [Le Roux et al., arXiv1811.02508v1](https://arxiv.org/html/1811.02508v1), §2.1 và abstract: reference bị lọc thích ứng theo từng estimate có thể làm SDR che méo phổ; SI-SDR giảm một số vấn đề nhưng bỏ độ lớn tuyệt đối. Không gọi SI-SDR là quality/perception đầy đủ.
2. Đã đọc [museval README](https://raw.githubusercontent.com/sigsep/sigsep-mus-eval/master/README.md), BSSEval v4 và Usage: matching qua distortion filters và nguồn thật là một phần recipe; filter theo từng cửa sổ có thể nâng điểm. Cần ghim recipe, không so lẫn các loại SDR.
3. Đã đọc [ViSQOL README](https://raw.githubusercontent.com/google/visqol/master/README.md), Guidelines: audio mode48k, mono mixdown, reference sạch, độ dài khoảng8–10s. Vocal hát không tự thành speech-mode16k; separator reference không đáp ứng mặc nhiên giả định sạch.
4. Đã đọc `src/v25/toolkit/stems.py:6–8,79–109`: T6 dùng HTDemucs4.0.1, normalization mono mean/std và chỉ lưu vocal/drums. Đây là pseudo-stem và nhãn vocal tự động, không ground-truth source. V cần raw4-stem output trước export để kiểm resumming, không đổi T6 lịch sử.
5. Suy ra thiết kế: trên mix dùng C thật và pinned PQ/ViSQOL/Mel-SSIM/KL/FAD/stereo; trên vocal ghi rõ `pseudo_ref=Sep(C).vocals`, không diễn giải gain thành giảm robotic. Báo raw/aligned cùng support, gain/lag/energy và SI-SDR chỉ bổ trợ.
6. Giới hạn bias: với reference r=v+e, bất đẳng thức tam giác chỉ cho |‖y−r‖₂−‖y−v‖₂|≤‖e‖₂. Không biết ‖e‖₂ thì không có bound số cho lỗi vocal thật; bootstrap nguồn không loại bias hệ thống. Đây là suy luận toán học, không kết quả thực nghiệm.
7. Kiểm nhạy cần separation-only, codec-only, native sum và residual-corrected sum; có thể báo sensitivity envelope khi reference perturbation≤ε nhưng phải ghi ε giả định. Hai separator đồng ý không chứng minh reference đúng. Chẩn đoán synthetic-stem chỉ kết luận về chính proxy đó.
8. Câu hỏi mở: thay reference/extractor có đảo thứ hạng arm không? Chưa có human/true-stem validation; nếu thiếu, giới hạn paper ở fidelity trên mix và diagnostic pseudo-stem.

## V-L5 — Thu hẹp scope mà không cherry-pick
1. Đã đọc [Nosek et al., PNAS2018](https://www.pnas.org/doi/10.1073/pnas.1708274114), abstract và phần mở đầu: dùng quan sát cũ để sinh giả thuyết phải tách khỏi kiểm trên quan sát mới; khóa cả câu hỏi và kế hoạch phân tích trước outcome. Không giả vờ chưa biết TRAIN cũ.
2. Đã đọc [Dwork et al., arXiv1506.02629v2](https://arxiv.org/abs/1506.02629v2), abstract: tái dùng holdout để điều chỉnh giả thuyết có thể overfit chính holdout. SC203 không triển khai cơ chế reusable-holdout của paper; áp dụng đơn giản là giữ source mới tách khỏi selection.
3. Đã đọc [scikit-learn GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html), định nghĩa/Parameters/Examples: nhóm không giao giữa folds. Suy ra đơn vị tách là source_id, không phải variant/window; việc chia source độc lập cũng phải bao gồm K, W5, Phase R và mọi registry cũ.
4. Quy tắc V chọn hai họ nominal có phép tác động phổ (EQ) và đáp ứng thời gian (Reverb), mỗi mẫu có một group theo metadata TRAIN. Không xếp hạng nhóm theo gain, PQ/ViSQOL mới hoặc nhãn nghe. Khóa danh sách nhóm trước inference/scoring V.
5. Đã đọc script degradation ghim `outputs/v26/provenance/ag_sources/SonicMaster/dataset_scripts/degrade_final_chunks.py:60–90,181–186,517–567`: Reverb có thể kèm hidden clipping; normalization theo biên độ là bước phụ. Scope là nhãn dataset, không tuyên bố mọi operator thuần tuyến tính. Không loại mẫu sau khi biết outcome.
6. Dữ liệu chọn: metadata/nhãn TRAIN đã có ở W5/K và rationale codec từ Phase R TRAIN; panel192/test không dùng. Báo vì sao loại Dynamics/Amplitude/Stereo/Combined theo scope, không tuyên bố các nhóm ấy vô ích.
7. Diagnostic chỉ screen cơ chế; pilot và scale dùng nguồn khác. Nếu gate thất bại, giữ kết quả âm, không đổi groups/ε/metric hoặc thử nhiều separator rồi chọn theo confirmation.
8. Câu hỏi mở: giới hạn EQ/Reverb có đủ generality cho venue mục tiêu không? Chỉ quyết sau V/K verdict; mở rộng scope nếu cần phải là nghiên cứu tiếp theo với prereg và cohort mới.
