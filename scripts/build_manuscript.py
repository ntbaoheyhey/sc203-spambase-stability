"""Generate the Markdown manuscript and claim map from audited CSV inputs."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/v2/pilot-reanalysis'


def read_csv(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def main():
    stats = read_csv(OUT/'statistics.csv')
    selected = [r for r in stats if r['contrast']=='full-base' and r['seed']=='203']
    table = '\n'.join(f"| {r['split']} {r['condition']} | {float(r['mean_delta_db']):+.6f} | [{float(r['ci_low_db']):+.6f}, {float(r['ci_high_db']):+.6f}] | {float(r['holm_p']):.6f} |" for r in selected)
    refs = json.loads((ROOT/'results/v2/reference-audit/references.json').read_text())
    text = '''# Khi nào phục hồi giúp hay hại trong Music Source Restoration

SC203 Scientific Methods · Bảo, Thảo Anh, Nhật · 2 tháng 11 năm 2026

## Tóm tắt

Pilot dùng checkpoint có sẵn trên CPU, không huấn luyện. Validation có trung bình full−base = −1,30 dB SI-SDR, chỉ 4/12 clip tăng; ca xấu nhất 215_DT0 giảm −11,4 dB. Test tăng +0,136 dB, là mức tăng nhỏ; endpoint H2 non-blind +0,178 dB chưa đạt ngưỡng thực dụng +0,5 dB. Chỉ 4 clip mỗi điều kiện nên kết quả là thăm dò. Khoảng 95% trên proxy validation toàn tập là [−3,376411; +0,017283] dB, chứa 0: không phân biệt được hiệu ứng ở cấp proxy. Chưa có mapping bài hát để suy luận ở cấp bài. Demo xuất tám tệp nhưng keyboards gần im lặng. Nghiên cứu mở rộng ở trạng thái CHƯA DONE; chưa mở test xác nhận, chưa chạy GPU notebook. Nguồn: paired_differences.csv và statistics.csv trong results/v2/pilot-reanalysis, tạo từ hai scores.csv pilot gốc.

## Giới thiệu và câu hỏi nghiên cứu

Music Source Restoration ước lượng các nguồn thô từ một bản phối đã qua xử lý hoặc suy hao [1]. Quá trình xử lý có mất thông tin, vì vậy không thể bảo đảm khôi phục chính xác từng tệp ban đầu. Hệ thống X-LANCE cung cấp chuỗi khử nhiễu, tách nguồn và khử vang vocals [2]; cách tổ chức mô-đun cũng là động cơ của Restore Separate Restore [3]. Chúng tôi hỏi điều kiện nào khiến phục hồi trước hoặc sau tách nguồn có ích, theo loại nhiễu, mức vang, nhạc cụ và SNR đầu vào.

Đóng góp của nhóm là thiết kế đối chứng, kiểm tra tính tái lập và phân tích thất bại. Kiến trúc và checkpoint thuộc tác giả nguồn. MSRBench [4] và challenge [5] không phải cùng một giao thức đánh giá; không so trực tiếp điểm dưới đây với leaderboard. U-Former chỉ là phân tích phụ vì khác cả kiến trúc lẫn dữ liệu học. Các hệ thống liên quan gồm Band-Split RoPE Transformer [7], Hybrid Demucs [8] và dữ liệu MoisesDB [9].

## Giả thuyết và trạng thái

- H1: pre−base giúp nhiều hơn ở DT4 so với DT6. Không kết luận được ở cấp bài hát; chưa có CI bài cho tương tác. Không coi ba điều kiện của một source clip là ba bài độc lập.
- H2: full−base cải thiện có ích ít nhất +0,5 dB. Pilot non-blind không đạt ngưỡng theo trung bình +0,178211 dB; CI proxy [ +0,039558; +0,374437 ] dB không thay thế xác nhận ở cấp bài. Trạng thái xác nhận: không kết luận được, chưa chạy test mới.
- H3: một gate chọn trên validation tránh giảm chất lượng so với luôn full mà không kém base. Chưa chọn gate, chưa có CI hoặc test xác nhận; không kết luận được.

Đăng ký trước nghiên cứu mới đã được commit tại 08a689b trước mọi xác nhận. Điểm pilot đã được xem trước mốc đó; mọi phân tích trong báo cáo này là hồi cứu. Không trình bày lại pilot như một thí nghiệm đã đăng ký trước. PREREGISTRATION.md khóa lưới gate dựa trên LSD giữa mixture và đầu ra denoise; gate không được xem target khi áp dụng. Kế hoạch này chưa được kiểm thử bằng dữ liệu xác nhận.

## Phương pháp

Giữ nguyên các nhánh base chỉ tách nguồn, pre thêm denoise trước tách, post thêm dereverb vocals sau tách, full gồm cả hai. Giữ checkpoint đã pin, stereo 44.100 Hz, CPU fp32, chunk 5 giây và overlap 50%. Quy tắc bỏ dereverb nếu RMS giảm hơn 10 dB của tác giả giữ nguyên. Target inactive được loại theo quy tắc có sẵn; không loại ca xấu. Ba clip streaming có phần đuôi chênh 256 mẫu ở 48 kHz; cắt prefix chung trong giới hạn 10 ms, không dịch thời gian theo target.

SI-SDR zero-mean dùng một hệ số chiếu chung cho stereo [6]; metric bổ sung là SNR và LSD. SI-SDR bất biến theo gain và nhạy với pha/căn chỉnh, nên thay đổi SI-SDR không chứng minh thay đổi cảm nhận. Không dùng SNR của vocals so với mixture làm SNR nhiễu. Chưa có RT60/SNR riêng để phân tích định lượng các moderator này.

Validation gồm bốn source clip lặp qua DT0, DT4, DT6. Test gồm bốn non-blind và bốn streaming. Thống kê mới tính chênh lệch từng clip, trung bình trong proxy group, rồi bootstrap cả group 10.000 lần [10]. Các seed 203, 1203, 2203 chỉ kiểm độ nhạy Monte Carlo, không phải ba lần suy luận. Wilcoxon hai phía trên trung bình nhóm [11], Holm trên toàn family 28 contrast hồi cứu [12], triển khai với SciPy [13]. Mean/median dB, paired dz, rank-biserial, tỷ lệ tăng và leave-one-proxy-group-out đều có trong statistics.csv. Không gọi các phép này là CI hay leave-one-song-out khi chưa xác minh ID bài.

Pilot hiện chỉ có hai trục ablation denoise/dereverb. Trục vị trí đảo và moderator nhạc cụ chưa chạy. Phân tích công suất trước test cần các bài độc lập và chưa thực hiện; không thay bằng observed power từ test đã xem.

## Kết quả thăm dò

Bảng 1. Chênh lệch full−base, SI-SDR đơn vị dB. CI percentile 95% theo proxy group, seed 203. P Holm là của family hồi cứu, không dùng xác nhận hiệu ứng bài hát. Nguồn: results/v2/pilot-reanalysis/statistics.csv.

| Tập và điều kiện | Trung bình dB | CI proxy 95% dB | P Holm |
|---|---:|---|---:|
''' + table + '''

Khoảng validation toàn tập chứa 0, nên không phân biệt được hiệu ứng trên proxy. CI proxy của test toàn tập dương nhưng rất nhỏ và không chứng minh lợi ích ở cấp bài; H2 chưa đạt +0,5 dB. Không chọn lại seed hoặc nhóm để làm CI đẹp hơn. Khi loại từng proxy group, trung bình validation nằm trong [−1,747729; −0,234139] dB; test nằm trong [+0,087659; +0,156119] dB. Các phạm vi này chỉ là chẩn đoán, không phải leave-one-song-out. Nguồn: statistics.csv, condition ALL, contrast full-base, seed 203.

![Chênh lệch từng clip validation](../results/v2/pilot-reanalysis/validation_paired.png)

Hình 1. Mọi clip validation, gồm ca xấu nhất. Trục ngang là full−base SI-SDR dB, trục dọc là ID clip; đường chấm là ngưỡng thực dụng +0,5 dB. Nguồn: paired_differences.csv.

![Chênh lệch từng clip test](../results/v2/pilot-reanalysis/test_paired.png)

Hình 2. Test pilot có bảy trong tám clip tăng nhưng độ lớn nhỏ. Không bỏ clip giảm. Trục và đường ngưỡng cùng quy ước Hình 1. Nguồn: paired_differences.csv.

## Phân tích thất bại

Chỉ một ca full−base giảm hơn 3 dB trong pilot: 215_DT0, −11,445084 dB. Trường hợp này được giữ nguyên, không sửa âm thanh. Welch PSD đo từ ba WAV target/base/full đã lưu dùng chung trục và đơn vị dBFS/Hz; hash tệp đầu vào ghi trong failure-audit/provenance.json. Phổ full suy giảm ở nhiều vùng so với target, đặc biệt các vùng ngoài dải trung. Đây là bằng chứng về thay đổi phổ, không đủ để phân biệt mất thành phần hữu ích, sai pha, khác căn chỉnh hay tác động riêng của denoise/dereverb. Chưa có thí nghiệm cơ chế để chọn một nguyên nhân chắc chắn.

![Phổ của ca giảm mạnh nhất](../results/v2/pilot-reanalysis/215_DT0_spectrum.png)

Hình 3. Phổ Welch trung bình hai kênh, trục ngang Hz dạng log, trục dọc dBFS/Hz; cùng giới hạn đồ thị cho target, base và full. Nguồn: results/v2/failure-audit/spectra.csv, đo bằng scripts/extract_failure_spectra.py từ WAV pilot, không chạy lại mô hình.

Demo chỉ có một bản phối thật, chưa đủ ba bản phối theo rubric E1. Tám tệp có 441.000 mẫu ở 44.100 Hz, hữu hạn và đồng bộ. Keyboards RMS −102,309422 dBFS, peak 0,0001263186, thất bại ngưỡng QA không im lặng −80 dBFS. Mapping key_mss khớp upstream; replay CPU trước migration cho cùng mẫu PCM, không phải cùng hash toàn tệp WAV. Tương quan keyboards với mixture trừ bảy nguồn khác khoảng −0,080286; chưa có bằng chứng đủ để gọi là sao chép phần dư. Thiếu reference keyboards nên chưa phân biệt vắng nguồn với lỗi bỏ sót. Không tăng gain, thay stem hoặc lọc để che lỗi. Nguồn mới: demo_stems.csv và demo_correlations.csv; audit replay trước đó: docs/KEYBOARDS_AUDIT.md. Drums peak vượt 1 được giữ trong WAV float; playback có thể clip, không normalize mẫu nghiên cứu.

## Hạn chế

Mẫu chỉ 4 clip mỗi điều kiện. Metadata challenge không có song_id; validation ID cũng chưa xác minh bài gốc. Audit nguồn công khai tìm được 125 vocals non-blind và chỉ 16 vocals streaming có target. Vì vậy chưa đạt 30 clip và 15 bài mỗi điều kiện hay chứng minh không rò bài giữa hai split. RawStems có tên bài nhưng X-LANCE công bố đã học RawStems; chưa có danh sách đầy đủ để kiểm contamination. Dùng một tập RawStems mới với suy hao tổng hợp là nghiên cứu khác và phải công khai phạm vi trước khi chạy.

Chỉ CPU inference pilot; GPU notebook chưa chạy. Không huấn luyện hoặc đổi checkpoint. Tests integration dùng FakeStore để kiểm logic, không chứng minh chất lượng mạng. make reproduce tạo lại bảng và hình từ điểm CSV và phổ đã đo; chưa tái chạy toàn pipeline từ raw audio/checkpoint nên A2 còn FAIL. Các giới hạn này không thể khắc phục bằng thêm bootstrap hay nhân bản clip. Chưa chạy gate, power theo bài, thứ tự đảo, đánh giá nhạc cụ mở rộng hoặc nghiên cứu nghe có hệ thống.

## Kết luận

Validation full−base trung bình −1,30 dB, chỉ 4/12 clip tăng; 215_DT0 giảm −11,4 dB. Test +0,136 dB là nhỏ, H2 non-blind +0,178 dB chưa đạt ngưỡng +0,5 dB. Với 4 clip mỗi điều kiện và thiếu song ID, kết quả chỉ thăm dò; không thể khẳng định bật phục hồi luôn có ích. Keyboards gần im lặng vẫn là giới hạn chưa giải quyết. Nghiên cứu mở rộng CHƯA DONE theo rubric; bảo toàn kết quả âm và dừng trước test chưa đủ điều kiện là kết quả kiểm tra, không phải hoàn thành nghiên cứu.

## Tái lập và thời gian thực thi

Chạy make test để kiểm số học, ràng buộc dữ liệu, pipeline bằng mocks, coverage/lint và hồi quy. Chạy make reproduce để dựng lại các bảng số/hình rồi so với bản lưu; scripts/final_check.sh in PASS/FAIL cho A1 đến G2 và commit thật, trả lỗi nếu chưa đạt. environment.lock đóng băng môi trường; manifest hash dữ liệu/checkpoint và audit bảo toàn nằm trong results/v2/integrity. Danh mục file thay đổi và toàn bộ file Spambase cũ được nêu trong PR và docs/MIGRATION_INVENTORY.md.

runtime_original.csv lưu thời gian từng nhánh/clip từ pilot gốc; các nhánh chia sẻ công đoạn nên không cộng các dòng thành wall time toàn thí nghiệm. Wall time tổng pilot gốc không được ghi đủ để báo chính xác. Thời gian audit metadata, trích phổ và phân tích mới lấy từ execution_times.csv; đây là phép đo thật của công việc tương ứng, không phải thời gian train. Việc chưa chạy không có số thời gian giả.

## Tài liệu tham khảo

''' + '\n\n'.join(f'[{i}] {r["title"]}. {r["url"]}' for i,r in enumerate(refs,1)) + '\n'
    (ROOT/'report/report.md').write_text(text)
    claims = [
        ('validation mean and 4/12, worst 215_DT0', 'results/pilot_validation/scores.csv', 'full minus base by clip'),
        ('test mean and 7/8, H2 non-blind', 'results/pilot_test/scores.csv', 'full minus base by clip and condition'),
        ('Table 1, CIs, Holm, effect sizes, leave-one-group-out', 'results/v2/pilot-reanalysis/statistics.csv', 'contrast full-base seed 203'),
        ('Figures 1 and 2', 'results/v2/pilot-reanalysis/paired_differences.csv', 'contrast full-base'),
        ('Figure 3 failure spectrum', 'results/v2/failure-audit/spectra.csv', 'clip 215_DT0'),
        ('demo RMS peak lengths sampling rates', 'results/v2/pilot-reanalysis/demo_stems.csv', 'all eight stems'),
        ('original per-stage inference time and RTF', 'results/v2/pilot-reanalysis/runtime_original.csv', 'each clip and method; not total wall time'),
        ('new audit and analysis timings', 'results/v2/verification/execution_times.csv', 'one row per measured operation'),
        ('public metadata counts', 'results/v2/feasibility-20261102/availability.csv', 'vocals by subset'),
        ('prior keyboards residual correlation', 'results/v2/verification/prior_keyboards.csv', 'copied measured audit value; replay not repeated'),
    ]
    with (ROOT/'report/CLAIM_SOURCES.csv').open('w', newline='') as f:
        writer=csv.writer(f);writer.writerow(['claim','source_csv','filter_or_interpretation']);writer.writerows(claims)


if __name__ == '__main__':
    main()
