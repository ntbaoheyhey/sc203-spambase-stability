# Học cách đo các dấu hiệu người nghe nhận ra — v25g

Ngày đọc: 15/11/2026. Chưa có kết quả machine-listening validation. Tài liệu này mô tả kiến thức, thiết kế và giới hạn; không tuyên bố đã nghe audio. Câu hỏi: chuyển một mô tả cảm nhận thành dự đoán đo được như thế nào, và làm sao phát hiện một “tai máy” suy diễn sai?

## Nguồn đã mở và điều học được

1. [ITU-R BS.1534-3, toàn văn](https://www.itu.int/dms_pubrec/itu-r/rec/bs/R-REC-BS.1534-3-201510-I!!PDF-E.pdf): MUSHRA dùng reference/hidden reference/anchors, huấn luyện và lặp để kiểm độ tin cậy. Browser tải PDF lỗi; đã đọc PDF bằng HTTP + pdftotext, SHA256 `0a751fa8941e72178de216c3008bc55affd456e2551cbaed67d7934c334f430f`. Không gọi phép đo tự động là MUSHRA.
2. [ITU-R BS.1116-3, §4 và Attachment 3](https://www.itu.int/dms_pubrec/itu-r/rec/bs/R-REC-BS.1116-3-201502-I!!PDF-E.pdf): chuyên gia làm quen với lỗi, so các đoạn ngắn đồng bộ và luyện cách dùng thang điểm trước blind grading. Chuyển nguyên tắc này thành injection có ground truth, self-pair và order-swap, không giả lập danh tính người nghe.
3. [Qwen2-Audio technical report](https://arxiv.org/html/2407.10759v1) và [implementation/examples](https://github.com/QwenLM/Qwen2-Audio): audio-language model có miền speech/sound/music, nhận nhiều audio trong hội thoại. Thành tích ASR/caption không chứng minh phân biệt lỗi nhỏ. Ví dụ chính thức khuyến nghị clip dưới30s; phải đo VRAM/runtime trên T4, không khẳng định chạy được chỉ từ kích thước model.
4. [NISQA implementation](https://raw.githubusercontent.com/gabrielmittag/NISQA/master/README.md): bản transmitted-speech dự đoán quality/noisiness/coloration/discontinuity/loudness; NISQA-TTS dự đoán naturalness. Dùng đúng checkpoint, trên vocal stem như proxy; singing, bè và leakage là domain shift.
5. [UTMOS implementation](https://raw.githubusercontent.com/sarulab-speech/UTMOS22/master/README.md): huấn luyện VoiceMOS từ TTS/voice conversion; có in-domain/OOD tracks, ensemble và bản strong learner. Không đồng nhất MOS tổng quát với đúng một lỗi F0.
6. [DNSMOS P.835 paper](https://arxiv.org/abs/2110.01763) và [mã local](https://raw.githubusercontent.com/microsoft/DNS-Challenge/master/DNSMOS/dnsmos_local.py): SIG/BAK/OVRL là các dự đoán cho noise-suppressed speech. Code dùng16kHz, cửa sổ9,01s và repeat audio ngắn. Bản9,01s không tự trở thành thước đo hợp lệ cho5s music; ghi rõ padding và dùng full vocal khi cần.
7. [Audiobox Aesthetics paper](https://arxiv.org/html/2502.05139v1) và [implementation](https://raw.githubusercontent.com/facebookresearch/audiobox-aesthetics/main/README.md): hỗ trợ speech/music/sound; tách PQ/PC/CE/CU. PQ là chất lượng sản xuất; content enjoyment không phải fidelity hay nhãn artifact. Bốn axes là một họ predictor, không phải bốn tai độc lập.
8. [ViSQOL implementation](https://raw.githubusercontent.com/google/visqol/master/README.md): full-reference spectro-temporal similarity, phân biệt audio/speech mode và sample rate. Tái dùng pinned evaluator, không thay mapping hoặc sample-rate bằng phiên bản mới; lag, bandwidth và reference sai có thể chi phối kết quả.
9. [CLAP implementation](https://raw.githubusercontent.com/LAION-AI/CLAP/main/README.md): audio/text embeddings hỗ trợ mô tả đối lập. Similarity biểu diễn nội dung, không phải xác suất lỗi; mô tả nhạc cụ có thể lấn át artifact. CLAP text-score và CLAP-FAD dùng chung embedding, không độc lập.
10. [Vocos, §1.1–2](https://arxiv.org/html/2306.00814v3): magnitude không chứa đầy đủ phase; phase wrapping và aliasing là cơ chế khác F0 quantization. Cùng một từ “robotic” không chỉ ra một nguyên nhân.
11. [BigVGAN](https://arxiv.org/abs/2206.04658): periodic activation/anti-aliasing là động cơ thiết kế trong vocoder. Không suy một peak periodicity trên nhạc vốn có harmonic là lỗi; cần so cùng đoạn C và control.
12. [Torcoli, Kastner & Herre, domain dependence](https://cris.fau.de/publications/258802810/): đối chiếu coding/source-separation cho thấy hiệu lực phụ thuộc miền. Chọn predictor bằng validation trên dữ liệu đang đo, không bằng một correlation được công bố ở miền khác.
13. [PEASS implementation](https://raw.githubusercontent.com/CVSSP/peass-software/master/README.md): tách target distortion/interference/artifacts; source separation tự tạo sai số. Stems HTDemucs là ước lượng, không ground-truth isolated tracks; không gọi mọi residual là lỗi SonicMaster.
14. [Hyrkas & Smyth, DAFx2024](https://dafx.de/paper-archive/details/vta7009LDd8QNZLW7OeEXw): vibrato là điều chế quanh pitch trung tâm; có thể kiểm bằng instantaneous frequency và modulation sidebands. Mất vibrato cần điều kiện C thực sự có vibrato.
15. [Waves, hướng dẫn của nhà sản xuất](https://www.waves.com/how-to-correct-vocal-pitch-more-naturally): speed/note-transition/vibrato là các biến khác nhau; pitch correction có thể là lựa chọn nghệ thuật. Dùng để hiểu từ vựng vận hành, không coi quảng cáo là validation khoa học.
16. [pYIN0.11 docs](https://librosa.org/doc/0.11.0/generated/librosa.pyin.html), [torchcrepe code](https://raw.githubusercontent.com/maxrmorrison/torchcrepe/master/torchcrepe/core.py): hai tracker khác thuật toán; pYIN có resolution, CREPE có20-cent bins và periodicity không đồng nghĩa HNR. Hai F0 tracker vẫn cùng họ pitch, không đủ independent-family gate.
17. [WORLD demo](https://raw.githubusercontent.com/JeremyCCHsu/Python-Wrapper-for-World-Vocoder/master/demo/demo.py): tách F0/envelope/aperiodicity rồi resynthesis; cần sham giữ F0 gốc để loại sai số vocoder khỏi ground truth quantization.
18. [Whisper implementation](https://raw.githubusercontent.com/openai/whisper/main/README.md): multilingual ASR có trade-off kích thước/tốc độ. Transcript C chỉ là pseudo-reference; lyrics, ngôn ngữ, bè và hallucination làm WER/CER khác độ hiểu lời thật.

Nguồn URL sai/không tải được đã loại, không tính vào18 mục trên. Mã nội bộ đã đọc: `artifact_features.py`, `injections.py`, `detectors.py`, `t5_validation_worker.py`, `stems.py`; đã xác định validation cũ chưa có self-pair/swap/independent ears và vẫn có human gate, nên không dùng để gán nhãn192.

## Từ mô tả của người nghe sang dấu hiệu có thể kiểm

Đây là tổng hợp cơ chế và dự đoán để thử; cột dấu hiệu chưa phải kết luận trên SonicMaster. Mel spectrogram bỏ phase và có thể che click ngắn, nên không dùng làm bằng chứng duy nhất.

| Mô tả trong tài liệu | Người nghe thường nhận xét | Dấu hiệu dự đoán / phép đo | Nhiễu gây nhầm cần kiểm |
|---|---|---|---|
| Robotic/autotune snap | Cao độ nhảy bậc, ít chuyển tiếp | Vocal F0 cents tập trung gần semitone, dwell/transition, micro-variation và vibrato3–9Hz so C | C đã autotune; tracker grid/octave error; khác nốt không phải quantization |
| Metallic/buzzy vocal | Âm sắc kim loại, tuần hoàn thô | Harmonic/sideband bất thường, MFCC/LPC envelope, modulation; vocal ViSQOL/quality proxy | Giọng vốn sáng, guitar leakage; E1 quantization không đại diện mọi metallic artifact |
| Lost vibrato | Nốt giữ cứng, mất dao động nhỏ | Giảm modulation power3–9Hz/extent trên đoạn voiced ổn định của C; kiểm pYIN và CREPE | Nốt ngắn, portamento, unvoiced hoặc C không có vibrato: unavailable |
| Phasiness/flanging | Âm rỗng, dao động, comb | STFT complex coherence/group-delay, cepstral peak5–60ms, stereo correlation | Mel magnitude có thể gần như giữ nguyên; room/mic phase có sẵn trong C |
| Musical noise | Hạt âm/tiếng chim rời rạc | Spectral islands tồn tại ngắn, excess tonal peaks trong quiet frames, modulation sparsity | Percussion, hi-hat và âm thanh nghệ thuật; HF flatness một mình có thể bỏ sót |
| Pre-echo | Năng lượng xuất hiện trước attack | Energy trước onset C, đối chiếu đường envelope và spectrogram thời gian cao | Lag cố định hoặc look-ahead alignment; không gộp với tail reverb |
| Smearing | Attack kéo rộng, thiếu nét | Drums attack10–90%, peak onset ratio, temporal energy spread | Mất mức âm, onset mismatch, separator leakage |
| Muffled/underwater | Thiếu treble, âm bị lọc hoặc gợn | 1/3-octave deficit, >2kHz envelope/flux; modulation holes nếu “underwater” | EQ có chủ đích; một từ có thể chỉ nhiều cơ chế, không tự tạo code mới |
| Muted instruments | Một nhạc cụ nhỏ đi/mất | ΔLUFS/RMS mỗi bass/drums/other stem so C; xác nhận waveform reconstruction/ear khác họ | Separator đổi phân bổ giữa stems; mixture level giảm đều |
| Crackle/click | Xung ngắn rời rạc | Derivative outliers, broadband vertical lines, event count/location | Drum attack tự nhiên; count phải so vị trí/độ vượt C |
| Buzz/distortion | Âm rè/overtones thêm | Harmonic residual trên đoạn sustained, crest/flatness; quality delta | Không thể suy THD chuẩn từ một polyphonic mixture không biết excitation |
| Clipping | Đỉnh bị bẹt, méo attack | Samples sátfullscale, consecutive plateaus, crest factor | Limiter sạch, PCM rounding, gain thấp sau clip làm mất dấu fullscale |
| Added/residual reverb | Đuôi dài hoặc khoảng không gian chưa được bỏ | Onset-conditioned late/early excess, decay slope, modulation attenuation, reverb attribute | Sustain và tempo; blind C50/DRR trên nhạc bất kỳ không có RIR không identifiable |
| Pumping | Mức âm lên xuống theo nhịp xử lý | Envelope gain modulation/short-term loudness std/LRA, relative C | Nhịp tự nhiên/sidechain có sẵn; LUFS trung bình không phát hiện mọi pumping |
| Stereo change | Hẹp/rộng/lệch/đảo phase | Side/mid energy, L/R correlation, spectral coherence | Mono reference, near-zero side; không chia cho gần0 |
| Seam/drift | Gấp đôi attack/ghép lệch/nhịp trôi | E9 vị trí seam; E10 lag-vs-time slope, raw và compensated tracks | Splice proxy30/60s phải loại; offset cố định không phải drift |

## Quyết định trước pilot

Áp dụng protocol ở `../MACHINE_LISTENING_PROTOCOL.md`: detector cơ chế + ear khác họ, không voting các bản sao feature; threshold TRAIN, test chỉ mô tả; giữ NA và coverage. Dùng Qwen2-Audio làm ứng viên judge, Audiobox/ViSQOL làm quality ears có sẵn; DNSMOS là proxy speech khả thi nhỏ hơn NISQA/UTMOS. NISQA/UTMOS được nghiên cứu nhưng chưa chọn chạy thêm khi cùng miền và tốn bootstrap; chỉ thêm nếu pilot chỉ ra thiếu family. CLAP có thể thử mô tả đối lập nhưng không mặc định thành detector. Không train/fine-tune bất kỳ model nào.

Pilot bắt buộc: bốn source từ cohort T5 khóa, chọn bằng SHA-rank `20261115:machine-pilot`, không quality; kiểm imports, support, self-pair, swapped pair, runtime/VRAM và missingness. Chưa chạy; chưa có AUC hoặc nhãn. Full validation dùng40C+40Cv,3strengths/controls; không sửa hướng score/prompts dựa trên test. Nếu fail thì ghi fail/drop, không đổi tên metric thành “machine ears đã valid”. Giới hạn cuối: injection sensitivity và agreement không chứng minh equivalence với người nghe hoặc độ dễ chịu của nhạc.

### Hạ tầng đã khóa trước pilot
Đã mở thêm TransformersQwen2Audio docs và README chính thức ngày15/11; runtime hiện hữu dùngtransformers4.57.1, hỗ trợ multiple audio qua processor, không remote code. HF API metadata revision cốđịnh: Qwen/Qwen2-Audio-7B-Instruct@0a095220c30b7b31434169c3086508ef3ea5bf0a (13files,16806491804bytes); whisper-small@973afd24965f72e36ca33b3055d56a652f456b4d (11files,971367937bytes). Mac chỉ đọc metadata; CPU Kaggle sẽ kiểm LFS SHA256 hoặcGitblobSHA1 từngfile, build pyworld0.3.5 với --no-index --no-deps --no-build-isolation; torchcrepe0.0.24 vàonnxruntime1.23.2 từwheel cóSHA. Chưa staged/tried inference. Max_new_tokens512 thay192 trước mọivalidation để14keys không bị giới hạn tùy tiện; schema failures vẫnNA. Không đổi acceptance hay đòi taiLLM phảiPASS.

Đã kiểm assetstage r1 COMPLETE:24model files+3wheels,189.953951395sCPU,0model/metric calls. Result manifest liên kết mỗi file với pinned revision+SHA, archivewheel90675200bytesSHA4bf30b9a…; model/audio không tải vềMac. Đây là transport thành công, không phảiQwen/Whisper inference hoặc earvalidation.
