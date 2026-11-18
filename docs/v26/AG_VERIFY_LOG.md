## AGR46-C1 — 2026-11-18T18:51:29.501396+00:00, đóng correction 1/1

Nhập SHA `a5ae57fac05a85ac99e75f198f40e9ada517841ab4e290ae88d0f397e5d4e8ee`, giữ mẫu 4/1/2. Claim 4 vẫn thiếu nguồn và bị loại; claim 1/2 chỉ nhận phạm vi implementation/framework tự kiểm ở paper gốc, metadata workshop 2023 đã đúng. Claim 3 UNKNOWN, claim 5/6 không nhận. Delivery thiếu canonical URL/version; SELF_CHECK không thay kiểm độc lập. Không C2. [Review cuối](../v29/AGR46_C1_REVIEW.md), [receipt](../../outputs/v29/provenance/agr46_c1_review.json).

## AGR46 — mẫu 4/1/2, kiểm ngày 18/11/2026 UTC

SHA nhập `4d2ead0c9dd63d60f62a0e7d763ffe82d0093a55f6898b33989b237743cc21a3`; giữ mẫu khóa trước kiểm nguồn. Claim4 UNSUPPORTED (universal không nguồn); claim1 PARTIAL (mir_eval không chứng minh chuẩn hóa toàn ngành); claim2 PARTIAL/METADATA_ERROR (mir_ref là workshop NeurIPS 2023). Chỉ dùng phạm vi tự kiểm, không chấp nhận toàn file hoặc SELF_CHECK. Đã giao AGR46-C1, correction duy nhất 1/1. [Review và URL/sections](../v29/AGR46_REVIEW.md), [receipt](../../outputs/v29/provenance/agr46_review.json).

# Kiểm chứng output Antigravity

## 17/11/2026 — AGR-00 / AG_LEARNING_NOTES.md
Import: `ag_import/20261117/AG_LEARNING_NOTES.md`, SHA256 `03a4dcf835e4ec1837b28b2ad836e3a0aacc69f6728ca8c8ff2870580e97fec4`.
Chọn ngẫu nhiên có thể tái hiện: `random.Random(int(sha256[:16],16)).sample(range(1,7),3)` → Q3, Q5, Q4. Đã mở trực tiếp source ghim trong worktree sau import; đây là kiểm metadata/code, không compute khoa học.

| Claim | Đã kiểm | Verdict |
|---|---|---|
| Q3: pooled train first-third giữ25%, infer zero/CFG | `U/official_model.py:524–531` đúng cơ chế train; infer thực tế :421–426, đoạn trích AG đánh số422–427 bị lệch1. | FAIL về file:line chính xác; cơ chế đã tự xác minh, chỉ dùng cơ chế với dòng sửa. |
| Q5: clamp trước carry, clamp dòng166 | `U/infer_single.py:163–170`: clamp thực tế165, tail169, encode170; comment164. Fullsong :255–260 không clamp. | FAIL citation/numbered quotation; quan hệ clamp→carry PASS khi tự mở nguồn. |
| Q4: ptload_batch empty prompt/100 Euler | `U/inference_ptload_batch.py:277–293`: text rỗng277, steps100 tại284, Euler292. | PASS. |

Quy tắc sử dụng: file có FAIL nên không tiếp nhận nhãn “all6 verified”; chỉ dùng claims đã tự kiểm ở bảng trên. Không kế thừa venue2027 hoặc kết luận “giảm nghiêm trọng”. Decode645×2048 cần trace/model config, không chỉ hai dòng gọi encode/decode. `U/` = `outputs/v25/provenance/upstream/`. Đã gửi yêu cầu sửa qua AG_REQUESTS (không ghi vào thư mục Antigravity).

## 17/11/2026 — AGR01/02/03

Ba file import nguyên byte, SHA trong IMPORT_LOG. Chọn3 claims/file bằng `random.Random(int(sha256[:16],16)).sample(claims,3)` trước khi mở nguồn. AGR03 dùng6 mục (metadata fields, TRAIN intervals, degradation functions, IR paths, split counts, alt prompt training); AGR01 dùng1…16; AGR02 dùng8 hàng repo. Source đã kiểm trùng Git object, lưu tại `outputs/v26/provenance/ag_sources/`; commit/SHA trong `ag_claim_source_pins.json`. Chưa xác minh HEAD remote.

| File/claim chọn ngẫu nhiên | Kiểm độc lập | Verdict |
|---|---|---|
| AGR03 / IR paths | SonicMaster `dataset_scripts/degrade_final_chunks.py:49–55` đúng paths hard-coded và glob. Chưa kiểm Issue3/Drive links, không dùng chúng làm fact. | PASS paths. |
| AGR03 / alt prompt training | `train_ptload_inference.py:492–500`: alt_text xác suất0,4 khi args.text_cfg bật. | FAIL vì thiếu điều kiện; chỉ dùng fact có điều kiện. |
| AGR03 / TRAIN intervals | `outputs/v25/provenance/longform_metadata_audit.json`:23500 TRAIN sources, mỗi nguồn1 interval30s;0 contiguous90s. | PASS; không suy ra khả năng lấy track gốc ở nơi khác. |
| AGR01 / Item1 | `U/infer_single.py:113–124` đúng loop/stride/pad. AG gọi một chunk là S_off sai quy ước SC203. | PASS cơ chế; FAIL tên arm. S_on=SkipChunk, S_off=official. |
| AGR01 / Item7 | `U/official_model.py:524–531` đúng clean first-third/dropout75%; infer thực tế:421–426. | PASS cơ chế; FAIL citation infer lệch1 dòng. |
| AGR01 / Item11 | Gate>1 ở `U/official_model.py:389`, default1 ở `U/infer_single.py:43`, không phải354/46. | FAIL citations; CFG tắt mặc định chưa chứng minh defect. |
| AGR02 / Apollo | e84bcacc… `inference.py:118–124,174–183` đúng stop/comment. | PASS code; comment không phải bằng chứng thực nghiệm độc lập. |
| AGR02 / VoiceFixer | `voicefixer/base.py:117–138` đúng stride30/concat; có peak-scale131–132 và trim135. | FAIL bảng “không normalize”; chỉ dùng loop/scale/trim đã kiểm. |
| AGR02 / AudioSR | `inference.py:76–90,118–139` đúng loop dư khi overlap>0, trim từng chunk, loudness normalize. | PASS giới hạn này; mảng cuối cấp theo số chunks:95, chưa suy trim toàn file. |

Kiểm bổ sung AGR01 Item10: `U/official_model.py:444–446,470–497` thực hiệnN Euler updates với dt=1/N; không đánh giá derivative tại0 không đồng nghĩa không tích phân đến0. Comment sai không chứng minh bug endpoint. Không mở K5 thêm timestep0 từ kết luận này. AGR02 hai phép thử đề xuất vẫn trên SonicMaster, chưa đáp ứng replication mô hình khác; ngân sách0,05GPU-h chưa có trace. Cả ba file có FAIL/giới hạn: chỉ claims tự kiểm mới được sử dụng.

## 17/11/2026 13:10 VN — AGR07, ba bản CORRECTED

Đã import nguyên byte; SHA và lựa chọn ngẫu nhiên trước kiểm trong `outputs/v26/provenance/ag_corrected_import.json`. Cùng seed rule SHA như trên: SonicMaster15/7/6; cross-repo Demucs/AudioCraft/TangoFlux; dataset split_counts/metadata_fields/alt_prompt_training. Mở source ghim trực tiếp; ba nguồn mới đối chiếu Git object và lưu trong `ag_corrected_source_pins.json`. Các nhãn “None / all verified” trong OUTBOX không phải bằng chứng.

| Claim | Bằng chứng độc lập | Verdict |
|---|---|---|
| SonicMaster15: explicit PCM_S/16 bit tại186; fullsong FLAC276 | `U/infer_single.py:186` chỉ tạo Path; :192/194/197 gọi soundfile không đặt subtype. Fullsong export ở280, không phải276. | FAIL code quotation/citations. Không suy bit depth hoặc integer wrapping khi chưa kiểm runtime. |
| SonicMaster7: clean first-third, giữ25%, first chunk None | `U/official_model.py:421–426,524–531`; `infer_single.py:137–150`. | PASS cơ chế. Zero cũng là một điều kiện training; không suy defect chất lượng. |
| SonicMaster6: carry10s encode mode | `U/infer_single.py:169–170`; `inference_fullsong.py:259–260`. | PASS thao tác carry; số215 là suy từ hop/config, không coi là trace mới. |
| Demucs: normalized OLA và không có chunk dư | Git e976d93, `demucs/apply.py:257–299`: offsets=range(0,length,stride), out có length gốc, chia sum_weight. | PASS chuẩn hóa/length. FAIL nhãn “No redundant chunk”: range vẫn có start cuối dù chunk trước phủ đủ. Không suy không có artifact từ OLA. |
| AudioCraft: nối token rồi decode | Git896ec7c, `audiocraft/models/genmodel.py:243–266` đúng while, cắt prompt tokens, torch.cat và decode. | PASS cơ chế/citation; không chứng minh mọi discontinuity biến mất. |
| TangoFlux: trim theo duration | Git164420f, `tangoflux/__init__.py:57–60` có decode/trim. Phạm vi AG42–56 không chứa trim. | PASS cơ chế tự kiểm; FAIL citation. |
| Dataset split_counts | Receipt metadata SHA c3fbba90…; kiểm danh tính/count trong `ag_dataset_claim_check.json`: TRAIN164500/23500; val3500/500; test7000/1000. | FAIL: bản sửa đảo val và test. Chỉ metadata, không đánh giá official test. |
| Dataset metadata_fields: clip_start=0, clip_end=30, duration=30 | Cache `00001.json:1`, SHA a4412180…: source1000079 có start106/end136/duration213. Interval dài30 nhưng offset không phải0; duration không thể mặc định là clip duration. | FAIL. Không suy mọi interval bắt đầu0; kết luận mỗi source chỉ một interval30s vẫn dựa audit trước, không dựa bản AG. |
| Dataset alt_prompt_training | Source ghim `train_ptload_inference.py:492–500` có guard args.text_cfg; xác suất0,4 alt_text khi guard bật. | PASS. |

Cả ba bản vẫn có FAIL, chỉ dùng claims tự kiểm. Hai paired-test proposals chưa có trace hỗ trợ runtime3,5s/chunk hoặc RTF0,05; Demucs sửa bỏ normalization còn là đối chứng nhân tạo, chưa chứng minh defect thật để chọn làm generality. Chưa launch mô hình khác.

## 17/11/2026 13:25 VN — AGR08 corrections

Copy nguyên byte; receipt `outputs/v26/provenance/ag08_verified.json` chọn ba claim ngẫu nhiên bằng SHA trước khi lưu kết luận; đã đối chiếu thêm cả sáu mục. Export bỏ subtype (Item1) và TangoFlux trim57–60 (Item3) PASS. Counts/counterexample (Items4–5) khớp receipt đã tự kiểm; nhưng SHA c3fbba90 là receipt nguồn, không phải SHA tệp `ag_dataset_claim_check.json`. Demucs (Item2) vẫn FAIL: source thật cấp out theo length tại258, chia `sum_weight` tại299 và return tại301; không có hai dòng trim/return304–305 được trích. Không suy OLA bảo đảm không clicks. Item6 chỉ giới hạn phương pháp, chưa là kết quả runtime. File FAIL; chỉ dùng các code/metadata facts tự kiểm, không dùng nguyên văn hay tuyên bố hết sai.

## 17/11/2026 — AGR05 r2, AGR04 literature và AGR06 draft

Ba bản import nguyên byte, SHA/ba claim ngẫu nhiên đã khóa trong `outputs/v26/provenance/ag_literature_import.json` trước kiểm. Nguồn/code SHA, commit và phạm vi trang đã mở ở `ag_literature_checks.json`. Không nhận tuyên bố đã đọc27 paper hoặc “all verified” trong OUTBOX.

| File / claim | Kiểm độc lập | Verdict / giới hạn sử dụng |
|---|---|---|
| Notes r2 / Q5 | `U/infer_single.py:163–170`; `U/inference_fullsong.py:255–280`: đúng clamp trước carry ở entrypoint đầu; entrypoint sau không clamp tường minh. | PASS code; FAIL phần suy “distort latents” như kết quả đã đo. Chất lượng và over-range thuộc K2, chưa scored. |
| Notes r2 / Q6 | `U/official_model.py:452–453` comment Gaussian; :457 là txt_ids, :467 là `latents.to(device)`; input latents là tham số :356. | FAIL dòng457/đoạn code gán deg_audio bị tạo sai. Chỉ dùng các dòng thật và seed-floor receipt đã có. |
| Notes r2 / Q2 | Stable Audio config :13/24 có strides; :34 ratio2048; SonicMaster config :29/30 có645/30. Config copy khớp Git object. | PASS config. Output length thực dựa trace K1/K1+, không coi phép chia floor đơn thuần là kiểm runtime của mọi convolution. |
| LIT_MAP / Apollo | [arXiv v2](https://arxiv.org/abs/2409.08514v2): Kai Li và Yi Luo, ICASSP2025; code ghim `Apollo/inference.py:118–124` dừng khi đã phủ tín hiệu. | FAIL “Lee et al.2024” như attribution venue; PASS cơ chế code đã tự kiểm. Comment padding không thay thực nghiệm paper. |
| LIT_MAP / Resemble Enhance | Source ghim `ResembleEnhance/resemble_enhance/inference.py:35–74,94–99`: FFT correlation trên log1p mel rồi dịch vị trí ghép theo offset. | PASS cơ chế lag; không gọi đây là waveform phase alignment chính xác hoặc bảo đảm hết artifact. |
| LIT_MAP / MUSHRA | [ITU BS.1534-3](https://www.itu.int/rec/R-REC-BS.1534-3-201510-I/en), PDF §5.1/5.3: phiên bản2015, reference/anchors ẩn, double blind. | PASS. Chỉ bối cảnh tài liệu; SC203 không thực hiện human listening. |
| Related draft / claim8 | [MusicGen](https://arxiv.org/pdf/2306.05284v3) p1 nói khó khăn modeling long-range; [Noise2Music](https://arxiv.org/abs/2302.03917v2) abstract nói clips30s. | FAIL độ rộng câu chung về restoration vượt training length. Chỉ dùng các phát biểu hẹp của từng nguồn. |
| Related draft / claim32 | [Sculley et al.](https://proceedings.neurips.cc/paper_files/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf) §5 pp4–5 mô tả glue code/pipeline jungles và chi phí bảo trì. | PASS hai anti-patterns; FAIL “predominantly” như thống kê tỷ lệ lỗi. Không suy loss/core model hiếm khi có lỗi. |
| Related draft / claim35 | Hai citations SonicMaster/Sculley không cung cấp khảo sát đủ để chứng minh giao điểm “crucial, underexplored”. | FAIL novelty claim; giữ như câu hỏi nghiên cứu, bỏ kết luận novelty khỏi R2. |

Kiểm bổ sung: [SyncDiffusion](https://proceedings.neurips.cc/paper_files/paper/2023/hash/9ee3a664ccfeabc0da16ac6f1f1cfe59-Abstract-Conference.html) nghiên cứu panorama ảnh; câu “guaranteeing coherent harmonic continuity” FAIL về modality và bảo đảm. LIT_MAP vẫn đề xuất sửa endpoint Euler đã bị bác trong log trước: N updates với dt=1/N đi hết khoảng, không cần thêm update tại0. Cả ba file có FAIL nên chỉ các facts tự kiểm được đưa vào related work; không chép nguyên draft.

## 17/11/2026 — AGR09, kiểm ba bản mới

Import nguyên byte và SHA tại `outputs/v26/provenance/ag09_import.json`; giữ riêng Notes r2_AGR09, không ghi đè bản trước. Chọn bằng seed SHA như trước: LIT_MAP ba hàng3/23/1; RELATED ba câu8/30/12; Notes Q1/Q6/Q3. Parser đầu của LIT_MAP bắt nhầm heading, đã ghi lại và bỏ mẫu không phải claim trước khi kiểm; mẫu chính lấy từ27 hàng bibliography. Không nhận tuyên bố đọc27 paper.

| File/claim | Bằng chứng tự mở | Kết luận |
|---|---|---|
| LIT corrected / MultiDiffusion | [PMLR ICML2023](https://proceedings.mlr.press/v202/bar-tal23a.html), abstract: ghép các quá trình diffusion theo ràng buộc chung cho ảnh/panorama. | PASS phạm vi này; audio còn là giả thuyết. |
| LIT corrected / VoiceFixer | Source ghim `VoiceFixer/voicefixer/base.py:117–138`: scale chỉ khi peak>1, trim rồi cat. | PASS code; chưa kiểm riêng venue. |
| LIT corrected / SonicMaster | [arXiv v5](https://arxiv.org/abs/2508.03448v5), abstract và journal reference ghi ICML2026; code loop và trace K1+ có decoded1320960. | PASS giới hạn; shortfall là audit/trace SC203, không gán cho paper. |
| Related corrected / câu8 | AudioCraft `genmodel.py:243–266`; Demucs `apply.py:257–301`. | PASS bối cảnh xử lý biên; không suy artifact-free. |
| Related corrected / câu30 | [BS.1387-1](https://www.itu.int/dms_pubrec/itu-r/rec/bs/R-REC-BS.1387-1-200111-S!!PDF-E.pdf), Annex1 §3.5/§5 và Annex2 §3; [BS.1534-3](https://www.itu.int/dms_pubrec/itu-r/rec/bs/R-REC-BS.1534-3-201510-I!!PDF-E.pdf) §5.1/5.3. | PASS masking/ODG và hidden reference/low-pass anchors/double blind; SC203 không chạy human listening. |
| Related corrected / câu12 | Stable Audio Open abstract44,1kHz stereo; config ghim `stable_audio_2_0_vae.json:4–5,13,24,34`; trace K1+. | PASS implementation cụ thể; tỷ lệ2048 đơn thuần không chứng minh output length của mọi pipeline. |
| Notes corrected / Q1 | `U/infer_single.py:107–124`, trace K1+ starts0/882000. | PASS. |
| Notes corrected / Q6 | `U/official_model.py:356,452–453,467`; ptload:280 đúng. `infer_single.py:141` là Generator; z_in ở145/148. | FAIL citation mới vẫn sai; chỉ dùng các dòng đúng và seed-floor evidence đã có. |
| Notes corrected / Q3 | `U/official_model.py:421–426,524–531`; `infer_single.py:140,150,169–170`. | PASS zero/clean first-third/dropout/carry. |

Kiểm thêm LIT trục(a): câu VAE tạo “độ trễ pha46,26ms per-chunk” FAIL. Thiếu2040 mẫu output không tự chứng minh intrinsic phase delay; dịch origin xuất hiện ở cách ghép theo decoded length. LIT và Notes có FAIL, chỉ dùng claims đã tự kiểm. Ba câu Related được kiểm không xác nhận toàn bộ40 câu; mọi claim khác vẫn cần nguồn độc lập trước khi dùng.

## 17/11/2026 15:02 VN — AGR10

Import nguyên byte `ag_import/20261117/AGR10_CITATION_CHECKS.md`, SHA và mẫu chọn tại `outputs/v26/provenance/ag10_import.json`. Ba hàng bibliography chọn theo SHA256 seed20261117: hàng3/17/13; tự mở nguồn chính thức.

| Claim | Bằng chứng tự mở | Kết luận |
|---|---|---|
| SyncDiffusion: title/authors/venue và cơ chế | [arXiv v3](https://arxiv.org/abs/2306.05178v3), title/authors/abstract/comments. Tên đúng là “SyncDiffusion: Coherent Montage via Synchronized Joint Diffusions”; tác giả Yuseung Lee, Kunho Kim, Hyunjin Kim, Minhyuk Sung; NeurIPS2023. | FAIL bibliography của AG; PASS giới hạn cơ chế gradient perceptual trên ảnh. Không suy hiệu quả audio. |
| Sculley et al., glue code/pipeline jungles | [PDF chính thức](https://proceedings.neurips.cc/paper_files/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf), §5 pp.4–5. | PASS bối cảnh chi phí bảo trì; tỷ lệ code minh họa không phải prevalence lỗi. |
| BS.1534-3, hidden reference/anchors/double-blind | [PDF ITU](https://www.itu.int/dms_pubrec/itu-r/rec/bs/R-REC-BS.1534-3-201510-I!!PDF-E.pdf), title10/2015, §5.1/5.3 pp.7–8. | PASS. Chỉ bối cảnh; SC203 không human listening. |
| Kiểm thêm caller/callee Q6 | `U/infer_single.py:145,147–150`; `U/official_model.py:452–453,467`. | PASS citation đã sửa. Seed-floor bằng0 phải viện dẫn phép đo Phase A; code không tự chứng minh bitwise mọi thiết bị. |
| Kiểm thêm shortfall vs clock | `U/infer_single.py:163–183`, trace K1/K3. | PASS phân biệt thiếu output và origin ghép sớm; đoạn code đánh số trong AGR10 vẫn sai từ blended (thật179) và cat (180–183). Không coi thiếu2040 là intrinsic phase delay. |

Có FAIL nên file chỉ dùng từng claim đã tự kiểm, không xác nhận cả18 nguồn hoặc phạm vi AG tự khai đã đọc. Giữ nguyên bản import để audit.

## 17/11/2026 15:32 VN — AGR11

Import nguyên byte SHA `5f12afc24914010115b02d4c7a5d826688f31dcf77d3c1ae665511a47f9bdd73`. Mẫu18 rows, chọn SHA256(seed20261117:index) trước mở URL: hàng6/8/2; receipt `outputs/v26/provenance/ag11_import.json`. Đây là kiểm ba mẫu và các sửa trọng tâm, không xác nhận toàn bộ18 nguồn.

| Claim | Bằng chứng tự mở | Kết luận |
|---|---|---|
| CFG, Ho/Salimans và workshop | [arXiv abstract/comments](https://arxiv.org/abs/2207.12598); `U/infer_single.py:43,153`, `U/official_model.py:389` | PASS authors,2022 arXiv/short2021 workshop, kết hợp conditional/unconditional; CLI default1 nhưng có tham số thay đổi, không nói code không hỗ trợ CFG. |
| DPM-Solver metadata/cơ chế | [arXiv v3](https://arxiv.org/abs/2206.00927), abstract/comments | PASS title/authors/NeurIPS2022 và giải tích phần tuyến tính của diffusion ODE. Abstract báo10–20 evaluations; FAIL số10–15 gắn cho abstract. Không dùng câu không tương thích mọi flow như định lý; cần mapping solver riêng trước áp dụng. |
| MultiDiffusion | [PMLR](https://proceedings.mlr.press/v202/bar-tal23a.html), [PDF](https://proceedings.mlr.press/v202/bar-tal23a/bar-tal23a.pdf), §3 pp.3–4 | PASS authors/ICML2023, các bước diffusion được hòa giải bằng least-squares/shared constraints trên ảnh. Không suy bảo đảm pha audio. |
| SyncDiffusion sửa metadata | [arXiv v3](https://arxiv.org/abs/2306.05178v3), title/authors/abstract/comments | PASS tên dùng “via”, Lee/Kim/Kim/Sung,NeurIPS2023 và gradient perceptual trên denoised images. Chưa xác minh các khẳng định chi phí VRAM/FLOPs cho audio. |
| AYS venue và phạm vi | [trang tác giả NVIDIA](https://research.nvidia.com/labs/toronto-ai/AlignYourSteps/), header/Paper/method; [arXiv v1](https://arxiv.org/abs/2404.14507v1), abstract | FAIL CVPR2024: trang tác giả ghi ICML2024. PASS tối ưu schedule riêng solver/model/dataset và thí nghiệm image/video/toy; không tự suy yêu cầu covariance phổ audio như điều kiện bắt buộc. |
| Stitch code sửa dòng | `U/infer_single.py:172–183` đối chiếu `nl -ba` | PASS blended179/cat180–183. Claim comb filtering cho mọi tín hiệu không phải kết quả đã đo; chỉ dùng cơ chế origin sớm và số trace đã có. |

File có FAIL nên vẫn chỉ dùng từng claim tự kiểm. Không đổi bản import. Các suy đoán phase/harmonic/audio-compute không trở thành facts trong R2 hoặc prereg.

## 2026-11-17T13:11:21.170997+00:00 — COMMUNITY_FINDINGS_v27, một lượt kiểm mẫu

Đã import nguyên byte SHA `d61999d7f528d941099aa610c88a8e2c5557cb44414004781268bc535a16c502`. Lấy mẫu claim6/3/2 bằng rank SHA256(`20261117:COMMUNITY_FINDINGS:<id>`), thêm4/5 vì là nguồn tiếng Trung được nhấn mạnh. Không nhận SELF_CHECK làm bằng chứng.

| Claim | Kết quả | Phạm vi kiểm và xử lý |
|---|---|---|
| 6 — SonicMaster không có issue seam/click và mitigation theo general docs | FAIL về mức hỗ trợ | Mở repo/all issues (6 entries), issue1 và PR5. [Issue1](https://github.com/AMAAI-Lab/SonicMaster/issues/1) là báo cáo volume fluctuation, chưa causal fix; [PR5](https://github.com/AMAAI-Lab/SonicMaster/pull/5) đã có geometry/clock fix từ24/08. Link repo không chứng minh vắng báo cáo hoặc khuyến nghị tổng quát. Chỉ nhận các facts tự đọc, không nhận claim âm rộng. |
| 3 — issue147 và WebDataset | FAIL quote/diễn giải fix | Đọc body và toàn bộ4 comments [issue147](https://github.com/Stability-AI/stable-audio-tools/issues/147). Có user report file cực dài làm loader lỗi; comment cuối báo lọc oversized files giúp chạy tiếp. WebDataset được người khác nói giảm một vấn đề memory leak, không phải fix cuối đã kiểm cho artifact âm thanh. Câu gắn nhãn Verbatim trong file không khớp nguyên văn. |
| 2 — issue196/137, normalization−3dB | FAIL quote/khái quát | Đọc body và3 comments mỗi issue. [Comment196](https://github.com/Stability-AI/stable-audio-tools/issues/196#issuecomment-2889245204) có anecdote normalization khoảng−3dB; không chứng minh latent-space break hoặc causal fix. [137](https://github.com/Stability-AI/stable-audio-tools/issues/137) nghi chưa load VAE đúng. Không có câu Verbatim như file nêu. |
| 4 — CSDN | UNVERIFIED, loại khỏi bằng chứng | Mở URL `your_tech_path/article/details/AI_Audio_Seams` thất bại; không có nội dung nguồn để đối chiếu. Không kết luận URL chắc chắn không tồn tại chỉ từ lỗi truy cập. |
| 5 — Aliyun | UNVERIFIED, loại khỏi bằng chứng | Mở URL `/article/VAE_Artifacts` thất bại; không xác minh được tác giả/ngày/đoạn trích. |

Quyết định: chỉ dùng facts tự kiểm (các báo cáo có giới hạn và PR5); không dùng câu quote hoặc nguồn4/5. AGR14 là vòng sửa duy nhất cho file này. Sau đó claim vẫn FAIL/UNVERIFIED bị bỏ, không thêm vòng sửa. Không nghe hoặc tải audio trong issues.

## 2026-11-17 13:24 UTC — A4 CONSISTENCY_PIPELINE_AUDIT, kiểm cả ba claim

Import nguyên byte SHA256 `bcb73cac64e0a21fb726b83a904d321bf12df68c056c64f557275fab7556a261`. File chỉ có ba claim nên kiểm toàn bộ, không cần lấy mẫu. Bằng chứng: `outputs/v27/provenance/a4_consistency_verified_20261117.json`; Mac chỉ đọc metadata và hash, không tính metric hoặc CI.

| Claim của A4 | Kết quả | Đối chiếu đã thực hiện |
|---|---|---|
| K1 ở PIPELINE_AUDIT dòng 7 thiếu chunk metadata hashes trong importance-SonicMaster-fad_clap.json | FAIL: sai claim và sai nguồn | Dòng 7 là kết quả TRAIN12 kế thừa, không nêu count hash. K1+ ở dòng 9; manifest `v26-k1plus-aggregate-pilot-r1` có đúng 30 local outputs, kiểm SHA256/bytes đều PASS. JSON importance thuộc Phase A. |
| K4 aggregate hashes không có trong importance-summary.json | FAIL: sai nguồn | Manifest `v26-k4-aggregate-r1` có đúng 29 outputs; mọi file tồn tại, bytes và SHA256 PASS. Không thể suy mismatch K4 từ summary của Phase A. |
| K2 có 153 metadata hashes nhưng không thấy trong importance-inputs.json | FAIL: sai nguồn | Manifest `v26-k2-inference-pilot-r1` có 153 outputs; kiểm lại toàn bộ bytes/SHA256 PASS, khớp receipt `outputs/v26/provenance/k2_inference_verified.json`. |

Không nhận kết luận của A4 rằng bằng chứng ở dataset chưa công bố hoặc archive khác. Đã thêm link trực tiếp đến ba manifest trong bảng audit để giảm nhầm nguồn. Tự phát hiện và sửa một câu cũ ở hàng K1: “replication v26 chưa chạy” không còn đúng sau pilot K1+; đây là lỗi trạng thái mô tả, không đổi số hoặc verdict. AGR15 là tối đa một vòng sửa của A4, không chặn job/verdict; claim vẫn không đủ nguồn sẽ bị bỏ.

## v28 — kiểm các file tồn sau v27, 17/11/2026

Mẫu được khóa trước kiểm tại `outputs/v28/provenance/ag_claim_samples.json`; SHA bản import ở IMPORT_LOG. Claim đánh theo các nhận định chính theo thứ tự xuất hiện, bỏ SELF_CHECK/OUTBOX lặp lại. File có đúng ba claim kiểm cả ba. Receipt code/hash: `outputs/v28/provenance/ag_verification_sources.json`. PASS chỉ áp dụng câu được nêu, không xác nhận toàn file.

| File; mẫu | Kết quả từng claim và phần thực sự kiểm | Xử lý |
|---|---|---|
| CODE_AUDIT; 2/1/4 | 2 PASS `_zero_pad_modulo_sequence`, autoencoders.py:108–115; 1 PASS code pad ở infer_single.py:118–124 nhưng không mới: đúng vòng SkipChunk đã biết; 4 PASS duration_padding_sec=6 ở generation.py:103,159, có điều kiện adapt_duration | Không mở K mới từ padding; giữ facts code có phạm vi |
| PAPER_BAR; 10/2/8 | 10 UNVERIFIED “Understanding the Reproducibility of Diffusion Models” không URL/tác giả; 2 FAIL tên AudioSR/kiến trúc: [arXiv2309.07314v1](https://arxiv.org/abs/2309.07314v1), title/abstract là “at Scale”, diffusion-based, không phải tên “with Audio-Spectrogram Transformer”; 8 UNVERIFIED title chung “Various, IEEE Access”, không nguồn | Bỏ cả ba claim; C8 tự đọc vẫn là bằng chứng chính, không thêm vòng sửa bibliography |
| NEXT_IDEAS_AG; 6/5/3 | 6 FAIL kết luận consistency discrepancies: kiểm manifest K1+/K4/K2 đều khớp; 5 FAIL CUDA driver tự đặt default half: `.to(device)` ở TangoFlux:44–45 và [Module.to docs](https://docs.pytorch.org/docs/2.15/generated/torch.nn.Module.html#torch.nn.Module.to) chỉ cast khi có dtype; 3 PASS VolumeNorm có LUFS target ở utils.py:153–180, không suy mọi entrypoint dùng nó | Không nhận summary “all audited” hoặc dtype risk thành defect |
| AGR12_COMMUNITY_AUDIO_EDGES; 2/3/1 | 2 FAIL câu quote “break the latent space”: [issue196](https://github.com/Stability-AI/stable-audio-tools/issues/196) body/comments không hỗ trợ câu đó, chỉ anecdote normalization; 3 PASS nội dung user [TangoFlux31](https://github.com/declare-lab/TangoFlux/issues/31) về duration dưới10s, không maintainer validation; 1 FAIL quote “structural breakdown…”: [issue154](https://github.com/Stability-AI/stable-audio-tools/issues/154), body và comments chỉ báo quality/conditioning suy giảm sau tăng sample_size | Giữ anecdote hẹp tự đọc, bỏ quote không đúng; không yêu cầu sửa tiếp vì cùng họ COMMUNITY đã có AGR14 |
| AGR14_COMMUNITY_CORRECTED; 2/1/3 | 2 PASS lọc oversized files, issue147 comments và log v27 tự đọc; 1 PASS PR5 code geometry/clock ở head ghim, nhưng nhãn Maintainer không được xác minh: tác giả zonnart17-collab; 3 PASS chỉ anecdote −3dB, comment2889245204 | Vòng1/1 kết thúc; giữ fact hẹp, bỏ vai trò maintainer và mọi ngụ ý chất lượng đã đo |
| AGR15_CONSISTENCY_CORRECTED; 3/2/1 | PASS cả ba: K2 có153 outputs, K4 có29, K1+ có30; đọc lại từng file, bytes/SHA256 đều PASS | Vòng1/1 kết thúc. Báo cáo cũ dùng importance Phase A, không phải nguồn K. Chưa thấy bằng chứng chính xác rằng đã dùng v11 như thông tin người dùng kể |
| ISSUE_PATTERNS; 3/2/1 | Cả ba UNVERIFIED: link GitHub search/issues-list không ghim issue, version, comment hoặc nội dung hỗ trợ từng kết luận | Loại cả ba; không mở broad crawl lại |
| VAE_PADDING_AUDIT; 3/2/1 | 3 FAIL suy inference-only/training chưa thấy padding: loader official_utils.py:56–66,76–92 có pad; 2 PASS phạm vi riêng degradation script không chứng minh training loader; 1 PASS nhóm EQ/Dynamics/Reverb/Stereo/Amplitude tại degrade_final_chunks.py:60–90 | Bỏ kết luận chưa từng thấy padding trong train; không suy phân phối train chỉ từ script degradation |
| BUFFER_ALIGNMENT_AUDIT; 2/1/4 | 2 PASS pad cuối dòng122; 1 PASS stride/start dòng113,124; 4 FAIL kết luận robust against cumulative drift: stitch infer_single.py:173–183 nối theo decoded length, không input start; K1 trace đã đo shortfall | Không bỏ clock-drift evidence vì lập luận integer slicing của A |
| NORMALIZATION_AUDIT; 3/1/2 | 3 UNVERIFIED quan hệ −3/−16dB với latent stability, chỉ hypothesis; 1 PASS LUFS T.Loudness dòng153–175; 2 PASS declip khi peak≥1 dòng179–180 | Chỉ dùng code facts của class, không nhận effect quality hoặc mặc định pipeline |
| DT_TYPE_AUDIT; 3/2/1 | 3 FAIL CUDA driver khiến `.to(device)` tự đổi half; 2 PASS generate gọi inference_flow/decode không cast dtype tại __init__.py:47–59; 1 PASS ctor không nêu dtype ở :32–45, không chứng minh dtype toàn call graph | Bỏ causal half-precision claim; không mở K precision từ câu này |
| STITCHING_AUDIT; 2/3/1 | 2 UNVERIFIED clicks, không có phép đo; 3 FAIL/thiếu phạm vi “không có core.py”: file `src/v25/engine/core.py` hiện có, không có trong upstream không phải không tồn tại; 1 PASS alpha+beta=1 tại infer_single.py:177–179, nhưng gọi crossfade “không là OLA” quá tuyệt đối | Giữ weighted crossfade code; không nhận artifact hoặc taxonomy thuật ngữ |
| D1_SEPARATORS; 1/3/2 | 1 FAIL hỗ trợ SOTA: URL anvuew/BS-Roformer trả404, không benchmark/version; 3 PASS Demucs README License ghi MIT, phải kiểm weights trước dùng; 2 PASS repo chính thức xác nhận4 stems/v4, chưa chứng minh đứng đầu hiện tại | AGR17 là vòng sửa duy nhất; T4 khả thi có receipt nội bộ T6 độc lập, không phải đo mới |
| D2_SEPARATE_THEN_PROCESS; 3/2/1 | Cả ba UNVERIFIED: UVR/MSNet/MSR không có URL/version/section; “Search result[n]” không nguồn truy cập được | AGR18 là vòng sửa duy nhất; không coi các hệ thống này là prior art đã xác minh |
| D3_VENUES; 2/5/4 | 2 PASS ICLR A* tại [ICORE2026](https://portal.core.edu.au/conf-ranks/?by=all&page=1&search=iclr&sort=atitle&source=all); 5 PASS nhãn best-Q1 2025 tại [SCImago TISMIR](https://www.scimagojr.com/journalsearch.php?q=21101092537&tip=sid), chưa khẳng định mọi category Q1; 4 UNVERIFIED TASLP Q1 từ link IEEE không phải ranking và không có năm/category | AGR19 bổ sung bảng ranking chính xác, vòng1/1; chưa chọn venue từ list chung |

Kết luận vận hành: không dùng claim chưa tự kiểm. Không sửa bản import. Các file audit code cũ đóng ở facts đã kiểm, không dành thêm vòng sửa. D1/D2/D3 được tối đa một vòng hoàn thiện nguồn.

## v28 — kết thúc vòng sửa D1/D2/D3; kiểm AGR16 (17/11, lượt 14:54 UTC)

SHA và mẫu theo `outputs/v28/provenance/ag_corrected_imports.json`. Với D1/D2/AGR16 có ba claim chính, kiểm cả ba; D3 lấy 1/3/5 bằng SHA-rank. Không nhận SELF_CHECK là phép kiểm độc lập.

| File; mẫu | Kết quả và nguồn trực tiếp đã đọc | Quyết định |
|---|---|---|
| D1 corrected; 2/1/3 | 2/1 PASS licence code MIT tại LICENSE của [Demucs](https://github.com/facebookresearch/demucs/blob/main/LICENSE) và [lucidrains](https://github.com/lucidrains/BS-RoFormer/blob/main/LICENSE). 3 cảnh báo chung về weights chưa ghim bằng chứng; tự kiểm [tác giả Demucs](https://github.com/facebookresearch/demucs/issues/327#issuecomment-1134828611): weights chỉ scientific use, không thuộc MIT | Giữ hai fact code và permission scientific riêng; không nhận ranking/model-size/T4 chưa đo từ A. Vòng 1/1 đóng. |
| D2 corrected; 3/1/2 | 3 PASS trong phạm vi README repo theMoro dùng Apollo/GAN, không là bằng chứng paper Zang dùng GAN. 1 FAIL ghép tác giả/paper với repo: [Zang paper](https://arxiv.org/abs/2505.21827) là MSR/U-Former; [repo theMoro](https://github.com/theMoro/music_source_restoration) đi với [Morocutti et al.](https://arxiv.org/html/2610.08284v1). 2 UNVERIFIED: README [Mamba-S-Net](https://github.com/NMLAB8/Mamba-S-Net) chỉ ghi kiến trúc dựa SCNet, không chứng minh title/tác giả MSNet của A hoặc restoration/remix | Dùng prior art tự kiểm trong V-L2; bỏ association sai. Vòng 1/1 đóng, không nhờ sửa tiếp. |
| D3 corrected; 1/3/5 | 1 UNVERIFIED record NeurIPS ở lượt này: portal không truy cập được, homepage không đủ. 3 UNVERIFIED Qualis A1: ISMIR homepage không cung cấp nguồn ranking đó và Qualis không là CORE. 5 UNVERIFIED nhãn Q1 chung: thiếu năm/category; SCImago trả403 ở lượt này. Receipt trước chỉ hỗ trợ best-Q1 2025, không mọi category. Ngoài mẫu đã mở lại [ICLR ICORE2026](https://portal.core.edu.au/conf-ranks/?by=all&page=1&search=iclr&sort=atitle&source=all), PASS A* | Không chọn venue từ bảng corrected. Giữ ICLR A* 2026 và prior observation TISMIR có scope; không biến lỗi truy cập thành refutation. Vòng 1/1 đóng. |
| AGR16; 1/3/2 | Cả ba FAIL về citation support: DAC paper §1–2 không chứng minh solo-vocal sparsity claim; [X-Codec abstract](https://arxiv.org/abs/2408.17175v3)/README bàn semantic/RVQ, không phase-misalignment cause của metallic vocal; [DACVAE README](https://github.com/facebookresearch/dacvae) không có dense-mix masking comparison như A dẫn | Không dùng các causal claims. V-L3 ghi câu hỏi mở, V0 sẽ đo. AGR20 là tối đa một vòng sửa của AGR16; không chặn V0. |

## v28 — AGR20/AGR21 và khôi phục bản R2 sau handoff

Import nguyên byte và mẫu SHA-rank tại `outputs/v28/provenance/ag20_ag21_import.json`. Không ghi vào thư mục Antigravity. Kiểm ngày 17/11/2026; SELF_CHECK không là bằng chứng.

| File; mẫu | Kết quả kiểm trực tiếp | Quyết định |
|---|---|---|
| AGR20; 3/1/2 | 3 và 1 UNVERIFIED: không có search log/phạm vi, URL hay phiên bản hỗ trợ kết luận không tìm thấy nghiên cứu causal/paired; chỉ xác minh được A đã viết câu đó. 2 UNVERIFIED: “ISMIR 2026 papers/search results” không định danh paper hoặc phần đọc, nên không kiểm được forensic masking claim. | Đây là vòng sửa 1/1 của AGR16, đóng. Bỏ cả ba claim khỏi bằng chứng khoa học; không suy rằng nghiên cứu ấy không tồn tại. V-L3 giữ câu hỏi mở. |
| AGR21; 4/3/1 | 4 PASS nội dung gate tại V0_DIAGNOSTIC:36–44; commit `a456b245fc` lúc 14:49:23Z trước scorer p0 submit 15:28:57Z. 3 PASS setting tại prereg:11, môi trường T6 đúng đường dẫn prereg, và `v0-inference/result.json` (`separator_settings`, checkpoint SHA); V0 không có file environment.json riêng. 1 PASS manifest K1+ aggregate có 30 outputs, tất cả hash kiểm lại khớp; FAIL locator R2:26 vì dòng đó dẫn receipt inference64, không phải pilot manifest. File không ghi SHA/version đã đọc. | Chỉ giữ facts tự kiểm; không nhận nhãn audit toàn R2/PAPER_DECISION PASS. Không cần sửa thêm vì đã tự đối chiếu các câu quyết định ở R2:73–81 và PAPER_DECISION: mục quy tắc: GO khác WIN, pseudo-reference khác true stem, chưa chọn tuyến. AGR21 đóng ở phạm vi này. |

Ngoài mẫu, V0 inference result thực có 8 source IDs và toàn bộ 14 collected hashes khớp manifest; các số trong R2 là inference metadata, không quality verdict. R2 prior-art paragraph đã mở lại arXiv2505.21827v1 abstract, arXiv2610.08284v1 §1–2 và README `theMoro/music_source_restoration`; attribution tách Zang/U-Former khỏi Morocutti/Apollo. PDF hoàn tất lúc 15:48:10Z; kiểm 5 trang (4 chính + 1 phụ lục), phần prior art mới trang 3 không bị cắt.

## AGR22 — kiểm trước khi dùng (2026-11-17T16:23:45.976638+00:00)
Đã nhập SHA tại `outputs/v28/provenance/agr22_import.json`; chỉ có ba claims, chọn cả ba theo thứ tự seed 20261117: 1,3,2. Claim1 FAIL: không URL/log query nên không xác minh được “không tìm thấy”. Claim2 FAIL: không nguồn cho genomics, không liên quan quyết định. Claim3 PARTIAL: A2SB có thật; tự đọc paper v2 §3.6 và code commit02ddff01 cho thấy MultiDiffusion mỗi step, gần hơn các prior art ảnh. Không nhận khẳng định phân biệt cơ chế từ SELF_CHECK. AGR23 là vòng sửa duy nhất, không chặn thí nghiệm. Evidence tự kiểm: `outputs/v28/provenance/a2sb_prior_art.json`.

## AGR23 — đóng sau vòng sửa 1/1
Đã nhập `docs/v26/ag_import/20261117_v28_k7/AGR22_AUDIO_LATENT_CONSENSUS_CORRECTED.md`, SHA256 `f8feecdc2e8b7bc79261f91fbdb3080ef93c832092f50328d68e8a343b68d60c`. Mẫu SHA-rank seed20261117: 3, 4, 1. Cả ba FAIL về evidence: chỉ có tên GitHub/Stability-AI, ISCA Archive hoặc ArXiv chung, không URL, commit/version hay section để mở. Không nhận SELF_CHECK3/3 hoặc UNVERIFIED=N/A; không suy không tồn tại paper từ search không có log. Không nhận claim nào, không yêu cầu sửa tiếp. Facts A²SB Codex đã kiểm độc lập ở `learn/K7_PRIOR_ART_UPDATE.md` vẫn giữ nguyên. Receipt `outputs/v28/provenance/agr23_import_checked.json`.

## AGR24 — kiểm cả ba hàng ứng viên, v28a
Đã import nguyên bytes/SHA256 theo `outputs/v28/provenance/agr24_checks.json`. Hai URL không truy cập được bằng GitHub connector; README MSR đã mở không hỗ trợ OLA50%/licence. Không nhận claim nào vào lựa chọn model. AGR25 yêu cầu một vòng sửa duy nhất; không lặp D1–D3.

## AGR25 — đóng sau vòng sửa duy nhất, 17/11 17:55 UTC
Đã nhập nguyên byte bản corrected, SHA256 `18a66a0f837984a2943b74c7ed2b7052a1a0de695afd262e543174e2cbb2b631`. Bảng có đúng ba hàng; kiểm cả ba, không còn hàng chưa lấy mẫu. Giữ riêng fact được kiểm và phần không có bằng chứng:

| Hàng | Nguồn thực mở | Kết luận |
|---|---|---|
| Apollo | GitHub API repo `lucidrains/apollo` trả 404 tại lần kiểm | UNVERIFIED canonical URL/licence/chunking; không suy repo không bao giờ tồn tại. Không nhận hàng này. |
| AudioSR | [LICENSE](https://github.com/haoheliu/versatile_audio_super_resolution/blob/main/LICENSE), blob `7f2b58612adb4f7ca2a0ec6a75ba0bc715260e29`; [README](https://github.com/haoheliu/versatile_audio_super_resolution/blob/main/README.md), blob `7fd6e788afb044f8bb0242228c1a3ec2aa41edef`, Commandline Usage | PASS licence code MIT; URL corrected có thật. Không có `--chunking` trong usage được mở; claim native flag UNVERIFIED. Không nhận licence weights hoặc T4 feasibility. |
| MSR | [LICENSE](https://github.com/CPJKU/music-source-restoration/blob/main/LICENSE), blob `955ae3ff1d944ea3d62535468fae9baee7e6d995`; `inference.py` đúng URL được A dẫn trả 404 | PASS licence code MIT. Locator inference.py không kiểm được; không nhận native OLA, weights hoặc T4 feasibility. |

Hai fact licence code được giữ trong phạm vi trên; SELF_CHECK 3/3 không được nhận. Không chọn model, không mở generality trước K WIN. AGR24/25 đóng, không yêu cầu sửa vòng nữa. Hạn chế licence weights/compute còn thiếu không được lấp bằng suy đoán.

## AGR26 — kiểm ba claim, 2026-11-17T18:19:51.181672+00:00
Đã nhập nguyên byte/SHA theo agr26_import.json; mẫu SHA-rank seed20261117 là1,2,3, toàn bộ ba hàng. Claim1 UNVERIFIED: “literature survey” không là nguồn mở được, không nhận theoretical ceiling cho audio. Claim2 PARTIAL: đã mở [Analog Bits v2](https://arxiv.org/html/2208.04202v2), abstract/§2/Algorithms1–2: đổi training và dùng dự đoán trước tại sampling; paper kiểm ảnh/captioning, không hỗ trợ câu temporal coherence audio. Claim3 PARTIAL: prereg K6 và adapter xác nhận inference-only/no retrain; không chứng minh novelty. K6 thực nghiệm hiện KILL oracle, input/self chưa chạy. Không nhận SELF_CHECK3/3 hoặc claim audio prior art nào. AGR28 là vòng sửa duy nhất của AGR26; giữ facts địa phương đã tự kiểm. Receipt `outputs/v28/provenance/agr26_source_checks.json`.

## AGR27/28/29 — 2026-11-17T18:46:20.984973+00:00
Đã nhập nguyên bytes/SHA và kiểm cả ba claims mỗi file. AGR27: KILL V0 được decision gốc xác nhận; phần controls A chỉ trỏ header, Codex đã độc lập so24dòng; gate-before-run được xác nhận bằng bytes prereg tại hai submission commits, không chỉ line41. AGR29: hai verdict đúng theo decision JSON; claim A đã kiểm31hash chưa có evidence trực tiếp, Codex đã kiểm độc lập. Cả hai file thiếu SHA/thời điểm đọc; footer01:50VN nằm sau thời điểm import thực nên không dùng làm provenance. AGR30/31 yêu cầu đúng vòng sửa1/1, không thay verdict.

AGR28 là vòng sửa cuối của AGR26. Claim1 thiếu nguồn ceiling: DROP. Đã mở lại [Analog Bits v2](https://arxiv.org/html/2208.04202v2), phần Self-Conditioning/Algorithms1–2: thay training và dùng dự đoán trước khi sampling; chỉ giữ fact hẹp, không nhận audio-prior-art/headroom claim. Claim3 đúng về thiết kế inference K6 theo k6_reference.py, không chứng minh novelty. Đóng AGR26/28, không sửa nữa. Receipt `outputs/v28/provenance/agr27_28_29_checks.json`.

## 2026-11-17T19:32:36.550024+00:00 — đóng AGR27/30 và AGR29/31 sau vòng sửa 1/1
Đã nhập nguyên văn với SHA256; kiểm toàn bộ ba claims mỗi file. Source hashes và kiểm từng claim: `outputs/v28/provenance/agr30_31_checks.json`.

| File / claim | Kiểm độc lập | Kết luận |
|---|---|---|
| AGR30 / 1 | V_TRACK:7 khớp decision.next_action; SHA A ghi là bản cũ | Giữ KILL; không nhận current readback của A |
| AGR30 / 2 | Line30 chỉ là header; receipt controls Codex vẫn khớp report/source | Loại attestation của A; giữ controls Codex đã kiểm |
| AGR30 / 3 | Path A dẫn không tồn tại; prereg thực khớp bytes tại hai submission commits | Citation FAIL; chronology giữ theo kiểm Codex |
| AGR31 / 1 | K6 decision và report:5 cùng KILL | Giữ verdict; không nhận attestation hash của A |
| AGR31 / 2 | K5 decision và report:5 cùng INCONCLUSIVE_PILOT/SCALE_TO_64, R10 | Giữ verdict; chưa scale WIN |
| AGR31 / 3 | Report:3 thuật lại kiểm Codex; A không cung cấp manifest digest/readback | Loại attestation; Codex tự kiểm lại 31 hashes mỗi aggregate |

Không có metric/bootstrap/test số mới; không đổi verdict, gate, R2 hoặc paper decision. Đóng cả hai sau vòng sửa duy nhất; không gửi correction nữa. SELF_CHECK 3/3 PASS không là provenance.


## 2026-11-17T21:21:59.165189+00:00 — AGR32, ba claims; cần sửa một vòng
Đã import SHA256 và tự kiểm cả ba claims (thứ tự ngẫu nhiên seed20261117: [1, 3, 2]). Claim K1+24/64 khớp receipt; claim K2 đúng phân bổ nguồn nhưng cần nói rõ chỉ có score sau khi hai job hoàn tất, không gọi RUNNING là đã phủ scoring. Claim chưa đủ scale WIN/venue khớp R2/PAPER_DECISION; A thiếu SHA R2 và tọa độ dẫn chứng. Không nhận SELF_CHECK thành kiểm toàn bộ hashes. Yêu cầu AGR33 là vòng sửa duy nhất1/1; receipt `outputs/v28/provenance/agr32_checks.json`. Không thay verdict/gate.


## 2026-11-17T21:24:10.891101+00:00 — đóng AGR32/33 sau một vòng sửa
Đã import bản sửa SHA256, đọc lại toàn bộ source pins và kiểm ba claims theo thứ tự1/3/2. K1+24/64 và điều kiện K2 sau completion khớp metadata Codex. SHA R2/PAPER_DECISION đúng, nhưng A vẫn thiếu đường dẫn đầy đủ/tọa độ nguồn và còn gom “mọi kết quả chỉ pilot/exploratory”: loại phần diễn giải rộng và citation attestation không đủ. Chỉ giữ facts đã có bằng chứng độc lập của Codex; không thêm kết luận khoa học hoặc tự nhận A đã kiểm output hashes. Đây là vòng1/1 cuối; không yêu cầu sửa tiếp. Receipt `outputs/v28/provenance/agr32_final_checks.json`.

## 18/11/2026 — AGR34/AGR35: giao nộp chưa kiểm được
Đã nhập snapshot OUTBOX/STATE với SHA256 vào `ag_import/20261118_v28b_delivery/`. OUTBOX báo hai file delivered/self-check3/3; tìm tên và nội dung trong toàn bộ thư mục A, gồm hidden/ignored, không thấy hai file. Không có nội dung/URL/claims để lấy mẫu ba claims mỗi file; số claims khoa học/venue được kiểm là0, không nhận self-check là PASS. `AG_REQUESTS.md` đã yêu cầu giao đúng path+SHA, vòng duy nhất1/1 cho từng file. Khi file thật xuất hiện sẽ nhập hash và kiểm ba claims; claim không đạt bị loại, không có vòng sửa thứ hai. Receipt `outputs/v28/provenance/agr34_agr35_missing_delivery.json`.


## 2026-11-18T04:10:51.743134+00:00 — AGR34/35: đã nhập, kiểm và đóng
Hai SHA nhập khớp file A. Mẫu xác định trước: AGR34 C-05/C-03/C-01; AGR35 ISMIR/WASPAA/JAES. Đã mở nguồn canonical độc lập: ACE-Step1235, Audiocraft531+comment, stable-audio-tools decode_audio; ISMIR2026 guidelines, WASPAA2025/2027, JAES guidelines. Giữ report stall/câu hỏi tempo/cảnh báo overlap, loại fix/stateful/OLA chưa được chứng minh. Giữ page policy đúng edition ISMIR2026 và WASPAA2025; loại JAES8trang chưa có nguồn. Không xác nhận attestation SELF_CHECK hoặc các claim chưa lấy mẫu. Review đầy đủ: `docs/v28/AG34_AG35_REVIEW.md`; receipt `outputs/v28/provenance/ag34_ag35_final_checks.json`. Không có vòng sửa thứ hai.


## 2026-11-18T07:06:29.223571+00:00 — AGR36–39

Nhập bốn file với SHA256 và ba mẫu ngẫu nhiên/file tại outputs/v29/provenance/agr36_39_import.json. Kết quả và nguồn trực tiếp tại docs/v29/AG36_39_FINAL_REVIEW.md. AGR36–38 đóng1/1; chỉ giữ default Demucs và nhận diện MusicGen đã kiểm độc lập, không nhận bảng licence/causal taxonomy của A. AGR39 còn đúng một correction AGR40; không đổi gates hoặc mở test.

2026-11-18T09:55:26.897833+00:00 — AGR42-C1 SHA7d954f58 đã nhập, sample1/3/5 kiểm nguồn gốc. CLOSED correction1/1; PARTIAL claim5, không đổi gate. [Review](../v29/AGR42_REVIEW.md).

## 2026-11-18T16:51:08.737264+00:00 — AGR45-C1 đã đóng1/1

Giữ mẫu1/6/3; bản sửa đổi thứ tự chủ đề nên mapping gốc3→2 và6→4 được ghi riêng. Đã đọc Audiobox v1 §2.1–2.2/5.5, ViSQOL Guidelines và ví dụ LSD AudioSR tại full revision ghim. Giữ các phát biểu hẹp, loại threshold-absence universal và claim5 thiếu citation; SELF_CHECK/canonical URL attestation không đạt. Không C2, metric/gate/cohort hoặc compute mới. [Review](../v29/AGR45_REVIEW.md), [receipt](../../outputs/v29/provenance/agr45_c1_review.json).
