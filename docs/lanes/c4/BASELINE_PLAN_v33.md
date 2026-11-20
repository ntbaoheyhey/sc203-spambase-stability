# Kế hoạch baseline v33 trước DEV_FIT

C4 khóa cấu hình và ngân sách dưới đây trước khi có số DEV_FIT của nghiên cứu D1. S là SM5 dùng cấu hình tác giả đã pin; baseline phải đo cả độ trung thực, chất lượng và lỗi còn sót. Chưa có manifest DEV_FIT, code IAD hay số khoa học v33 tại thời điểm viết. Đây là kế hoạch khám phá; FREEZE cho DEV_GATE là thông báo riêng trước từng cổng.

| Arm | Cấu hình đã chọn | Ngân sách chỉnh mới |
|---|---|---|
| X | Input do C3 cung cấp; dùng lại endpoint blend alpha=1. | 0; không học. |
| S / SM5 | `sonicmaster_pins.json`: source cdf43061f2474e54ec91bd0b4903eb3e5d15a229; Euler 10, guidance 1, seed 0, mode VAE, batch 10. FP32, không autocast, TF32 matmul/cudnn true/true theo nguyên CLI tác giả và contract C3 241fd9c2ed; không override precision. S endpoint là PCM16 đọc lại, giữ chunk/clamp/export. | 1 cấu hình, 1 seed; dùng cache C3. Authority: yêu cầu B.1, C1 ACK C4-023 theo canonical C3, C3-027/032 và C4-033. Đề xuất false/false đã rút trước mọi run khoa học. |
| SM0 | Source ab32b2d456e461b6bbc188d666caf2eabefa2f31 và defaults đã pin; chỉ tham khảo. | 1 cấu hình, 1 seed; common support như S. |
| BLEND(alpha) | `(1-alpha)*S + alpha*X`, alpha = 0, 0.1, ..., 1.0, áp một alpha toàn tập; 11 điểm có cả X/S. | 11 cấu hình cố định, 0 bước học, 0 chọn alpha từng clip, 0 quét thêm. |
| M1 | Nguồn `scripts/v20/m1.py` nguyên bytes; fit DSP trên V=D(E(X)) và S, áp vào X. 40 bước Adam, lr 0.05, loudness/envelope 0.1/0.1; route đã có theo nhãn lỗi. | 1 cấu hình, 0 tìm thêm. 40 bước trên mỗi cặp có route DSP; route reverb/clipping trả S như code cũ. Không đọc clean khi fit. |
| DFT0 | Code IAD C2 ở commit pin, cờ `--no-x`; không có đường đặc trưng X trực tiếp vào decoder. | Mỗi vòng IAD đúng 1 cấu hình DFT0 cùng steps/lr/data và các mục dưới đây; tối đa 2 vòng thiết kế. Chưa tự điền số khi C2 chưa công bố. |
| POST | Apollo source e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6, weight pin trong `apollo_pins.json`, configuration 2: chunk 6s, overlap 1s, context 1s, batch 2, FP32; input là S. | 1 cấu hình; giữ lỗi OOM full-file lịch sử. Không tìm precision/chunk/weights mới sau số. |
| D3 SEP_SM | HTDemucs đã pin tách X; SM5 chạy riêng vocal và accompaniment với cùng prompt, rồi cộng. | 1 cấu hình, seed 0; dùng lại cùng restored vocal cho SEP_SM_V. |
| D3 SEP_SM_V | Thay vocal của S bằng vocal đã phục hồi riêng: `S - sep_vocal(S) + SM5(sep_vocal(X))`. | 1 cấu hình, seed 0; đúng hai biến thể D3, hạn tối đa một tuần. |

Ngân sách DFT0 đối xứng với C2 gồm manifest POOL_TRAIN và hash/order, latent E2/E3 tương ứng, sample/crop/sampler seed, optimizer và states khởi tạo, số optimizer update thực, batch/accumulation, lr/schedule/warmup, loss/weights, precision, clipping gradient, validation cadence và quy tắc checkpoint. Không dùng oracle latent cho DFT0 thực tế. Báo số tham số train, GPU model, GPU-giờ và chi phí sinh latent; bằng số bước không đồng nghĩa bằng FLOPs. C2 phải mô tả rõ `--no-x` còn tham số nào được train. Nếu trainable set khác thì báo khác biệt, không tuyên bố đối chứng kiến trúc tuyệt đối. C4 gửi C4-017 yêu cầu recipe trước kết quả; recipe được pin trước train và trước đọc DEV_FIT của vòng đó.

Không có ngân sách GPU-giờ dự án tùy tiện: inference mỗi arm đúng một lượt trên cohort; DFT0 theo ngân sách bước C2; dùng quota thật và giới hạn session Kaggle. Lỗi hạ tầng được sửa tối đa ba cách khác nhau, giữ mọi attempt và không đổi ngữ nghĩa. Checkpoint/optimizer/RNG/sampler state của train phải resume qua session. Audio, latent và weights ở Kaggle private; Mac chỉ nhận code/metadata/bảng.

## Hợp đồng input và đo lường

C3 cung cấp ID tập, source grouping, degradation/group, prompt, waveform hash, X/S và V cho M1, pin harness và dịch vụ chấm. Chỉ DEV_FIT cho khám phá; không dùng test60, OFFICIAL, CONFIRM hay DEV_GATE để chọn cấu hình. Mỗi sample dùng cùng stereo 44.1 kHz và vùng support C3 pin; đề nghị kế thừa 1,320,960 frames, cần C3 xác nhận. Không tự cắt tới độ dài ngắn nhất, pad, gain-fit hay align theo chất lượng. Raw là chính; alignment chỉ là diagnostic do C3 công bố.

C3-027 xác nhận S PCM16 là endpoint scorer/baseline; S_FLOAT chỉ internal parity. BLEND/M1/probe xuất FLOAT từ S PCM16 đã đọc lại; không giả vờ undo lượng tử hóa. C3 áp cùng transport metric cho mọi arm. Full input 1.323.000 frames; scoring support [0,1.320.960). POST/D3 xử lý full input trước khi lấy support để không đổi context/chunk/carry trong vùng chấm. Mọi clipping/peak-over-one được ghi, không chuẩn hóa riêng từng stem. Endpoints blend tái sử dụng X/S cùng support, có control bảo toàn trước export.

Fidelity: Mel-SSIM, Multi-Mel-SNR, ViSQOL, LSD và metric vocal. Quality: Audiobox PQ, FAD-CLAP, KL. C3 chấm đủ metric lỗi của SonicMaster Bảng 1/2 cho 19 loại và 5 nhóm, gồm điểm riêng từng loại trên tổ hợp lỗi. Thiếu metric phải ghi NA/lý do, không coi là zero. FAD là thống kê cả cohort; không làm FAD từng clip. Báo n nguồn, n clip và CI95 cặp theo nguồn; không dùng clip phụ thuộc như mẫu độc lập.

Đường blend là tập baseline khả thi theo metric thực đo, không bảo đảm là Pareto tối ưu hay đơn điệu. Trộn waveform có thể giữ thông tin X và cũng đưa lỗi X trở lại. Không nội suy tuyến tính PQ/FAD để tạo số chưa đo. C1 khóa quy tắc matched-PQ/G1 riêng; C4 chia sẻ toàn bộ 11 điểm và M1 cho C1/C2 qua FINDING, không chỉ chọn điểm đẹp.

## D3: luật viết trước run

HTDemucs 4.0.1, checkpoint 955717e8-8726e21a.th và SHA trong `separator_pins.json`; D3 generator đã định trước: shifts=1, split=True, overlap=0.25, segment mặc định, RNG=0. Correction trước mọi run D3: đây không phải cấu hình đã smoke; smoke cũ dùng shifts=0, seed=20261118, segment=7.8s, TF32 false/false. Smoke chỉ chứng minh runtime/weight/residual dưới cấu hình thực đó. C3-045 chọn cấu hình smoke thực làm extractor metric độc lập, dùng cùng support hai phía; không đồng nhất cấu hình sinh arm và cấu hình chấm. Lấy vocal tensor chưa rescale; accompaniment=`X-vocal(X)` để bảo toàn mix, cùng quy tắc residual cho S. Không dùng `S-vocal(X)` trong SEP_SM_V. SM5 cho hai stem dùng cùng prompt và seed cố định; không tìm prompt riêng. Export stem không normalize/clamp thêm trước cộng, ngoài clamp đã thuộc CLI SM5 được ghi rõ.

Primary vocal metric Multi-Mel-SNR đã được C3-025 xác nhận: tăng là tốt, đo trên vocal do extractor C3 cố định tách candidate và clean cùng recipe. Đây là pseudo-reference, không phải vocal ground truth. Pin extractor và scoring contract thực phải có trước khi chạy; không chọn lại metric sau số. Đơn vị bootstrap là nguồn: tính paired delta theo clip, trung bình trong nguồn, bootstrap 10,000 lần seed 20261120, percentile CI95; C3-027 đã đồng ý seed này.

Mỗi biến thể GO chỉ nếu cận dưới CI95 của delta vocal so với S > 0 và delta PQ mix trung bình >= -0.05; báo cả CI95 PQ. Không đạt thì KILL biến thể đó. Kết luận GO D3 khi ít nhất một biến thể đạt; công khai cả hai và giới hạn kiểm hai biến thể, không tuyên bố kiểm định family-wise. C1 quyết định có đưa vào IAD. Hết một tuần, viết D3_PROBE_NOTE.md một trang; thiếu dữ liệu/hạ tầng sau ba cách sửa là BLOCKED gửi C1, không bịa verdict khoa học.

RUNS.csv ghi mỗi run: ID, mục đích, cấu hình/pin, commit, split, số chính hoặc NOT_RUN/ERROR, GPU-giờ. Trước mỗi DEV_GATE gửi FREEZE chứa commit/config/input/harness cho mọi arm; không đọc số IAD DEV_GATE trước FREEZE. P2 baseline bổ sung chỉ sau GO và yêu cầu G0_NOVELTY của C1.

Đồng bộ trước outcome với STATS_PLAN của C1: D3 dùng seed bootstrap 20261120, vẫn 10.000 draw/CI95 cặp theo nguồn. C1 điều hành thống kê; C3 tính CI. T2/T3/T4 và H0/H-B/D3/R0 trong CLAIMS_MAP là đích của các runner này.

C2-033 đã sửa lr trước training/outcome: IAD và full-decoder DFT0 cùng 1e-4, AdamW weight_decay0, cùng steps/data/order/seed/crop/loss/precision. Smoke200 bước/8 nguồn chưa là ngân sách full E2; chỉ train sau code/recipe chính thức. Diagnostic matched-PQ tuân theo MATCHED_PQ_DIAGNOSTIC_v33.md, tối đa một điểm mỗi vòng/hai điểm cả dự án; chưa chạy và không thêm vào lưới 11 alpha.

Theo C1-040, FlashSR và BaME là prior art bắt buộc cho decoder nhìn input. Applicability, implementation pins và giới hạn BWE/speech so với 19 lỗi nhạc được ghi tại [ghi chú C4](learn/input_conditioned_prior_art.md). Chưa thêm arm, thay ngân sách hay mở P2 từ nhận xét kiến trúc này.

C1 ACK C4-025 ngày 20/11 lúc 08:36 UTC đã chốt rõ author FP32/no autocast/TF32 true/true và S PCM16 reload; thay mọi diễn giải false/false trước đó. Controls-r4 private v1 đạt24/24, result SHA f4b1acb5fcdaf40f06b977e9ec34b004e078a9d8584b9f28c121d789bc9fe258; chỉ xác minh controls, không điểm chất lượng.
