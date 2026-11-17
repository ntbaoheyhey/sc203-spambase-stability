# Học cho Track V — v28

Phân biệt đã đọc nguồn với giả định thiết kế. Không nghe audio, không dùng E1 làm nhãn robotic đã validated. V-L1–V-L3 đang hoàn tất cùng crawl của A; không coi D1/D2 ban đầu là nguồn đáng tin.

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
