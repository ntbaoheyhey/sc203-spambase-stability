"""Write evidence-derived Vietnamese interim reports; never mutate pinned inputs."""
from common import *
import csv


def write(path, value):
    with Path(path).open('x', encoding='utf-8') as stream:
        stream.write(value)


def main():
    ctx = launch('reports-checkpoint1', 'scripts/v15/write_reports_checkpoint1.py', device='local-report')
    stats = read(OUT/'clap-v2/statistics/result.json')
    f1 = read(OUT/'statistics-f1/result.json')
    assert stats['P13v2'] == 'PASS' and not stats['ranking_changed']
    rows = list(csv.DictReader((OUT/'clap-v2/statistics/summary.csv').open()))
    table = '\n'.join('| '+r['method']+' | '+f"{float(r['cpu_v2_fad']):.6f} | [{float(r['ci_low']):.6f}, {float(r['ci_high']):.6f}] | {float(r['t4_v1_fad_flagged']):.6f} |" for r in rows)
    write(DOCS/'CLAP_V2.md', f'''# FAD-CLAP v2 — CPU và kiểm độc lập

## Verified — kết quả

P13v2 **PASS**; P13 lịch sử vẫn **FAIL**. Đây là phiên bản metric mới đã khóa trong PREREG_v15 tại commit 3267680 trước tính toán. Không sửa số T4 cũ, threshold cũ hoặc lựa chọn đã khóa. Cùng 64 nguồn validation đã dùng ở v5/F1/M3, không phải mẫu kiểm định độc lập.

| Hệ thống | FAD CPU v2 ↓ | CI bootstrap nguồn 95% | FAD T4 v1, P13 FAIL |
|---|---:|---|---:|
{table}

Bootstrap paired 10.000 lần, seed 15007. Thứ hạng 7 hệ thống giữ nguyên. Chênh FAD SonicMaster − copy là {float(rows[4]['cpu_v2_fad'])-float(rows[0]['cpu_v2_fad']):.6f}; CI paired [{stats['sonic_minus_copy_ci95'][0]:.6f}, {stats['sonic_minus_copy_ci95'][1]:.6f}]. Điểm thấp hơn trên metric này không đồng nghĩa người nghe thích hơn.

F1 đã tính đủ {f1['details']['configurations']} cấu hình × 64 nguồn; thứ hạng CPU/T4 cũng không đổi. Không chọn lại F1 hoặc M3 từ kết quả v2. Chi tiết và thời gian thực ở `outputs/v15_20261107T234821Z/clap-v2/f1/result.json` và `outputs/v15_20261107T234821Z/statistics-f1/result.json`.

## Verified — kiểm bằng implementation khác

Upstream LAION-CLAP 1.1.7 so với Transformers 4.44.0 `ClapAudioModelWithProjection`, cùng checkpoint HTSAT-base, mapping tensor strict và frontend riêng. Kiểm 7/64 nguồn (10,9375%), mỗi nguồn đủ 8 điều kiện gồm target. Sai khác embedding lớn nhất {stats['max_embedding_error']:.9g}; FAD lớn nhất {stats['max_independent_fad_error']:.9g}, đều dưới ngưỡng prospective 1e-4. Số học FAD Gram/covariance được kiểm riêng với ngưỡng 1e-7. Đây không chỉ là chạy lại cùng implementation.

CPU, float32 model/float64 tổng hợp; common prefix 1.320.960 mẫu, stereo 44.100 Hz; mean-channel, soxr_hq 48.000 Hz, 3 crop 480.000 mẫu, quantization upstream, thứ tự batch và seed như PREREG_v15. Tất cả input/checkpoint/embedding đều có receipt SHA256. Nguồn sự thật: `clap-v2/core-plan.json`, `clap-v2/core-result.json`, `clap-v2/independent-repair1/result.json`, `clap-v2/statistics/result.json`, cùng thư mục output v15.

## Nghiên cứu và giới hạn

- [PyTorch 2.8 — Numerical accuracy](https://docs.pytorch.org/docs/2.8/notes/numerical_accuracy.html): cùng input có thể khác kết quả do thiết bị, batching và thứ tự cộng floating point. Điều này làm giả thuyết GPU numerics hợp lý, chưa chứng minh nguyên nhân lỗi T4 cụ thể.
- [PyTorch 2.8 — Reproducibility](https://docs.pytorch.org/docs/2.8/notes/randomness.html): cố định seed không bảo đảm đồng nhất qua nền tảng hoặc phiên bản. V2 vì vậy khóa cả implementation, thiết bị và preprocessing.
- [Adapting Fréchet Audio Distance for Generative Music Evaluation](https://arxiv.org/html/2311.01616v2): FAD phụ thuộc cỡ mẫu và encoder; nguồn này đã có ở vòng trước, không tính mới vào WS7. Bootstrap v2 mô tả biến thiên của tập nguồn hiện có, không loại bias do số mẫu nhỏ hay biến nó thành đánh giá cảm nhận đã xác nhận.
- [An Empirical Analysis of Task-Induced Encoder Bias in Fréchet Audio Distance](https://arxiv.org/html/2602.23958): nhiệm vụ huấn luyện encoder ảnh hưởng thuộc tính được bảo toàn; không suy từ một encoder ra mọi khía cạnh chất lượng.

Toàn văn và hash đã lưu dưới `literature/fulltext/`; không thay metric hoặc trọng số theo các nguồn mới. FAD là metric cấp tập, không báo FAD từng clip. Các CI chỉ thăm dò trên 64 nguồn được tái sử dụng, không hiệu chỉnh selection bias.

## Assumed — chưa xác minh

Nguyên nhân chính xác sai khác T4/CPU chưa được chứng minh. Khả năng khái quát lên cohort 474 và độ tương quan với người nghe mới vẫn chờ R2 và nghiên cứu nghe thực.
''')
    band = list(csv.DictReader((OUT/'statistics-band/summary.csv').open()))
    table = '\n'.join(f"| {r['method']} | {r['metric']} | {float(r['mean']):.6f} | {float(r['favorable_headroom']):+.6f} | [{float(r['ci_low']):+.6f}, {float(r['ci_high']):+.6f}] |" for r in band if r['baseline']=='per_source_best')
    write(DOCS/'BAND_ORACLE_VALIDATION.md', f'''# Oracle theo dải — validation thăm dò

## Verified

64 nguồn validation tái sử dụng; 192 waveform K ∈ {{4,8,16}} hoàn tất. Đây là oracle dùng target, có selection bias và không triển khai được như predictor. Không thay P1-full trên 329 train+val.

Transform và alpha grid khóa trước: Hann-STFT 2048/hop512, ERB partition, alpha ∈ {{0,.25,.5,.75,1,1.25}}, tối thiểu STFT-MSE theo band/frame rồi smoothing 5 frame. Kiểm synthetic identity và loss scalar brute-force đã lưu ở `band-oracle/synthetic-tests.json` và receipt từng nguồn. Không gọi đây là tối ưu toàn cục mel/PQ.

Headroom có hướng tốt hơn so với **hệ thống tốt nhất riêng từng nguồn** giữa copy và SonicMaster; số dương là tốt hơn. CI paired-source percentile 95%, 10.000 bootstrap, seed15007.

| Oracle | Metric | Trung bình | Headroom | CI95% |
|---|---|---:|---:|---|
{table}

Oracle scalar chọn alpha riêng cho từng metric nên không phải một phương pháp đa mục tiêu chung. Bảng so với max(mean(copy), mean(SonicMaster)) cũng có đầy đủ ở `outputs/v15_20261107T234821Z/statistics-band/summary.csv`; không lẫn hai loại baseline.

Các K cải thiện trung bình MR-STFT nhưng giảm mel-SSIM và PQ. CI headroom PQ so với per-source best đều âm. K8/K16 còn có CI LSD âm theo cách so sánh này. Không có căn cứ tuyên bố Pareto-dominance hoặc mở gate M3 full. Không chọn K dựa trên test, không chấm test83.

## Assumed

Predictor triển khai có thể đạt một phần headroom hay không chưa biết. Mọi kết luận về 329 train+val vẫn chờ R2. Kết quả âm trên metric này không quyết định cảm nhận người nghe.
''')
    write(DOCS/'REPRODUCTION_REPORT.md', '''# R2 — trạng thái tái lập v15

## Verified

Phạm vi đã khóa: **partial reproduction on the locked 474-source cohort**. Hiện verdict toàn cohort vẫn **unavailable**; không có shard R2 mới hoàn tất và không có T4-hour mới phát sinh.

| Shard / route | Thiết bị | Trạng thái | Bằng chứng |
|---|---|---|---|
| s1 old ref, aajayagh | Kaggle T4 | BLOCKED: 403 đã xác minh ở v14 | docs/v14/REPRODUCTION_REPORT.md |
| s1 new ref, aajayagh | Kaggle T4 | BLOCKED: owner listing không tìm thấy dataset; quyền create lần 2 để trống | outputs/v15_20261107T234821Z/s1-reconcile/owner-list-endpointfix-result.json; outcome.json |
| s2 new private ref, lquangnhtt | Kaggle T4 | Create HTTP200; metadata verify HTTP403; dừng nhánh, chưa xác minh remote hash, chưa submit | outputs/v15_20261107T234821Z/new-private-s2/verify-result.json |
| R2-alt MPS | Mac MPS | Không được phép cast float32 vì trường quyền trống | outputs/v15_20261107T234821Z/r2-alt-decision.json |
| CPU pilot v14 | Mac CPU | Chỉ 2/8 equivalence; không phải R2 hoặc check 8/8 | docs/v14/REPRODUCTION_REPORT.md |

S1: đã đối chiếu client/API và tái hiện lỗi offline. Legacy UploadFile không tương thích ApiDatasetNewFile; wrapper có mock tests. **Traceback gốc không được lưu ở v14**; traceback tái hiện được ghi nhãn, không giả là bản gốc. Intent v14 đã tiêu thụ; không create lại. S2: local archive byte-identical được upload bằng tài khoản đã cho phép; 403 không được retry, không né bằng đổi token/call. Intents và receipts được giữ nguyên.

| Bảng phân tích yêu cầu | Kaggle | Mac DEVICE DEVIATION | Verdict |
|---|---|---|---|
| Reproduction metrics toàn 474 | Chưa có đủ hai shard | Không chạy | unavailable |
| P1-full 329 train+val / Pareto / oracle | Chưa có R2 | Không chạy | unavailable |
| M3 full / FROZEN_SELECTION | Gate P1 chưa đạt | Không chạy | unavailable |
| Test83 một lần | Chưa freeze hợp lệ | Không chạy | unavailable |

Ledger kế thừa: aajayagh 22.236671547642224; lquangnhtt 1.456868022821111; tổng 23.693539570463336/60 T4-h, gate58. Phiên v15 chưa submit GPU nên chưa phát sinh gate cần fresh quota. Không dùng snapshot quota cũ để cấp quyền mới. Không đọc hoặc dùng các tài khoản khác trên Mac.

SonicMaster CPU cho bộ nghe sử dụng nguồn mới riêng; Apollo và DSP trên validation64 là WS4. Không dùng chúng để đổi nhãn R2 thành đã hoàn tất.

## Assumed

Dataset s2 có thể tồn tại sau createHTTP200, nhưng chưa đọc được metadata và hash nên không xác nhận khả dụng. Không giả định GPU quota còn nguyên sau snapshot lịch sử. Phần chặn cần quyền hoặc trạng thái dịch vụ thay đổi, không thể giải quyết bằng đoán.
''')
    paths = [DOCS/n for n in ['CLAP_V2.md','BAND_ORACLE_VALIDATION.md','REPRODUCTION_REPORT.md']]
    put(OUT/'reports-checkpoint1-result.json', {'utc':now(),'status':'complete','reports':[artifact(p) for p in paths], 'final_z':False})
    record(ctx,'v15_reports_checkpoint1',[OUT/'reports-checkpoint1-result.json',*paths])
    print('3 evidence-derived interim reports written')


if __name__ == '__main__':
    main()
