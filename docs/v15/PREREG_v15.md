# PREREG v15 — khóa bổ sung trước tính toán mới

## Verified — căn cứ và phạm vi

HEAD đầu phiên 6f1df45; ba khóa v11/v12/split đã kiểm trong run-gate. Giữ nguyên cohort 474, split 247/82/83 và 62 consumed; pilot vẫn là cùng 64 nguồn validation, không độc lập với các vòng trước. Không sửa metric cũ, threshold, cache T4 hay gói thứ Hai v14. V15 ưu tiên trên mọi xung đột với prompt trước. Không chấm test83 trước FROZEN_SELECTION thực và commit; không dùng test128 cũ để chọn.

Đã mở tài liệu [PyTorch 2.8 numerical accuracy](https://docs.pytorch.org/docs/2.8/notes/numerical_accuracy.html), mục floating point/batching: khác thiết bị/thứ tự phép tính có thể khác số dù input như nhau. Đây chỉ là căn cứ thiết kế, không chứng minh nguyên nhân P13. Đã mở [Transformers CLAP](https://huggingface.co/docs/transformers/model_doc/clap), phần model/config/feature extractor: có implementation CLAP riêng và frontend NumPy. Đối chiếu source cài đặt 4.44.0 trước chuyển checkpoint. Nguồn phương pháp nghe và ARM-B kế thừa docs/v14/LISTENING_DESIGN.md, docs/v11/PREREG_v11.md, docs/v12/PREREG_v12.md; nghiên cứu bổ sung trước chọn mô hình.

## WS3 — FAD-CLAP v2 CPU

Thiết bị CPU; eval/inference_mode, float32 cho model, float64 cho chuẩn hóa ngoài model và FAD. Torch/torchaudio2.8.0, transformers4.44.0, numpy1.26.4, scipy1.14.1, librosa0.11.0, soxr1.1.0, soundfile0.13.1, timm0.9.16, torchlibrosa0.1.0; laion_clap1.1.7 từ wheel đã pin. Torch2threads; seed15007, không autocast. Checkpoint HTSAT-base `fae3e9c087f2909c28a09dc31c8dfcdacbc42ba44c70e972b58c1bd1caf6dedd` như v14; kiểm toàn bộ tensor audio/projection strict. Không tải text tower để thay phép tính audio.

Nguồn theo thứ tự source_id dạng chuỗi tăng dần; trong mỗi nguồn: copy, alpha.25/.5/.75, SonicMaster(alpha1), alpha1.25, M3 OOF đã khóa, target. M3 OOF tái dựng đúng alpha từ receipt v12; không refit. Audio float32 stereo44100, common prefix1320960 mẫu; mono mean channels rồi librosa soxr_hq48000. Ba crop tuần tự [0,480000), [480000,960000), [960000,1440000), pad zero bên phải; clipping [-1,1], nhân32767, int16 truncation, chia32767 về float32 như upstream. Batch đúng3crop, không trộn nguồn. L2 từng embedding float32 từ model, L2 lại float64 rồi trung bình3crop; không L2 lần nữa sau mean. Dùng đường upstream audio HTSAT/projection đã kiểm v14.

FAD tính trên embedding nguồn, covariance ddof1, PSD cutoff và GramFrechet giữ nguyên metric đã khóa. 10000 paired source bootstrap seed15007, percentile95%; cùng chỉ số bootstrap cho mọi hệ thống. Báo số trung tâm, CI, delta/ranking cạnh T4 cũ có cờ P13 FAIL; CI thăm dò, không population-bias correction. Không FAD từng clip. FAD cũ không được đổi tên thành v2.

F1: dự toán từ CPU thời gian đo của lượt core, theo số waveform còn thiếu và margin1.25. Nếu 48×64 vượt3CPU-giờ, chỉ 6config đứng đầu SHA256(config_id+"v15-f1-clap-subset"), cố định trước đọc kết quả v2. Báo subset/coverage rõ; không lấy config có metric tốt. Ràng buộc3CPU-giờ áp dụng F1, không core.

Kiểm độc lập: 7/64 nguồn (>=10%) đầu theo SHA256(source_id+"v15-clap-independent"), tất cả hệ thống core. Ưu tiên `transformers.ClapAudioModelWithProjection`4.44.0, chuyển cùng audio checkpoint bằng mapping công bố của HF; frontend độc lập, crop/quantization như trên. Kiểm strict tensor/shape, không đổi weight. Tolerance max-abs embedding1e-4, FAD trên7nguồn1e-4; FAD số học độc lập trên cùng embedding1e-7. Đây là tolerance mới prospective, không nới P13 lịch sử. Sai khác ghi FAIL và dừng nhánh kiểm; không chọn source khác hoặc tune tolerance. Nếu không thể chuyển đúng cùng checkpoint, sensitivity bằng checkpoint CLAP công bố khác được ghi nhãn riêng, không gọi embedding-equivalence PASS. P13v2 PASS chỉ khi different implementation cùng checkpoint đạt toàn bộ ngưỡng. CPU determinism không thay kiểm độc lập.

## WS4 — mô hình thứ hai

Mở >=5 nguồn gốc trước chọn. Bảng ứng viên dùng 4 tiêu chí, mỗi tiêu chí0/1/2: giấy phép (không rõ/giới hạn rõ/phù hợp nghiên cứu); checkpoint (không có/chưa xác minh/công khai pin được); khả thi (không chạy trong giới hạn/cần GPU<=2T4h/CPU trong thời gian phiên); khớp tác vụ (khác domain/một loại suy giảm/nhạc đa suy giảm hoặc mastering). Loại license0 hoặc checkpoint0 đối với neural. Chọn tối đa1neural có tổng cao nhất, tie theo tên tăng dần, và1DSP. Không xem metric64 để xếp ứng viên. Cấu hình mặc định công bố, không tune; pin implementation/checkpoint/parameters trước inference trong selection.json. Nếu neural không khả thi thì báo BLOCKED, vẫn làm DSP.

DSP mặc định prospective: chuẩn hóa loudness input theo ITU BS.1770 ở -14LUFS, gain cố định toàn clip, giảm gain nếu true/sample peak vượt-1dBFS; không EQ target-dependent, không limiter học hoặc chọn LUFS bằng kết quả. Chỉ gọi baseline mastering loudness, không nói khôi phục mọi suy giảm. Dùng cùng64nguồn/common support, năm pairedmetric mel/MR/LSD/SI/PQ gốc và FAD-CLAPv2. Thêm hàng Pareto/no-op; giữ practical thresholds/CI/Holm v12 và không chọn lại M3/F1 đã khóa. CPU trước; GPU tối đa2T4h chỉ khi gate tổng/account/quota thực cho phép và account dư nhiều nhất.

## WS5 — bộ nghe mới, không tuyển người

Chỉ dataset SonicMaster train với giấy phép đã đọc. Loại theo source_id gốc: toàn bộ474 (bao gồm62 consumed),64pilot,128test cũ và mọi nguồn đã dùng ở pilot khác có manifest. Loại exact target PCMhash và near-duplicate theo protocol v14 với tập loại trừ; nếu không xác minh được danh tính/giấy phép, ghi BLOCKED, không gọi fresh. Không coi việc kiểm nhận dạng là chấm test.

Một hàng/nguồn. Stratify group EQ/Dynamics và severity từ metadata: số phép suy giảm/thuộc tính được liệt kê (1=single,>=2=multiple), không dùng metric chất lượng hoặc output model. Nếu metadata có cấp severity chính thức dùng nguyên nhãn đó và ghi bảng ánh xạ trước chọn. Phân bổ round-robin các stratum không rỗng theo tên; trong stratum tăng SHA256(source_id+"v15-listening") rồi degradation_id; bỏ nguồn đã chọn. Lấy24, thêm2nguồn training theo cùng thứ tự ngoài24. Chọn đoạn cố định [10,20)giây trong output30giây; không lựa bằng nghe/metric. Không đủ24 hợp lệ thì báo thiếu, không lấp từ test/pilot.

SonicMaster CPU dùng nguyên config v14: seed0, steps10, Euler, guidance1, prompt metadata, input30giây stereo44100, VAE/textfloat32, transformer CPUautocastfloat16; không MPS. Điều kiện: target hidden+visible reference, anchor Butterworth lowpass3500Hz order6 zero-phase từ target, copy, SonicMaster, fixed blend chọn từ sáu alpha validation bằng ref rank mean/PQ>=model-.10 như rule v12 (tiealpha nhỏ); M3 chỉ nếu deploy predictor hợp lệ theo rule đã khóa, không oracle; WS4 nếu đã có output.

V15 yêu cầu loudness matching, supersedes gain-chung dự kiến v14: từng điều kiện đo integrated LUFS BS.1770, tuyến tính về-23LUFS. Sau đó nếu bất kỳ condition vượt-1dBFS truepeak(oversample4), áp dụng một attenuation bổ sung chung toàn bộ clip; ghi LUFS đạt thực, gains, silence/nonfinite/clipping. Không nén động học. Điều kiện số liệu nghiên cứu WS3/4 không dùng audio nghe đã cân loudness. WAV PCM24, cùng support và rate, fade10ms chung biên.

Blinding bằng seed15007, random filename và condition order độc lập clip; mapping chỉ trong admin/local, không nằm publicconfig. Cấu hình webMUSHRA hoặc công cụ mã nguồn mở tương đương chạy local; không deploy internet. Hướng dẫnVI/EN, consent template, không thu tên/email, schema, attention plan và analysis chỉ test synthetic. Pilot3–5thành viên nội bộ,24clip chia block; pilot dùng ước lượng phương sai, không bằng chứng hiệu quả. Lock N sau pilot bằng mô hình crossed listener/source và mục tiêu5điểm,power.8,familyalpha.05/Holm; không giả định36người đủ. Cần người tổ chức và lịch thật.

## WS6 — oracle-band thăm dò trên64validation

Không thay P1-full329train+val, không claim phương pháp. Transform: input+alpha*(model-input), HannSTFT2048/hop512, centerreflect, ERBtriangular normalized partition K4/8/16, cùng alpha grid{0,.25,.5,.75,1,1.25}, float32inverse, moving-average5frame edge-replicate. ERB=21.4log10(1+.00437f), đều theo ERB0…22050, end triangles giữ partition ởDC/Nyquist.

Oracle theo clip/metric lấy trực tiếp grid sáu alpha đã có (PQ gồm trong các metric báo); tiealpha nhỏ. Oracle-band được định nghĩa rõ là STFT-MSE target-dependent: mỗi band/frame tối thiểu tổng có trọng số của |X+alpha*(Y-X)-T|² trên2kênh/bins, chọn gridalpha, tie nhỏ; rồi smoothing5frame và synthesis. Không gọi đây là global oracle tối ưu mel/PQ hoặc giả vờ đã exhaustive6^K. Báo tất cả metric/PQ của waveform này, headroom có hướng so max(mean copy,mean model) và paired per-source max;10000 source bootstrap seed15007,CI95. Negative headroom giữ nguyên. Không chọn K bằng test; thiếuPQ thì gate full chưa đạt. Kiểm độc lập>=5% band/frame tính loss bằng scalar brute grid; reconstruction identity kiểm trên synthetic trước audio thật.

## Quyền, tiến trình và bằng chứng

S1_CREATE_ONE_MORE_ATTEMPT và MPS_FLOAT32_POSITIONAL_EMBEDDING trống =>không. Chỉ read owner list s1, không create thêm; không cast MPS. S2 upload byte-identical local archive một private ref lquangnhtt đã có quyền; intent trước upload/create/submit; intent đã ghi không phát lại.403/429/hashmismatch dừng nhánh, không đổicredential để né. Không dùng tài khoản khác. Freshquota trước submit; total+1.25estimate<=58, accountused+1.25estimate<=freshquota−1; nguyên shard.

Một process mỗi type, tối đa2heavyCPU, R2-alt tính2 (không được chạy do thiếu quyền). PID/scriptSHA khi launch; receipt exclusive-create, registryv15 append-only liên kết registry trước; giữ nguyên mọi raw/pin. STOP trước mỗi workstream/submission và chờ tối đa15phút giữa các kiểm. Handoff ngữ nghĩa<=75phút; checkpoint commit/push/PR khoảng3giờ, Mondayaddendum<=21:00VN08/11. FinalZ sau07:00VN09/11, trừSTOP. Trạng thái chưa chạy không được ghi DONE.

## Assumed — chưa có kết quả v15

Chuyển cùng CLAPcheckpoint sangTransformers, khả thi neural thứ hai, license/khả năng lấy đủ24nguồntrain và quyền privateinput s2 server-side đều chưa chứng minh. Kiểm/receipt sẽ quyết định; không điều chỉnh protocol theo kết quả.
