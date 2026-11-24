# Bản đồ pipeline SonicMaster v25

Đã đọc source ngày 15/11/2026; chưa phải trace GPU. `U/` dưới đây là `outputs/v25/provenance/upstream/`; URL và SHA256 ở `U/source_index.json`. Upstream ghim [ab32b2d](https://github.com/AMAAI-Lab/SonicMaster/tree/ab32b2d). `official_model.py` và bản model đội dùng trong T0 chỉ khác newline cuối file. Số đo cũ được kế thừa, không chạy lại.

## Đường waveform → latent → waveform

| Giai đoạn / bằng chứng file:dòng | Tensor, dtype, chiều dài, tần số | Biến đổi và ngẫu nhiên |
|---|---|---|
| Đọc file: `U/infer_single.py:93` | `[channels,T]`, torchaudio FP32, sample rate từ file; cohort 44.1 kHz, stereo, T=1,323,000 | Mono lặp thành 2 kênh; >2 kênh lấy hai kênh đầu. Resample khi khác `--fs` tại dòng 102. Không chuẩn hóa gain/LUFS. |
| Utility khác: `U/official_utils.py:50,56,69` | `read_wav_file` đọc duration giây, resample 44.1 kHz; stereo xử lý riêng; mono vẫn 1 kênh | `pad_wav` cắt đầu hoặc pad zero bên phải. `normalize_wav` bỏ DC và peak về 0.5 chỉ là hàm định nghĩa: **không được gọi** trong infer_single. Không suy mọi entrypoint dùng cùng loader. |
| Chia chunk: `U/infer_single.py:107–127` | `[N,2,1,323,000]` FP32; stride 882,000; overlap 441,000 | `while start<T`: 30 s có hai start 0 và 882,000; chunk 2 có 441,000 mẫu thật + 882,000 zero. Đây là fact Claude đã xác minh trong REQUEST §1b. |
| Encode X: `U/infer_single.py:129–137` | Oobleck `[N,64,645]` FP32; latent hop 2,048 mẫu, khoảng 21.53 Hz | Batch tối đa 10 chunk; `latent_dist.mode()`, không sample. Khi thử `sample`, phải ghi seed và thời điểm reset. |
| Text/duration: `U/official_model.py:272,329,354–416` | T5 `[B,L,1024]`; duration thêm một token; pooled text `[B,1024]` | Tokenizer padding/truncation, eval FP32. Guidance >1 mới bật hai nhánh CFG; guidance=1 không chạy unconditional branch. Duration clamp 0–30 trong embedder. |
| Audio pooled condition: `U/official_model.py:420–430,524–531` | Đầu vào condition `[B,215,64]` → conv/pool → `[B,1024]` | Train lấy 1/3 đầu clean latent, giữ với xác suất 25%. First-chunk inference dùng zero pooled condition vì None. Chunk sau dùng VAE encode đuôi output, không phải clean condition. |
| Flow: `U/official_model.py:373–499` | Latent degraded transpose `[1,645,64]` FP32; output giữ shape | Seed được reset; dòng tạo Gaussian 452 đã comment. Euler dùng các thời điểm 1→0 và `latents += dt*velocity`; reference 10 bước. RK4 là nhánh riêng. Không thêm noise vào latent ở đường mode/eval đã đọc. |
| Decode: `U/infer_single.py:163` | `[1,2,1,320,960]` FP32; 645×2048; thiếu 2,040 mẫu so input | Độ dài này đã có trong reference đội `scripts/v16/val64_kernel.py:128`. T0 sẽ đo lại engine mới, không coi phép nhân là test GPU. |
| Clamp/carry: `U/infer_single.py:165–170` | Clamp [-1,1], CPU; last 441,000 samples → CUDA → latent `[1,215,64]` | Carry dùng waveform **sau clamp**. Chưa có số clamp-hit của v25. |
| Stitch: `U/infer_single.py:172–183` | Hai decoded chunk ghép còn 2,200,920 mẫu, khoảng 49.91 s | Crossfade tuyến tính hai đuôi/đầu dài 10 s, theo index decoded. Không dùng true input start để đặt chunk; không trim output. |
| Export: `U/infer_single.py:185–197` | WAV/FLAC theo đuôi file; không khai báo subtype | Phải kiểm subtype thực tế; không đồng nhất file export với float tensor trước ghi. v25 dùng WAV FLOAT, right-pad zero/trim về T, giữ raw length; scoring trim tới hỗ trợ thật chung. |

## Các entrypoint không đồng nhất

| Đường | Chunk, prompt, precision, export |
|---|---|
| `infer_single.py` | Hai chunk ở 30 s, prompt thật, 10 Euler, guidance 1, mode, FP32 + TF32, clamp trước carry, không trim. Đây là reference T0 OFFICIAL, sau cùng trim về T. |
| `inference_fullsong.py:193–280` | Bắt buộc 44.1 kHz, cùng loop/stride và 10 Euler; **không có clamp tường minh trước carry** ở dòng 255–260; FLAC ghi sau stitch. K1 long-form phải giữ khác biệt này khi tái hiện, không gộp mặc định với infer_single. |
| `inference_ptload_batch.py:266–301` | Đọc `.pt` latent có sẵn, overwrite `text=[""]`, 100 Euler, guidance 1, audio condition None, một pass; không thấy clamp tường minh trước export FLAC. Preprocessing của latent là provenance riêng. |
| `scripts/v16/val64_kernel.py:114–129` | Đọc FLAC rồi xuất/đọc PCM16 input; V/S một pass, FP32, mode, 10 Euler, prompt thật, clamp, output 1,320,960; T0 dùng cùng waveform input cho cả candidate/control. |
| `scripts/v15/listening_inference.py:49–53`, run1400 config | Một inference_flow, audio condition None. Kế thừa xác minh Claude: run1400, fgd-dev, Phase R thuộc S_on, không chịu wrapper hai chunk. Không chạy lại các kết quả DONE. |
| SpeedUp `src/v25/engine/upstream_boost.py:120–211` | Giữ model mỗi worker, split GPU qua shard, tùy chọn VAE half / AMP / giữ T5 FP32 / skip; trim khi output dài hơn T nhưng single pass thiếu vẫn thiếu. Có xử lý nonfinite khi export; v25 thay bằng fail rõ ràng. |
| Engine v25 `src/v25/engine/core.py` | EXACT=FP32 single-pass; APPROX=VAE FP16 + AMP, T5 FP32; OFFICIAL=FP32 loop gốc. Có `stitch=fix` đặt chunk theo true start và normalize weights trên hỗ trợ hiện hữu. T0 đang kiểm, chưa nhận tương đương. |
| Run7000 / ~100 clip Thảo Anh | **Chưa xác định**. Inventory đã thấy các kernel SonicBoost/triplet cùng run7000 input datasets; không được suy bộ nào đi vào Table 1 từ tên. K0 bổ sung code/version/frame counts/correlation/timestamps. |

## Điểm nghi vấn và phép thử rẻ nhất

| Điểm | Vì sao đáng kiểm / biểu hiện có thể thấy | Phép thử phân biệt |
|---|---|---|
| Chunk thừa | Clip đã phủ đủ nhưng có pass nữa; tail đổi, latency tăng | K1 S_on/S_off theo 0–19.9 và 20–30 s |
| Decode thiếu 2,040 mẫu | Support và origin không trùng input | T1 shapes; T3 lag trên từng cửa sổ |
| Crossfade lệch clock | Trộn hai render cách 46.26 ms theo giả thuyết Claude | S_fix, chunk-2-alone, E9 peak; chưa khẳng định comb đã xảy ra |
| Context/padding chunk 2 | 2/3 chunk là silence, carry là output | Chunk-2-alone so C tail và S_fix so S_on |
| Clamp trước carry | Outlier peak đổi cả waveform lẫn condition chunk sau | T1 đếm trước/sau clamp; A clamp-hits/E5/clip metric |
| Fullsong không clamp trước carry | Hai script “official” có thể cho kết quả khác khi peak vượt 1 | Cùng input, đo preclamp peak rồi diff carry |
| 10 vs 100 Euler / RK4 | Sai số tích phân hoặc tác động phục hồi khác nhau | A OFAT steps/solver + runtime; không mặc định thêm bước tốt hơn |
| Guidance 1 | Không CFG; guidance>1 đổi cả compute và conditioning | A guidance 1/2/3/4.5, E6/PQ |
| Empty vs given prompt | Batch script xóa instruction | A paired given/empty/alt; kiểm E6 và E1 riêng |
| mode vs sample | mode bỏ posterior sampling | A seed×vae_mode; không gán seed noise của sample cho mode |
| VAE FP16 / AMP | Sai số mã hóa và velocity có thể cộng dồn | T0 paired 64 và A precision so seed floor |
| Pooled audio train/infer | Train clean 1/3 đầu, infer zero hoặc output-tail | Trace branch, Cv/V/S và carry ablation có giả thuyết trước |
| Input level | Không normalization trong reference; kết quả cũ 258/314 clip-only output nhỏ hơn C (REQUEST) | A none/peak/LUFS, RMS deficit và clamp count |
| Seed có thể vô hiệu | Không Gaussian đầu vào; mode + eval có thể deterministic | A seed 0–4; nếu spread 0, không chia effect cho zero |
| PCM16 / float export | Parity có thể bị lẫn rounding, saturation và pad | So float common support trước export; ghi riêng subtype/hashes |
| Metric nhạy lag | Phase R sensitivity: shift 20 ms giảm Mel-SSIM 0.362352, aligned không đổi | T3; báo raw/aligned song song, không dùng alignment che artifact |

Số cũ cuối bảng lấy `docs/v22/METRIC_VALIDITY_FINDINGS.md:41–47`; không suy timing giải thích codec loss. Oobleck là latent liên tục: chưa có bằng chứng một bộ lượng tử hóa pitch/semitone trong pipeline. E1 phải kiểm bằng signal, stems và nghe mù, không suy từ chữ “codec”.

K0 bổ sung: 16 production kernels + 14 benchmark outputs, tổng 5.600/800 nguồn, đều S_on theo source FP32/Euler10/seed0/CFG1; headers/hashes trên Kaggle xác nhận 1.320.960 frames PCM16 cho toàn bộ. `K0_PROVENANCE.md` và `outputs/v25/provenance/k0/headers_summary.json`. Chưa nối bộ này với Table 1 hoặc ~100 clip đã nghe; không gán pipeline Thảo Anh từ tên kernel.
