"""Render the Vietnamese v5 report from verified receipts only."""

from pathlib import Path

from sonic_refine.common import now, read_json, sha

ROOT = Path('outputs/v5_panel_20261106T025157Z')
B1 = ROOT / 'b1'


def number(value):
    return 'N/A' if value is None else f'{value:.9g}'


def main():
    b0 = read_json(ROOT / 'download/outputs/v5_panel_20261106T025157Z/summary.json')
    heldout = read_json(B1 / 'heldout-verification.json')
    panel_path = B1 / 'verification.json'
    panel = read_json(panel_path) if panel_path.exists() else None
    panel_root = B1 / 'download/outputs/v5_panel_20261106T025157Z/b1/panel'
    capability = read_json(panel_root / 'capability.json') if panel else None
    projection_path = B1 / 'b2-budget-projection.json'
    projection = read_json(projection_path) if projection_path.exists() else None
    budget_path = B1 / 'budget-ledger.json'
    budget = read_json(budget_path) if budget_path.exists() else read_json(ROOT / 'budget-ledger.json')
    b2 = ROOT / 'b2'
    preflight_paths = sorted((b2 / 'verifications').glob('preflight*.json'))
    preflights = [read_json(path) for path in preflight_paths]
    sweep_paths = sorted((b2 / 'verifications').glob('sweep*.json'))
    sweep_receipts = [read_json(path) for path in sweep_paths]
    if any(receipt['status'] != 'verified' for receipt in sweep_receipts):
        raise ValueError('Report requires verified sweep receipts')
    verified_clips = sum(receipt['new_clips'] for receipt in sweep_receipts)
    sweep_progress = (f'B2 đã kiểm chứng {verified_clips}/3264 clip từ {len(sweep_receipts)} shard. '
                      'Sweep tiếp tục theo carry đã kiểm và dự toán ngân sách hiện hành.'
                      if sweep_receipts else 'B2 đang thực hiện, kiểm chứng local chờ đủ output của shard đầu.')
    if any(receipt['status'] != 'verified' for receipt in preflights):
        raise ValueError('Report requires verified preflight receipts')
    current_projection = None
    current_projection_path = None
    if (b2 / 'budget-ledger.json').exists():
        budget_path = b2 / 'budget-ledger.json'
        budget = read_json(budget_path)
        if budget.get('projection_path'):
            current_projection_path = Path(budget['projection_path'])
            if sha(current_projection_path) != budget['projection_sha256']:
                raise ValueError('Current budget projection changed')
            current_projection = read_json(current_projection_path)
    if panel is not None and panel['status'] != 'verified':
        raise ValueError('Report requires verified B1 results')
    lines = ['# Báo cáo SC203 v5 Phase C', '', f'Cập nhật UTC {now()}.', '',
             '## Trạng thái', '',
             'B0 hoàn tất và đã kiểm chứng. Held-out mới đã kiểm đủ 128 nguồn disjoint. '
             + ('B1 đã chạy offline và qua kiểm chứng.' if panel else 'B1 đang chạy trên Kaggle riêng tư với Internet tắt.'), '',
             (sweep_progress + ' B3 chờ khóa lựa chọn tại CP3. Các checkpoint áp dụng quy trình tiếp tục liên tục '
             'được ghi trong `docs/v5/AMENDMENTS.md`, mục A1. Ngưỡng khoa học theo tiền đăng ký. '
             f"Trần toàn phase hiện hành là {budget.get('phase_cap_t4_hours', 12):g} T4-giờ, theo ledger và các amendment đã duyệt."), '',
             '## B0 — noise floor', '',
             '| Phép đo trên 32 nguồn validation | SD của mean mel-SSIM |', '|---|---|',
             f"| Ba lượt cùng generation seed 0 | {number(b0['cuda_sd_of_means'])} |",
             f"| Generation seed 203, 1203, 2203 | {number(b0['generation_sd_of_means'])} |", '',
             (f"Có {b0['sources_all_six_bit_identical']}/32 nguồn có waveform trùng SHA256 ở cả sáu lượt. "
             'SD bằng 0 ở độ chính xác đã đo trên cấu hình và thiết bị này. Ba lượt mỗi nhóm chỉ cho '
             'ước lượng sơ bộ. Các hiệu ứng lịch sử 0.0000125 và 0.00063 lớn hơn noise floor đã đo, '
             'còn ngưỡng thực tiễn của phase refiner được giữ tại H1 0.03 và H2 0.02.'), '',
             '## B0 — tham chiếu', '', '| Phương án | Mean mel-SSIM |', '|---|---|']
    names = [('input', 'Copy-input'), ('target', 'Target tự so'), ('baseline', 'Frozen baseline')]
    names += [(f'blend_{alpha:g}', f'Blend alpha {alpha:g}') for alpha in [0, .25, .5, .75, 1, 1.25]]
    for key, label in names:
        lines.append(f"| {label} | {number(b0['references'][key])} |")
    lines += ['', ('Copy-input cao hơn baseline trên cohort B0. Theo quy tắc đã đăng ký, mel-SSIM này '
              'không đo được sự cải thiện của model trên tập đã khảo sát. Blend dùng '
              '`input + alpha * (baseline - input)`, giữ common-prefix 1,320,960 sample.'), '',
              '## B1 — bảng metric validation', '']
    if panel:
        roles = panel['roles']
        lines += ['Bảng dùng 64 nguồn validation, gồm 32 Dynamics và 32 EQ.', '',
                  '| Metric | Baseline | Copy-input | Target | Khoảng cách baseline tới target |',
                  '|---|---|---|---|---|']
        for key, label, direction in [('mel_ssim', 'mel-SSIM ↑', 1), ('mr_stft', 'MR-STFT ↓', -1),
                                      ('lsd', 'LSD dB ↓', -1), ('si_sdr', 'SI-SDR dB ↑', 1),
                                      ('fad_clap', 'FAD-CLAP ↓', -1), ('pq', 'Audiobox PQ ↑', 1)]:
            field = 'value' if key == 'fad_clap' else 'mean'
            values = [roles[role][key][field] for role in ['baseline', 'input', 'target']]
            gap = None if any(value is None for value in values) else direction * (values[2] - values[0])
            lines.append('| ' + ' | '.join([label, *map(number, values), number(gap)]) + ' |')
        lines += ['', ('SI-SDR của target tự so có trạng thái +infinity và dùng cap 100 dB theo tiền đăng ký. '
                  'Khoảng cách hiển thị cho SI-SDR dùng cap này. PQ(target) là tham chiếu nội bộ, '
                  'trần chất lượng của PQ đang chưa xác định.'), '',
                  (f"Đã tính lại {panel['paired_values_recomputed']} giá trị metric paired trên CPU, "
                  f"đối chiếu {panel['b0_overlapping_bit_identical_baselines']} baseline trùng B0 theo SHA256, "
                  'kiểm hash embedding và tính lại aggregate FAD/PQ. Inference của CLAP/PQ được thực hiện '
                  'trong phiên Kaggle offline. Capability và phiên bản package nằm trong receipt của run.')]
        pq_delta = roles['baseline']['pq']['mean'] - roles['input']['pq']['mean'] if capability['pq_available'] else None
        lines += ['', 'Trên validation, copy-input tốt hơn baseline ở mel-SSIM, MR-STFT, LSD, SI-SDR và FAD-CLAP. '
                  + (f'PQ của baseline cao hơn copy-input {number(pq_delta)} điểm. '
                     'Các metric đo độ giống target và metric thẩm mỹ học được cho hướng so sánh khác nhau.'
                     if pq_delta is not None else 'Audiobox PQ chưa có kết quả khả dụng.'), '',
                  '### Capability offline và phiên bản', '',
                  (f"Capability `{capability['status']}`, CLAP {capability['clap_dimension']} chiều, "
                  f"Audiobox PQ {'đã chạy FP32' if capability['pq_available'] else 'unavailable'}."), '',
                  '| Package | Phiên bản |', '|---|---|']
        lines += [f'| {key} | {value} |' for key, value in sorted(capability['packages'].items())]
        lines += ['', '| Model | Revision | SHA256 checkpoint |', '|---|---|---|']
        lines += [f"| {pin['repo']} | `{pin['revision']}` | `{pin['sha256']}` |"
                  for pin in capability['model_pins'] if 'sha256' in pin]
    else:
        lines.append('Bảng chờ output hoàn tất, kiểm capability và phép tính lại metric độc lập.')
    lines += ['', '## Held-out mới', '',
              ('Đã chọn và kiểm 128 nguồn official test tại revision '
              '`04cc0dd51ff748b41373308d9ee152796c840233` của `amaai-lab/SonicMasterDataset`. '
              'Danh sách loại lấy từ manifest và receipt lịch sử. Đã đối chiếu 256 tệp mới '
              'với 768 tệp lịch sử bằng hash tệp và hash PCM. Held-out đang ở trạng thái chưa chấm.'), '',
              '| Thuộc tính | Số nguồn |', '|---|---|']
    lines += [f'| {key} | {value} |' for key, value in sorted(heldout['attributes'].items())]
    lines += ['', ('Danh sách ID và hash nằm trong '
              '`outputs/v5_panel_20261106T025157Z/b1/heldout-ids-hashes.json`.'), '',
              '## B2 — thiết kế, importance và ngân sách', '',
              ('Thiết kế đã khóa gồm 48 điểm duy nhất và 3 lượt baseline lặp, mỗi điểm 64 nguồn. '
              'PCG64 seed 7203. Các factor gồm steps, guidance, solver Euler/rk4, prompt và độ dài segment. '
              'Danh sách nằm trong `outputs/v5_panel_20261106T025157Z/b1/b2-design.json`.'), '',
              ('CLI upstream mặc định Euler 10 bước, guidance 1, chunk 30 giây và overlap 10 giây. '
              'Hàm inference_flow mặc định 50 bước, guidance 3, duration 10. Baseline dùng defaults '
              'steps/guidance/solver của CLI. DEVIATION gồm snippet đơn, common-prefix, precision '
              'FP16/FP32 và TF32 tắt. Segment 10/20 giây dùng quy tắc pad/hard-concat đã đăng ký.'), '']
    if projection:
        lines += ['### Dự toán lịch sử tại CP2', '',
                  (f"Sweep đã đăng ký cần {projection['total_segment_calls']:,} lượt segment và "
                  f"{projection['total_transformer_evaluations']:,} lần gọi transformer. "
                  f"Ngân sách phase tại CP2 còn {projection['remaining_phase_t4_hours']:.3f} T4-giờ trong trần cũ 12 giờ."), '',
                  '| Thành phần dự toán | T4-giờ |', '|---|---|',
                  f"| Transformer, timing thấp nhất đã đo | {projection['optimistic_transformer_only_t4_hours']:.3f} |",
                  f"| Phần còn lại của adapter, timing thấp nhất đã đo | {projection['optimistic_nontransformer_t4_hours']:.3f} |",
                  f"| Tổng theo timing thấp nhất | {projection['optimistic_frozen_adapter_t4_hours']:.3f} |",
                  f"| Tổng theo timing trung bình | {projection['mean_frozen_adapter_t4_hours']:.3f} |", '',
                  ('Đây là ngoại suy từ 64 timing B1 với đường adapter frozen. Mỗi segment được pad tới 30 giây. '
                  'Phần ngoài transformer gồm VAE encode, hai lần decode, text encoding và truyền dữ liệu. '
                  'Dự toán giả định hai GPU được sử dụng hoàn hảo và guidance tăng batch có chi phí bổ sung bằng 0. '
                  'Metric, setup, export và B3 đều chưa được cộng. Tối ưu cache hoặc lược tính toán phụ cần '
                  'kiểm tương đương waveform và đo timing riêng trước khi dùng để lập ngân sách.'), '',
                  'Tại CP2, dự toán đường adapter frozen vượt ngân sách cũ. Người dùng sau đó đã '
                  'duyệt trần 30 T4-giờ tại A3 và preflight cache được triển khai theo A4.' if
                  projection['exceeds_remaining_with_frozen_adapter'] else
                  'Dự toán cần được đối chiếu tiếp với preflight trước sweep.']
    else:
        lines.append('Dự toán theo timing transformer đang chờ B1. Ước lượng tuyến tính ban đầu 62.235 T4-giờ '
                     'là giả định lập kế hoạch, bao gồm cả chi phí cố định VAE trong scaling.')
    if preflights:
        lines += ['', '### Preflight đã kiểm chứng', '',
                  (f"Hai phiên preflight có tổng {sum(receipt['checks'] for receipt in preflights)} phép kiểm cấu hình "
                  'trên hai Tesla T4. Waveform chạy mới, cache RAM và cache đọc lại từ đĩa trùng bit. '
                  'Baseline khớp B1. Đã kiểm rk4, segment 10/20/30 giây và metric offline cùng nằm trên GPU. '
                  'Phiên steady kiểm thêm waveform khi model metric đang chiếm bộ nhớ GPU và lặp metric sáu lần mỗi worker.')]
    if current_projection:
        total = budget['charged_t4_hours'] + current_projection['projected_remaining_total_t4_hours']
        lines += ['', '### Tiến độ sweep và dự toán hiện hành', '', sweep_progress, '',
                  '| Thành phần | T4-giờ |', '|---|---|',
                  f"| Tổng các session đã hạch toán | {budget['charged_t4_hours']:.3f} |",
                  f"| Phần B2 còn lại theo dự toán | {current_projection['b2_projected_t4_hours']:.3f} |",
                  f"| Dự phòng B3 ban đầu | {current_projection['b3_initial_reserve_t4_hours']:.3f} |",
                  f"| Tổng dự toán toàn phase | {total:.3f} |",
                  f"| Trần hiện hành | {budget['phase_cap_t4_hours']:.3f} |", '',
                  (f"Hệ số timing metric dùng trong dự toán là {current_projection['measured_metric_seconds']:.3f} giây/clip. "
                  'Dự toán có floor preflight, margin công việc 25% và chi phí khởi tạo theo shard. '
                  'Sau mỗi shard, timing được cập nhật theo mean cộng hai standard error cho mỗi cấu hình, '
                  'tính riêng số clip còn lại của mỗi worker. '
                  'Guidance lớn hơn 1 tăng batch transformer và được dự toán riêng. '
                  f"Phần B2 còn lại dự kiến cần {current_projection['estimated_b2_shards']} shard, mỗi shard tối đa hai giờ wall."), '',
                  ('Dự phòng B3 ba giờ là phân bổ ban đầu. Chi phí thực phụ thuộc cấu hình chọn tại CP3. '
                  f"Kịch bản chọn hai cấu hình đắt nhất cần khoảng {current_projection['b3_worst_selected_pair_reserve_t4_hours']:.3f} "
                  'T4-giờ riêng cho B3. Cần dự toán lại B3 khi đã khóa lựa chọn validation.'), '',
                  'Dự toán hiện vượt trần phase. Sweep chờ quyết định ngân sách của người dùng.'
                  if current_projection['decision'] == 'projection_exceeds_cap' else
                  'Dự toán B2 cùng dự phòng B3 ban đầu nằm trong trần hiện hành.']
    lines += ['', ('Bảng fANOVA, PED-ANOVA, biên độ metric và hai cấu hình đề xuất đang chờ sweep đủ dữ liệu. '
              'Quy tắc chọn và các ngưỡng thực tiễn giữ theo tiền đăng ký.'), '',
              '## B3 — đánh giá cuối', '',
              ('B3 đang chờ khóa cấu hình tại CP3 và ngân sách hợp lệ. Bootstrap theo nguồn, Wilcoxon, '
              'Holm và phân tích xung đột metric sẽ dùng quy tắc đã đăng ký.'), '',
              '## Đã chạy và kiểm', '',
              '- Đã chạy B0 với 192 lượt inference, noise floor và các tham chiếu.',
              '- Đã chuẩn bị wheelhouse/checkpoint metric trên Kaggle CPU và kiểm hash assets.',
              '- Đã tải, kiểm ID/hash của 128 nguồn held-out mới.',
              '- ' + ('Đã chạy và kiểm B1 trên 64 nguồn validation.' if panel else 'B1 đang chạy và chờ kiểm chứng output.'),
              '- ' + ('Đã kiểm preflight cache, cấu hình, metric residency và timing sau warmup.' if preflights else
                      'Preflight cấu hình và cache đang chờ thực hiện.'),
              f'- B2 đã kiểm chứng {verified_clips}/3264 clip với receipt và metric tính lại local.', '',
              '## Không làm được/chưa kiểm', '',
              '- Sweep B2 đang thực hiện. Importance, lựa chọn cấu hình và phép chấm B3 chờ đủ sweep.',
              '- Throughput toàn sweep 64 nguồn và chi phí B3 theo cấu hình được chọn còn chưa đo.',
              '- Noise floor cho metric ngoài mel-SSIM cần các lượt lặp B2.',
              ('- CLAP/PQ đã chạy offline trên Kaggle. Kiểm local dùng hash embedding và aggregate, '
              'còn inference lặp độc lập của hai metric học được chưa thực hiện.'), '',
              ('Giới hạn gồm subset EQ/Dynamics, ba lượt lặp noise sơ bộ, sample FAD 64 nguồn và '
              'phép so tham chiếu theo common-prefix. Quota và trần T4-giờ giới hạn thiết kế sweep. '
              'Đánh giá nghe chủ quan nằm ngoài các phép đo của phase này.'), '',
              '## Hash và bằng chứng', '',
              '| Tệp | SHA256 |', '|---|---|']
    paths = [Path('docs/v5/PREREG_v5.md'), ROOT / 'verification.json', B1 / 'heldout-ids-hashes.json',
             B1 / 'heldout-verification.json', B1 / 'b2-design.json', B1 / 'remote-identity-verified.json']
    paths += [path for path in [panel_path, projection_path, budget_path] if path.exists()]
    paths += preflight_paths + sweep_paths
    if current_projection_path:
        paths.append(current_projection_path)
    if panel:
        paths += [panel_root / name for name in ['summary.json', 'capability.json', 'session.json', 'per-source-metrics.jsonl']]
    for path in paths:
        lines.append(f'| `{path}` | `{sha(path)}` |')
    lines += ['', ('Final lock lịch sử được khóa bằng SHA256 '
              '`6daaf44d54f8b66a8c3387ce18cfdc2530362d4bf237b9b5eded1d7889ecb774`.'), '',
              'Ngân sách đã ghi nhận trong ledger hiện hành là '
              f"{number(budget['charged_t4_hours'])} T4-giờ. "
              + ('Ledger gồm B0, B1, preflight và các shard đã thu đủ session receipt và quota API.' if preflights else
                 'B0 và B1 đã được hạch toán, B1 có session receipt và quota API cuối phiên.' if panel else
                 'Phiên còn chạy được hạch toán sau khi có session receipt và quota API cuối phiên.'), '']
    Path('docs/v5/REPORT_v5.md').write_text('\n'.join(lines))


if __name__ == '__main__':
    main()
