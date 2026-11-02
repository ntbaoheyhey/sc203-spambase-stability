# Đăng ký trước nghiên cứu MSR v2

Ngày 2026-11-02. Nhánh `research-v2`. Trạng thái: giao thức có điều kiện;
CHƯA cho phép chạy test xác nhận trước khi cổng dữ liệu bên dưới đạt.
Commit đầu tiên chứa tài liệu này là mốc đăng ký trước; không sửa lịch sử Git.

## Những gì đã biết trước đăng ký

Pilot cũ đã được xem: validation full−base −1,3005343567839485 dB, 4/12 tăng,
215_DT0 −11,445084453421416 dB; test +0,13599483531113454 dB, 7/8 tăng.
H2 non-blind +0,17821087734351038 dB thấp hơn +0,5 dB. Chỉ bốn clip mỗi điều kiện.
Mọi phân tích lại các CSV này là hồi cứu, thăm dò, KHÔNG phải xác nhận đăng ký trước.
Không dùng pilot test để chọn gate, tham số, seed, metric hoặc ngưỡng.

## Câu hỏi và giả thuyết

Khi nào phục hồi trước hoặc sau tách nguồn giúp hay hại, theo nhiễu, vang,
nhạc cụ và SNR đầu vào? Đơn vị độc lập là bài hát, không phải file hoặc biến thể.

- H1: lợi ích pre−base tại DT4 lớn hơn DT6. Kiểm định tương tác cặp theo bài.
- H2: full−base đạt mức tăng có ích +0,5 dB SI-SDR. Đạt khi cận dưới CI 95%
  vượt +0,5 và p Holm < 0,05; nếu CI chứa 0: không phân biệt được. Nếu cận
  trên < +0,5: không đạt ngưỡng; còn lại: không kết luận được về ngưỡng.
- H3: gate chọn trên validation cải thiện so với luôn full và tránh tổn thất
  >3 dB, đồng thời không giảm so với base. Đánh giá hai chênh lệch với cùng
  family hiệu chỉnh. Không kết luận thành công nếu chỉ một endpoint đạt.
- Phân tích phụ: X-LANCE so với U-Former là so sánh cả hệ thống/dữ liệu học,
  không suy ra riêng hiệu quả kiến trúc. Chỉ dùng checkpoint đã pin từ pilot.

## Cổng dữ liệu và tập chia

Trước suy luận mới phải có manifest khóa bằng SHA256 chứa song_id, nguồn
xác minh song_id, clip_id, stem, condition, split, đường dẫn tương đối và hash
mixture/target. ID nguồn phải nhận diện cùng bài qua instrument, codec và
đoạn cắt; hash tệp khác nhau KHÔNG chứng minh bài khác nhau.
Tối thiểu mỗi split/điều kiện có 30 clip không chồng lấn và 15 bài; điều kiện
lặp trên cùng clip được ghép cặp, không tăng số mẫu độc lập. Loại toàn bộ bài
đã dùng trong pilot test khỏi test mới. Chọn bài bằng thứ tự SHA256 của
`203:song_id`, rồi chia theo bài trước khi cắt clip hoặc sinh suy hao.
Không dùng tên file số của MSRBench/challenge làm song_id nếu chưa có mapping
nguồn. Kiểm tra trùng bài, trùng hash target/mixture và khoảng đoạn cắt.

Nguồn ưu tiên là MSRBench/challenge đã pin. RawStems có thể bổ sung chỉ nếu
có mapping nguồn, license phù hợp, target thô và provenance tập chia. Do
checkpoint X-LANCE học RawStems, tập RawStems tự chia không tự động trở thành
test độc lập với pretraining. Phải ghi rõ contamination nếu không xác minh
được danh sách học. Không thay dataset/test endpoint âm thầm để qua rubric.
Nếu thiếu mapping bài, số mẫu hoặc target, dừng xác nhận và xuất bằng chứng
giới hạn; không chế tạo song_id. Mẫu lớn hơn ở cấp file không giải quyết cổng này.

## Phương pháp đã khóa

Không huấn luyện, thay checkpoint hoặc hậu xử lý để tăng điểm. Giữ revision
trong configs/artifact_pins.json, 44.100 Hz stereo, fp32, chunk 5 giây,
overlap 50%, CPU 4 threads; nếu chuyển CUDA phải khóa cấu hình trong commit
riêng trước đánh giá test. Không mix kết quả khác cấu hình trong một run.
Quy tắc dereverb RMS giảm >10 dB của tác giả giữ nguyên. Không chuẩn hóa gain,
dịch waveform theo target, hoặc loại ca xấu. Chỉ cắt đuôi chung nếu lệch ≤10 ms.
Target RMS <1e-5 hoặc năng lượng zero-mean <1e-12 là inactive; báo đầy đủ số lượng.

Nhánh chính: base=S(x), pre=S(D(x)), post=R(S(x)), full=R(S(D(x))).
Ba trục ablation dự kiến: denoise bật/tắt; dereverb bật/tắt; vị trí chuẩn
(D trước S, R sau S) so với vị trí đảo (R trước S, D sau S).
Thiết kế 2×2×2 có base trùng giữa hai thứ tự, nên có 7 đồ thị duy nhất:
S, S∘D, R∘S, R∘S∘D, D∘S, S∘R, D∘S∘R (phải đọc từ phải sang trái).
Dereverb pretrained vocals không được coi là phục hồi chung cho mọi nhạc cụ;
áp dụng lên mixture ở nhánh đảo là stress test ngoài phân phối và phải nêu rõ.
Nếu chưa chạy nhánh đảo hoặc instrument moderator thì báo chưa thực hiện,
không gọi factorial 2×2 cũ là đủ ba trục.

Metric chính SI-SDR zero-mean với phép chiếu chung stereo như pilot.
Metric phụ SNR, LSD cửa sổ 2048 hop 512, RTF trên cùng máy. Không so leaderboard.
SNR đầu vào chỉ phân tầng khi có metadata nhiễu hoặc clean mixture xác thực;
SI-SDR của mixture với vocals không phải SNR của nhiễu. Tương tự không suy
RT60 từ ID suy hao; thiếu metadata thì ghi không đánh giá được moderator đó.

## Thống kê và độ nhạy

Tính chênh lệch cặp theo clip trước, rồi trung bình clip trong mỗi bài để
ước lượng trung bình bài với trọng số bằng nhau. Bootstrap toàn cụm bài
10.000 lần, percentile 95%, seeds 203, 1203, 2203. Báo ba bộ CI và độ lệch
Monte Carlo; KHÔNG gọi ba seed bootstrap là ba lượt suy luận độc lập.
Wilcoxon signed-rank hai phía trên trung bình chênh lệch từng bài, loại zero
bằng quy tắc Wilcox; toàn zero trả p=1. Holm trên toàn family chính gồm các
contrast H1, H2, gate−full, gate−base và pre−base/post−base/full−pre theo
điều kiện đã khóa. Không tách family sau khi xem p.
Effect size: mean/median dB, standardized paired dz (NA khi sd=0), matched
rank-biserial, tỷ lệ tăng/giảm và số ca <−3 dB. Lưu từng cặp và phân vị.
Leave-one-song-out chạy cho mỗi contrast; không đổi thành leave-one-clip-out
mà vẫn gọi là theo bài. Pilot chỉ có proxy group: có thể tính cùng công thức
để chẩn đoán, nhưng phải gắn nhãn proxy, không dùng làm bằng chứng B1/B3/C1.

Power: trước test mô phỏng 10.000 mẫu theo phân phối cụm validation, shift
về hiệu ứng +0,5 dB, seeds trên, kiểm định family bảo thủ alpha=0,05/m.
Báo công suất dự kiến, không dùng observed post-hoc power để xác nhận H2.
Nếu CI chứa 0 phải kết luận không phân biệt được; CI không chứa 0 cũng chưa
chứng minh đạt +0,5. Không tăng n dựa trên test. Phần có ngẫu nhiên chạy ít
nhất ba seed và báo biến thiên; inference eval fp32 không có augment là xác định,
không nhân bản kết quả thành ba thí nghiệm giả.

## Gate và phân tích thất bại

Gate dùng mức đổi phổ giữa mixture x và D(x), không truy cập target khi áp dụng:
LSD(x,D(x)); nếu lớn hơn t thì trả base, ngược lại full. Lưới t cố định
{0, 0.5, 1, 2, 4, 8, infinity} dB. Chọn trên validation theo trung bình bài
SI-SDR, ràng buộc tỷ lệ ca giảm >3 dB không vượt base; hòa điểm chọn t nhỏ hơn
(bảo thủ). Nếu không ứng viên nào tốt hơn base, chốt luôn base và báo gate
không được validation hỗ trợ. Không thay đổi feature/lưới sau test.
Khóa gate và config hash trong commit riêng; chỉ sau đó chạy test đúng một lần.
Ghi receipt trước khi bắt đầu; lỗi sau khi tiêu thụ test không được tự thử
cấu hình khác. Không chạy test xác nhận khi cổng dữ liệu chưa đạt.

Mọi ca full−base <−3 dB phải có hàng CSV và phổ target/base/full trên cùng
thang dBFS, trục giây và Hz. Cơ chế chỉ là giả thuyết trừ khi có thí nghiệm
đối chứng. Không thay hoặc xóa demo hỏng; audit độ dài, SR, RMS/peak, NaN và
|correlation|>0,98 cho mọi cặp stem. Im lặng không chứng minh lỗi nếu nguồn
vắng mặt nhưng E1 vẫn FAIL khi rubric yêu cầu mọi stem không im lặng.

## Dừng và công bố

Tối đa 25 vòng. Mỗi vòng ghi docs/ITERATION_LOG.md, tiêu chí trượt và bằng
chứng. Mọi output mới results/v2/<run_id>/; run đã có không ghi đè thí nghiệm.
scripts/final_check.sh in A1..G2 PASS/FAIL và Git commit; chỉ DONE khi tất cả
PASS. Thiếu bằng chứng = FAIL, kể cả khi mã kiểm tra đã được viết.
Nếu chứng minh giới hạn dữ liệu/tài nguyên, dừng với CHƯA DONE và kế hoạch
gỡ chặn. Không giảm rubric. Báo cáo Word và Markdown, cả kết quả âm,
nguồn CSV, thời gian thực thi và ≥12 nguồn thật được xác minh.

## Bổ sung validation theo yêu cầu tiếp tục ngày 2026-11-02

Người dùng yêu cầu làm ngay các việc không phụ thuộc ID. Cho phép chạy
**thăm dò trên đúng 12 clip validation đã cố định** dù song-ID gate chưa đạt;
ngoại lệ này chỉ dành validation, không cho phép test xác nhận. Không đổi
ngưỡng +0,5 dB, −3 dB, RMS guard10 dB, metric, checkpoint hoặc rubric.
Chạy D(S(x)), S(R(x)), D(S(R(x))) với CPU/fp32/chunk5s/overlap50%/4threads.
Bốn nhánh chuẩn dùng WAV pilot đã lưu; kiểm hash và tính lại metric so CSV.
Ghi rõ nhánh tái dùng, nhánh suy luận mới và thời gian, commit/config hash.
R trên mixture là stress test ngoài phân phối vocals.

215_DT0: phân rã pre−base/post−base/full−pre/full−post; đo projection,
năng lượng sai số, zero-lag correlation và phổ. Độ trễ chỉ là chẩn đoán:
không shift waveform/fit gain hoặc thay điểm chính. Dải phổ cố định
0–200, 200–2000, 2000–8000, 8000–22050 Hz; không suy chất lượng cảm nhận.

Keyboards: kiểm config/adapter/head theo commit upstream. Không đoán target
của demo từ suffix số. Positive control chọn trước target keyboards đầu tiên
trong thứ tự filename archive MSRBench, DT0, không chọn theo RMS/score.
Chạy key_mss trực tiếp và sau denoise. Nếu thiếu target thật của demo thì
vẫn ghi UNVERIFIED dù control hoạt động. Không đổi checkpoint hay gain.

## Bổ sung v3 — 2026-11-02, trước dữ liệu xác nhận mới

Phần này là thiết kế mới theo yêu cầu SC203 → paper. Phần v2 phía trên giữ
nguyên lịch sử. Không hồi tố pilot hoặc order-validation thành xác nhận v3.
`configs/research_v3.json` là biểu diễn máy đọc của thiết kế. Commit chứa
bổ sung này là mốc protocol; **chưa phải cohort lock hoặc gate lock**.
Không có test v3 đã tiêu thụ. Những trường lock còn null phải được giải quyết
bằng commit bổ sung trước test; không dùng ngày trong tên thư mục làm bằng chứng.

### Phạm vi, nguồn và đơn vị

Hai separator có sẵn: X-LANCE và U-Former, đúng revisions trong
`configs/artifact_pins.json`; không huấn luyện separator/restorer. Hai stem
chung có target tương thích với candidate MUSDB18-HQ là vocals và bass.
Hai công cụ phục hồi độc lập: denoise X-LANCE (D) và NARA-WPE 0.0.11 (W).
W dùng stereo, STFT Hann 2048/hop512, taps10/delay3/iterations3/psd_context0;
không RMS guard của neural dereverb v2. Neural dereverb v2 chỉ thuộc phân
tích hồi cứu; không trộn WPE mới với kết quả neural dereverb cũ.
WPE dựa trên mô hình lời nói, nên áp dụng lên âm nhạc là domain transfer,
không giả định nó đúng về chất lượng hoặc cơ chế.

MUSDB18-HQ hiện chỉ là candidate, không được tự chọn làm test đã hợp lệ.
MSS processed-reference cohort (nếu được khóa) trả lời phục hồi sau suy giảm
bổ sung, không trả lời phục hồi dry raw MSR. Raw-reference cohort riêng chỉ
được thêm trước test bằng amendment và license/identity audit; không gộp
hai estimand. Với candidate MUSDB giữ official 50 test; official train chia
80 train/20 validation theo SHA256 `203:song_id`. Không di chuyển official
train sang test để bù N. Cross-dataset aliases, bài trong pilot đã xem và
training-song contamination của **cả hai** checkpoint phải được kiểm bằng
metadata nguồn; hash audio chỉ hỗ trợ toàn vẹn, không thay chứng minh ID.
Nếu không chứng minh được, cohort vẫn BLOCKED cho xác nhận.

Trước suy luận v3 trên bài thật: manifest train/validation/test có song_id,
source URL + hash metadata, license/terms, source subset, đoạn cắt, target
semantics, đường dẫn tương đối và SHA256 audio. Kiểm 0 bài trùng trên cả ba
split, aliases theo mapping đã duyệt, hashes trùng chéo, clip trùng/chồng
trong bài. Từng song tối đa ba đoạn không chồng, dài 10s, bắt đầu ở 10%,
50%, 90% khoảng start hợp lệ của bài; thiếu độ dài/target activity thì ghi
loại trước metric, không chọn lại đoạn theo điểm. Target inactive theo v2
được báo và không đi vào SI-SDR; phải báo missingness theo stem/điều kiện.
Không được cân lại trọng số ngầm khi thiếu một ô thiết kế.

### Lưới suy giảm và nhánh

SNR {0,10,20} dB × RT60 {0,0.3,0.6}s × noise {white,pink}, cộng clean
control. Seeds 203/1203/2203 tạo noise và stochastic exponentially decaying
RIR; key seed phụ thuộc song/clip/condition, không thứ tự vòng lặp. RIR là
mô phỏng thống kê, không mô hình phòng vật lý; RT60 là tham số thiết kế,
không được nói đã đo RT60 của recordings thật. Direct impulse tại mẫu0,
tail có envelope exp(-ln(1000)t/RT60), delay đầu giữ0; cắt common prefix,
không shift/gain-fit target. Add noise sau convolution, chuẩn SNR theo
năng lượng mixture reverberant; lưu achieved SNR và RIR/noise hashes.
Targets giữ processed stem trước suy giảm bổ sung; không normalize/clip.
Ba seed là ba hiện thực suy giảm, không ba bài mới hay ba training runs.

Graph trong JSON là thứ tự thực thi trái→phải. Chạy validation toàn bộ:
S; D→S; W→S; D→W→S; W→D→S; S→D; S→W; S→D→W; S→W→D; D→S→W.
Always-restore cố định D→S→W trước khi xem validation; gate chỉ chọn giữa
base S và always. Test chỉ base/always/gate/oracle của từng model/stem;
oracle chọn max theo SI-SDR target từng clip/condition/seed, là upper bound
có truy cập reference, không được triển khai như gate. Giữ fp32/chunk5s/
overlap50%/4threads; CPU/CUDA và deterministic-kernel settings phải khóa
trong device receipt trước test. Không dùng MPS thay CUDA.

### Giả thuyết, estimand, family và diễn giải

Đơn vị độc lập là song. Tính paired delta từng clip×condition×seed, trung
bình clip rồi condition rồi seed trong mỗi song, sau đó trung bình songs
trọng số bằng nhau, riêng mỗi model×stem. Không gộp file thành independent n.
H1: always−base khác0; H2: always−base vượt ngưỡng hữu ích0.5dB; H3:
gate−base và gate−always cùng dương. Family **16 tests** = hai models ×
hai stems × bốn contrasts/nulls trong JSON. Hai phía Wilcoxon signed-rank,
zero_method=wilcox/method=auto; toàn zero p=1. H2 dùng delta−0.5.
Holm trên toàn16, không bỏ endpoint không đẹp hoặc đổi sang BH sau xem p.
Rank test giả định phân phối chênh lệch đối xứng và không phải test trực tiếp
của mean; báo hạn chế này. Mọi claim directional còn cần percentile95% CI
của **mean song** không chứa0 và pHolm<0.05; H2 cần cận dưới>0.5 và
pHolm của shifted null<0.05. Các CI là marginal, không được gọi simultaneous.
Nếu dấu/đối xứng không phù hợp, chỉ báo mô tả và kiểm nhạy, không đổi test
chính. Null/negative vẫn báo đủ. Không có test v3 thì không claim confirmatory.

Bootstrap10000 whole songs, seed203 là CI chính;1203/2203 chẩn đoán Monte
Carlo. Báo mean/median dB, dz (null nếu sd0), rank-biserial, tỷ lệ bài tăng/
giảm/zero, tỷ lệ song-mean<-3dB và clip failures riêng; leave-one-song-out.
RQ1 heatmap SNR×RT60, tương tác noise/stem/order là exploratory, không
đưa p phụ vào family chính sau khi xem kết quả. Metric phụ SNR, LSD, BSS_eval
SDR và ViSQOL **audio mode** nếu cài/pin/validate được. Chưa có tool lock
SDR/ViSQOL thì báo chưa chạy, không gắn tên perceptual cho LSD hoặc SNR.

### Gate và power trước test

Đầu vào gate chỉ x, D(x), S(x). Features: LSD(x,D(x)), log RMS(x), spectral
flatness, spectral centroid/sample_rate và energy(S(x))/energy(x). Không
dùng true SNR/RT60, target, condition label hoặc song identity làm feature.
So rule LSD thresholds{0,.5,1,2,4,8,infinity}, logistic C{.1,1,10}, tree
depth{1,2,3}/min_leaf5, cộng luôn-base. Label delta(always−base)>0, weights
bằng nhau theo song. Chuẩn hóa logistic chỉ fit train fold; tree/rule không
fit scaler trên holdout. Năm folds theo song trên train+val; không chia clip.
Candidate score: mean held-out-song delta. Chỉ chọn score>0 và số song-mean
<-3 không vượt always. Hòa trong1e-12: base, rule ngưỡng nhỏ, logistic C nhỏ,
tree nông theo thứ tự đã nêu. Nếu không đủ5 bài/fold hoặc không feasible,
không fit gate; nếu mọi candidate không hơn base thì khóa always-base và
báo gate không được validation hỗ trợ. CV dùng để chọn, không là performance
estimate không chệch; chỉ test mới đánh giá. Fit winner trên toàn train+val;
seeds203/1203/2203 (mean probability>=.5 cho learned candidate). Lưu từng
fold, features/schema, training-song list, serialized estimators và hash.

Power target80% được đặt **prospectively trong amendment v3**, chưa phải
N_power đã đo. Dùng held-out-song deltas của validation, không pilot test:
center phân phối empirical theo mean, shift0.5dB cho contrasts null0 và
shift1.0dB cho H2 null0.5 (power tại ranh giới null không thể đạt80%).
Mô phỏng10000 samples/song counts{50,75,100,150,200,300,500}; cùng signed-rank
test, conservative alpha=.05/16. N_power là n nhỏ nhất mà cận dưới95%
Wilson của estimated power đạt.8 ở mọi primary contrast và cả ba seeds;
lấy max. Nếu không đạt trong grid, ghi N_power>500, không chặn trên thành500.
Test cần max(50,N_power) bài hợp lệ. Chưa có validation song thật => N_power
null, không tự điền. Nếu không thể đủ, giữ cổng xác nhận đóng và paper ghi
**underpowered** trong Abstract/Limitations; không dùng cờ này để mở test.

### Khóa, receipt, stopping và dữ liệu nghe

Chỉ mở xác nhận khi manifest/data/license/contamination audit, power, model
checksums, metric/tool/device lock và gate lock đã PASS và commit có ancestry
sau protocol; working tree phần code/config phải sạch. Receipt độc quyền
ở vị trí cố định theo cohort hash + config hash, ghi **trước** đọc target/
inference test. Đổi --out không tạo lượt test mới. Run lỗi sau claim vẫn tiêu
thụ receipt; không tự xóa, resume hoặc retry. Chỉ con người quyết định deviation
có ghi rõ đã thấy gì. Không có runner xác nhận hoàn chỉnh thì ghi BLOCKED,
không dùng runner pilot có khả năng resume để thay thế.

Dừng thu dữ liệu theo N_power/eligibility đã khóa, không theo hiệu ứng test.
Thiếu tài nguyên ghi BLOCKED: GPU và làm tiếp CPU; không gọi notebook là đã
chạy. Có thể chuẩn bị MUSHRA-like protocol và clip list nhưng không điền MOS.
Phân tích tối thiểu10 worst cases chỉ từ validation trước test, gồm215_DT0
như ca lịch sử; spectral/metric patterns là mô tả, cơ chế vật lý là giả thuyết.
Không đủ ca/target/license/demo gate rescue thì ghi thiếu, không tạo minh họa
giả. Mọi run mới results/v3/<run_id>/run.json; logs unit/fixture tách rõ với
thí nghiệm âm nhạc. Nghe chưa có phải ghi trong Limitations.

### Làm rõ triển khai trước commit protocol v3

Rule chọn always khi denoise_LSD <= threshold, ngược lại chọn base; threshold
null trong JSON có nghĩa +infinity. Log RMS là ln(max(RMS,1e-12)); phổ dùng
Hann2048/hop512, energy ratio có mẫu số tối thiểu1e-12. Flatness/centroid
được tính từ power spectrum, rồi trung bình theo frame và channel. Các
candidate learned là ensemble ba seeds, probability trung bình >=0.5 chọn
always. Phân fold bằng xếp SHA256 `203:song_id` rồi round-robin; mỗi fold
phải có ít nhất5 bài. Sample weights trong fit là 1/số rows của bài, chuẩn
hóa để tổng weights bằng số rows. Holdout score luôn trọng số đều theo bài.

RIR tổng hợp gồm direct impulse biên độ1 và tail Gaussian độc lập mỗi
channel, chuẩn tail RMS-envelope-energy bằng direct energy; chiều dài
ceil(RT60*sample_rate). Pink noise tạo bằng rFFT white noise, DC=0 và gain
1/sqrt(frequency) ở các bin dương. Mỗi cell có RNG riêng dẫn xuất SHA256 từ
seed/song/clip/SNR/RT60/noise; không dùng hash() của Python. Hash waveform
ghi theo contiguous little-endian float64 bytes trước model conversion.
Clean control được lặp lại ở ba seed, chỉ là control giống nhau, không được
nhận ba hiện thực clean độc lập.

Mỗi endpoint model×stem dùng các bài có toàn bộ cells hợp lệ. Một clip
inactive vẫn phải có hàng missingness trong mọi condition/seed; song có
bất kỳ cell thiếu/inactive không đi vào endpoint chính. Báo số bài/cell loại
và lý do; không impute hoặc âm thầm đổi trọng số. Tối thiểu max(50,N_power)
áp dụng sau loại cho từng endpoint. Phân tích available-case chỉ là sensitivity.
Mọi công cụ phần mềm mới được kiểm bằng fixtures tạo trong test; fixture
không tạo cohort lock, N_power hoặc kết quả gate cho paper.
