# Learning v30 — học từng mục rồi triển khai

Đọc trực tiếp 19/11/2026; ghi URL và phạm vi thực mở. Localisation v29b vẫn ưu tiên1. Suy luận áp dụng bên dưới là của Codex; không là verdict thí nghiệm hoặc bảo đảm venue.

Bổ sung L3 ngày20/11: [audit resource MSR](MSR_BASELINE_RESOURCE_AUDIT.md) đã tìm đúng repo CUPAudioGroup, ghim code/checkpoint metadata và kiểm semantics của vocal wrapper. Exact code có fallback từ silent stem sang mixture và những path cần đối chiếu; licence/resource cho toàn hệ chưa đủ. Áp dụng: chuẩn bị prior art/comparator có phạm vi rõ cho B sau verdict test60, chưa chọn hoặc execute. Không suy metadata weights thành VRAM, runtime hoặc baseline đã tái lập.

## L1 — Khi nào audit vượt quá engineering note?

Nguồn đã mở: [ISMIR reviewer guidelines](https://ismir.net/conferences/reviewer-guidelines/), Evaluation Criteria; [IEEE SPS Guidelines for Reviewers](https://signalprocessingsociety.org/publications-resources/guidelines-reviewers), bản July2025, đoạn novelty/appropriateness và conference-to-journal; [Clean-FID project](https://www.cs.cmu.edu/~clean-fid/), Abstract/Aliased Resizing/Effects of JPEG, paper CVPR2022. ISMIR nêu chất lượng khoa học, tính mới và hiểu biết tái sử dụng; SPS yêu cầu lợi ích mới rõ và thực nghiệm hoàn chỉnh. Clean-FID nối cơ chế preprocessing với biến động metric và implementation tham chiếu. Không nguồn nào trong phần đã mở đặt quy tắc đủ hai model là chắc được nhận.

Áp dụng: claim về lớp lỗi cần đối chứng PR5, miền độ dài, replication cùng cơ chế và đối chứng âm; H1/H2/H3/H4 giải quyết các khoảng thiếu riêng. Số commit/fixtures hoặc một gain trong một repo không tự trả lời các câu hỏi đó. Chưa biết: review công khai cụ thể của Implementation Matters/Clean-FID; OpenReview r1etN1rtPB trả browser-verification, chưa đọc review. AGR47 đang tìm nguồn đó; không coi search snippet là review đã mở.

## L2 — OLA, joint diffusion và tail policy khác gì?

[SonicMaster PR5](https://github.com/AMAAI-Lab/SonicMaster/pull/5), Summary/Background/Validation, mở19/11: PR vẫn open, head hiển thịcdf4306; cần API/full SHA và code trước H1. PR mô tả main645/carry215 frames và stride880640 ở VAE hop2048, duration conditioning30s. Validation trong PR là tác giả báo, không kết quả SC203.

[SaFa v3](https://arxiv.org/html/2502.05130v3), §1–5 tới Self-Loop Latent Swap: averaging ở mỗi diffusion step có thể làm trơn latent spectrum; SaFa dùng swap phần latent overlap và reference guidance. Đây là prior art trên generation, chưa chứng minh transfer sang restoration hoặc Oobleck. Waveform OLA/crossfade ghép output sau decode; carry conditioning đưa lịch sử vào model; joint diffusion trao đổi ở từng step. Chính sách dừng/pad quyết định có tạo chunk đuôi thêm hay không, độc lập với lựa chọn operator ghép.

Áp dụng: H1 tách PR5 clock khỏi early break, H4 cần giả thuyết pad/carry riêng. Không mở lại K7b NULL chỉ vì SaFa. Chưa biết: tail implementation và zero-pad của SaFa ở exact code; paper đã mở chưa đủ khóa một arm mới, D10 sẽ bổ sung. MultiDiffusion paper gốc còn phải đọc, không nhận mô tả của SaFa là đã đọc paper gốc.

## L3 — MSR có phải đã tách rồi sửa?

[Music Source Restoration v1](https://arxiv.org/html/2505.21827v1), abstract/§1–2.1: task phục hồi stem chưa xử lý từ mixture có production degradations; RawStems578 bài, tám nhóm chính. Không đồng nhất task có stem thật với pseudo-stem localisation SC203. §1 nêu Mel-SSIM và SI-SDR; chưa đọc đủ experimental section để nhận kết quả baseline.

[Challenge summary v1](https://arxiv.org/html/2601.04343v1), §2–5: validation2000 clip10s48kHz stereo, non-blind1000 và blind500; objective Multi-Mel-SNR/Zimtohrli/FAD-CLAP và human MOS ở một tập khác. Hệ đứng đầu chuỗi separation/dereverb/denoise; nhiều hệ modular. Spearman0.9 là tương quan thứ hạng năm hệ giữa hai đường đánh giá, không clip-level human validation của từng metric.

[CUPAudioGroup v1](https://arxiv.org/html/2603.16926v1), §2–3/Table1: ensemble separation rồi targeted BSRNN restoration đã có. Vocals MMSNR trong bảng validation không tăng so baseline; percussion bypass được chọn sau validation. Không copy selection đó vào test60. Áp dụng: B phải so với prior art này và chứng minh điểm khác; sau verdict mới thiết kế TRAIN pilot. Chưa biết: pin/licence weights/chi phí tái lập và domain overlap với SonicMaster. D7 nhận phần khảo sát rộng.

## L4 — Decoder/VAE ceiling
Câu hỏi: có tiền lệ sửa codec hoặc output sau decoder, với chi phí nào? Đã mở [Code Drift v2](https://interactiveaudiolab.github.io/assets/papers/oreilly2025icassp.pdf), §III–IV, 19/11/2026: tác giả nghiên cứu độ ổn định qua nhiều lần mã hóa, tái train DAC500k steps rồi freeze quantizer và fine-tune50k steps. Đây không phải decoder-only, không phải Oobleck, cũng không kiểm riêng vocal restoration. Số steps không đủ đổi thành GPU-hours trên T4.

Đã đọc [FlowDec v1](https://arxiv.org/html/2503.01485v1), §3.3–4.4: codec NDAC bỏ adversarial loss, thêm CQT/waveform loss; postfilter flow26M tham số được train800k iterations, batch64, snippets2s. Có đánh giá người nghe riêng; không suy metric của SC203 đã validated. Paper là tiền lệ rõ cho post-decoder enhancement, không chứng minh một enhancer nhỏ có thể sửa Oobleck với budget hiện có. Áp dụng: nếu verdict test60 nghiêng VAE, thiết kế B phải phân biệt fine-tuning codec, postfilter và bypass B1 đã âm. Chưa chọn phương pháp B, chưa có pin/chi phí cho một adaptation Oobleck; D8 bổ sung breadth.

## L5 — Metric và bằng chứng người nghe
Câu hỏi: metric bổ sung nào có validation human trên âm nhạc? Đã mở [Zimtohrli v1](https://arxiv.org/html/2509.26133v1), §3–4/Table1, 19/11/2026. SQAM-POP-MUSIC có30 cặp,15 người chấm, stimuli10s, Opus/DAC; tác giả báo tương quan trên corpus đó. Miền nhỏ, codec distortion và sự phụ thuộc nội dung không tự chuyển thành validation SonicMaster hoặc pseudo-vocal. Thuật toán có gain adjustment/DTW nội bộ; phải giữ rõ khi so với raw metrics SC203.

[Repository chính thức](https://github.com/google/zimtohrli), README/Build/Compatibility, đã mở: C++17,48kHz, distance từ spectrogram; command-line hỗ trợ stereo qua gộp khoảng cách kênh. Chọn một metric Zimtohrli cho H7 trước số mới, sau khi pin exact implementation và quy tắc preprocessing. Chỉ secondary trên TRAIN output đã có; không thay primary/WIN, không tự đặt ngưỡng ý nghĩa cảm nhận. Chưa biết transfer sang restoration artifacts. Multi-Mel-SNR/FAD-CLAP trong challenge có đánh giá thứ hạng hệ, chưa đủ coi từng metric được human-validated clip-level; PQ/ViSQOL đã là primary nên không giả thành metric mới.

## L6 — Holm/Hochberg với paired bootstrap

Câu hỏi: hiệu chỉnh họ sáu claim K thế nào khi metric/nguồn phụ thuộc? Đã mở [R stats4.6.0 p.adjust, Details](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/p.adjust.html), 19/11/2026: Holm cho strong FWER với p-values hợp lệ và không đòi independence; Hochberg cần điều kiện dependence. Vì cùng nguồn/metric, chọn Holm cho phụ lục H5; không suy Holm làm p-values sai trở thành đúng. Không lấy CI95 endpoints làm p-value hoặc sửa verdict prereg.

Đã đọc [Hall–Wilson, Biometrics47(2), 1991, §2 pp758–759](https://ruc-econometrics.weebly.com/uploads/2/3/3/8/23387606/two_guidelines_for_bootstrap_hypothesis_testing.pdf): phân bố bootstrap cho kiểm định phải phản ánh null; centered statistic và studentization có vai trò khác nhau. Áp dụng: với mean paired deltas có source rows, H5 dùng null-centered, studentized source bootstrap; cùng indices cho endpoints, không bootstrap cửa sổ. Receipt chỉ có CI endpoints không đủ; báo INCOMPLETE thay suy p.

H5 là hồi cứu sau kết quả K, không confirmatory FWER cho toàn lịch sử tìm kiếm. Cần khóa sáu family members, cách hợp nhất OR superiority/AND NI và missingness trước tính; FAD phi tuyến cần phân phối gốc và phép kiểm null phù hợp, không tự studentize bằng scalar nguồn. Đây là điểm chưa giải quyết trước prereg H5; không mở lại K để đổi kết luận.


## L2 bổ sung 2026-11-19T06:36:22.176180+00:00 — PR5 native coverage và MultiDiffusion gốc

Đã đọc exact PR5 helper/infer_single/inference_fullsong qua GitHub API và lưu full SHA tại `outputs/v30/provenance/upstream_pr5/readback.json`. PR vẫn open, headcdf43061f2474e54ec91bd0b4903eb3e5d15a229. Helper chia theo start<total; strict coverage stop trên30s vẫn cần hai chunks vì native chunk thiếu2040 so input. Đây là suy luận integer geometry của Codex, không quality measurement. H1 khóa alias P5K1=P5 ở miền này và không cắt input để tạo gain; H2 sẽ cần length grid độc lập. Câu hỏi còn mở: PR5 clock/carry geometry thay score trong common support bao nhiêu?

Đã mở [MultiDiffusion ICML2023 bản PMLR](https://proceedings.mlr.press/v202/bar-tal23a/bar-tal23a.pdf), §3 pp3–4, equations3–6/Algorithm1: tối ưu least-squares các crop updates từng denoising step; direct crops có nghiệm weighted average. Proposition3.1 đòi đúng marginal noise và zero objective, không unconditional quality guarantee. Phân biệt với waveform crossfade sau decode và policy quyết định số chunks. Không dùng paper ảnh để suy audio gain hoặc mở lại K7b.

L3 bổ sung: [MSR v1](https://arxiv.org/html/2505.21827v1), §4.3–5 đã đọc: per-stem heldout songs, synthetic degradations heuristic và single-stem models; author nhận metric disagreement/phase ambiguity. Đây không phải validation human-listening cho pseudo-stem của SC203. Không dùng kết quả VoiceFixer trong task có stem để nhận là baseline trực tiếp đủ cho mixture restoration.


## H2 — đọc nguồn duration trước census (2026-11-19T07:04:38.783495+00:00)

[FMA README](https://github.com/mdeff/fma/blob/607364e7d8263f890d23c838802f29637600611f/README.md), Data/Download, đã mở: metadata tracks.csv thuộc catalog106574 tracks; full track durations khác audio snippets30s của small/medium. Metadata archive có SHA1 tác giả công bố. Áp dụng: H2-G dùng census catalog và sensitivity±1s, không gọi mẫu đại diện mọi nhạc hoặc dùng geometry làm quality gain. src/v25/engine/core.py chunk_starts và exact PR5 helper cho hai clock riêng; không thay nominal stop bằng native coverage sau khi thấy kết quả. Grid chất lượng H2-Q khóa trong prereg trước đọc duration census.


## H5/H6 và review A — 19/11/2026

H5 đã khóa trước p mới: Bonferroni hai endpoint rồi Holm sáu target claims, bootstrap-t null-centered; báo riêng khỏi whole NI/FAD và verdict gốc. [Prereg](prereg/H5.md), [report](H5_REPORT.md). H6 đối chiếu REQUEST_v25j §4.8 với M1 receipt: detector freeze không phải G3/method freeze; gói F8 giữ trạng thái chưa executable.

D6 kiểm exact source1/6/13: DAC hop theo valid output nên input-window coverage chưa chứng minh redundant inference; decoder stable-audio anchor cuối chỉ chứng minh scope helper đó. D7 kiểm1/6/8: prior art separation→BSRNN có thật, universal non-use/licence chưa được chứng minh. D9 kiểm1/3/5 phát hiện nhầm PAM với Audiobox và Pearson với Spearman; Zimtohrli correlation đúng trong corpus nhỏ, chưa transfer validation. Các review có nguồn/version và một correction/file; không đổi test protocol hoặc gate.


## L5/H7 implementation đã đọc trước score — 19/11/2026

Đã mở source [Zimtohrli exact commit bca3c9c](https://github.com/google/zimtohrli/tree/bca3c9cdaa505b2c1c2c4ef083c514db9f5f1d94), cpp/zimt/{zimtohrli.h,zimtohrli.cc,pyohrli.py,pyohrli.cc,compare.cc}. C++ default full_scale_sine_db78.3 khác Python docstring80 và CLI flag80; H7 chọn native Python/C++78.3 tường minh trước outcome. Distance energy-matches spectrogram rồi DTW; CLI stereo dùng RMS distance kênh. Không gọi đây raw-clock metric hoặc predicted MOS người nghe. Highway gitlink và hai archive SHA đã khóa, không chạy metric tại Mac. H7 chỉ64 TRAIN output đã có, bootstrap source10000/seed20261119, whole/tail, ba contrasts cố định; mọi outcome secondary và không đổi verdict K/H1.

D10 mẫu8/2/4 đã kiểm: SaFa/FreeAudio có sliding-window evaluation và cross-view coherence; không nhận claim toàn literature chưa có đánh giá tail/boundary. Acoustic decay tails không tự là chunk cuối dư. [Review](D10_REVIEW.md) ghi chính xác phần đã mở, correction1/1.


## H3 — đọc source trước thiết kế và code, 2026-11-19T10:09:36.988569+00:00

Câu hỏi: input đã được chunk trước phủ đủ thì native loop/stitch còn làm gì? Đã mở exact archives/hash của [AudioSR pipeline](https://github.com/haoheliu/versatile_audio_super_resolution/blob/d312fbab9f0e94087d9f2802d03cf184353cc805/audiosr/pipeline.py), dòng205–333; [Resemble inference](https://github.com/resemble-ai/resemble-enhance/blob/8e978149bfe8abab3eb77d965d579a111afdb0ff/resemble_enhance/inference.py), inference_chunk/merge_chunks/inference; [Apollo](https://github.com/JusperLee/Apollo/blob/e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6/inference.py), chunk_starts/run_model. Hai positive dùng start<input_length; Apollo dùng coverage-aware while. Đây chỉ là source evidence, chưa quality. Resemble merge có branch first trước last nên singleton vẫn fadeout; khóa28s/15s/2s trước outcome để giữ hai retained chunks, không sửa nhánh đó. Đó là cấu hình low-level API, khác wrapper mặc định30s/1s; không claim defaults chung.

[Resemble model card exact revision](https://huggingface.co/ResembleAI/resemble-enhance/blob/4e3510ce4a8391159f665903544c5150bee7b2cb/README.md) đã mở: MIT, trained speech44.1kHz. H3 dùng music nên là domain shift, không validation native speech. Apollo source/weights CC-BY-SA4.0; AudioSR Apache2.0 pins giữ. Không copy kết luận bug từ D6 unverified rows. Import dependencies đọc từ source, không chạy model tại Mac.

AudioSR cost-r2 đã hoàn tất71.010110664s/chunk, reserved15315501056 trong actualT4 total15636037632bytes, chưa metric; thất bại là gate14GiB đã đặt trước. Theo v30§H3, nghiên cứu mới dùng actual-device fit gate, giữ lịch sử và không đổi precision/steps/chunk. Quota đã đọc lại ở h3_quota_before_prereg.json, không là reservation. Chưa biết effect tail/whole trên hai positive và không giả định fix sẽ WIN. [PreregH3](prereg/H3.md) khóa models/cohort/geometry/gates/seed trước compute.
# H4 — đọc cơ chế trước thiết kế, 19/11/2026 UTC

Câu hỏi: padding và carry ở chunk dư có thể thay đổi tail qua đường nào? [SonicMaster v5 §3.2, Long-Form Generation](https://arxiv.org/html/2508.03448v5) mô tả last10s conditioning và linear overlap-add; không coi đây là cơ chế mới do SC203 phát hiện. Đọc exact `model.py`/`core.py` trong package K1+ pilot đã commit, SHA lần lượt `874682816e536839b76b7ae893320d029a514264e3b868581bfab5ea8f5842d1` / `15dca85c0b26f72794f3c8730f1c60afd831ec7c2b7df5c0b617872d46e145eb`: chunk cuối input10s được pad zero thành30s; carry mã hóa last10s của decoded chunk trước. `inference_flow` reset seed mỗi call và None làm pooled-audio projection bằng0. Padding thay latent input; carry thay conditioning projection; overlap/clock tạo đường trộn chung.

Suy luận để kiểm, chưa là kết quả: loại zero continuation có thể giảm discontinuity hoặc chỉ tạo một continuation sai khác; bỏ carry có thể giảm ảnh hưởng output trước hoặc làm mất continuity hữu ích. Factorial pad×carry kiểm sensitivity có điều kiện của chính chunk cuối; không nhận dạng đầy đủ mọi nguyên nhân K1+ hoặc cơ chế bên trong VAE/transformer. Dùng lại saved first chunk cùng baseline đã có, chỉ sinh ba final chunks mới/source. Giữ nominal clock/overlap/clamp/seed; không đưa PR5 geometry vào factorial. Chưa biết chiều effect, tương tác, hay cách pad nào tốt hơn; không chọn từ test60, không fixture mới, không thay K.

## L1 follow-up 2026-11-19T17:15:09.434623+00:00 — public review chưa truy cập được

OpenReview forum r1etN1rtPB vẫn trả browser verification; endpoint public API `https://api.openreview.net/notes?forum=r1etN1rtPB&limit=1000` đọc trực tiếp trả HTTP403. [Receipt](../../outputs/v31/provenance/public_review_source_readback.json) giữ URL/status/hash; không có review-ID hoặc nội dung review được nhận. Giữ exclusions AGR47-C1, không trích ý kiến reviewer chưa đọc và không suy review không tồn tại. Guideline/paper đã mở tiếp tục là cơ sở framing; chưa cần nguồn này để chạy các prereg hiện hành. Không yêu cầu A sửa vòng2.

## L1 — review công khai đã đọc trực tiếp, 19/11/2026 17:25 UTC

Câu hỏi: reviewer có chấp nhận đóng góp kiểm toán thực nghiệm, và đòi giới hạn nào? Đã mở ba trang proceedings, HTTP200 và SHA ở [receipt](../../outputs/v31/provenance/public_reviews_verified.json); trang không hiển thị thời điểm riêng từng review, nên chỉ ghi năm hội nghị/paper ID/nhãn reviewer. Đây là nguồn tự tìm, không xác nhận những attribution OpenReview chưa đọc của AGR47.

- [Are GANs Created Equal?, NeurIPS2018, paper397](https://proceedings.neurips.cc/paper/2018/file/e46de7e1bcaaced9a54f1e9d0d2f800d-Reviews.html), R1/R2/R3 và cập nhật R2: R2 nhận giá trị của phương pháp so sánh, nhưng phản đối kết luận vượt một architecture; R1 hỏi định nghĩa compute budget và khả năng tái lập. Đây là ý kiến của các reviewer cụ thể, không tiêu chuẩn đủ để được nhận.
- [A Step Toward Quantifying Independently Reproducible ML Research, NeurIPS2019, paper2932](https://proceedings.neurips.cc/paper/2019/file/c429429bf1f2af051f2021dc92a8ebea-Reviews.html), R1/R2/R3: R1 coi dữ liệu thực nghiệm hữu ích dù sample bias; R2/R3 yêu cầu định nghĩa rõ thành công tái lập và mức gần của kết quả. Reviewers bất đồng về venue fit, không cho phép suy một nghiên cứu audit chắc được nhận.
- [NEXT, NIPS2015, paper1545](https://proceedings.neurips.cc/paper_files/paper/2015/file/89ae0fe22c47d374bc9350ef99e01685-Reviews.html), Assigned_Reviewer1–4 và Author Feedback: R1/R2 nghi ngờ novelty/generalisation; R3 công nhận hạ tầng hữu ích nhưng hỏi đóng góp nghiên cứu; R4 đánh giá cao thực nghiệm thật. Phản hồi tác giả là lập luận của tác giả, không đồng nhất quyết định reviewer.

Suy luận áp dụng của Codex: bài A phải trả lời một câu hỏi khoa học tái sử dụng được về stopping policy, có miền áp dụng và đối chứng, thay vì lấy quy mô hạ tầng làm đóng góp. Phân biệt rõ ba tầng: hash/metadata đúng; metric tái lập trong tolerance; và claim khoa học qua gate. Một source-bootstrap CI trong setup ghim không đo biến động giữa checkpoint, seed sinh hoặc quần thể nhạc khác. Bảng results phải giữ NULL/KILL/missingness, compute scope và các kết quả giới hạn khái quát hóa. H1–H4 đã có thiết kế phù hợp để kiểm những điểm này, nhưng chưa được gọi là đã trả lời khi aggregate chưa đủ.

Chưa biết: public review cụ thể của Implementation Matters/Clean-FID vẫn chưa đọc được; không nhập lời reviewer từ hai bài đó. Không C2 cho AGR47, không đổi cohort/gate hoặc phát sinh thí nghiệm để khớp một review lịch sử.


## L3 bổ sung — baseline MSR và resource thực mở, 19/11/2026 17:39 UTC

Câu hỏi: baseline nào có đủ mô tả để đối chiếu B, và đã có bằng chứng tái lập đến đâu? Đọc thêm [MSR v1 §4–5](https://arxiv.org/html/2505.21827v1#S4): U-Former được train85.000steps, tác giả báo khoảng24h trên mộtH20 với clip10s. Đây không là budget Oobleck/T4. Table1/§4.4 cho thấy kết quả waveform và mel khác nhau; VoiceFixer kém trong chính vocal task của paper. Không suy mọi speech model thất bại trên music hoặc lấy số này làm baseline SC203.

Đọc [README CUPAudioGroup tại commit3f397ce](https://github.com/xinghour/Music-source-restoration-CUPAudioGroup/blob/3f397ce126647abf25e55dc9f02b3c4fc9ddfe05/README.md) và hai launcher: tách source rồi BSRNN, môi trường riêng; launcher percussion đi MDX23C. Có bất nhất đường dẫn giữa README/scripts và giữa hai bước; chưa execute nên không gọi là lỗi runtime đã đo. Tree đầy đủ không có file tên licence; không nhận MIT toàn repository từ code upstream.

Hai model cards [UFormers](https://huggingface.co/yongyizang/MSR_UFormers/blob/ae66d47313592d1c1e1d1ff8c977dcae5a037e6a/README.md) và [MSRChallengeBaseline](https://huggingface.co/yongyizang/MSRChallengeBaseline/blob/e3d2e56b96ff861468492a0eac1b7694edb83a9d/README.md) đều khai báo Apache2.0; card baseline chỉ có metadata, các URL LICENSE tại pin trả404. Repo underscore trong paper cũng404. Đây là readback resource cụ thể, không xác nhận licence mọi checkpoint separator hoặc khả năng chạy T4. [Receipt HTTP/hash/revisions và phạm vi](../../outputs/v31/provenance/msr_resources_readback.json).

Áp dụng: giữ ensemble→targeted restoration là prior art gần, phân biệt U-Former paper gốc với BSRNN challenge; B cần comparator phù hợp target có true stems thay vì coi pseudo-stem metric tương đương. Chưa chọn B, chưa lấy weights/audio hoặc chạy baseline; design vẫn sau verdict test60. Chưa biết chi phí adaptation Oobleck, compatibility và hash của từng checkpoint sẽ dùng.

## L4 bổ sung — nguồn code và ngân sách decoder/postfilter, 19/11/2026 17:56 UTC

Câu hỏi: các tiền lệ có thật sự chứng minh một phép sửa decoder Oobleck nhỏ và rẻ không? [DisCoder v1](https://arxiv.org/html/2502.12759v1), III-A/IV-A/IV-C/IV-D, dùng mel→latent DAC với decoder mở khóa sau100ksteps; ablation500k và model chính2Msteps. Đây là vocoder được học cả encoder mới, không decoder-only Oobleck. [Code8aee1ee](https://github.com/ETH-DISCO/discoder/tree/8aee1ee82008d4ac48cce6df7a85c65f7d157581), configs/config_z.json và discoder/trainer.py: batch32, segment16384, unfreeze100000; n_epochs500000 là epochs, không bằng ngân sách500ksteps trong paper. LICENSE gốc ghiMIT; không suy điều khoản checkpoint. Chưa có GPU-hours hoặc VRAM T4 đã kiểm.

[FlowDec v1](https://arxiv.org/html/2503.01485v1), 3.3–3.4/4.1–4.2, học NDAC không adversarial rồi postfilter26M riêng; postfilter800kiterations/batch64/snippet2s. [Code26ec106](https://github.com/facebookresearch/FlowDec/tree/26ec106281f061a720e0399b0edfd3c3c020d7ab), README/config/global_defaults.yaml: code mẫu batch8/max_steps1M/devices1, datamodule chứa dummy paths; không coi default repo là reproduction nguyên cấu hình paper. README yêu cầu tự chuẩn bị cặp clean/codec output. Root LICENSE làCC-BY-NC4.0, README liệt kê điều khoản riêng của dependencies. Không tải weights/audio hoặc chạy code.

Rút ra cho SC203: adaptation và postfilter có prior art; “ít tham số hơn” hoặc sốsteps không chứng minh vừa quota hiện có. Muốn có ngân sách Oobleck cụ thể cần protocol/hardware riêng được khóa sau verdict test60. Hiện chỉ học nguồn, chưa chọn hướngB. [Receipt/hashes](../../outputs/v31/provenance/postfilter_resources_readback.json).

## L6 — phạm vi họ kiểm định sau H1/H7, 20/11/2026

Đọc lại [R stats4.6.0 p.adjust, Details](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/p.adjust.html): Holm không cần giả định độc lập giữa các phép kiểm; Hochberg/Hommel có điều kiện phụ thuộc, còn BH/BY nhắm FDR. Không chọn phương pháp hiệu chỉnh theo số rejection. Nguồn này mô tả thủ tục p-value, không xác nhận calibration bootstrap-t hoặc toàn lịch sử selection của SC203.

Đối chiếu prereg/code (suy luận của Codex): H5 chỉ gồm sáu claim target-superiority, mỗi claim đã Bonferroni hai endpoint. Whole NI/FAD là thành phần khác của WIN, nên bốn target qua Holm không tự xác lập FWER cho toàn composite. H4 có sáu primary endpoints raw (P/C/I×PQ/ViSQOL), adjusted quantiles0.05/12 và1−0.05/12; aligned là điều kiện đồng dấu bổ sung, không12 replication. H7 có12 đối chiếu dấu nhưng cùng64 nguồn/output và chỉ descriptive. H1/H2/H3 CIs giữ pointwise. Không tính lại p/CI, đổi họ hoặc gate; chưa biết finite-sample coverage/selection calibration cho các dữ liệu này.


## L5/L6 — FAD cohort nhỏ và số draws, 20/11/2026

Câu hỏi: cùng16 nguồn và10000 paired draws có loại bias của FAD không? [Gui et al., v2 ngày05/03/2024](https://arxiv.org/html/2311.01616v2), §3.3, cho thấy bias thay theo model/embedding; FAD∞ ngoại suy theo số embedding frames. §4.4 kiểm per-song Pearson riêng từng testset, không xác nhận CI cho cohort FAD16. [Chong–Forsyth, CVPR2020, Abstract](https://openaccess.thecvf.com/content_CVPR_2020/html/Chong_Effectively_Unbiased_FID_and_Inception_Score_and_Where_to_Find_CVPR_2020_paper.html) chỉ ra cùng sample count không tự loại bias phụ thuộc generator của FID.

Suy luận cho SC203: paired draws giữ ghép nguồn, nhưng resample cùng cỡ cohort không phải phép ngoại suy FAD∞ hoặc chứng minh bias của hai arm triệt tiêu. Giữ finite_sample_bias_removed=false; không biến10000 draws thành10000 nguồn. H2/H3 dùng FAD trong NI đã khóa; H4 chỉ descriptive. Không đổi estimator/margin, thêm metric hoặc chạy lại. Chưa biết mức bias của chênh FAD và coverage thực của CI trên các cohort này. [Nguồn đã mở và hashes](../../outputs/v31/provenance/fad_bias_source_readback_20261119T182619Z.json); direct HTTP200 cho hai trang, không tải audio hoặc execute statistics.
