# Học trước thí nghiệm định vị lỗi v29

Đọc độc lập ngày 18/11/2026, trước mã và outcome v29. V0 KILL giữ nguyên; đây là localisation, không mở lại split-before-codec. Chưa chọn separator bằng TRAIN, chưa có kết quả v29. AGR37/38 đã giao; OUTBOX tại lần kiểm này vẫn chỉ giao AGR34/35. Các kết luận dưới đây là đọc của Codex, không nhận SELF_CHECK của A làm bằng chứng.

## L1 — Separator mở, weights, license và triển khai
| Họ / checkpoint ứng viên | Đã kiểm trực tiếp | Cần phân biệt / triển khai |
|---|---|---|
| HTDemucs 4.0.1, `htdemucs` | [README và licence chính thức](https://github.com/facebookresearch/demucs), [LICENSE](https://github.com/facebookresearch/demucs/blob/main/LICENSE): MIT. Checkpoint `955717e8-8726e21a.th` đã pin trong T6/V0, SHA256 `8726e21a993978c7ba086d3872e7608d7d5bfca646ca4aca459ffda844faa8b4`. | Tái dùng package, FP32, normalization mono mean/std, shifts0, overlap0.25 và native4 stems của V0. 44.1 kHz; không lấy file CLI đã normalize/clamp. Runtime T6 train198 đã có trên Kaggle, không suy runtime sang model khác. Code MIT; weights chỉ scientific use theo phát biểu tác giả ở issue327, đã lưu `outputs/v28/provenance/demucs_weights_permission.json`; không gọi weights MIT. |
| SCNet bản nhỏ của tác giả | [README](https://github.com/starrytong/SCNet), `conf/config.yaml`, `scnet/inference.py`, `scnet/apply.py` đã đọc. [Tác giả xác nhận code và pretrained weights MIT](https://github.com/starrytong/SCNet/issues/35#issuecomment-4999873539). | 44.1 kHz, native4 stems; inference normalization, overlap0.5. `apply_model` mặc định segment20s, shifts1; **11s trong config là segment training**, không phải inference20s. Phải khóa shifts0 để tất định, seed và setting trước TRAIN. Không dùng CLI PCM mặc định làm output đo. Source blobs đã kiểm: inference `7ce0344a51359d8e5671e26dba52bad6b4ece73a`, config `4ad9344662066999dfd46673bae2df325ff58653`. |
| Mel-Band RoFormer, KimberleyJSN | [Model card tác giả](https://huggingface.co/KimberleyJSN/melbandroformer/blob/main/README.md) revision `ac9b061` ghi MIT. [Danh mục checkpoint của wrapper](https://github.com/ZFTurbo/Music-Source-Separation-Training/blob/main/docs/pretrained_models.md) dẫn `MelBandRoformer.ckpt` và config KimberleyJensen. [Wrapper LICENSE](https://github.com/ZFTurbo/Music-Source-Separation-Training/blob/main/LICENSE) MIT, blob `9d7186e88bca9975edd65956cd499fa60bd04251`. | Một output vocal; accompaniment suy bằng mixture−vocal phải ghi **residual**, không gọi native. Cần ghim config/checkpoint/revision thực tế trước package. Card hiện tại và thảo luận licence cũ không được nhập nhằng; chưa có số runtime Kaggle cho checkpoint này. |
| BS-RoFormer, viperx | [Implementation](https://github.com/lucidrains/BS-RoFormer) và [LICENSE](https://github.com/lucidrains/BS-RoFormer/blob/main/LICENSE) MIT, blob `2e201f6e81ea23df185549039b1386559815ce8f`. Danh mục wrapper dẫn `model_bs_roformer_ep_317_sdr_12.9755.ckpt` tại TRvlvr/model_repo. | Licence code không tự cấp licence cho third-party weights. Licence weights và cấu hình triển khai cụ thể chưa đủ kiểm: không đưa vào compute vòng này chỉ nhờ SDR cao. Sample rate/chunk/overlap phải gắn đúng checkpoint; không suy từ tên họ. |
| MDX23C | [KUIELab SDX23](https://github.com/kuielab/sdx23), danh mục wrapper và `configs/config_musdb18_mdx23c.yaml` đã mở. Config MUSDB này ghi 44.1 kHz, chunk261120, inference num_overlap4, batch1. | Config đó không tự áp dụng cho checkpoint vocal10.17. Licence/code/weights tách riêng; weights permission cho candidate chưa đủ kiểm để chạy. Không gán chi phí T4/P100 từ mô hình khác. |

Phần cài đặt: README SCNet dùng `pip install -r requirements.txt` và `python -m scnet.inference`; Demucs tái dùng wheels/checkpoint đã ghim. Đây là lệnh upstream, **chưa phải receipt cài thành công của v29 trên Kaggle**. Package sẽ ghim source commit, wheel hashes, checkpoint SHA và adapter. T4/P100/CPU cost của SCNet/RoFormer/MDX23C hiện UNKNOWN; đo wall/VRAM trên TRAIN trước khi dự báo subset. Không hứa tốc độ dựa trên benchmark SDR. Hàng đợi K vẫn cùng dispatcher; v29 không chiếm GPU chỉ để lấy CPU slot.

Shortlist kỹ thuật để screen trên TRAIN: HTDemucs, SCNet-small, Kimberley Mel-Band RoFormer, với điều kiện pin/licence/bootstrap đủ. Đây chưa phải lựa chọn separator cho test. Native4 của hai model đầu và residual2 của model cuối phải báo riêng. Các anecdotes bleed/reverb chưa kiểm không được biến thành lỗi model đã xác nhận; AGR37 tìm rộng, Codex sẽ kiểm ba claims khi có file.

## L2 — Robustness downstream trên dữ liệu degraded
[Jeon và Lee, ISMIR2022](https://archives.ismir.net/ismir2022/paper/000069.pdf), abstract và introduction trang575–576, tạo musdb-L/XL bằng limiter và báo domain shift làm giảm separation quality. Điều này hỗ trợ việc kiểm degraded inputs; không cho phép suy model đứng đầu MUSDB sẽ bền nhất trên EQ/Reverb/clip của SC203. [Zang và cộng sự, Music Source Restoration v1](https://arxiv.org/abs/2505.21827v1), abstract, phân biệt mixture tổng đơn giản với các xử lý EQ/compression/reverb; chưa đọc đủ experimental section để nhận số benchmark.

Quyết định thiết kế của SC203: lựa chọn trên TRAIN theo tính đầy đủ, native resum khi có, equivariance trên C, leakage no-vocal, stability theo ladder perturbation khóa trước và chi phí. Không dùng SDR leaderboard hoặc SI-SDR để xếp hạng model. Ladder C+α(X−C), α={0,0.5,1}, chỉ là đường perturbation có biên độ residual tăng; **không** tuyên bố α là thang perceptual severity hoặc phép mastering vật lý. Monotonicity là screen consistency, không là bằng chứng vocal đúng. Không loại nguồn vì output khó; ambiguity/missingness có mã riêng.

Nhãn vocal/no-vocal sẵn có do HTDemucs tự động tạo, nên chọn theo nhãn này có thể ưu ái HTDemucs. Phải ghi bias này; không gọi no-vocal là ground truth. Dùng cùng cohort cho mọi separator, không để từng model chọn nguồn của nó. TRAIN dùng lại dữ liệu đã chạm được phép, không gọi fresh confirmation. Test chỉ 60 ID khóa trong panel192; chưa tiêu nguồn test khác.

## L3 — Pseudo-reference và sàn lỗi separator
[Wisdom và cộng sự, arXiv1811.08521](https://arxiv.org/abs/1811.08521), abstract/introduction, trình bày mixture consistency như ràng buộc/projection. Suy luận đại số riêng: với bất kỳ sai số e, (v+e)+(a−e)=C; vì thế resum bằng0 không bound sai số vocal. Residual accompaniment C−Sep(C).vocal làm identity đúng theo định nghĩa. Với native4, resum error vẫn chỉ đo mixture fidelity.

Do không có true stems, Sep(C) là **pseudo-reference**. Đổi separator và perturb C cho một empirical sensitivity envelope, không phải upper bound đã chứng minh cho separator bias. Hai separator có thể cùng bias do training data hoặc cùng bị codec đánh lừa. Bootstrap chỉ lượng hóa biến thiên nguồn, không loại bias này.

Phải tách hai contrast: Cv−C là reconstruction path của clean qua codec; S−Cv là deviation của restoration path khỏi codec-clean target, **không phải** can thiệp chỉ transformer vì S nhận degraded input và còn đi qua decoder. V−X và X−C là controls bắt buộc. `LOCALISED_TRANSFORMER` chỉ có nghĩa operational: phần sau target codec-clean chi phối dưới các separator/metric đã khóa; chưa chứng minh transformer weights là nguyên nhân nhân quả. Cv không phải trần tuyệt đối: một model có thể bù codec và metric không đơn điệu.

Prereg cần: floor cùng đơn vị với contrast; native/residual phân biệt; concordance từ ≥2 separator; veto khi model còn lại có hướng trái vượt floor; báo cả raw/aligned; kết luận bảo thủ `SEPARATOR_FLOOR_TOO_HIGH` nếu floor lớn, thiếu dữ liệu hoặc không định vị được một tầng. Giữ subreason để không đánh đồng thiếu dữ liệu, hai tầng cùng hỏng và thực sự floor lớn.

## L4 — Codec vocal và đặc trưng tự động
[Stable Audio Open v2](https://arxiv.org/html/2407.14358v2), §2.1, §4.1, §5.2 đã đọc: VAE waveform liên tục; tác giả bỏ output tanh vì harmonic distortion, và đánh giá reconstruction riêng bằng STFT/MEL/SI-SDR. Music subset dùng cho autoencoder evaluation là no-singing. Nguồn này **không** chứng minh Oobleck của SC203 gây giọng robot. Clamping và support1320960 so với input1323000 của SC203 phải được mô tả từ chính W1 code/receipt, không thay bằng kiến trúc paper.

[Le Roux và cộng sự, SDR—half-baked or well done? v1](https://arxiv.org/html/1811.02508v1), §1–2, giải thích SI-SDR tránh reference filter thích nghi của BSS_eval. SI-SDR vẫn bỏ qua gain và cần reference không silent; không phải metric nhận dạng giọng robot. Sẽ báo giữa pseudo-stems như distance bổ trợ, cùng RMS/lag và không dùng chọn separator.

Hai đặc trưng ứng viên rẻ, có định nghĩa và miền hiệu lực:

1. Sai khác F0 theo cents với [pYIN/librosa0.10.2](https://librosa.org/doc/0.10.2/generated/librosa.pyin.html), docs Parameters/Returns đã đọc: pYIN trả F0, voiced flag/probability; unvoiced có thể NA. Đây là pitch estimator cho tín hiệu có F0, dễ sai octave/polyphony/bleed; chỉ đo trên frame đồng voiced của pseudo-vocal, luôn báo coverage và voiced disagreement. Không lấp missing F0 bằng0 hoặc gọi mất voiced là pitch chính xác.
2. Sai khác spectral flatness trên frame vocal có năng lượng: [định nghĩa librosa](https://librosa.org/doc/0.10.2/generated/librosa.feature.spectral_flatness.html) là tỷ lệ geometric/arithmetic mean của power spectrum. Chỉ proxy độ tonal/noise; không gọi là HNR hoặc validated breathiness/robotic. Từ chối LPC formant smoothness vòng này vì nhạc/polyphony/bleed làm diễn giải formant không vững và chưa có validation miền này.

Kiểm code ghim `paired_score_worker.py` và `metric_runtime.py`: **PQ là no-reference Audiobox Aesthetics**, không phải khoảng cách hai waveform. Báo PQ(candidate)−PQ(reference) như thay đổi chất lượng dự đoán, không viết PQ distance hoặc cộng vào floor hình học. ViSQOL, Mel-SSIM, KL giữ nguyên evaluator binding; pYIN/flatness có version/parameters riêng. Không huấn luyện detector E1, không listening. Thiếu metric do silence phải giữ NA; source-bootstrap10000, seed20261118 và cùng source draws cho mọi separator/contrast.


## L5 — Generality AudioSR: feasibility trước compute

Đọc source revision `d312fbab9f0e94087d9f2802d03cf184353cc805`, receipt `outputs/v29/provenance/audiosr_dependency_reading.json`. [setup.py chính thức](https://github.com/haoheliu/versatile_audio_super_resolution/blob/d312fbab9f0e94087d9f2802d03cf184353cc805/setup.py) pin numpy≤1.23.5, librosa0.9.2, transformers4.30.2. Đây là yêu cầu upstream, không phải receipt cài thành công trên Kaggle. Không được pip downgrade trực tiếp môi trường metric đã pin hoặc coi cài --no-deps là bằng chứng tương thích.

[pipeline.py](https://github.com/haoheliu/versatile_audio_super_resolution/blob/d312fbab9f0e94087d9f2802d03cf184353cc805/audiosr/pipeline.py#L141) ghi đè ckpt_path; [utils.py](https://github.com/haoheliu/versatile_audio_super_resolution/blob/d312fbab9f0e94087d9f2802d03cf184353cc805/audiosr/utils.py#L385) tải basic không revision. Một probe tái lập phải chọn revision và kiểm LFS SHA đã ghi trong generality_model_cards.json trước load; cùng loader cho cả arms, không gọi tham số ckpt_path là đã pin nếu code bỏ qua nó. Feature path pad chunk15s lên bội5.12s, tức15.36s; không nhầm support model với input chunk hoặc suy peak VRAM từ weights.

Áp dụng: bước kế là kiểm khả năng cài/import môi trường tách biệt trên Kaggle, không tải audio/weights lên Mac. Chỉ sau đó cân nhắc cost probe FP32/50steps, một source TRAIN cố định; runtime/VRAM hiện UNKNOWN. Chưa có thí nghiệm hoặc kết quả generality. Câu hỏi mở: môi trường upstream tương thích T4 hiện tại không, và chunk15s có fit? AGR41 đang tìm nguồn resource/dependency; không mở thêm model hoặc separator theo kết quả.


Bổ sung đã đọc [uv0.9.13 Python guide](https://github.com/astral-sh/uv/blob/0.9.13/docs/guides/install-python.md): uv dùng python-build-standalone, hỗ trợ explicit versions. Metadata chính thức cùng tag ghim CPython3.10.19/build20251120 và checksum; wheel uv/PyTorch lấy metadata PyPI/chỉ mục PyTorch. Đây là lựa chọn runtime trước outcome, không measurement AudioSR. Static import path còn tạo RobertaTokenizer ở global scope trong clap/training/data.py; probe phải pin tokenizer/config và đặt offline, không mặc nhiên xem import là không có download. AGR41 sample3/4/5 chưa kiểm được; correction1/1, không nhận khuyến nghị đổi precision/steps/backend.

AGR41 correction1/1 đã đóng: UNKNOWN resource không là bằng chứng không tồn tại measurement toàn cục. Kiểm độc lập requirements.txt tại revision ghim dùng torch2.0.1, setup.py dùng torch>=1.13.0; claim torch>=2.6 của A bị loại. Package CPU dùng list setup.py và constraints đã commit, không tự đổi dependency hoặc scientific settings theo file A.

Đọc tiếp source ghim trước cost probe: [pipeline.py seed_everything](https://github.com/haoheliu/versatile_audio_super_resolution/blob/d312fbab9f0e94087d9f2802d03cf184353cc805/audiosr/pipeline.py#L26) đặt cả cudnn.deterministic=True và benchmark=True; CLI còn set_float32_matmul_precision(high). Vì vậy từ FP32/seed không được suy các backend flags hoặc bitwise reproducibility. Probe sau phải ghi actual flags/versions, không thừa nhận source setting giống SonicMaster. CLAP nhánh RoBERTa dựng RobertaModel từ config, không tải weights RoBERTa trong nhánh này; tokenizer/config đã pin riêng. Đây là đọc mã, chưa load checkpoint hoặc đo memory.

Đọc lại [long-audio loop](https://github.com/haoheliu/versatile_audio_super_resolution/blob/d312fbab9f0e94087d9f2802d03cf184353cc805/audiosr/pipeline.py#L205): với chunk15s/overlap2s, input28s có starts0/13/26s; chunk thứ hai đã phủ tới cuối, chunk thứ ba chỉ chứa tail2s rồi pad. Code không fade-out chunk thứ hai khi end bằng total, nhưng vẫn thêm fade-in của chunk thứ ba và normalize contribution map. Vì vậy việc bỏ chunk dư có thể đổi tail qua cả nội dung model lẫn trọng số trộn; chưa có measurement chứng minh gain. Input30s cần chunk thứ ba để phủ hai giây cuối, không đại diện cùng redundancy. Đây là suy luận trực tiếp từ geometry, không phải inference chạy trên Mac.

[Ví dụ LSD của tác giả](https://github.com/haoheliu/versatile_audio_super_resolution/blob/d312fbab9f0e94087d9f2802d03cf184353cc805/example/lsd_calculation_pitfall/README.md) cho thấy lựa chọn energy scaling thay đổi phép đo; không xem các số minh họa đó là kết quả SC203 hoặc bằng chứng chuẩn hóa hậu nghiệm luôn đúng. Thiết kế sau phải giữ peak-rescale/Hann/contribution normalization/clamp như code ghim và ghi preprocessing rõ. Không thêm LSD hoặc gain-match vào gate K đang chạy. AGR42 nhận phần tìm nguồn rộng; runtime/VRAM vẫn UNKNOWN tới cost probe Kaggle riêng, chỉ được thiết kế sau import PASS.


2026-11-18T08:48:47.601189+00:00: Kaggle CPU import đã PASS; kiểm11 output hashes/10 file pins, versions ghim và nguyên source. Worker240,6695s gồm cài/đóng archive, không chi phí model; archive2.898.759.600 bytes ở cùng owner, sẽ rehash trước GPU load. Prereg AUDIOSR_COST_PROBE khóa một first chunk15s, không chạy hai arms hoặc quality metrics. Native long-loop15s tự sinh chunk dư nên không dùng nó làm phép đo một call. Giữ peak rescale/crop/clamp, state key coverage, backend flags và first-call timing tách model-load; không dùng kết quả nhanh nhất trong nhiều lần. [Receipt](../../outputs/v29/provenance/audiosr_environment_verified.json).


2026-11-18T09:15:29.805734+00:00: AGR42 sample1/3/5 kiểm độc lập: chỉ giữ LSD sensitivity với gain; normalization trong ví dụ dựa vào giả định dải thấp không đổi, không quy tắc chung. Không có nguồn nhận dạng cho boundary claim. SI-SDR và SD-SDR phải phân biệt; không thêm gain-match hoặc LSD vào gate K. [Review](AGR42_REVIEW.md). Một correction1/1 đã giao, không tự nhận SELF_CHECK.

2026-11-18T09:49:16.364706+00:00: Import pipeline không bảo đảm các module/class config lazy-load đã được kiểm. AudioSR r1 gặp matplotlib ở utilities/tools qua AutoencoderKL; remedy chỉ bổ sung dependency có hash và kiểm all config targets trên CPU. Không có generate_batch/metric, không sửa scientific settings. [Nguồn, giới hạn và remedy](AUDIOSR_DEPENDENCY_REMEDY.md).

2026-11-18T09:57:54.077954+00:00: AGR42-C1 đóng correction1/1, sample1/3/5; giữ LSD gain sensitivity và SI-SDR global-scale invariance, loại spectral-shape wording/unsupported claims. Không đổi gate/normalization. [Review cuối](AGR42_REVIEW.md).


## L6 — 2026-11-18T11:10:19.411266+00:00, chạy được không đồng nghĩa qua gate chi phí

AudioSR cost-r2 COMPLETE, **NOT_CHEAP_AT_LOCKED_SETTINGS**: chunk đầu mất 71,010 s, qua ngưỡng 180 s; peak reserved 14,264 GiB vượt ngưỡng 14 GiB. Output đủ mẫu, checkpoint đầy đủ, không OOM; chưa gọi metric hoặc chấm chất lượng. Đã kiểm sáu output hashes và một registry row. Park quality theo prereg, không hạ precision/steps hoặc nới gate; chưa có generality outcome. [Verdict và evidence](AUDIOSR_COST_VERDICT.md). Runtime first-call qua, reserved-memory không qua; allocated memory không thay cho tiêu chí reserved đã khóa. Đây là một phép đo trên một T4/source, không suy upper bound toàn cohort hoặc performance distribution. Source code vẫn cho pattern chunk dư, nhưng chưa có paired quality/runtime evidence ở model thứ hai. Câu hỏi chất lượng vẫn chưa trả lời và tuyến quality park dưới cấu hình hiện hành; không tìm settings/model khác sau kết quả này.


## L7 — 2026-11-18T11:39:41.609421+00:00, gate futility và phạm vi CI

1. [Koopmeiners, Feng và Pepe, Stat Med 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3641588/), abstract và §1–2.1: phân biệt ước lượng ở các nghiên cứu đi đủ mẫu sau futility với tính chất trung bình qua mọi thời điểm dừng. Mô hình paper là normal mean/independent increments và biomarker ROC/PPV; không phải phép chứng minh hoặc phép đo coverage của bootstrap audio SC203.
2. [Chang và cộng sự, J Biopharm Stat 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7954786/), §1–2: stopping chỉ vì futility có thể giảm type-I error khi giữ kiểm định cuối, khác dừng sớm để tuyên bố efficacy. Không suy từ một go/no-go gate rằng false-positive chắc chắn tăng. Paper không hiệu chuẩn quy tắc hai endpoint/FAD của SC203.
3. [Howard và cộng sự, arXiv1810.08240v9](https://arxiv.org/abs/1810.08240v9), abstract và metadata bản 06/08/2022: confidence sequence có bảo đảm đồng thời theo thời gian. Đây là khái niệm khác CI pointwise; chưa triển khai confidence sequence trong SC203.

Đối chiếu protocol/code SC203: first8 selection bị loại khỏi confirmation56, nhưng confirmation8 của pilot vừa quyết định SCALE_TO_64 vừa nằm trong56. K1+ giữ toàn64 theo prereg, có pilot16 quyết định scale. Các draw IDs hiện tại là bootstrap nguồn thông thường của cohort cuối, không tái hiện go/no-go hoặc arm selection trong từng draw. Đây là mô tả thiết kế/mã đã đọc, không tính lại số và không chứng minh mức bias/coverage cụ thể.

Áp dụng vào cách viết: gọi CI là paired source-bootstrap pointwise theo prereg; chưa kiểm coverage có điều kiện trên việc qua gate pilot, chưa có family-wise guarantee cho OR endpoints/nhiều K. Giữ và báo cả KILL/NULL/INCONCLUSIVE. Không thay cohort, estimator, seed, gate hoặc thêm simulation/comparator theo các outcome đã có. Câu hỏi mở cho thiết kế độc lập sau này: coverage có điều kiện và sai số toàn họ dưới đầy đủ cơ chế tuyển/chọn/tiếp tục là bao nhiêu? Vòng hiện tại không chạy nghiên cứu hiệu chuẩn đó.


## L8 — 2026-11-18T11:59:46.755705+00:00, mức đóng góp của bài audit và tiêu chí venue

Đọc lại sau các verdict đã có, chỉ để đánh giá/báo cáo, không đổi thiết kế hoặc mở compute mới.

1. [TISMIR Focus and Scope](https://transactions.ismir.net/about), mục Focus and Scope, và [Publication Types](https://transactions.ismir.net/about/submissions), mục Research Article: phạm vi gồm audio processing, evaluation methodology, separation và music transformation. Research article cần đóng góp đáng kể và kết quả thực nghiệm mạnh; không có quy tắc trong phần đã đọc bắt buộc đúng hai model. Code/data reproducibility được khuyến khích. Xếp hạng category/year là bằng chứng riêng, không suy từ scope.
2. [Clean-FID, Parmar và cộng sự](https://www.cs.cmu.edu/~clean-fid/), abstract/leaderboard/aliasing/JPEG: bài audit nối chi tiết preprocessing với cơ chế biến thiên metric và implementation tham chiếu. Đây là ví dụ cách biến lỗi triển khai thành hiểu biết, không phải phép chứng minh mọi fix một implementation đều đủ venue.
3. [Implementation Matters, Engstrom và cộng sự](https://arxiv.org/abs/2005.12729v1), abstract/metadata ICLR 2020: các code-level optimizations làm thay đổi kết quả và cách hiểu tiến bộ PPO/TRPO. Phần đã đọc không đưa checklist định lượng áp dụng trực tiếp cho SC203.

Nhận định của Codex: K1+ cung cấp can thiệp ghép cặp rõ trong pipeline ghim; K2/K5 có gain nhỏ và trade-off; không đồng nghĩa chất lượng cảm nhận hoặc đóng góp phương pháp rộng. Localisation TRAIN thất bại và AudioSR quality chưa chạy làm hai câu hỏi chính còn thiếu bằng chứng. K3/K7 đang hoàn tất đúng gate, nhưng thêm một WIN proxy cũng không tự giải quyết generality hoặc attribution.

Áp dụng: giữ bài theo framing audit pipeline, tách novelty khỏi upstream PR5 và A²SB, giữ kết quả âm và CI pointwise. Nêu rõ kết luận chưa đủ cơ sở cam kết mức A*/A hoặc Q1/Q2 là đánh giá của Codex, không phải quyết định editor hay một gate mới để nới thí nghiệm. Câu hỏi mở: sau verdict K3/K7, bài học cơ chế nào thật sự vượt cấu hình SonicMaster đã thử? Vòng hiện tại không mở model, separator, cohort hoặc metric mới để lấp chỗ trống này.

Kiểm lại 18/11 12:19 UTC từ [SCImago primary record](https://www.scimagojr.com/journalsearch.php?q=21101092537&tip=sid), bảng Quartiles qua search extraction: TISMIR năm 2025 Music Q1, Electrical and Electronic Engineering Q2; direct open trả 403. Không dùng CiteScore hoặc website tổng hợp để thay xếp hạng này. [Receipt](../../outputs/v29/provenance/venue_category_recheck_20261118.json). Facts này giữ phạm vi category/year; chúng không thay đánh giá contribution hoặc mở compute mới.


## L9 — 2026-11-18T12:47:33.983216+00:00, metric gain và phạm vi kết luận cảm nhận

Đọc phục vụ diễn giải bản thảo, sau outcome K1+/K2/K5; không thiết kế lại metric hoặc gate.

1. [Tjandra và cộng sự, Audiobox Aesthetics v1](https://arxiv.org/html/2502.05139v1), §2.1–2.2 và §5.5: PQ là **Production Quality**, tập trung khía cạnh kỹ thuật; Content Enjoyment là trục riêng. Tác giả dùng đánh giá cặp bởi người cho lợi ích downstream. Vì vậy PQ của SC203 phải gọi là điểm dự đoán production quality, không đổi thành preference, MOS đo trực tiếp hoặc tỷ lệ người nghe thích. Phần đọc không cung cấp một ngưỡng chênh PQ tối thiểu có ý nghĩa cảm nhận áp dụng cho SC203.
2. [ViSQOL README chính thức](https://github.com/google/visqol/blob/master/README.md?plain=1), Guidelines/General guidelines for interpreting the output, đọc 18/11/2026: tác giả khuyên gộp nhiều mẫu cùng treatment, dùng reference sạch và lưu ý ảnh hưởng mode/sample rate. Đây không là validation riêng cho gain nhỏ, vocal robot hoặc cửa sổ last3/blend của SC203. Giữ label MOS-LQO dự đoán và support thực tế; không coi CI hẹp là bảo đảm validity của metric ở mọi độ dài.
3. [Gui và cộng sự, FAD v2](https://arxiv.org/html/2311.01616v2), §3.2–3.3 và §4.1: embedding và cỡ mẫu tác động FAD; bias theo model có thể khác nhau. Cùng cỡ cohort là cần cho so sánh nhưng chưa chứng minh bias triệt tiêu trong delta. SC203 giữ estimator đã pin và CI ghép cặp; không áp extrapolation hoặc đổi embedding theo kết quả.
4. [Jeong, arXiv2602.23958v3](https://arxiv.org/abs/2602.23958v3), chỉ abstract và metadata ngày 06/10/2026 đã mở: tác giả báo encoder task dẫn tới các trade-off đánh giá. Chưa đọc experimental sections nên không dùng các số hoặc suy CLAP của SC203 có một mức bias cụ thể. Đây là nguồn để A kiểm phạm vi sâu hơn, không thay kết quả SC203.

Suy luận áp dụng của Codex: báo effect cùng CI theo đúng đơn vị, phân biệt superiority endpoint, whole non-inferiority và runtime. Một WIN theo prereg không tự là cải thiện cảm nhận, giảm robotic hoặc phương pháp đã tổng quát. Không có human listening trong SC203; giữ giới hạn đó thay vì suy benefit từ nguồn validation khác miền. Câu hỏi mở: có validation đúng miền cho độ lớn effect và các supports của nghiên cứu này hay không? AGR45 chỉ tìm evidence/giới hạn; không thêm metric, model, threshold hoặc thí nghiệm.


## L10 — 2026-11-18T13:14:44.824036+00:00, miền độ dài và ý nghĩa validation

[ViSQOL Guidelines](https://github.com/google/visqol/blob/master/README.md#guidelines) khuyến nghị input khoảng 8–10 s. [Audiobox v1](https://arxiv.org/html/2502.05139v1), §2.3/4.3, mô tả phần lớn clip huấn luyện và AES-Natural dài 10–30 s. Các mục đã đọc không cung cấp validation riêng cho target 3 s của SC203.

Đối chiếu source ghim: K3 raw last3 và chín cửa sổ blend K7 dài 3 s; ngưỡng ViSQOL ≥3 s là contract thực thi. Suy luận của Codex: qua ngưỡng này không tự chứng minh validity cảm nhận ở độ dài đó. Whole K7 dùng chín crop gần 10 s cho ViSQOL và ba đoạn gần 30 s cho PQ/CLAP; không đánh đồng hợp đồng whole với target. Giữ nguyên gates, NA, scorer và verdict; chỉ giới hạn diễn giải. Không chạy fixture/comparator hoặc calibration mới. [Receipt và source hashes](../../outputs/v29/provenance/short_window_metric_scope_reading.json).


## L11 — 2026-11-18T16:34:34.765084+00:00, evidence nào làm một audit có ích ngoài một lỗi riêng

Đọc phục vụ đánh giá contribution, không đổi metric hoặc mở compute.

1. [Le Roux và cộng sự, SDR — half-baked or well done? v1](https://arxiv.org/html/1811.02508v1), §2–4: tác giả nối tính chất của reference filtering với các phản ví dụ có kiểm soát, đề xuất SI-SDR/SD-SDR và đặt cạnh kết quả separation đã công bố. Bảng §4 không tự chứng minh mọi thứ hạng đảo ngược. Đây là audit định nghĩa phép đo; không phải validation SI-SDR cho robotic voice hoặc pseudo-stems SC203.
2. [Gui và cộng sự, Adapting Frechet Audio Distance v2](https://arxiv.org/html/2311.01616v2), §3.1–3.3 và §4.1–4.4: bài xem xét reference set, embedding và sample-size bias, rồi kiểm độ nhạy perturbation và đối chiếu đánh giá chủ quan. Đây là chuỗi evidence cho giới hạn của metric; không chứng minh FAD CLAP trong SC203 đã được debias hoặc có validity ở mọi support. SC203 không sao chép estimator mới hoặc human listening từ paper.
3. [TISMIR Submission Guidelines](https://transactions.ismir.net/about/submissions), Publication Types/Research Article và Author Guidelines: tiêu chí là đóng góp đáng kể cùng thực nghiệm mạnh, không một số lượng model cố định trong phần đã đọc. Quy cách và ranking là hai loại thông tin khác nhau. [Receipt quy cách hiện hành](../../outputs/v29/provenance/venue_guidelines_20261118T163218Z.json).

Suy luận của Codex: một phát hiện implementation có thể tạo bài học hữu ích nếu nêu chính xác cơ chế, đối chứng, miền áp dụng và điều chưa kiểm. SC203 đã có can thiệp ghép cặp trong một pipeline; chưa có evidence về perceptual validity hay chất lượng ở model thứ hai. Các tiền lệ trên không là checklist bảo đảm được nhận hoặc lý do thêm benchmark sau outcome. Không dùng NULL của một adaptation để bác bỏ toàn bộ prior art.

Áp dụng vào bản thảo: [mở đầu](PAPER_INTRO_DRAFT.md) đặt contribution ở phép cô lập chunk dư và audit có controls, ghi credit upstream/A²SB, giữ các kết quả âm. [Phương pháp](PAPER_METHODS_DRAFT.md) tách input coverage, output support và phạm vi CI. Câu hỏi mở cho đánh giá cuối: evidence hiện có hỗ trợ bài học nào vượt lên trên khuyến nghị sửa riêng SonicMaster? Hoàn tất K7a để trả lời trong phạm vi đã khóa, không mở hướng hoặc gate mới. AGR46 vẫn là breadth request hiện có; không giao task trùng.


## L12 — 2026-11-18T17:02:19.058546+00:00, runtime của đường chạy và effect riêng của conditioning

Đọc source ghim trong bốn package waveform K7: [stitch_inference_worker](../../scripts/v26/stitch_inference_worker.py) đặt save_chunks cho L10 và cộng export vào engine wall_s; [stitch_adapter](../../scripts/v26/stitch_adapter.py) bỏ audiocond_latents ở N10 nhưng giữ đường encode carry; [core](../../src/v25/engine/core.py) ghi chunks và encode carry bên trong vùng wall_s. Runtime config của đủ64 nguồn xác nhận L10 save_chunks=true và N10=false. [Receipt source/metadata](../../outputs/v29/provenance/k7a_runtime_scope_reading.json). Đây là đọc metadata/code, không tính metric hoặc thời gian mới.

Suy luận: delta runtime đo đường chạy đầy đủ đã triển khai, bao gồm bất đối xứng I/O; không nhận nó là effect riêng của carry conditioning hoặc tốc độ fast path đã bỏ encode. Giữ estimator và runtime đã prereg, không trừ I/O, bootstrap lại hoặc chạy thêm benchmark. Chưa có aggregate scale K7a khi ghi nhận phạm vi này. Bản thảo và report waveform cần giữ lưu ý cạnh runtime dù verdict nào xuất hiện.

## L13 — 2026-11-18, phạm vi mới của audit so với chính paper SonicMaster

[SonicMaster v5](https://arxiv.org/html/2508.03448v5), §3.2/§4/§A.10, đã mô tả carry 10 s, linear overlap-add, ablations conditioning và giả thuyết về latent artifacts/segment consistency. Không nhận các câu hỏi này là phát hiện mới. Đối chiếu [engine ghim](../../src/v25/engine/core.py) và [metadata K1+](../../outputs/v29/provenance/chunk_coverage_figure_rendered.json) xác định can thiệp SC203 ở chính sách dừng.

Suy luận của Codex: đóng góp có thể biện luận là cô lập và đo một lỗi triển khai cụ thể, không phát hiện đầu tiên giọng robot hoặc long-form inconsistency. Các phát biểu của tác giả chưa chứng minh attribution cho dữ liệu SC203. TRAIN được khóa cho thí nghiệm vẫn không tự là dữ liệu chưa từng dùng train model; không gọi cohort “fresh” là model-unseen. Card live không thay split manifest ghim. [Receipt phạm vi đọc](../../outputs/v29/provenance/sonicmaster_scope_reading.json). Câu hỏi mở về generality/attribution vẫn giữ nguyên; chỉ sửa cách viết, không mở compute hoặc đổi gate.
