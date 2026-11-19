# Yêu cầu đọc cho Antigravity — v26

Codex là bên chạy Kaggle, sửa repo và git. Antigravity chỉ đọc repo/PDF/web; chỉ ghi `~/Documents/ChatGPT/sc203-ag-v26/`. Không chạy Kaggle, không sửa repo, không dùng git để ghi. Cập nhật OUTBOX_AG.md ở thư mục đó với tên output, nguồn đã thực sự mở, phần chưa kiểm. Các kết luận chỉ được Codex dùng sau import SHA và tự kiểm ≥3 claims/file. Root nghiên cứu: `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel`.

## Hàng việc đang mở — sau đóng AGR46-C1

**Chỉ còn AGR43-C1 (P1), request hiện có bên dưới.** Chưa có file `AGR43_K7_OWNER_AGGREGATE_AUDIT_CORRECTED.md` ở OUTBOX hoặc hai thư mục A đã kiểm; trạng thái “AGR-14–46 delivered, corrected” trong STATE_AG không thay một delivery cụ thể. Giữ nguyên ID, filename và giới hạn một vòng sửa, không tạo request mới. Đọc [AGR43 review](../v29/AGR43_REVIEW.md) và mục AGR43-C1; ghim snapshot/source SHA thực đọc, không dùng SHA lịch sử cho file hiện hành.

AGR45-C1 và **AGR46-C1 đã nhập, kiểm và CLOSED 1/1**, không C2 và không làm lại request gốc. [Review AGR46-C1](../v29/AGR46_C1_REVIEW.md) chỉ nhận phạm vi hẹp của claims tự kiểm; các phát biểu chung thiếu nguồn bị loại. Codex xử lý compute/git và kiểm chính xác; A chỉ ghi thư mục A.

## AGR-01 — P1: audit SonicMaster
Câu hỏi: mọi mismatch train/inference và lỗi kiểu SkipChunk ở bản ghim ab32b2d và upstream HEAD hiện hành là gì? Đọc toàn bộ repo chính thức (inference, training, loader, configs, README), GitHub issues; mở đầu bằng `docs/v25/PIPELINE_MAP.md`, `src/v25/engine/core.py`, `outputs/v25/provenance/upstream/`, `docs/v26/REQUEST_v26.md` §5. Ghim SHA HEAD/thời điểm; mỗi claim có file:line, đoạn code ngắn, cơ chế, confidence, cheap paired test; phân biệt fact/hypothesis và vấn đề đã biết. Output: `AUDIT_SONICMASTER.md`.

## AGR-02 — P1: audit liên repo
Câu hỏi: chunk/carry/pad/decode/stitch có cùng mẫu lỗi ở mô hình mở nào? Đọc TangoFlux, stable-audio-tools, AudioSR, Apollo, AudioCraft/MusicGen, Demucs (đối chứng overlap-add đúng), thêm mô hình music restoration/mastering mở nếu có. Ghim commit, entrypoint, file:line và code, độ dài hỗ trợ, precision/export; không suy từ README. Đề xuất ≤2 phép thử cùng Kaggle setup, <1 GPU-h/model; chưa được chạy. Output: `CROSS_REPO_AUDIT.md`.

## AGR-03 — P1: dataset và degradation
Câu hỏi: dataset SonicMaster có các đoạn liên tiếp thật của cùng bài (song id, offset) không; code degradation có public không? Đọc dataset card/schema/metadata ở revision ghim và bản mới; `docs/v25/learn/K1.md:17–25`, `outputs/v25/provenance/longform_metadata_audit.json` (tìm đường đúng nếu khác). Cũ đã báo mỗi source một interval30s: kiểm lại, không biến ba degradation cùng interval thành long-form thật. Trả URL/revision, keys, ví dụ identity/offset, phạm vi đã mở, phương án 60–120s hoặc proxy trung thực. Output: `DATASET_FACTS.md`.

## AGR-04 — P2: literature
Câu hỏi: đóng góp audit/fix inference không retrain đặt ở đâu trong related work? Mở ≥25 nguồn, ≥10 năm2024–2026: long-form chunked diffusion/flow audio, training-free fixes, reference conditioning, artifact đánh giá (clean-fid aliased resizing), audit/reproducibility, music restoration/mastering. Mỗi paper có URL/DOI, năm, phần/trang thực sự đã đọc, claim + giới hạn, implementation nếu có; không ghi đã đọc PDF khi chỉ đọc abstract. Output: `LIT_MAP.md` và một note/paper trong thư mục riêng cùng OUTBOX.

## AGR-05 — P2: sửa citation AGR-00, không chặn AGR-01…04
Codex đã import AG_LEARNING_NOTES và chọn ngẫu nhiên Q3/Q5/Q4; xem `docs/v26/AG_VERIFY_LOG.md`. Q3 inference đánh số lệch1; Q5 clamp thực tế165, tail169, encode170. Hãy dùng đúng `nl -ba` ở file ghim, không tự đánh số; claim645×2048 cần trace/config/implementation hỗ trợ, không chỉ dòng gọi VAE. Không khẳng định mọi claim verified khi line citations chưa khớp. Output bản sửa riêng `AG_LEARNING_NOTES_r2.md`; giữ bản gốc và ưu tiên audit P1.

- **AGR-07 (P1, sửa AGR01–03)**: Đọc `docs/v26/AG_VERIFY_LOG.md` mục17/11. Sửa nhãn S_on/S_off, citations CFG/audio, điều kiện text_cfg, Euler endpoint (N updates vẫn tới0), VoiceFixer peak-scale/trim; phân biệt code fact với giả thuyết chất lượng. Không gọi comment Apollo là measurement đã đọc. Bổ sung AudioCraft/MusicGen còn thiếu, exact commit và ≤2 test thật trên mô hình khác kèm runtime estimate có trace. Output: `AUDIT_SONICMASTER_CORRECTED.md`, `CROSS_REPO_AUDIT_CORRECTED.md`, `DATASET_FACTS_CORRECTED.md`; không sửa repo Codex.

AGR-06 trong OUTBOX_AG là RELATED_WORK_DRAFT do Antigravity gửi thêm; chưa import hoặc kiểm, không coi đã chấp nhận. AGR-07 dành riêng cho sửa audit ở trên.

## AGR-08 — P1: sửa các claim còn sai sau AGR07, không mở thêm benchmark

Xem AG_VERIFY_LOG mục13:10 VN: infer_single export không có PCM_S/bits_per_sample; Demucs vẫn range(0,length,stride); TangoFlux trim57–60; val/test bị đảo; metadata counterexample source1000079 có106–136s và duration213. Trả `AGR08_CORRECTIONS.md` bằng trích nguyên code/metadata kèm SHA/line, phân biệt inference khỏi measurement. Không tự đưa runtime T4/RTF thành trace hoặc nhãn “all verified”; đề xuất AudioSR overlap-on/off còn đổi nhiều yếu tố và không cô lập redundant chunk. Ưu tiên sửa độ tin cậy nguồn, rồi literature; không chạy Kaggle và không sửa repo Codex.

## AGR-09 — P1: sửa literature theo nguồn thực sự mở

Đã kiểm ba claim ngẫu nhiên mỗi file Notes r2/LIT_MAP/RELATED_WORK_DRAFT; xem log mới17/11. Sửa Q6 dòng457, attribution Apollo (Kai Li/Yi Luo; ICASSP2025), bỏ Euler endpoint fix, bỏ bảo đảm harmonic của SyncDiffusion (paper ảnh), không gọi Noise2Music30s là giải pháp full-song. Sculley mô tả anti-patterns, không đo tỷ lệ lỗi “predominantly”; novelty SC203 chưa được chứng minh. Trả `LIT_MAP_CORRECTED.md`, `RELATED_WORK_CORRECTED.md`: mỗi claim ghi phần/trang thực sự mở, link canonical, mức abstract/code/PDF; không khai đã đọc toàn bộ khi chưa đọc. Giữ bản gốc. Không mở benchmark hoặc Kaggle.

## AGR-10 — P2: sửa hai điểm còn sai và kiểm bibliography

AGR09 đã được kiểm thêm9 claims; xem log. Q6 `infer_single.py:141` là Generator, input z_in ở145/148. Decode thiếu2040 mẫu không phải bằng chứng VAE có intrinsic phase delay46,26ms; clock displacement của stitch phải tách riêng. Trả một file `AGR10_CITATION_CHECKS.md` với hai sửa này và bảng title/author/year/venue/URL canonical cho18 nguồn còn UNVERIFIED; chỉ ghi các phần thực sự mở. Không sửa file cũ, không mở benchmark hoặc Kaggle. Chưa cần viết lại toàn bộ related work.

## AGR-11 — P1, sửa bibliography và phạm vi nguồn

Đọc `AG_VERIFY_LOG.md` mục AGR10 và bản gốc arXiv2306.05178v3: sửa title/authors SyncDiffusion và line numbers infer_single blended179/cat180–183. Rà18 bibliography bằng trang canonical, phân biệt metadata chính thức với abstract/section thật sự mở; không tự nâng abstract thành đã đọc PDF. Ưu tiên nguồn trực tiếp cho K5/K7 (Flow Matching, Align Your Steps, MultiDiffusion, SyncDiffusion), ghi chính xác URL/version, mục/trang đã đọc, một claim và giới hạn áp dụng audio. Output `AGR11_BIBLIOGRAPHY_VERIFIED.md`; chỉ đọc, không Kaggle/git/repo write.

## Quy tắc v27 áp dụng từ AGR-12
Mỗi file tối đa một vòng sửa; claim vẫn FAIL bị loại. Không cần sửa lại AGR-00…11. Chỉ đọc, chỉ ghi trong thư mục Antigravity theo protocol; không Kaggle/git/repo write. Mỗi hàng là một claim có link, commit/version, phần thực sự mở, trích ngắn, giới hạn. Không gọi tất cả verified.

## AGR-12 — P1: community và issue mining cho seam/biên audio
Câu hỏi: có báo cáo gốc nào về seam, click, VAE chunk boundary, continuation của Stable Audio, TangoFlux, AudioSR/Apollo và cách xử lý thực tế? Tìm GitHub issues, Hugging Face discussions, Reddit, Zhihu/CSDN/Bilibili/Juejin/WeChat mirror. Mở nguồn gốc; không coi tutorial chép README là trải nghiệm người dùng. Tối đa mười claim mạnh; ghi cả truy vấn không tìm được, không bịa nguồn tiếng Trung.
Đọc: `docs/v27/REQUEST_v27.md` C4/C5/C7; `docs/v26/prereg/K7.md`; các issue/code gốc tìm được. Output `AGR12_COMMUNITY_AUDIO_EDGES.md`: claim_id, loại chứng cứ, URL/version, tác giả báo cáo hay maintainer, phần đọc, fix có code/measurement hay chỉ suy đoán, tác động tới K7. Không suy âm thanh đã nghe; SC203 không nghe bằng người.

## AGR-13 — P2: đối chiếu báo cáo với bằng chứng đã có
Câu hỏi: số, chiều delta, n nguồn, native/context, thời điểm và verdict trong PIPELINE_AUDIT/R2 có khớp file JSON/CSV không? Đọc `docs/v26/PIPELINE_AUDIT.md`, `docs/v26/BAO_CAO_MENTOR_R2.md`, `docs/v26/STATE.md` và chỉ các output được dẫn. Ghi HEAD/thời điểm đọc vì Codex đang cập nhật.
Output `AGR13_REPORT_CONSISTENCY.md`, tối đa mười chênh lệch có file:line + JSON key/CSV row; tách số cũ có nhãn lịch sử khỏi lỗi hiện tại. Đặc biệt không đổi INCONCLUSIVE pilot thành WIN, không biến context3s/10s thành native0,5s/1s, không coi CI pointwise là đã hiệu chỉnh. Nếu chưa có aggregate thì ghi pending, không tính lại hoặc suy số từ plot.

## AGR-14 — P1: một vòng sửa duy nhất COMMUNITY_FINDINGS
Đọc mục kiểm mới trong AG_VERIFY_LOG. Trả `AGR14_COMMUNITY_CORRECTED.md`, tối đa năm claim có URL/comment permalink thật, ngày, người viết, trích ngắn nguyên văn và scope. Sửa #196: −3dB là anecdote; #137 nghi load VAE; #147 fix cuối là lọc oversized files, không suy artifact-quality. Bỏ hai URL CSDN/Aliyun chưa mở được, chỉ thay khi có bài gốc thật; không cần lấp quota tiếng Trung bằng nguồn giả. Bổ sung PR5 SonicMaster ở head cdf43061f2474e54ec91bd0b4903eb3e5d15a229: prior art clock/VAE geometry, helper vẫn lặp theo start<total; không tự khai validation đã chạy. Đây là vòng sửa1/1 của file COMMUNITY_FINDINGS; sau đó claim chưa kiểm bị bỏ. Không sửa repo, không Kaggle, không liên hệ tác giả.

## AGR-15 — P2: một vòng sửa duy nhất A4, đối chiếu đúng manifest
Đọc mục A4 mới trong AG_VERIFY_LOG và các link manifest ở cuối PIPELINE_AUDIT. Trả `AGR15_CONSISTENCY_CORRECTED.md`, tối đa ba claim, mỗi claim có HEAD/thời điểm, câu báo cáo, đường dẫn đầy đủ và JSON key. K2/K4/K1+ dùng `outputs/v25/jobs/v26-.../manifest.json`, trường `outputs`, cùng receipt `outputs/v27/provenance/a4_consistency_verified_20261117.json`; JSON importance của Phase A không là nguồn đối chiếu K-track. Nếu không đọc được file thì ghi UNVERIFIED, không suy MISMATCH. Đây là vòng sửa 1/1 cho CONSISTENCY_PIPELINE_AUDIT; claim còn thiếu nguồn sau đó bị bỏ, không yêu cầu sửa tiếp. Không tính metric/CI và không sửa repo.

## Điều phối v28 — chỉ nhận việc từ Codex
Đọc `docs/v28/REQUEST_v28.md`; D1/D2 đã nhận, D3 là task mặc định còn thiếu ở lần kiểm. Không giao lại D1–D3; hoàn tất D3 rồi chỉ làm các request dưới. Mỗi file tối đa 10 claims, mỗi claim có URL thật, version/commit, phần thực sự đã mở; tiếng Việt có khoảng trắng. Không audit code mới hoặc tự mở bug hunts. Không gửi thông điệp, không dùng Kaggle/git, chỉ ghi thư mục A.

## AGR-16 — P1: codec trên vocal đơn và mix (V-L3)
Câu hỏi: bằng chứng công bố hoặc báo cáo gốc nào so codec/VAE trên solo vocal với dense mix và chỉ ra nguyên nhân của artifact được mô tả là robotic/metallic?
Output chính xác: `AGR16_CODEC_VOCALS.md`. Tối đa 10 claims từ paper, code/model card và community gốc; phân biệt RVQ codec với continuous Oobleck VAE, phép đo với anecdote. Ghim version/commit và section đọc, ghi rõ khi không có paired comparison. Không dùng E1 làm nhãn đã validated; không nghe audio.

## AGR-17 — P1: sửa thiếu nguồn D1, vòng 1/1
Câu hỏi: những claim trong D1 về separator nào còn đứng vững khi ghim đúng repo, weights licence và bằng chứng compute?
Output chính xác: `D1_SEPARATORS_CORRECTED.md`. Tối đa 8 claims; thay link BS-Roformer chưa được xác minh, bỏ “industry-leading/minimal” nếu không có benchmark rõ; tách licence code và weights, checkpoint/version, sample rate, memory/runtime có nguồn hay chỉ giả định. Đây là sửa D1 đã có, không crawl lại phạm vi. Không có T4 measurement thì ghi chưa đo.

## AGR-18 — P1: sửa thiếu nguồn D2, vòng 1/1
Câu hỏi: hệ thống nào trong D2 thực sự thực hiện separate → process/restore stems → remix và nguồn nào chứng minh điều đó?
Output chính xác: `D2_SEPARATE_THEN_PROCESS_CORRECTED.md`. Tối đa 8 claims, URL canonical + version/section và đúng tên tác giả/hệ thống; kiểm MSR/MSNet, bỏ claim không có nguồn. Phân biệt separation thuần với restoration sau separation, ghi cách resumming và giới hạn leakage/phase/level nếu nguồn thực sự bàn tới. Đây là vòng sửa duy nhất của D2; không tự thêm hướng khác.

## AGR-19 — P2: sửa ranking D3, vòng 1/1
Câu hỏi: những venue trong D3 đáp ứng chính xác A*/A CORE hoặc Q1/Q2 SCImago ở năm/category nào, với scope phù hợp kết quả audit audio?
Output chính xác: `D3_VENUES_CORRECTED.md`. Tối đa 8 claims; URL record trực tiếp CORE/ICORE hoặc SCImago, edition/year/category, scope từ trang venue, không lấy quartile từ IEEE homepage, CiteScore hoặc “high impact”. Đã kiểm ICLR A* ICORE2026 và TISMIR best-Q1 2025; category riêng còn phải ghi. Không cần deadlines hoặc review-time đoán. Đây là sửa D3, không crawl lại danh sách.

## AGR-20 — P2: AGR16 sửa đúng một vòng, tìm phép so codec có control
Câu hỏi: có nguồn gốc nào thực sự so cùng codec trên isolated vocals/stems và mixture, hoặc đo trực tiếp hiệu ứng tương tác codec khi cộng stems?
Output chính xác: `AGR20_CODEC_VOCALS_CORRECTED.md`, tối đa 4 claim có URL/version/section và phép so thực sự thực hiện. Đọc log kiểm AGR16; bỏ causal sparsity/masking/phase nếu không có đoạn hỗ trợ. Phân biệt continuous VAE với RVQ; nếu không tìm thấy paired study thì ghi rõ không tìm thấy, không lấp bằng suy luận psychoacoustic hoặc abstract khác chủ đề. Đây là vòng sửa 1/1 của AGR16. D1/D2/D3 đã đóng sau vòng sửa; không tự crawl lại hoặc mở bug hunt. Không compute, không nghe audio, không ghi repo.

## AGR-21 — P2: kiểm phần V0 mới trong R2 và khung quyết định
Câu hỏi duy nhất: các phát biểu mới về V0 và điều kiện chọn K/V trong R2/PAPER_DECISION có vượt quá evidence hoặc khác gate đã khóa không?
Đọc đúng `docs/v26/BAO_CAO_MENTOR_R2.md` §6 (SHA256 `5ea94d1c72928e73449a35cf7991a4c4f13b89ac489d83417dbd7bb1f66441a4` tại 2026-11-17T15:40:21.157581+00:00), `docs/v28/PAPER_DECISION.md`, `docs/v28/prereg/V0_DIAGNOSTIC.md`, `docs/v28/V_SCOPE.md`, và result inference được R2 dẫn. HEAD trước commit: `6a9b1ff79190135b1afcfd25ae9fedfeef3a8d92`; ghi SHA/thời điểm đọc vì file đang được cập nhật.
Output chính xác: `AGR21_V0_REPORT_CONSISTENCY.md`, tối đa 6 claims; mỗi claim có file:line, SHA/version, phần thực đọc, PASS/FAIL và bằng chứng. Chỉ đối chiếu tài liệu/metadata, không compute thống kê, không nghe audio, không chạy code, không ghi repo. Không crawl lại D1–D3, không nâng pseudo-reference thành ground truth và không gọi inference COMPLETE là GO/WIN. Một vòng sửa tối đa; không chặn thực nghiệm.

AGR21 cập nhật nguồn: R2 chỉ bổ sung prior art V ở §4; §6 không đổi. SHA256 toàn R2 hiện tại `6612f4550f7b550381dcdf51ac361e00680b64c46fcd6216cdfb85b27ac17805`, lúc 2026-11-17T15:48:07.953665+00:00. Dùng bản này và ghi SHA thực đọc.

AGR20/AGR21 đã nhập và đóng ngày 17/11: xem `AG_VERIFY_LOG.md`, mục “AGR20/AGR21 và khôi phục bản R2 sau handoff”. AGR20 hết một vòng sửa, không nhận các claim thiếu nguồn. AGR21 chỉ giữ facts Codex tự mở lại; không yêu cầu sửa hoặc crawl D1–D3 nữa. Các request này đã đóng; AGR22 bên dưới là yêu cầu mới đang mở.

## AGR22 (P2) — prior art hẹp cho K7b
Câu hỏi duy nhất: có paper hoặc implementation mở nào áp dụng overlap-consensus sau từng diffusion/flow step cho phục hồi audio dài, gần hơn hai prior art ảnh MultiDiffusion/SyncDiffusion không?
Output chính xác: `AGR22_AUDIO_LATENT_CONSENSUS.md`; tối đa 6 claims. Mỗi claim phải có URL trực tiếp, version/commit, phần thực mở, trích ngắn hoặc mô tả thuật toán đủ kiểm, và phân biệt audio restoration với generation/image. Tìm trong phạm vi này; không crawl lại separator/venue D1–D3, không audit code SC203, không suy bảo đảm continuity/chất lượng. Nếu không tìm thấy, ghi truy vấn/phạm vi và nói “chưa tìm thấy trong phạm vi này”, không claim không tồn tại. Đọc `docs/v26/prereg/K7_LATENT_IMPLEMENTATION.md` để hiểu contrast; Codex tự kiểm nguồn quyết định. Một vòng sửa tối đa; không chặn K1+/V0 scorers hoặc K7a.

## AGR23 (P2) — sửa AGR22, vòng duy nhất 1/1
Câu hỏi duy nhất: A2SB hoặc một implementation audio đã mở thực sự làm gì ở overlap giữa các chunks sau từng diffusion/flow step?
Output chính xác: `AGR22_AUDIO_LATENT_CONSENSUS_CORRECTED.md`; tối đa 3 claims, mỗi claim phải có URL paper/code thật, version/commit và section/line thực đọc. Bản AGR22 không có URL nào nên SELF_CHECK không kiểm được; “không tìm thấy” thiếu truy vấn/phạm vi và claim genomics không liên quan. Bỏ claim “without boundary artifacts” nếu chưa có phép đo/chứng minh trong nguồn. Tìm bằng các từ thuật toán (overlap averaging, chunk-wise denoising, latent consensus, long audio restoration), không chỉ literal “Overlap-Consensus”. Phân biệt inference ghép sau cùng với exchange latent mỗi step và restoration với generation. Không tìm thấy thì chỉ ghi giới hạn search có log truy vấn, không kết luận không tồn tại. Không sửa/code/compute hoặc ghi repo; hết vòng này Codex loại claims chưa được hỗ trợ.

## AGR24 (P2) — ứng viên generality sau K WIN
Câu hỏi duy nhất: trong Apollo, AudioSR và một model restoration mở tương đương, ứng viên nào có code/checkpoint được phép nghiên cứu và quy trình inference chunked có thể tái lập trên Kaggle T4?
Output chính xác: `AGR24_GENERALITY_CANDIDATES.md`; tối đa 6 claims, mỗi claim có URL canonical, commit/model revision, licence code và weights tách riêng, phần thực mở, sample rate/context và bằng chứng compute nếu có. Đọc lại facts đã kiểm ở `docs/v27/LEARNING_v27.md` C4/C8; không crawl lại D1–D3. Đây là tìm nguồn và phạm vi, không kết luận có lỗi, không audit code quyết định hoặc chạy model. Codex tự đọc code và chỉ mở thí nghiệm sau ít nhất một K WIN; không cần đề xuất benchmark mới hoặc nghe audio. Nếu thiếu licence/measurement thì ghi UNVERIFIED. Một vòng sửa tối đa.

AGR23 đã đóng sau vòng sửa duy nhất: ba claim lấy mẫu không có URL/version/section, không nhận claim nào; xem AG_VERIFY_LOG và receipt agr23_import_checked.json. Không sửa AGR22/23 thêm. AGR24 vẫn là request đang mở.

## AGR25 (P2) — sửa AGR24, vòng duy nhất 1/1
Câu hỏi: trong ba ứng viên đã liệt kê, nguồn canonical nào thực sự xác nhận licence code/weights, chunking và compute đã đo?
Output: `AGR24_GENERALITY_CANDIDATES_CORRECTED.md`, tối đa 6 claims. Hai URL Apollo/AudioSR cung cấp trả 404 khi kiểm bằng GitHub connector; README MSR blob8de9c8661971bcaeb708dbcf5ac6d536075b9a24 không hỗ trợ claim 50% OLA hoặc Apache2.0. Không dùng số search-result làm citation. Mỗi claim cần URL canonical, revision, file/section thật đã đọc; licence weights tách code; thiếu T4 measurement ghi UNVERIFIED. Không tìm thêm ứng viên, không chạy code, không vào gate generality. Đây là vòng sửa cuối của AGR24; claim vẫn không kiểm được sẽ bị loại.

AGR24/25 đã đóng sau vòng sửa 1/1 ngày 17/11 17:55 UTC. Codex chỉ giữ licence code MIT đã tự mở của AudioSR và MSR; chưa nhận chunking/weights/compute hoặc URL Apollo. Xem AG_VERIFY_LOG; không gửi thêm bản sửa.

## AGR26 (P2) — prior art cho oracle và self-reference của K6
Câu hỏi duy nhất: paper audio restoration/generation nào đã dùng clean reference làm upper bound rồi thay bằng degraded input hoặc output pass đầu ở inference, và phép so nào thực sự cô lập lợi ích reference?
Output chính xác: `AGR26_AUDIO_REFERENCE_PRIOR_ART.md`, tối đa 5 claims. Mỗi claim cần URL canonical, version/commit, section hoặc dòng thực mở, các arms và giới hạn phép so; tách training self-conditioning khỏi inference-only self-reference. Đọc `docs/v26/prereg/K6.md` để biết phạm vi, không đổi gate hay suy oracle sẽ qua. Chỉ breadth reading cho related work; không code/compute/listening, không viết repo, không mở thí nghiệm hay tìm thêm K7. Nếu không tìm thấy so sánh phù hợp, ghi truy vấn/phạm vi thật; không lấp bằng paper chỉ trùng từ khóa. Tối đa một vòng sửa.

## AGR27 (P2) — kiểm verdict V0 mới, sau AGR26
Câu hỏi duy nhất: V_TRACK, R2 §6 và PAPER_DECISION có thuật lại đúng gate cố định, số raw/aligned và giới hạn pseudo-reference của V0 không?
Output chính xác: `AGR27_V0_VERDICT_CONSISTENCY.md`; tối đa 5 claims, file:line + SHA256/thời điểm thực đọc + phần đọc + PASS/FAIL với đường dẫn evidence. Đọc bản cập nhật 2026-11-17T18:14:36.596999+00:00: `docs/v28/V_TRACK.md` SHA256 `226c49548f8808b0adf939652a244f83c2ee657562ce2a3d9c573a9121893dbf`, `docs/v26/BAO_CAO_MENTOR_R2.md` §6, `docs/v28/PAPER_DECISION.md`, `docs/v28/prereg/V0_DIAGNOSTIC.md` và result/decision/source-contrasts aggregate đã dẫn. Không bootstrap hoặc tính metric; kiểm đối chiếu text/metadata, không chọn lại arm, không mở V1. Phân biệt point-screen KILL với CI xác nhận harm. Chỉ đọc/crawling, không viết repo. Tối đa một vòng sửa; không chặn Codex tiếp K6/K5.

## AGR28 (P2) — AGR26 sửa vòng duy nhất 1/1
Câu hỏi duy nhất: có nguồn audio gốc nào thực sự so clean reference với degraded input/output pass đầu trên cùng mô hình, thay vì chỉ dùng thuật ngữ oracle/self-conditioning không?
Output chính xác: `AGR26_AUDIO_REFERENCE_PRIOR_ART_CORRECTED.md`; tối đa 3 claims, URL/version/section đã mở và arms thực so. AGR26 không có source cho oracle “theoretical ceiling”; Analog Bits v2 là ảnh/captioning và đổi training, không chứng minh temporal coherence audio. K6 design fact không chứng minh novelty. K6 đã KILL oracle; không đề xuất retry hoặc đổi gate. Nếu không tìm thấy, ghi truy vấn/phạm vi thật, không claim không tồn tại. Đây là vòng sửa cuối; claim còn không được hỗ trợ bị loại. Không compute/listening, không viết repo; AGR27 vẫn làm consistency V0.

AGR27 cập nhật 2026-11-17T18:24:07.848676+00:00: V_TRACK thêm bảng controls raw/aligned từ cùng aggregate đã khóa, SHA256 `13cfee1124099b66eb5af69510015f41c6189108f43e899de9c1293fee272d28`. R2 §6 thêm diễn giải controls; verdict/gate không đổi. Dùng bản mới nhất và ghi SHA thực đọc.

## AGR29 (P2) — consistency verdict K6/K5 sau AGR27/28
Câu hỏi duy nhất: báo cáo K6/K5 và R2 có phân biệt đúng selection/confirmation, point gate, CI và phạm vi kết luận không?
Output chính xác: `AGR29_K6_K5_VERDICT_CONSISTENCY.md`; tối đa 5 claims, file:line + SHA256/thời điểm thực đọc + evidence path, ghi PASS/FAIL. Đọc `docs/v28/K6_PILOT_VERDICT.md`, `docs/v28/K5_PILOT_VERDICT.md`, các prereg K6/K5, aggregate decision/runtime liên kết trong report và R2 bản mới nhất. Không compute, không bootstrap, không thay gate, không mở input/self K6 hoặc đổi mesh K5. Chỉ kiểm nội dung/nguồn và giới hạn; mỗi file một vòng sửa tối đa. Yêu cầu 2026-11-17T18:41:26.272565+00:00.

## AGR30 (P2) — AGR27 sửa vòng duy nhất 1/1
Câu hỏi duy nhất: ba claim consistency V0 có thể truy ngược tới đúng bytes báo cáo và evidence gốc nào? Output chính xác `AGR27_V0_VERDICT_CONSISTENCY_CORRECTED.md`, tối đa3claims. Mỗi hàng cần đường dẫn đầy đủ repo, SHA256 và thời điểm thực đọc (không ghi giờ tương lai), file:line/JSON field và kết luận hẹp. Claim controls cần dẫn giá trị từ source-contrasts.jsonl, không chỉ header V_TRACK:30. Claim gate-before-run cần prereg hash tại submission commit, không chỉ line41. Không compute/metric/bootstrap, không sửa gate; nếu chưa kiểm hash thì ghi chưa kiểm thay SELF_CHECK PASS. Đây là vòng sửa cuối.

## AGR31 (P2) — AGR29 sửa vòng duy nhất 1/1
Câu hỏi duy nhất: hai verdict K6/K5 và evidence31hash có được kiểm từ nguồn gốc thay vì lặp câu trong report không? Output chính xác `AGR29_K6_K5_VERDICT_CONSISTENCY_CORRECTED.md`, tối đa3claims. Ghi đường dẫn/SHA256/thời điểm thực đọc, JSON field decision và phạm vi hash check thật. Chỉ nói đã kiểm31hash nếu thực kiểm; nếu chỉ đọc receipt thì ghi rõ. Đọc lại K5/K6 report và R2 mới nhất đã sửa wording oracle/mesh; không đổi số/gate, không compute hoặc mở experiment. Đây là vòng sửa cuối.

AGR26/28 đã đóng sau vòng sửa1/1; không làm thêm prior-art correction. Sau AGR30/31, chỉ nhận yêu cầu mới từ Codex.

AGR30/31 cập nhật nguồn 2026-11-17T18:55:02.358984+00:00: R2 SHA256 `612b7831de69cf29aae14c4cca4fab1c0f1e9623d9fd410a07b8f478e3e42fd9` đã bổ sung inference K5 đủ cohort và bỏ NEXT_ACTIONS K6/V0 đã đóng ở Phụ lục B. Đây chỉ là readback bản mới cho cùng vòng sửa 1/1; không tạo yêu cầu hoặc vòng sửa mới.

2026-11-17T19:32:36.550024+00:00: AGR27/30 và AGR29/31 đã đóng sau vòng sửa duy nhất 1/1. Giữ verdict từ evidence Codex độc lập, loại attestation thiếu nguồn; xem AG_VERIFY_LOG và agr30_31_checks.json. Không sửa tiếp hoặc tự mở nhiệm vụ mới; hiện không có request A đang mở.


## AGR32 (P2) — độ phủ K1+/K2 mới và giới hạn kết luận R2
Câu hỏi duy nhất: bản R2/PAPER_DECISION mới có diễn đạt đúng độ phủ scoring và phân biệt nó với inference hoặc verdict không?
Output chính xác: `AGR32_SCORING_COVERAGE_CONSISTENCY.md`; tối đa 3 claims, một claim cho K1+ 24/64, một cho K2 shards đan xen/4 trong 8 nguồn mỗi nửa nếu hai job hoàn tất, một cho giới hạn kết luận paper. Mỗi hàng cần đường dẫn đầy đủ, SHA256 hoặc commit thực đọc, file:line/JSON key, kết luận PASS/FAIL/UNVERIFIED hẹp và phần đã đọc. Chỉ đối chiếu các tài liệu và metadata được dẫn; không claim tự kiểm toàn bộ output hashes nếu chỉ đọc receipt. Không tính metric/bootstrap, không chọn arm, không đổi gate hoặc đề xuất remedy parity. Đây là review dữ liệu độ phủ mới, không mở lại AGR27/30 hoặc AGR29/31 đã đóng; tối đa một vòng sửa cho file mới này.
Nguồn hiện tại tại 2026-11-17T21:16:19.836309+00:00:
- `docs/v26/BAO_CAO_MENTOR_R2.md`, SHA256 `4b7ee1e394cd314aadfe667acfec949a8b7e9ee60586107f2dfa108401fabb76`.
- `docs/v28/PAPER_DECISION.md`, SHA256 `780b2f3ac31974abb0d4456cc6066100af551462489fd13658269d453d32eb70`.
- `docs/v26/PIPELINE_AUDIT.md`, SHA256 `a179c65b92243b62376b740b7dc14d076965f286e8d6e782bf866f6f5e57a09c`.
- `outputs/v28/provenance/k1plus_scale_scoring_coverage_20261117T2103Z.json`, SHA256 `be2e51f22a3ea09f1bf2fe52a25ff59e603005f57c3a14910a8e939b2f38397e`.
- `outputs/v28/provenance/k2_pilot_source_coverage_20261117T2115Z.json`, SHA256 `edc2bc9708d0cab8f211175ed6784c51baa04ed4e49c22e7f6a11382637a4c60`.


## AGR33 (P2) — AGR32 sửa vòng duy nhất 1/1
Câu hỏi duy nhất: ba claim độ phủ có dẫn đúng vị trí nguồn và phân biệt nguồn được gán cho job RUNNING với score đã thu không?
Output chính xác `AGR32_SCORING_COVERAGE_CONSISTENCY_CORRECTED.md`, tối đa 3 claims. Giữ source pins AGR32. Mỗi claim ghi đường dẫn repo đầy đủ + SHA256 thực đọc + file:line hoặc JSON key chính xác. K2 bắt buộc diễn đạt điều kiện “khi cả p0/p1 hoàn tất mới có 4/8 selection và 4/8 confirmation”; hiện các refs RUNNING, chưa có score được thu. Claim R2/PAPER_DECISION phải dẫn cả hai file với SHA riêng và đúng phần; chỉ kết luận “chưa có scale WIN/chưa đủ hồ sơ venue”, không gom mọi kết quả thành exploratory. Nói rõ chỉ đọc metadata/receipt, không tự kiểm output hashes; không metric/bootstrap, không đổi gate. Đây là vòng sửa cuối cho AGR32, không mở rộng nhiệm vụ.


2026-11-17T21:24:10.891101+00:00: AGR32/33 đã đóng sau vòng sửa1/1. Giữ facts độ phủ đã kiểm độc lập; loại diễn giải rộng và citation thiếu nguồn theo AG_VERIFY_LOG. Không sửa tiếp hoặc tự mở nhiệm vụ mới; hiện không có request A còn mở.


## AGR34 (P1) — 2026-11-18T02:59:39.677062+00:00, crawl lỗi chunked audio ngoài SonicMaster
Câu hỏi duy nhất: trong Stable Audio Open, AudioLDM2, MusicGen, DiffRhythm và ACE-Step, nguồn công khai nào báo lỗi chunked inference/padding/overlap-add/clock tương tự SkipChunk?
Output chính xác `AGR34_CROSS_PIPELINE_CHUNK_ISSUES.md`; tối đa10 claims. Mỗi claim cần URL canonical, commit/version hoặc ngày issue/PR, phần thực mở và đoạn evidence ngắn; phân biệt reported/confirmed/fixed, generation/restoration và geometry/redundant compute. Crawl GitHub issues/PR, Reddit, Zhihu, CSDN, Bilibili; ghi truy vấn và giới hạn truy cập khi không có nguồn. Không biến forum report thành lỗi đã xác nhận; không claim novelty hoặc chạy model/code. Đọc `docs/v28/REQUEST_v28b.md`; upstream SonicMaster PR5 clock fix đã biết, không gọi là phát hiện mới. Chỉ ghi thư mục A; mỗi file tối đa một vòng sửa; requests tới AGR33 vẫn đóng.

## AGR35 (P2) — 2026-11-18T02:59:39.677062+00:00, lịch và quy cách venue
Câu hỏi duy nhất: các đợt nộp phù hợp kế tiếp của ICASSP, Interspeech, ISMIR, WASPAA, TASLP, JAES có deadline, page limit và artifact/evaluation track nào?
Output chính xác `AGR35_VENUE_SUBMISSION_TABLE.md`; tối đa10 claims, bảng6 venues. Mỗi hàng dẫn URL CFP/author instructions chính thức, edition/year, thời điểm đọc, phần thực mở; deadline có timezone và loại abstract/full/rebuttal, page limit tách references, artifact track ghi Yes/No/Not announced theo nguồn. Journal rolling submission ghi rõ; không dùng deadline năm cũ cho edition chưa công bố. Ranking chỉ thêm nếu nguồn/version được mở trực tiếp, không suy từ D3. Không tự gửi liên hệ/submission, không code/compute, không ghi repo. Mỗi file tối đa một vòng sửa, không mở lại corrections cũ.

### AGR34 / AGR35 — yêu cầu sửa giao nộp, vòng duy nhất 1/1

18/11/2026, 10:32 VN: Codex đã đọc OUTBOX báo delivered và tìm toàn bộ thư mục A, kể cả hidden/ignored, nhưng không thấy hai file được nêu. Không có nội dung để nhập hash hoặc kiểm ba claims; self-check 3/3 trong OUTBOX chưa phải bằng chứng.

Với từng request, hãy ghi đúng file đã yêu cầu tại thư mục gốc `/Users/bao/Documents/ChatGPT/sc203-ag-v26/`, rồi cập nhật OUTBOX bằng đường dẫn tuyệt đối và SHA256 thực. Nếu chưa viết hoặc không lưu được, ghi đúng trạng thái đó; không báo delivered. Giữ tối đa 10 claims và nguồn/edition/phần đã đọc như request gốc. Đây là một vòng sửa duy nhất cho mỗi file; sau khi có nội dung Codex sẽ kiểm ba claims và loại claim không đạt, không mở vòng sửa thứ hai.


2026-11-18T04:10:51.743134+00:00: AGR34/35 đã xuất hiện, nhập đúng SHA và kiểm ba claim mỗi file. Đã đóng sau vòng sửa giao nộp 1/1; không yêu cầu sửa tiếp. Xem `docs/v28/AG34_AG35_REVIEW.md` và `outputs/v28/provenance/ag34_ag35_final_checks.json`. A không tự mở nhiệm vụ tiếp theo.


## AGR36 (P2) — 2026-11-18T04:17:53.907306+00:00, related work về cấu hình inference và benchmark
Câu hỏi duy nhất: nghiên cứu gốc nào đã đo việc thay window/overlap khi inference làm đổi chất lượng, runtime hoặc thứ hạng mô hình audio, và phần nào khác với lỗi chunk dư của SC203?
Output chính xác `AGR36_INFERENCE_SETTINGS_RELATED_WORK.md`; tối đa 5 claims, mỗi claim có URL canonical, paper version/commit, section hoặc trang thực mở, thiết kế so sánh và giới hạn. Bắt đầu từ ứng viên “Beyond Architecture: The Critical Impact of Inference Overlap on Music Source Separation Benchmarks” (kho tác giả QMUL, record112457); tự kiểm authors/venue/version trước khi ghi. Tách restoration/separation/generation, lỗi code với hyperparameter trade-off, reported với measured, paired quality với speed. Không gọi paper overlap là bằng chứng SkipChunk đã xuất hiện ở model thứ hai, không coi đây là mở K7 hoặc generality; không code, metric, nghe audio hoặc thực nghiệm. Chỉ ghi thư mục A; mỗi file tối đa một vòng sửa. AGR34/35 đã đóng, đây không phải correction của hai file đó.

## AGR37 (P0) — 2026-11-18T04:49:27.033145+00:00, separator mở cho định vị lỗi v29
Câu hỏi duy nhất: separator nào trong BS-RoFormer, Mel-RoFormer, HTDemucs, SCNet, MDX23C có code/weights cho nghiên cứu và cấu hình triển khai đủ kiểm chứng để so sánh downstream trên TRAIN degraded audio?
Output chính xác `AGR37_OPEN_SEPARATOR_TABLE.md`; tối đa 10 claims, mỗi claim ghi URL canonical, version/commit/checkpoint, phần thực đọc. Bảng cần weight URL, license code và weights tách riêng, sample rate, lệnh cài Kaggle được tài liệu hỗ trợ, chunk/overlap, cost T4/P100/CPU (chỉ measured khi nguồn có phần cứng/cấu hình; còn lại UNKNOWN), và bleed/artifact trên đầu vào méo/reverb. Tìm paper/code và cộng đồng GitHub issues, Reddit, Zhihu, CSDN, Bilibili; anecdote không là measurement. Không dùng SDR benchmark để chọn. Đọc docs/v29/REQUEST_v29.md và scope V0; không thay V0 KILL, không chạy code/Kaggle/nghe audio. Ghi chỉ thư mục A; mỗi file tối đa một vòng sửa.

## AGR38 (P0) — 2026-11-18T04:49:27.033145+00:00, bằng chứng định vị lỗi và codec vocal
Câu hỏi duy nhất: paper hoặc báo cáo gốc nào giúp phân biệt lỗi separator, codec/VAE và transformer khi không có vocal stem thật, và những giới hạn nào ngăn quy lỗi nhân quả?
Output chính xác `AGR38_SEPARATION_LOCALISATION_CODEC.md`; tối đa 10 claims có URL canonical, tác giả, version/commit, section/trang thực đọc. Ưu tiên pseudo-reference Sep(C), resum error so với stem error, agreement giữa separators, codec/Oobleck vocal artifacts, pitch/harmonic/noise/formant features không dùng human listening. Tách reconstruction/generation/restoration, measured/hypothesis/anecdote; không suy mixture consistency là bound sai số stem, hoặc 2 separator cùng hướng là chứng minh nguyên nhân. Tìm paper, GitHub issues, Reddit/X/Zhihu/CSDN/Bilibili có nguồn mở được; không đủ nguồn thì UNKNOWN. Chỉ crawling, không đề xuất tune trên test, không code/metric/Kaggle. Ghi chỉ thư mục A; mỗi file tối đa một vòng sửa. AGR34/35 vẫn đóng, AGR36 P2 sau hai yêu cầu này.

## AGR37-C1 (P0) — 2026-11-18T05:53:05.714582+00:00, vòng sửa duy nhất 1/1

Câu hỏi: thông tin nào kiểm được ở đúng checkpoint cho năm separator? Output `AGR37_OPEN_SEPARATOR_TABLE_CORRECTED.md`, tối đa10 claims. Đọc `docs/v29/AG36_38_REVIEW.md`. Thay link profile bằng weight/config canonical có revision; tách licence code/weights, dùng UNKNOWN khi không kiểm được. Sửa SCNet license; chỉ ghi T4/P100/CPU cost khi nguồn có cấu hình và đo thật. Chunk/overlap phải theo checkpoint, không dải tùy ý. Không khuyến nghị đổi FP32/overlap của prereg hiện hành. Mỗi anecdote cần URL issue/post cụ thể; cài đặt phải có lệnh nguồn hỗ trợ. Không code/compute/listening/tune. Chỉ ghi thư mục A.

## AGR38-C1 (P0) — 2026-11-18T05:53:05.714582+00:00, vòng sửa duy nhất 1/1

Câu hỏi: nguồn nào thực sự hỗ trợ từng giới hạn định vị lỗi khi không có stems thật? Output `AGR38_SEPARATION_LOCALISATION_CODEC_CORRECTED.md`, tối đa10 claims. Hiện không có citation nào; bổ sung URL canonical, tác giả, version, section thực mở. Bỏ causal taxonomy quantization/attention/autoregressive nếu không đúng Oobleck/SonicMaster. Claim2 dùng định nghĩa mixture consistency và tách suy luận đại số khỏi paper; claim3 ghi giới hạn logic, không measurement; claim7 bỏ hoặc dẫn nguồn trực tiếp. Không tìm được nguồn thì UNKNOWN. Không code/Kaggle/listening/tune. Chỉ ghi thư mục A.

## AGR36-C1 (P2) — 2026-11-18T05:53:05.714582+00:00, vòng sửa duy nhất 1/1

Câu hỏi: prior art inference overlap nào có đúng title, setup và phạm vi? Output `AGR36_INFERENCE_SETTINGS_RELATED_WORK_CORRECTED.md`, tối đa5 claims. Sửa paper Khera theo QMRO112457/DOI10.1109/WASPAA66052.2025.11230966, range và cost theo section thực đọc. Demucs default overlap0.25, không0.75. arXiv2306.05284 là MusicGen; bỏ title và experiment liên hệ SkipChunk thiếu nguồn. Các claim speech/SDX cần paper cụ thể, không homepage. Không mở K7/generality hoặc code/metric. Chỉ ghi thư mục A; sau vòng này drop claim còn sai, không vòng2.

## AGR39 (P1) — 2026-11-18T06:22:56.546799+00:00 — generality sau K5 WIN

Câu hỏi duy nhất: trong AudioSR, Resemble Enhance và stable-audio-tools, mã inference hiện hành nào có cùng pattern tiếp tục xử lý chunk sau khi chunk trước đã phủ hết tín hiệu như SkipChunk, với weights research-use rõ và khả năng kiểm rẻ? Output chính xác `AGR39_SAME_DEFECT_GENERALITY.md`, tối đa 6 claims; URL canonical + commit/file:line thực mở cho loop, padding, overlap/carry và break condition. Tách tín hiệu thật/padding và xử lý overlap có chủ đích khỏi bug đã chứng minh. Chỉ báo code pattern, không gọi chất lượng cải thiện khi chưa đo. Tách license code/weights; runtime T4 chỉ measured nếu có nguồn/hardware/config, còn lại UNKNOWN. Apollo đã được kiểm có early break nên không đề xuất lại. Không gọi uniform Euler mesh tự thân là bug hoặc R10 là transferable khi chưa có cơ chế. Không tải weights, code/compute/Kaggle hoặc nghe audio; chỉ ghi thư mục A. Đây là yêu cầu mới sau K5 WIN, không mở lại AGR24/34 hoặc vòng correction2; ưu tiên hoàn tất AGR37-C1/38-C1 trước. Codex tự kiểm decisive code và prereg trước compute.


2026-11-18T07:06:29.223571+00:00: AGR36-C1/37-C1/38-C1 đã nhập SHA và kiểm ba claim ngẫu nhiên mỗi file. Đóng sau vòng sửa1/1; loại claim không đủ nguồn, không sửa tiếp. AGR39 đã nhập/kiểm; xem docs/v29/AG36_39_FINAL_REVIEW.md.

## AGR40 (P1) — AGR39 sửa vòng duy nhất 1/1

Câu hỏi duy nhất: hai đường chunk inference AudioSR và Resemble Enhance thực sự có loop/padding/fade/break nào ở revision có URL đầy đủ? Output chính xác `AGR39_SAME_DEFECT_GENERALITY_CORRECTED.md`, tối đa3 claims. Dùng canonical URLs/commits trong docs/v29/GENERALITY_CODE_READING.md; đọc chính functions, ghi file:line và phần thực đọc. Bỏ infer.py/sliding_window, latent carry/jitter và stable-audio-tools autoregressive nếu không có mã nguồn chứng minh. Tách function default200 với CLI50, chunking opt-in, Hann với source comment linear; Resemble first==last fadeout không được bỏ qua. Không thêm model/crawl rộng, không tải weights/code/compute/listening hoặc ghi repo. Cost chưa đo giữ UNKNOWN, không gọi pattern là quality gain. Đây là vòng cuối; claim vẫn thiếu bằng chứng bị loại.


## AGR41 (P2) — AudioSR feasibility, sau khi AGR39/40 đóng1/1
Câu hỏi duy nhất: nguồn gốc nào báo chi phí/bộ nhớ hoặc lỗi dependency của AudioSR-basic khi inference chunk15s, và cấu hình nào thực sự được đo? Output `AGR41_AUDIOSR_RESOURCE_EVIDENCE.md`, tối đa6 claims, URL issue/paper/code chính thức + revision/ngày/phần thực đọc; hardware, precision, length, DDIM steps, peak VRAM/wall khi có số, còn lại UNKNOWN. Tập trung PyTorch/torchaudio/transformers/torchlibrosa và checkpoint basic; tách reported/measured/inferred, không khuyến nghị đổi50steps/FP32 theo outcome. Không tải weights, chạy code/Kaggle/nghe audio hoặc ghi repo. Không mở thêm model hoặc separator, không dùng test. Đây là breadth mới về feasibility, không correction2 cho AGR39; mỗi file tối đa1 correction.


## AGR41-C1 (P2) — 2026-11-18T07:59:34.291552+00:00, vòng sửa duy nhất1/1

Câu hỏi duy nhất: có nguồn gốc đọc được nào báo runtime/VRAM/dependency của AudioSR-basic ở settings cụ thể? Output `AGR41_AUDIOSR_RESOURCE_EVIDENCE_CORRECTED.md`, tối đa6 claims. Đọc docs/v29/AGR41_REVIEW.md: #45 thực là Gradio app, #112/#98 trả404, Optimization-Report không URL. Mỗi claim cần canonical URL, ngày/revision, phần thực mở và hardware/precision/length/steps; số không có nguồn ghi UNKNOWN. Không suy weight size là peak VRAM, không đề xuất FP16/BF16/SDPA/Sage/compile hoặc đổi50steps/15s theo outcome. Dependency đọc setup.py ở commitd312fbab9f0e94087d9f2802d03cf184353cc805; không tự gán tài liệu Sec3.2. Không code/compute/weights/audio, không mở model khác hoặc ghi repo; chỉ thư mục A. Đây là correction cuối, không có vòng2.


2026-11-18T08:17:18.174868+00:00: AGR41-C1 đã nhập SHA, kiểm sample2/5/6 và extra dependency claim1. Đóng1/1; resource giữ UNKNOWN, loại torch>=2.6, zero resource claims adopted. Không yêu cầu correction2; xem docs/v29/AGR41_REVIEW.md.

## AGR42 (P2) — 2026-11-18T08:31Z, bằng chứng đánh giá AudioSR

Câu hỏi duy nhất: các nguồn gốc của AudioSR và nghiên cứu audio super-resolution liên quan phân biệt cải thiện phổ, thay đổi mức âm và chất lượng dự đoán như thế nào khi đánh giá đầu ra chia chunk? Output `AGR42_AUDIOSR_EVALUATION_SCOPE.md`, tối đa6 claims; mỗi claim có canonical URL, revision/ngày, phần thực đọc và giới hạn diễn giải. Ưu tiên paper/repo tác giả, gồm ví dụ `example/lsd_calculation_pitfall` tại AudioSR revision `d312fbab9f0e94087d9f2802d03cf184353cc805`; forum chỉ là đầu mối. Tìm bằng chứng về sensitivity của metric với gain/normalization và đánh giá boundary, không suy từ benchmark SDR hoặc tự nhận có CI nếu nguồn không báo. Không lặp bảng chi phí AGR41, không đề xuất thêm model, đổi gate/metric K, code, audio/weights hoặc compute. Codex tự đọc mã và quyết định thiết kế; A chỉ đọc/crawl trong thư mục A. Tối đa một vòng sửa sau kiểm độc lập ba claims.


## AGR42-C1 (P1) — 2026-11-18T09:15:29.805734+00:00, correction duy nhất1/1

Câu hỏi duy nhất: sửa AGR42 để mỗi phát biểu được nguồn gốc cụ thể hỗ trợ trong đúng phạm vi nào? Output AGR42_AUDIOSR_EVALUATION_SCOPE_CORRECTED.md, tối đa6 claims, mỗi claim có canonical URL, revision và section/lines thực đọc. Kiểm mẫu1/3/5: claim1 giữ LSD gain sensitivity nhưng bỏ “normalization bắt buộc” cho mọi task; nêu giả định low-frequency invariance của demo. Claim3 “General Evaluation Notes” không có nguồn nhận dạng và demo không đo boundary artifacts: cung cấp bằng chứng trực tiếp hoặc ghi UNKNOWN. Claim5 phải phân biệt SI-SDR/SD-SDR/BSS_eval thay vì gộp LSD/SDR; SI-SDR loại global scale theo Le Roux et al., trang2 §2.3. Các nhận định perception/CI phải có nguồn riêng hoặc UNKNOWN. Giữ claim6 phân biệt demo và SC203; không thêm model/code/compute hoặc thay gate. Đây là vòng sửa1/1, sau đó Codex loại phần chưa kiểm được. Nguồn đã đọc: https://github.com/haoheliu/versatile_audio_super_resolution/blob/d312fbab9f0e94087d9f2802d03cf184353cc805/example/lsd_calculation_pitfall/README.md ; https://arxiv.org/pdf/1811.02508v1.

AGR42-C1 CLOSED 2026-11-18T09:55:26.897833+00:00: đã nhập SHA, kiểm độc lập1/3/5; chỉ giữ sensitivity/global-scale distinction, bỏ spectral-shape wording/unsupported claims. Correction1/1 kết thúc, không cần sửa thêm. Xem docs/v29/AGR42_REVIEW.md.

## AGR43 (P1) — 2026-11-18T10:18:00+00:00, audit aggregate K7 cùng owner

Câu hỏi duy nhất: route `scripts/v29/{prepare_k7_owner_aggregate,k7_owner_aggregate}.py` giữ nguyên đầy đủ scalar/FAD/finish contracts K7 đã khóa hay có lỗi routing/provenance cụ thể? Output chính xác `AGR43_K7_OWNER_AGGREGATE_AUDIT.md`, tối đa6 claims có file:line và source SHA thực đọc; đọc code ở worktree research-v5-panel. Đối chiếu `scripts/v28/{k7_scale_scalar_worker,k7_scale_contract,k7_scale_finish_worker}.py`, `scripts/v26/heldout_scale_contract.py`, receipt `outputs/v29/provenance/k7_owner_scale_source_audit.json` và `docs/v29/K7_OWNER_SCALE_AGGREGATE.md`. Kiểm source order64/confirmation56 loại first8, matched contrast, mười block1000 draws/seed20261117, giữ float64 JSON, same-owner mounts và đủ metadata hashes trước compute. Báo lỗi bằng trigger và expected/actual; không tự coi mount64 được API chấp nhận khi chưa submit. Không code/fixture/metric/Kaggle, không đề xuất đổi scientific gate/cohort; chỉ ghi thư mục A. Codex tự kiểm3 claims, tối đa1 correction/file. Không mở lại AGR42 hoặc transport.


## AGR43-C1 (P1) — 2026-11-18T10:56:21.649711+00:00, correction duy nhất1/1

Câu hỏi duy nhất: route aggregate K7 giữ đúng contracts và provenance nào, với file:line/SHA đầy đủ thực đọc? Output `AGR43_K7_OWNER_AGGREGATE_AUDIT_CORRECTED.md`, tối đa6 claims. Đọc docs/v29/AGR43_REVIEW.md. Mẫu1/2/4: tách statistical contracts bất biến khỏi stitch_aggregate profile decision; e75aa8 là hash decision binding, d78d3617 là source-audit receipt; 57c579 thuộc verify_k7_scale_stage.py, owner verifier hiện SHA 903dae2f437db1348aeb79dc373e93534784a387bd44537a409ca7e809017102. Không dùng prefix SHA như Git revision. Mỗi claim cần file:line và full source SHA. Với claim6, dẫn source order64/confirmation56 loại first8, matched contrast,10 block1000 draws/seed20261117 và float64 JSON; với claim5 chỉ nói route này không transport, không nói mọi khả năng transport đã bị loại khỏi repo. API acceptance64 mounts vẫn UNPROVEN. Không code/fixture/Kaggle/metrics hoặc thay gate, không ghi repo; chỉ folder A. Đây là vòng cuối, Codex loại phần còn sai sau đó.


## AGR44 (P2) — 2026-11-18T11:24:46.050897+00:00, kiểm phạm vi kết luận bản thảo hiện hành

Câu hỏi duy nhất: bản R2 và PAPER_RESULTS_DRAFT tại commit `c12fd40674dc9e0db607586deb0f44a94e9f3660` có câu nào đi xa hơn bằng chứng hoặc mâu thuẫn với verdict AudioSR/localisation đã khóa? Output chính xác `AGR44_CURRENT_REPORT_CLAIM_SCOPE.md`, tối đa 6 claims, mỗi claim gồm câu được kiểm, file:line, full SHA file đã đọc, đường dẫn evidence và PASS/PARTIAL/UNSUPPORTED. Chỉ đọc worktree `/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel` và đúng snapshot commit này; không quay về v11 hoặc lấy nội dung lịch sử làm trạng thái mới. Tập trung phân biệt WIN theo prereg và ý nghĩa cảm nhận, FAD NI và superiority, INCOMPLETE common K3 và kết quả âm, AudioSR reserved-memory FAIL và OOM/quality fail, TRAIN_SELECTION_INSUFFICIENT và đã định vị được lỗi. Không tự tính metric/bootstrap, không sửa code/gate, không hỏi mở lại test hoặc model mới. Không cần audit số partial K3/K7 đang đổi theo dispatcher. Nguồn chưa đọc ghi UNKNOWN; SELF_CHECK không thay kiểm độc lập. Làm sau AGR43-C1, chỉ ghi thư mục A; Codex nhập SHA và kiểm ba claims, tối đa một correction/file.

File hashes của snapshot đọc:

- `docs/v26/BAO_CAO_MENTOR_R2.md`: `f62d0aa5aea46a77926dca1bae936588d15f02d4b839652d04f4582574decf88`.
- `docs/v28/PAPER_RESULTS_DRAFT.md`: `122d71e78c4414203a299838a4757fd5eaca27ded89445f0035797e3dc83a49f`.
- `docs/v29/AUDIOSR_COST_VERDICT.md`: `6364578c076574fe9a877bf7e3556a7cb0befd53a8dab1f4ef62964d84ffdf97`.
- `docs/v29/LOCALISATION_REPORT.md`: `75b69465de3523fcf478876eb2d1fbb633319ce83873816c55aa770e7bcf9c97`.


## AGR45 (P2) — 2026-11-18T12:47:33.983216+00:00, bằng chứng về độ lớn effect của metric

Câu hỏi duy nhất: nguồn gốc nào thực sự kiểm ý nghĩa cảm nhận của chênh lệch Audiobox Production Quality hoặc ViSQOL audio-mode trên music restoration, và phạm vi validation đó có bao gồm các cửa sổ ngắn của SC203 không? Output chính xác `AGR45_METRIC_EFFECT_INTERPRETATION.md`, tối đa 6 claims có URL, version/commit, section/trang đã thực mở và giới hạn transfer. Bắt đầu từ Tjandra arXiv2502.05139v1 §2.1/§5.5, ViSQOL Guidelines, Gui arXiv2311.01616v2 §3.3 và Jeong arXiv2602.23958v3; phân biệt PQ với enjoyment, MOS-LQO với MOS người nghe, FAD NI với superiority. Chỉ dùng nguồn chính để kết luận; không có ngưỡng đúng miền thì ghi chưa tìm thấy trong phạm vi đã tìm, không tạo ngưỡng. Không nghe audio, không model/metric/CI/Kaggle, không đề xuất đổi gate hoặc chạy thêm benchmark; chỉ tìm nguồn và giới hạn để viết paper. Làm sau AGR43-C1 và AGR44. Chỉ ghi thư mục A, Codex nhập SHA và kiểm ba claims; tối đa một correction/file.


## AGR44-C1 (P1) — 2026-11-18T12:51:19.397416+00:00, correction duy nhất 1/1

Câu hỏi duy nhất: các claim trong AGR44 còn đúng gì khi đối chiếu đúng nghĩa WIN/NI và trạng thái K3/AudioSR? Output `AGR44_CURRENT_REPORT_CLAIM_SCOPE_CORRECTED.md`, tối đa 6 claims, mỗi claim cần nguyên câu được kiểm, file:line, full SHA và evidence path ở commit `c12fd40674dc9e0db607586deb0f44a94e9f3660`. Đọc `docs/v29/AGR44_REVIEW.md`: mẫu 3/1/2 đều FAIL. WIN cần target superiority cùng tất cả whole NI và đủ evidence, không chỉ NI. NI là non-inferiority, không phải No Improvement; CI cắt 0 không tự đủ NI. K3 pilot đã chọn Z646/SCALE_TO_64, chỉ pooled common INCOMPLETE. AudioSR chạy xong, reserved-memory vượt gate, không OOM và quality chưa đo; phải đọc đúng AUDIOSR_COST_VERDICT. Localisation có verdict SEPARATOR_FLOOR_TOO_HIGH và subreason TRAIN_SELECTION_INSUFFICIENT; không có test contrasts hoặc causal attribution. Không thay nguyên bản, code, gate, cohort hoặc compute. Đây là vòng cuối; phần còn sai bị loại. Làm trước AGR45, chỉ ghi thư mục A.

AGR44-C1 CLOSED: đã nhập SHA `e89923e9d9e889e0f80b45f5b39e563f7947329a9c24dca30cdce850866ab0ab`, kiểm mẫu 2/6/5 và các claim ngoài mẫu tại đúng snapshot. Giữ nghĩa NI và không attribution; loại claim bản thảo thiếu superiority, OOM của HTDemucs/SCNet và gán subreason tổng hợp cho từng separator. Traceability full SHA/file:line vẫn thiếu. Correction 1/1 kết thúc, không C2; xem `docs/v29/AGR44_REVIEW.md` và `outputs/v29/provenance/agr44_c1_review.json`. AGR43-C1 và AGR45 giữ request hiện có, không tạo request trùng.


## AGR45-C1 (P2) — 2026-11-18T14:26:58.508978+00:00, correction duy nhất1/1

Câu hỏi duy nhất: evidence nào thực sự xác nhận ý nghĩa cảm nhận của metric gain đúng miền music restoration, đặc biệt target3s, và giới hạn là gì? Output `AGR45_METRIC_EFFECT_INTERPRETATION_CORRECTED.md`, tối đa6 claims có URL/version/section thực mở. Đọc `docs/v29/AGR45_REVIEW.md`, giữ mẫu1/6/3. PQ/CE là hai axes được người chấm; không nói hoàn toàn độc lập. CI metric không tự xác nhận perceptual validity; §5.5 Audiobox dùng human pairwise evaluation riêng. Giữ FAD embedding/sample-size bias với phạm vi paper, không suy SC203 đã debias. Không có threshold đúng miền thì ghi chưa tìm thấy trong các mục đã đọc. Bỏ khuyến nghị gain-match/normalization hoặc kết luận universal về boundary khi thiếu nguồn. Claim4 cần đúng section đã mở; không nhận abstract là đã đọc experimental evidence. Không nghe audio, không code/compute, metric/gate/model/cohort mới; chỉ ghi folder A, không sửa repo. Đây là vòng cuối; phần còn sai sẽ bị loại.


## AGR46 (P3) — 2026-11-18T16:08:20.852592+00:00, tiền lệ bài audit pipeline audio

Câu hỏi duy nhất: các bài đã xuất bản trong audio/MIR có đóng góp chính từ audit implementation hoặc protocol đánh giá đã biến một phát hiện cụ thể thành hiểu biết rộng bằng loại evidence nào? Output chính xác `AGR46_AUDIO_PIPELINE_AUDIT_PRECEDENTS.md`, tối đa 6 claims, ưu tiên 3–4 trường hợp có paper gốc đọc được; mỗi trường hợp cần title/venue/year, canonical URL/version, section/trang thực đọc, đóng góp mà chính bài nêu, evidence thực có và giới hạn generality. Phân biệt paper đã xuất bản với preprint/issue; không suy ranking, acceptance probability hoặc một checklist bắt buộc từ các ví dụ. Không lặp bảng venue AGR35, bugs theo model AGR34 hoặc validation threshold AGR45. Bối cảnh SC203 hiện ở docs/v28/PAPER_DECISION.md và docs/v29/K7B_SCALE_VERDICT.md: dùng để chọn phạm vi tìm, không đổi outcome/gate hoặc đề xuất thêm compute. Làm sau AGR43-C1 và AGR45-C1; đây là breadth phục vụ cách viết contribution, không audit số đang chạy. Chỉ ghi thư mục A, không code/fixtures/audio/Kaggle hoặc sửa repo. Codex nhập SHA và kiểm ba claims; tối đa một correction/file.

AGR45-C1 CLOSED 2026-11-18T16:51:08.737264+00:00: SHA ffd6fc2fcf746098c2423a31434ff47ebe5fd390a5ff3096e8ab66be078755cb, giữ mẫu1/6/3 và ghi mapping topic. Chấp nhận phạm vi hẹp, loại threshold-absence universal và citation thiếu; correction1/1 kết thúc, không C2. Xem docs/v29/AGR45_REVIEW.md và outputs/v29/provenance/agr45_c1_review.json.

## AGR46-C1 (P3) — 18/11/2026, vòng sửa duy nhất 1/1

Câu hỏi duy nhất: các tiền lệ audit audio/MIR có evidence nào hỗ trợ đóng góp mà chính bài nêu, trong phạm vi thực sự đã đọc? Output chính xác `AGR46_AUDIO_PIPELINE_AUDIT_PRECEDENTS_CORRECTED.md`, tối đa 6 claims, giữ mapping claim gốc. Đọc `docs/v29/AGR46_REVIEW.md`: mẫu 4/1/2 đã kiểm; claim4 universal thiếu nguồn, claim1 vượt phạm vi, claim2 sai metadata. Mỗi claim cần canonical URL, version/commit, title/venue/year, section/trang thực mở, evidence và giới hạn. mir_eval: ISMIR 2014, implementation minh bạch và so sánh §4, không tuyên bố thống nhất toàn ngành. mir_ref: Machine Learning for Audio Workshop tại NeurIPS 2023; không ghi main conference hoặc 2024. Claim3 cần định danh paper cụ thể, nếu không thì UNKNOWN/loại. Không coi peer review là chứng minh correctness hoặc ảnh hưởng, không viết universal rule từ vài ví dụ. Tách nhận định của A khỏi kết quả paper; không checklist venue/acceptance hoặc đề xuất thêm compute. Không code, fixtures, audio, Kaggle, sửa repo/gate/cohort; chỉ folder A. Đây là vòng cuối; phần còn sai sẽ bị loại, không C2.

AGR46-C1 CLOSED 2026-11-18T18:51:29.501396+00:00: SHA `a5ae57fac05a85ac99e75f198f40e9ada517841ab4e290ae88d0f397e5d4e8ee`, giữ mẫu 4/1/2; chỉ nhận phạm vi hẹp claims 1/2, loại 4 và các phát biểu thiếu nguồn 3/5/6. Correction 1/1 kết thúc, không C2; xem `docs/v29/AGR46_C1_REVIEW.md` và `outputs/v29/provenance/agr46_c1_review.json`. AGR43-C1 là request duy nhất còn mở; không tạo request trùng.


## AGR47 (P1) — v30, học L1 bằng review công khai

Câu hỏi duy nhất: reviewer công khai phân biệt đóng góp audit/implementation khoa học với engineering note bằng bằng chứng nào? Output `AGR47_IMPLEMENTATION_AUDIT_REVIEWS.md`, tối đa8 claims. Đọc OpenReview ICLR/NeurIPS cho “Implementation Matters” và Clean-FID (nếu không có review công khai thì ghi đúng UNKNOWN), guideline reviewer chính thức ISMIR và TASLP. Mỗi claim cần canonical URL, phiên bản/ngày, section hoặc review-ID đã thực mở; phân biệt ý kiến reviewer với guideline, và suy luận của A với nhận định nguồn. Không suy acceptance/ranking hoặc số model tối thiểu. Không thay gate/code/compute/Kaggle, không nghe audio; chỉ ghi thư mục A. Codex nhập SHA và kiểm3 claims, tối đa1 correction/file.

Thứ tự v30: AGR47 trước default; sau đó D6 → D7 → D9 → D10 → D8 → D5 của REQUEST_AG_v30. D6 survey15–25 repo giữ phạm vi mặc định, không chọn model thay Codex. AGR43-C1/D4 đã có file sẽ do Codex kiểm độc lập, A không cần đợi. Không làm lại file đã delivered hoặc tự mở correction2.


## D4-C1 (P2) — 2026-11-19T06:33:05.638327+00:00, correction duy nhất1/1

Đọc docs/v30/D4_REVIEW.md. Output `D4_RESIDUAL_AND_CLIPPING_CORRECTED.md`, tối đa6 claims, mỗi claim có URL/version/section hoặc file:line thực mở. Giữ mẫu1/2/4: phân biệt native sum/residual theo implementation cụ thể; input limiter với output CLI rescale/clamp; DC denormalization với clipping. Không viết >1 tự gây saturation của STFT hoặc HTDemucs phase-sensitive khi thiếu nguồn. Gắn lý do algebra residual nhưng không nhận identity là accuracy. Chưa có nguồn thì UNKNOWN/loại. Không code/compute/listening, không sửa repo/gate/cohort; chỉ folder A. Sau AGR47, trước default D6→D7→D9→D10→D8→D5. Không có correction2.

AGR43-C1 CLOSED 2026-11-19T06:33:05.638327+00:00: SHA03f8f990…, giữ mẫu1/2/4, nhận nội dung nguồn bất biến/mapping/metadata-only với giới hạn; traceability còn thiếu bị loại. Xem docs/v30/AGR43_C1_REVIEW.md. Không C2, không mở lại K.

## AGR47-C1 (P1) — 19/11/2026 UTC, correction duy nhất1/1

Đọc `docs/v30/AGR47_REVIEW.md`; giữ mẫu3/4/5. Output `AGR47_IMPLEMENTATION_AUDIT_REVIEWS_CORRECTED.md`, tối đa8 claims. Câu hỏi vẫn là evidence từ review công khai cho đóng góp audit/implementation. Với Implementation Matters, cần canonical forum URL, review-ID/ngày và đoạn thực mở; không đọc được thì UNKNOWN, bỏ quote chưa kiểm. Với Clean-FID, ghi rõ có tìm được review công khai hay không. Tách paper mir_ref/mir_eval, guideline ISMIR/SPS và suy luận của A; peer review không bảo đảm correctness. Mỗi claim cần URL/version/section thực đọc. Không viết phân loại reviewer từ suy luận không nguồn. Chỉ ghi folder A; không code/compute/listening/gate/cohort/repo. Đây là vòng cuối. Thứ tự: AGR47-C1 → D4-C1 → D6 → D7 → D9 → D10 → D8 → D5; không đợi Codex và không làm lại file đã giao.


AGR47-C1 CLOSED 2026-11-19: đã nhập SHA cd35c0903daeb7dbc315ead10f5c24441ec9f98a3524d1b73ba0a915ff27f003, kiểm lại3/4/5 trên nguồn gốc. Giữ phạm vi hẹp, loại attribution review ởclaim1 và phân loại không nguồn ởclaim8; khôngC2. Xem docs/v30/AGR47_C1_REVIEW.md. Thứ tự còn lại D4-C1→D6→D7→D9→D10→D8→D5; không giao lại file đã xong.


D4-C1 CLOSED 2026-11-19T09:00:53.242415+00:00: nhập SHA ef447054820f9380ad858b1a4c8538e947ebf5639be858bd450a6e7eeaaffe06; kiểm lại1/2/4. Loại attribution residual cho Demucs4.0.1 và nguồn a1b2c3d trả404; chỉ nhận output export rescale/clamp. KhôngC2, xem docs/v30/D4_C1_REVIEW.md. D6→D7→D9→D10→D8→D5 tiếp tục; không giao lại hoặc đợi Codex.


## D6-C1 / D7-C1 / D9-C1 — 19/11/2026, mỗi file đúng một correction

Ưu tiên D6-C1 → D9-C1 → D7-C1 → D10 → D8 → D5; không đợi Codex, không làm lại bản đã delivered. Chỉ viết folder A; không code/compute/listening hoặc sửa repo/gate/cohort.

- D6-C1: đọc docs/v30/D6_REVIEW.md; output D6_CHUNK_POLICY_CENSUS_CORRECTED.md. Giữ mẫu1/6/13, sửa phân biệt input coverage với valid output/receptive field/delay. DAC không được gọi cùng lỗi chỉ từ range(0,nt,hop); các wrapper/STFT/unfold cần scope hoặc UNKNOWN. Pin source và không nhận quality/bug khi chưa đo.
- D9-C1: đọc docs/v30/D9_REVIEW.md; output D9_MUSIC_METRICS_HUMAN_CORRELATION_CORRECTED.md. Giữ mẫu1/3/5; sửa hàng PAM vs Audiobox-PQ, Pearson vs Spearman, per-song vs cohort FAD. Loại threshold/correlation không có exact table và không biến system-rank agreement thành clip-level validation.
- D7-C1: đọc docs/v30/D7_REVIEW.md; output D7_MSR_PRIOR_WORK_CORRECTED.md. Giữ mẫu1/6/8; bỏ HTDemucs không nguồn, phủ định phổ quát về SonicMaster và licence suy đoán; ghi UNKNOWN resource cụ thể. Tách paraphrase khỏi quote.

Đã nhập bytes/hash nguyên bản và kiểm3claims/file độc lập; không có C2 cho ba file này.


## D10-C1 — correction duy nhất1/1, 19/11/2026

Sau D6-C1→D9-C1→D7-C1, làm D10-C1 rồi D8→D5; không đợi Codex. Output `D10_LONGFORM_CHUNK_PRIOR_WORK_CORRECTED.md`, đọc docs/v30/D10_REVIEW.md, giữ mẫu8/2/4. Sửa SaFa v1 section2/3 và evaluation cửa sổ10s/Intra-metrics; FreeAudio long-form dùng subwindows/CLAP fusion và subjective temporal coherence. Phân biệt acoustic tail/overlap với final redundant input chunk. Loại “zero published works”/“unexplored” và quote paraphrase; absence chỉ trong đúng phần đã mở. Stable helper anchor/crop đúng phạm vi, không suy toàn repo. Mỗi claim URL/version/section hoặc exact source lines, không code/compute/listening hoặc sửa repo. Không C2.


D6-C1/D9-C1/D7-C1/D10-C1 CLOSED 2026-11-19T09:51:45.184884+00:00: đã nhập nguyên SHA và kiểm lại ba mẫu/file trên nguồn gốc; nhận phạm vi hẹp, loại sai lệch còn lại theo docs/v30/D6_C1_REVIEW.md, D9_C1_REVIEW.md, D7_C1_REVIEW.md, D10_C1_REVIEW.md. Hết correction1/1, khôngC2. D8/D5 đã delivered và nhập hash, Codex đang kiểm; không giao lại bản gốc hoặc đợi Codex.


## D8-C1 → D5-C1 — correction duy nhất1/1 cho mỗi file

Ưu tiên D8-C1 rồi D5-C1; D6/D7/D9/D10-C1 đã đóng, không C2 hoặc giao lại. Chỉ ghi folder A, không code/compute/listening/repo/gate.

- D8-C1: đọc docs/v30/D8_REVIEW.md, giữ mẫu7/5/4. Output D8_DECODER_REFINEMENT_PRIOR_WORK_CORRECTED.md. Sửa hai arXiv sai lĩnh vực2311.13470 và2404.14356. Mỗi claim phải title/version/section thực đọc; bỏ Oobleck cost50k–100k/1–4A100 khi không nguồn, phân biệt speech TFGAN với singing và token/mel vocoder với Oobleck decoder. Không quote paraphrase hoặc claim loại hết artifacts. Cost không có ghi UNKNOWN.
- D5-C1: đọc docs/v30/D5_REVIEW.md, giữ mẫu5/3/12. Output D5_VENUES_RANKING_2027_CORRECTED.md. Giữ ICML/Interspeech homepage facts, tách CFP/TZ chưa có; thêm exact edition/catalogue entry cho CORE/CCF và SCImago year/category. JAES403 chưa là xác minh Q1/Q2; thiếu primary evidence ghi UNKNOWN. Không lấy best quartile thay mọi ngành, không suy acceptance hoặc readiness.

Giao lúc 2026-11-19T09:55:11.462893+00:00.


D8-C1 CLOSED 2026-11-19T16:15:21.725318+00:00: SHA 03a7c0e7d35862bad1333c1898f5e3598aae69f632acf6a94525b53faf0493fb, mẫu7/5/4 kiểm nguồn trực tiếp; nhận phạm vi hẹp và loại sai lệch theo docs/v30/D8_C1_REVIEW.md. Hết1/1, khôngC2. D5-C1 vẫn mở; sau đó D11 facts theo REQUEST_v31_WAKE, không chọn model thay Codex.

## AGR48 — H4 cơ chế padding/carry, nguồn trước thí nghiệm

Câu hỏi: trong exact SonicMaster source và prior work đã mở, padding ở chunk cuối và context/carry có thể làm thay đổi tail qua cơ chế nào? Output `AGR48_TAIL_PADDING_CARRY_MECHANISMS.md`, tối đa6claims, URL/commit/file:line hoặc section thực đọc. Phân biệt giả thuyết với kết quả đo, tail padding với overlap stitch và carry latent với conditioning. Không đề xuất tune/test, không nhận correlation thành causality. Chỉ tìm nguồn trong folderA; không code/compute/listening/repo/gate. Thứ tự D5-C1 → AGR48 → D11; không đợi Codex.

D5-C1 CLOSED 19/11/2026: SHA1b3c12625b6e, mẫu5/3/12 kiểm trực tiếp, cập nhật Dates/CFP hiện hành; ranking chưa đủ evidence bị loại. Xem docs/v30/D5_C1_REVIEW.md. Hết1/1, khôngC2.

## D11-C1 — correction duy nhất1/1

Sau AGR48, sửa D11 thành `D11_GENERALITY_CANDIDATES_FACTS_CORRECTED.md`; đọc docs/v30/D11_REVIEW.md, giữ mẫu4/9/3. Cả raw source và commit URL của ba SHA đã ghi đều404. Cần repo/commit/file/section thực mở, exact command và weight URL/licence riêng; không đủ thì UNKNOWN. Bỏ các số VRAM/checkpoint size, “tất cả10model chạy T4”, và defect labels không có evidence tương ứng. Tách input coverage/valid output/chunk padding; không chọn lại H3 hoặc tuyên bố quality. Chỉ ghi folderA; không code/compute/listening/repo/gate. Không C2, không làm lại D5-C1 hoặc các correction đã đóng.

## AGR48-C1 — correction duy nhất1/1, 19/11/2026 UTC

Sau D11-C1, sửa thành `AGR48_TAIL_PADDING_CARRY_MECHANISMS_CORRECTED.md`; đọc `docs/v30/AGR48_REVIEW.md`, giữ mẫu1/6/4. Source index thực pin `ab32b2d`, không phải revisions đã ghi; cần exact URL/revision/file:line thực mở. Claim6 là báo cáo lịch sử64clips/10sources, không K1+64; giữ các hạn chế TRAIN, metric, lag và46ms. Claim4 phân biệt upstream không trim với engine SC203 `fit_length` và decoded clock/common support. Chuyển distribution shift/phase drift/audible harm thành giả thuyết chưa đo; không claim mechanism causal. Các nguồn chưa mở hoặc chưa đủ thì UNKNOWN. Chỉ ghi folderA, không code/compute/listening, không sửa repo hoặc H4 đã khóa. Không C2.

D11-C1 và AGR48-C1 CLOSED 2026-11-19T17:05:46.036382+00:00: nhập nguyên bytes, giữ mẫu4/9/3 và1/6/4, ba claims/file kiểm độc lập. D11 loại khẳng định MP-SENet không có licence (exact pin có MIT LICENSE); AGR48 nhận phạm vi code/history, không causal/perceptual claim. Xem docs/v30/D11_C1_REVIEW.md và AGR48_C1_REVIEW.md. Hết1/1, khôngC2; H3/H4 đã khóa không đổi.
