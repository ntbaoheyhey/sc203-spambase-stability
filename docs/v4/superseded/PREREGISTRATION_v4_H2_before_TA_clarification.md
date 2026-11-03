# SC203 v4 preregistration — prospective, chưa kích hoạt

**[ASSUMED design] H2 được khuyến nghị nhưng nhóm chưa chọn hướng hoặc duyệt budget.** Commit tài liệu này không cấp phép chạy model. Tất cả quyết định dưới đây phải được nhóm chấp nhận và commit trước calibration/baseline thật. Chưa có kết quả baseline, HPO hay test v4; không diễn giải fixture thành evidence cho hypothesis.

## Task và hypotheses

Task: robust **vocal** separation từ corrupted MUSDB18-HQ mixture; reference là processed vocals của dataset. Không claim raw/dry MSR hoặc live-recording restoration. Baseline frozen là Sony BS-RoFormer large của `mimo`, checkpoint release/hash trong YAML. Challenger reference là Sony MIMO BS-RoFormer large, inference-only. Không lấy checkpoint community có training data không công bố làm baseline chính.

H-main: adaptation dùng LoRA + FiLM từ mixture features + clean-output preservation có mean song-paired SDR delta ≥0.5 dB so với frozen baseline trên hai test conditions, lower 95% CI>0. H-preserve: clean-input mean delta có lower 95% CI>−0.2 dB. H-mechanism: conditioning và clean-preservation có lợi hơn các matched controls. H-importance: có thể xác định một số knobs chi phối gain; ranking có thể khác giữa conditions. Không preregister giả thuyết “rank X chắc chắn quan trọng nhất”.

Method candidate dùng (L=2L_{time}+w_{stft}L_{MRSTFT}+w_{clean}L_{preserve}), với (L_{preserve}) so output trên clean mixtures giữa adapted và frozen models. Cần ghi chính xác reduction/normalization trong resolved vendor config trước training. FiLM chỉ nhận spectral flatness, crest factor và high-band ratio tính từ mixture, không target, không SNR/RT60 ground truth. Training clean target là vocals; không áp đặt sum clean targets bằng corrupted mixture. Một conditional-LoRA implementation chưa được viết trong phase này; đây là thiết kế phải kiểm tra khả thi, không claim method đã tồn tại trong repo.

## Data, identity và split lock

MUSDB18-HQ official test **50 songs**; train partition **100 songs** được tách **86 adaptation train / 14 validation** theo `validation_tracks` của official `sigsep-mus-db`. Snapshot list: `docs/v4/sources/musdb_split.txt`. Trước chạy, manifest phải chứa canonical song ID, artist khi có, split, file SHA256, samplerate/channels, stem name, absolute/local path provenance và segment start/end. Mọi clip/degradation của một song giữ cùng split. Cùng song trong nhiều stems không được coi là nhiều independent samples.

Audit exact normalized identities và fingerprint phát hiện duplicate phiên bản trên train/val/test; quyết định loại track theo identity/license phải có **trước** model scores. Không xóa “song khó” sau test. Với pretrained Sony, chỉ có declaration MUSDB-only của tác giả; không chứng minh độc lập membership. Backbone có thể đã thấy adaptation validation khi pretraining, phải disclose. Test chỉ còn được gọi held-out khi không có evidence checkpoint train chứa 50 test songs. Nếu phát hiện contamination, dừng confirm, ghi issue nội bộ và amend protocol; không tự gọi reset seed là cách sửa leakage.

RawStems/MSRBench không dùng trong core H2. Song-ID gap của challenge, cross-stem RawStems overlaps và license nguyên gốc không được coi đã giải quyết. MoisesDB optional phải có group/artist split và budget amendment riêng; không nhập nó sau khi xem test MUSDB để cứu kết quả.

## Conditions, seeds và preprocessing

Tất cả mixtures/references 44.1kHz stereo. Không normalize output theo target. Codec delay được xác định từ codec impulse fixture trước model evaluation, dùng cùng phép alignment cố định cho mọi method; không căn chỉnh tối ưu theo từng target/output để tăng score. Store FFmpeg/codec version, encode arguments, target và actual bitrate, decoded samples/hash, peak/clipping statistics; lưu measured SNR, thiết kế RT60 và RT60 estimate riêng. RIR exponential là simulation; không gọi design RT60 là measurement. Silence/missingness phải có lý do, không thay bằng 0.

Train corruptions: synthetic white/pink noise SNR `{10,20,30}` dB; simulated RT60 `{0,0.15,0.3}` s; MP3 `{96,128}` kbps; sampling isolated corruptions theo probability của trial. Validation: `(SNR=10, RT60=0.3, no codec)` và `(MP3=64 kbps, no noise/reverb)`. Test đã khóa: `(SNR=5, RT60=0.5, no codec)` và `(SNR=15, MP3=64 kbps, RT60=0)`; kèm clean control. Thứ tự corruption **reverb → noise → codec**. Các held-out compositions và severity giúp kiểm tra generalization có giới hạn, không đại diện mọi tình huống thực tế.

Seeds model `[203,1203,2203]`; HPO model seed 203. Degradation RNG train/val/test lần lượt 203/1203/2203, tạo local RNG bằng SHA256 của `(global_seed,song_id,clip_id,condition_id)` theo encoding canonical đã commit. Worker seeds phải xuất đầy đủ (không dựa vào OS PID); ví dụ hai workers `[model_seed,model_seed+1]`. Python/NumPy/torch/CUDA và sampler seeds đều ghi trong run config; bootstrap=3203, importance=4203. Không chọn seed theo validation score.

## Metric và analysis lock

Primary: BSS Eval v4 `museval` vocals SDR, 1-s windows/hops, time-invariant distortion filter, stem permutation off. Mỗi song lấy median finite active frame SDR; mỗi method–baseline delta tính paired theo song/condition/seed; average conditions và fixed three seeds rồi mean across 50 songs. Standard benchmark headline median-of-songs cSDR được báo riêng để đối chiếu README 11.40 [REPORTED]. Không trộn mean paired improvement với median absolute score.

Secondary: SI-SDR, accompaniment cSDR (đặc biệt lưu ý residual-mixture architecture), clean retention, RTF tách load/inference/scoring, peak memory, failures. Tất cả active-frame exclusions dựa reference-only RMS threshold −60 dBFS đã đăng ký, kèm unfiltered benchmark export để không đổi protocol benchmark ngầm. Standard museval silence behavior là reference comparator; nếu custom threshold đổi tập frames thì bảng phải gắn cờ khác protocol. Không dùng aggregate FAD làm clip-level metric.

Bootstrap 95% CI: 10,000 resamples **song clusters**, giữ các method/conditions/seeds đi cùng song. Đơn vị n=50, không n=clips×seeds. Chi tiết effect sizes/seed variance trong HPARAM_PLAN. Họ Wilcoxon hai phía + Holm alpha=0.05 gồm: (C1) final–frozen; (C2) final–unconditional LoRA với augmentation tương ứng; (C3) final–no-clean-preservation. Hai controls phải match update budget/seed/loss và các knobs còn lại, trừ yếu tố bị ablate. Tất cả-zero deltas được ghi degenerate (p=1 cho test vô hiệu lực theo quy tắc trước), effect size undefined để NA.

Kết luận có ích chỉ khi Δ≥0.5 dB, CI lower>0, Holm p<0.05 cho C1 và clean retention pass. CI chứa 0: **“không phân biệt được”**. CI không chứa 0 nhưng Δ<0.5: detectable, chưa đạt ngưỡng hữu ích. Improvement kèm clean harm vi phạm margin: reject H-preserve, không tuyên bố toàn diện. Failure của C2/C3 giới hạn mechanism claim dù C1 có ích. Không hứa accept venue từ p-value.

## HPO, lựa chọn và test receipt

Không gian và 64-trial design khóa theo `configs/v4_search_space.yaml`; không pruning, không thay trial lỗi. Timing/gap gate chỉ dùng train/val. Nếu measured resource projection vượt 97 GPU-h, hoặc gap không đủ, ghi amendment **trước HPO**; không suy diễn từ budget ASSUMED. fANOVA/PED và OAT≥3 seeds là mandatory; surrogate không đạt kiểm tra thì kết luận importance chưa xác định, không publish chart như confirmatory evidence.

Winner chọn trên validation với clean mean constraint −0.2 dB và tie rule trong HPARAM_PLAN. Sau HPO/OAT, chọn đúng một config family; ba model seeds là replicates. Trước test, tạo file receipt bằng exclusive create `open(path,'x')`: git/config hashes, final checkpoint hashes cho mọi replicate/control, data/test manifest hash, evaluator version, metrics, comparison family, seed list và timestamp. Receipt nằm trong run directory `results/v4/<run_id>/test_receipt.json`, được parent campaign manifest tham chiếu. Nếu receipt tồn tại thì từ chối mở lại test. Copy receipt vào run metadata/external configs; không dựa vào mutable tag `main`.

Một **locked test batch** đánh giá frozen baseline, final ba seeds, hai controls ba seeds và challenger frozen. Không xem intermediate test metrics để chọn/retrain/retune. Crash trước reveal được resume cùng receipt/hash, log parent run; completed item IDs dùng để resume, không rerun chọn tốt hơn. Sau reveal không được đánh giá một cấu hình mới dưới preregistration này. Test receipt enforcement sẽ được nối vào runner khi hướng được chọn; hiện tại chỉ có runlog infrastructure và smoke fixture.

## Budget, records và amendments

Budget hard envelope 97 GPU-h (≤100); bảng đầy đủ ở HPARAM_PLAN. Download cần duyệt: MUSDB archive 22.6567 GB; optional MoisesDB 30–60 GB ASSUMED; selected checkpoint archive 0.2708 GB và challenger 0.2664 GB. Không tải dữ liệu/checkpoint trong phase này. RawStems/MSRBench không nằm trong budget H2 core.

Mọi numerical artifact của run mới đi qua `runlog`, kể cả failed/killed. Report tables chỉ xuất từ recall; literature/estimates gắn nhãn và nguồn riêng. Run trên dirty tree mặc định bị từ chối; exception phải ghi lý do, không thay git SHA bằng SHA giả. SIGKILL cần recovery; end time không biết phải để null. Trước run thật, seal preregistration SHA và trial manifest. Mọi amendment ghi ngày UTC, người/nhóm quyết định, lý do, dữ liệu/score nào đã xem, scope thay đổi; không sửa im lặng lịch sử. Chưa có experiment thật nào được thực hiện dưới preregistration này.
