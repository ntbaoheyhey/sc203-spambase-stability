"""Write the remaining prospective plans; no inference, recruitment or locks changed."""
from common import *
import csv, math
from statistics import NormalDist
ctx=launch('write-plans','scripts/v14/write_plans.py'); stop()
files=[]
def write(path,text):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x') as f:f.write(text)
 files.append(p)

write(DOCS/'DIRECTIONS_v14.md', '''# Hướng nghiên cứu v14

## Verified - Bằng chứng để chọn hướng

Tổng quan [32 nguồn, 22 nguồn gần đây](LIT_REVIEW_v14.md) đã có toàn văn và phạm vi đọc. Trên cùng 64 nguồn validation, 48 cấu hình inference không đạt gate; M3 pilot 150 trial chỉ tăng PQ 0,052395 so SonicMaster, thấp hơn ngưỡng 0,10. Chưa có R2, test độc lập hoặc kết quả nghe. Những con số này không chứng minh mô hình nói chung thất bại. Nguồn: `outputs/v12_20261107T142957Z/pilot-statistics.csv`, PREREG_v12 và gói F1 trong registry.

## Assumed - Sáu hướng cho vòng tiếp theo

Chi phí dưới đây là khoảng dự toán lập kế hoạch, chưa benchmark; không phải lệnh chạy hoặc ngân sách mới. Novelty được đối chiếu các nguồn đã mở, chưa phải xác nhận ưu tiên tuyệt đối. Cột cơ chế là giả thuyết cần bác bỏ được.

| Hướng | Câu hỏi / đóng góp và novelty đã đối chiếu | Bằng chứng và thí nghiệm tối thiểu | Chi phí dự kiến; rủi ro; venue |
|---|---|---|---|
| M4 - độ tin cậy đánh giá, **ưu tiên chính** | Khi nào metric thưởng copy-input dù output được người nghe thích hơn? Protocol hai trục, kiểm embedding, no-op và uncertainty. MusicPrefs [V14-02], Benchmarking Music [V14-11], Close [V14-16] đã làm metric validity; novelty khả dĩ là restoration có target, baseline không xử lý và lỗi thiết bị được kiểm, chưa chứng minh mới. | Hiện có bất đồng reference/PQ và FAD phụ thuộc embedding. Cần ít nhất hai mô hình, hai tập độc lập, một test nghe, phân tích theo suy giảm đã khóa; lặp lại kết luận trên tập thứ hai. Không tối ưu reward dùng để đánh giá. | 7-14 T4-h cho baseline; 4-12 CPU-h; 20-35 giờ người nghe + 12-24 giờ chuẩn bị. Rủi ro kết quả chỉ do cohort. ISMIR chính/ICASSP dự phòng; hạng chưa xác minh. |
| M3 - residual có kiểm soát, **ưu tiên dự phòng** | Chỉ sửa vùng thực sự hỏng, giữ vùng tốt. ARM scalar đã có prior art; cần gate theo thời gian/tần số có kiểm data consistency, không chỉ đổi tên blend. DDRM [V14-28], RESTORE [V14-09], PASE [V14-03] giới hạn novelty. | Scalar pilot chưa đạt. Chỉ mở sau R2 và oracle-band có headroom theo PREREG_v12; học trên train, chọn bằng val, test một lần. Bỏ gate, bỏ band, bỏ constraint và so copy/model; kiểm cả fidelity và PQ. | 7-12 T4-h, 4-16 CPU-h, 12-24 giờ người nghe. Rủi ro gate suy biến về copy hoặc chọn theo metric. ISMIR/ICASSP, hạng chưa xác minh. |
| M1 - adapter/LoRA | Adapter nhỏ sửa conditional latent để phục hồi đúng nội dung trong khi giữ prior cảm nhận. Miipher-2 [V14-08] có frozen encoder+adapter; LoRA tự thân không mới và speech không chứng minh music. | Chưa chạy. Kiểm gradient/VRAM trên train; thử đối chứng adapter tắt, full/low rank trong vòng mới; giữ dữ liệu tốt qua identity loss và vùng hỏng qua conditional loss; cần nghe để kiểm hallucination. | 12-24 T4-h, 4-12 CPU-h, 12-24 giờ người nghe. Khả năng vượt phần quota thực dùng còn lại; chưa có code tích hợp đáng tin. ICASSP; hạng chưa xác minh. |
| M2 - best-of-N có ràng buộc | Tạo ứng viên đa dạng và chọn reward đa trục dưới ràng buộc fidelity. SCORE [V14-01], Noise Trajectory [V14-18] và flow maps [V14-21] đã có reward/search; áp dụng nguyên dạng không mới. | Recipe SonicMaster hiện tại tất định, đổi seed không tạo lựa chọn. Cần vòng khóa mới chứng minh diversity trước bất cứ sweep; budget-matched baseline, reward ngoài tập đánh giá và counterexample metric gaming. | 14-28 T4-h, 2-8 CPU-h, 12-24 giờ người nghe. Rủi ro chi phí và gaming cao; tạm chưa làm. ICASSP, hạng chưa xác minh. |
| M5 - DSP sửa đúng loại suy giảm | Detector định tuyến EQ/declip/denoise với bypass; target-consistency đo được ở dải không hỏng. Diff-MST [V14-10], Diff2Mix [V14-07], Agentic Post-Production [V14-22] đã có điều khiển effect; novelty chỉ có nếu chứng minh tính bảo toàn trên restoration. | Cần ground truth loại suy giảm và đối chứng DSP chuẩn; holdout nguồn mới, identity-control và ablation detector/DSP. Hiện chưa có kết quả. Cơ chế kỳ vọng giảm méo ngoài vùng hỏng, xử lý artifact để tăng cảm nhận. | 2-6 T4-h, 6-20 CPU-h, 12-24 giờ người nghe. Detector sai hoặc artifact nằm nhiều dải; DAFx/ISMIR, hạng chưa xác minh. |
| M6 - consistency / distillation | Rút số bước nhưng giữ frontier hai trục. Consistency Models [V14-29] là prior art mạnh; chỉ giảm steps không là đóng góp. | Chưa có student. Cần teacher đủ tốt, đối chứng equal-compute và robustness ngoài miền. Cơ chế có thể chỉ tiết kiệm chi phí, **không có căn cứ hiện tại để kỳ vọng tăng cả hai trục**. | 20-40 T4-h, 4-12 CPU-h, 12-24 giờ người nghe. Không phù hợp budget còn lại; chưa làm. ICML/ICLR hạng A* theo khảo sát v11, chưa đủ độ chín. |

M4 không phải phương pháp tạo audio nên không thể tự nâng fidelity/PQ; đóng góp của nó là kiểm tính hợp lệ của lời khẳng định cải thiện. Hai trục ở M1/M2/M3/M5 là giả thuyết, không được đổi gate khóa để biến chúng thành kết quả dương.

## Rubric 0-3, tổng 21

Thứ tự: hỗ trợ tài liệu; không trái dữ liệu; khả thi ngân sách; novelty; TA1-TA4; ít rủi ro; viết được trong 4-8 tuần. Điểm là đánh giá chủ quan của nhóm, không phải đo thực nghiệm. Mọi hướng chưa thử nhận điểm novelty thận trọng.

| Hướng | Tài liệu | Dữ liệu | Ngân sách | Novelty | TA | Ít rủi ro | Viết được | Tổng |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|M4|3|3|3|1|3|2|3|18|
|M3|3|1|2|1|3|1|2|13|
|M5|2|1|3|1|2|1|2|12|
|M1|2|1|1|1|2|1|1|9|
|M2|2|0|1|1|2|0|1|7|
|M6|2|1|0|0|1|0|0|4|

Giữ M4 chính, M3 dự phòng theo khóa hiện tại. M5 chỉ là đề xuất vòng sau; không thay selection bằng rubric mới. Nguồn venue và giới hạn deadline ở [PAPER_ROADMAP](PAPER_ROADMAP.md).
''')

# Crossed-effects planning sensitivity, no listener data.
norm=NormalDist(); critical=norm.inv_cdf(1-.05/(2*3)); rows=[]
for scenario,sl,sc,se in [('low',5,4,12),('moderate',8,8,15),('high',12,12,20)]:
 for listeners in [24,36,48,72]:
  for clips in [12,24,36,48]:
   sd=math.sqrt(sl*sl/listeners+sc*sc/clips+se*se/(listeners*clips)); effect=5/sd
   power=1-norm.cdf(critical-effect)+norm.cdf(-critical-effect)
   rows.append(dict(scenario=scenario,listeners=listeners,clips=clips,listener_sd=sl,clip_sd=sc,interaction_sd=se,delta=5,alpha_family=.05,comparisons=3,se=sd,power_normal_known_variance=power,scope='planning assumptions; not empirical or guaranteed'))
p=OUT/'listening-power-sensitivity.csv'
with p.open('x',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
files.append(p)
write(DOCS/'LISTENING_DESIGN.md','''# Thiết kế đánh giá nghe - chưa tuyển, chưa chạy

## Verified - Nguồn phương pháp

[ITU-R BS.1534-3](https://www.itu.int/rec/R-REC-BS.1534) là phương pháp chất lượng âm thanh mức trung gian; trang ITU đã mở, bản 10/2015 ghi In force. [webMUSHRA](https://www.audiolabs-erlangen.de/resources/webMUSHRA) hỗ trợ hidden reference, anchor, chuyển mẫu chính xác và cấu hình YAML. Trang công cụ đã mở; không gọi URL PDF lỗi 404 là toàn văn đã đọc.

Lechler, Moradi, Balic, [Crowdsourcing MUSHRA](https://arxiv.org/html/2506.00950), §2-5, mô tả qualification, chia block, screening và sai khác nền tảng; không đưa cỡ mẫu phổ quát cho nhạc. [Rethinking MUSHRA](https://arxiv.org/html/2411.12719) và [MUSHRA-1S](https://arxiv.org/html/2509.19219) nhắc rủi ro anchor, ceiling và reference. Đây là căn cứ thiết kế; số người phía dưới do power sensitivity quyết định, không trích thành yêu cầu của ITU.

## Assumed - Protocol dự kiến, phải khóa trước dữ liệu người nghe

- Câu hỏi chính: so với SonicMaster, blend/M3 có giữ nội dung và cải thiện chất lượng cảm nhận? Bài nghe hỏi chất lượng tổng thể tương đối với reference; câu hỏi fidelity/artifact riêng là endpoint phụ, không gộp điểm sau khi xem số.
- Dùng 24 nguồn mới có giấy phép, mỗi nguồn một clip 8-12 giây. Loại toàn bộ nguồn thuộc cohort 474, validation 64, test cũ 128, pilot và mọi consumed source bằng ID/PCM/fingerprint trước khi sinh stimuli. Không lấy đoạn khác cùng bài để giả là độc lập. Chưa có roster audio mới; đây là dependency thực.
- Sáu điều kiện ẩn: hidden reference, low-pass anchor, copy-input, SonicMaster, blend cố định chọn bằng validation trước, M3 đã khóa nếu gate đạt. Reference hiển thị riêng. Nếu M3 thiếu, protocol phải được sửa trước thu thập; không thay bằng oracle dùng target. Anchor 3,5 kHz là lựa chọn dự kiến, cần kiểm suitability trên tập calibration mới; không dùng làm kết quả thuật toán.
- Một gain chung cho tất cả điều kiện của từng clip, không cân loudness riêng làm mất sai khác cần đo. Kiểm clipping, format và đồng bộ support. Randomize điều kiện và thứ tự clip, cân block, giữ mã hệ thống khỏi người nghe. Ghi seed mapping riêng, chỉ giải mù sau QA.
- Hai buổi mỗi người, mỗi buổi 12 clip, dự kiến 20-30 phút kèm nghỉ. Headphone check, hướng dẫn và clip huấn luyện ngoài test; hỏi đồng ý, thiết bị, kinh nghiệm âm nhạc và khả năng nghe tự báo cáo. Không thu tên/email trong dữ liệu điểm.
- Loại trước phân tích: không đồng ý; lỗi playback làm thiếu block; không qua headphone/huấn luyện. Với người chấm hidden reference dưới 90 ở hơn 15% clip, ghi sensitivity có/không loại theo quy tắc dự kiến này; phải đối chiếu đầy đủ phụ lục ITU và khóa trước tuyển. Không loại chỉ vì thích copy hoặc không đồng ý thứ hạng kỳ vọng. Công khai số loại và lý do.

## Cỡ mẫu và power, không giả định đã đủ

Kế hoạch khởi đầu: pilot phương sai độc lập 8-12 người, 8 clip calibration mới; main dự kiến 36 người hợp lệ, 24 clip mới. Pilot không dùng chọn phương pháp. Mục tiêu chính 5 điểm trên thang 0-100, power 80%, family alpha 0,05 cho ba đối chiếu: SonicMaster-copy, blend-SonicMaster, M3-SonicMaster. Đây là design targets, không phải kết quả nghe.

`listening-power-sensitivity.csv` ở output v14 dùng mô hình hiệu ứng chéo cho **paired difference**: Var(mean)=sigma_listener²/L + sigma_clip²/C + sigma_interaction²/(L*C); normal known-variance approximation, Bonferroni alpha/3 để lập kế hoạch bảo thủ cho Holm. Quét L={24,36,48,72}, C={12,24,36,48} với ba mức SD giả định. Số dòng không phải số người. Khi SD tăng, 36×24 không bảo đảm 80%; không tăng L thay thế C nếu clip variance chi phối. Sau pilot phải mô phỏng mô hình chéo với finite-sample uncertainty và khóa main N trước thu thập. Nếu nguồn lực không đủ, hạ claim thành pilot, không hạ effect/p threshold sau số.

Phân tích chính: mô hình condition cố định, intercept/slope người nghe và nguồn khi khả định; CI bootstrap hai chiều người×nguồn, đối chiếu Holm trong family đã khóa. Báo điểm, paired effect, CI và sensitivity screening; không coi L×C rating là độc lập. Kiểm robust bằng permutation cấp người/nguồn phù hợp. Liên hệ metric-người dùng chỉ trên nguồn mới với CI theo nguồn; FAD là cấp tập, không tính tương quan FAD từng clip. Không dùng PQ thay cho điểm người nghe.

## Mẫu biểu

`listening-form.csv` là schema trống; không có phản hồi giả. Các trường: anonymous_id, consent, hearing_self_report, device, music_experience, session, block, clip_id, condition_blinded, score_0_100, replay_count, playback_error, elapsed_s, optional_artifact_note. Khóa mã điều kiện riêng và retention data trước tuyển. Công cụ dự kiến webMUSHRA local, chưa triển khai public. Cần người dùng/TA duyệt nguồn audio, protocol, chi phí và tổ chức tuyển; phiên này không mời hoặc liên hệ ai.
''')
write(DOCS/'listening-form.csv','anonymous_id,consent,hearing_self_report,device,music_experience,session,block,clip_id,condition_blinded,score_0_100,replay_count,playback_error,elapsed_s,optional_artifact_note\n')
write(DOCS/'PAPER_ROADMAP.md','''# Lộ trình paper - kế hoạch, chưa viết bài

## Verified - Điểm xuất phát

Phân tích hiện tại là validation thăm dò; chưa R2 đầy đủ, chưa đánh giá test độc lập hoặc nghe thử. [DIRECTIONS](DIRECTIONS_v14.md) chọn M4 và M3; [LIT_REVIEW](LIT_REVIEW_v14.md) giới hạn novelty. Gói thứ Hai mô tả kết quả thật, không phải bản thảo submission.

## Assumed - Hai câu chuyện và bằng chứng bắt buộc

**A. “When doing nothing scores better: auditing music restoration evaluation”.** Ba đóng góp dự kiến: baseline no-op cùng frontier hai trục; audit metric/thiết bị/cỡ mẫu tái lập; meta-evaluation với người nghe trên nguồn mới. Claim cần chứng minh là thứ hạng reference có thể bất đồng có hệ thống với preference trong những loại suy giảm xác định, không phải “metric reference sai”. Cần ít nhất hai mô hình và hai dataset độc lập, nghe mới ngoài toàn bộ cohort, prereg trước thu thập, CI chênh lệch preference hoặc tương quan ngoài zero sau Holm. Phân tích âm vẫn báo nếu không có bất đồng lặp lại; fallback là audit kỹ thuật có phạm vi, không claim tổng quát.

Outline: câu hỏi và phạm vi; related work; dataset/identity/splits; no-op và kiểm metric; Pareto/subgroups; listening meta-evaluation; sensitivity/limitations. Hình/bảng: flow dữ liệu, frontier, no-op theo suy giảm, FAD theo n/embedding, người-nghe-vs-metric, lỗi tái lập và compute. `paper/v14/main.tex` chỉ outline và TODO-NUMBER.

**B. “Conservative residual control for music restoration”.** Ba đóng góp dự kiến: gate local có bypass/data consistency; chứng minh headroom trước học; audit Pareto và ablation có nghe. Claim phương pháp chỉ hợp lệ nếu tốt hơn cả copy và SonicMaster trên ít nhất một reference độc lập **và PQ**, không tệ quá practical threshold trên trục khác, CI có hướng và Holm p<0,05 theo PREREG_v12; FAD chỉ phụ. Ngưỡng khóa: mel 0,02; MR 0,05; LSD 0,5; SI-SDR 1 dB; PQ 0,10. Cần R2, oracle-band, train/val riêng, freeze trước test, seed/ablation khóa. Không dùng scalar pilot thất bại để đổi ngưỡng. Outline: headroom; gate; training/constraints; comparison; ablation; listening; failure cases. Hình/bảng: mask và bypass, oracle gap, frontier, OOD, ablation, chi phí. Fallback sang A nếu headroom/gate không đạt.

## Kế hoạch sáu tuần, có thể kéo tới tám tuần

Dự toán T4-h có margin, chưa là quota mới được duyệt. Ledger hiện 23,693540/60; phần tới gate58 khoảng34,306460. Reset aajayagh ghi ở receipt quota v14 là 14/11/2026 00:00Z; cần đọc quota mới trước mỗi submission, reset không xóa ledger tích lũy của chiến dịch.

| Tuần | Việc và gate | GPU dự kiến aajayagh / lquangnhtt | CPU / con người | Fallback |
|---|---|---|---|---|
|1|Giải quyền/ref và hash của cả hai shard. Chỉ full khi cohort đủ; quyết định CLAP bằng amendment prospective, không nới gate cũ.|3,5 / 3,5 T4-h R2|4-8 CPU-h; 4-8 giờ chuẩn bị|Nếu dataset không verified, tiếp tục A local và công khai không R2.|
|2|Oracle-band train+val; kiểm gate P1-full. Lập cohort mới cho nghe, audit ID/giấy phép. Khóa baseline thứ hai nếu có code/checkpoint hợp lệ.|0 / 4 T4-h tối đa|8-16 CPU-h; 8-12 giờ chuẩn bị|Không headroom thì dừng M3, không thêm HPO.|
|3|M3 chỉ nếu P1 đạt; đầy đủ seed và ablation theo prereg, chưa test. Pilot variance người nghe sau duyệt.|4 / 4 T4-h tối đa|8-16 CPU-h; 4-8 giờ nghe pilot|Memory/budget/gate fail thì không chạy; giữ story A.|
|4|Freeze phương pháp, confirm/test một lần đúng cohort; main listening chỉ sau sample-size gate ≥80% cho effect5 dưới variance pilot.|2 / 2 T4-h tối đa|6-12 CPU-h; 20-35 giờ người nghe tổng|Không đủ power thì ghi exploratory, không claim listener superiority.|
|5|Meta-evaluation hai model/hai dataset; subgroup prereg, robustness embedding và artifact; tổng hợp objections.|0 / 0|8-16 CPU-h; 8-12 giờ nghiên cứu|Nếu chỉ một dataset hoặc ranking không lặp, thu hẹp claim.|
|6-8|Viết sau khi đủ evidence; audit nguồn/số, blind package, xin TA phản biện và chọn kỳ có deadline đã kiểm.|0 / 0, dự trữ4 tổng chưa phân account|8-16 CPU-h; 16-24 giờ viết|Chưa đủ novelty/confirm thì báo cáo kỹ thuật, không gửi vội.|

Phân bổ dự kiến tổng23 T4-h + dự trữ4, nằm trong phần gate còn lại ở snapshot; mỗi account vẫn phải qua quota mới−1. Đây là kế hoạch ngoài phiên hiện tại, không tự chạy hoặc tuyển. TA1 giữ registry/params; TA2 báo instability của importance; TA3 kiểm venue/rank riêng; TA4 cần khoảng cách khả thi và baseline ngoài một model.

## Venue: fit là nhận định, rank/deadline là dữ kiện riêng

**Chính: ISMIR kỳ tới**, hợp nội dung âm nhạc/evaluation. Trang [guidelines2026](https://ismir2026.ismir.net/authors/author-guidelines) đã mở: 6 trang nội dung, references riêng; không dùng điều đó làm guideline2027. CORE hiện chưa xác minh; deadline kỳ tới chưa xác minh, cần kiểm website chính thức trước chốt lịch.

**Dự phòng: ICASSP kỳ tiếp theo còn nhận bài**, hợp audio/signal processing. [CFP2027](https://2027.ieeeicassp.org/call-for-papers/) mở lại ghi full-paper23/09/2026, đã qua; 06/01/2027 là published journal/letters, không phải hạn paper mới. Không hứa nộp ICASSP2027. Khảo sát [portal CORE](https://portal.core.edu.au/conf-ranks/?by=all&page=1&search=icassp&sort=asource&source=all) v11 ghi Multiconference, không gán A/A*; deadline kỳ sau chưa xác minh.

Nếu TA yêu cầu A/A*: khảo sát [ICML](https://portal.core.edu.au/conf-ranks/?by=acronym&search=ICML) và [ICLR](https://portal.core.edu.au/conf-ranks/?by=acronym&search=ICLR) trong v11 ghi A* ICORE2026; chưa kiểm lại hôm nay, chưa có deadline khả dụng hay đóng góp đủ rộng. Không chọn venue chỉ để đủ hạng. Không có submission/liên hệ ban tổ chức.

## Mười phản biện dự kiến và phép kiểm trả lời

1. Copy thắng vì tập quá dễ: báo suy giảm định nghĩa trước và dataset độc lập có severity đủ rộng.
2. Alignment/normalization làm model thiệt: audit support/resample/dtype, calibration riêng, không fit gain/shift theo test.
3. PQ bị reward gaming: người nghe độc lập, metric khác không tham gia selection, báo artifact cụ thể.
4. CLAP không tái lập: giữ FAIL, cách ly claim phụ thuộc CLAP, phân tích embedding khác với nhãn diagnostic.
5. FAD64 mẫu quá ít: sensitivity paired n và cohort lớn khi có, không gọi bootstrap empirical là bias correction.
6. Leakage cùng bài/crop: roster, PCM, fingerprint trước split; thử pitch/tempo/shift rộng trong protocol mới.
7. HPO chọn trên OOF nên optimistic: nested hoặc train/val/test rõ, test một lần sau freeze, không cộng seed thành n.
8. Baseline yếu/chỉ một model: thêm model mạnh có checkpoint và recipe kiểm, budget-matched.
9. Thống kê sai đơn vị: bootstrap source; listening crossed người×nguồn; Holm family và effect size khóa trước.
10. Novelty chỉ negative result: so trực tiếp MusicPrefs/Close/RESTORE; cần giao thức kiểm và insight lặp lại, không dựa vào 0/48 để claim paper.

## Quyết định cần người dùng/TA

Khuyến nghị giữ M4 chính, chỉ mở M3 sau gate; chọn nguồn nghe có quyền và người phụ trách; giải input private của lquangnhtt; thống nhất fit venue trước yêu cầu hạng. Mỗi quyết định dùng gói evidence hiện có, không yêu cầu thay đổi tolerance hay chọn lại test. Không quyết định nào ở đây được hiểu là đã có approval tuyển người hoặc publish.
''')
write('paper/v14/main.tex',r'''\documentclass{article}
\usepackage[T1]{fontenc}
\usepackage{hyperref}
\title{When Doing Nothing Scores Better: Auditing Music Restoration Evaluation}
\author{Anonymous planning skeleton}
\begin{document}
\maketitle
% Planning only: not a paper or a submission. No empirical results inserted.
\section{Research question and bounded claims}
TODO-NUMBER: verified scope and independent cohorts.
\section{Related work}
% SonicMaster; MusicPrefs; metric-driven hallucination; RESTORE; FAD validity.
\section{Data, identity and locked protocol}
TODO-NUMBER: sources, exclusions, split and compute evidence.
\section{No-op baselines and Pareto analysis}
TODO-NUMBER: estimates, paired intervals, and multiplicity family.
\section{Embedding and sample-size sensitivity}
TODO-NUMBER: CLAP failure status and separate arithmetic verification.
\section{Independent listening evaluation}
TODO-NUMBER: preregistration, crossed power analysis, exclusions and outcomes.
\section{Limitations and reproducibility}
TODO-NUMBER: external validity, failed gates and complete registry.
\end{document}
''')
put(OUT/'plans-receipt.json',{'utc':now(),'status':'complete_design_only','files':[artifact(p) for p in files],'power_model':'known-variance Gaussian crossed paired-difference sensitivity; no participant data','inference':False,'recruitment':False,'publication':False})
record(ctx,'v14_remaining_plans',files+[OUT/'plans-receipt.json'])
print('plans complete')
