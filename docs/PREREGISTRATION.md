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
