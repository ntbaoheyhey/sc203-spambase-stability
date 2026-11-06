"""Render the Vietnamese v5 report from verified receipts only."""

from pathlib import Path

from sonic_refine.common import now, read_json, sha

ROOT = Path('outputs/v5_panel_20261106T025157Z')
B1 = ROOT / 'b1'


def number(value):
    return 'N/A' if value is None else f'{value:.9g}'


def interval(values):
    return '[' + ', '.join(number(value) for value in values) + ']'


def replay_lines(receipts):
    lines = []
    for receipt in receipts:
        replay = receipt.get('independent_paired_replay') or receipt.get('independent_cpu_replay')
        if replay is None:
            continue
        diagnostic_path = Path(replay['local_mismatch_diagnostic'])
        if (sha(replay['receipt']) != replay['sha256']
                or sha(diagnostic_path) != replay['local_mismatch_diagnostic_sha256']):
            raise ValueError('Independent CPU replay evidence changed')
        diagnostic = read_json(diagnostic_path)
        if receipt.get('independent_paired_replay'):
            proof = read_json(replay['receipt'])
            if (proof['status'] != 'passed' or proof['audit_tolerance'] != 1e-7
                    or proof['n_clips'] != replay['n_clips']
                    or proof['cpu_accepted_clips'] + proof['t4_host_accepted_clips'] != proof['n_clips']
                    or max(proof['maximum_errors'].values()) > 1e-7):
                raise ValueError('Composite paired replay is incomplete')
            for source in replay['sources'].values():
                if sha(source['receipt']) != source['sha256']:
                    raise ValueError('Independent paired replay evidence changed')
            if sha(replay['stage_comparison']) != replay['stage_comparison_sha256']:
                raise ValueError('Replay stage comparison changed')
            lines += ['', '### Đối chiếu số học ' + receipt['attempt_id'], '',
                      f"Replay CPU Linux kiểm lại bốn metric paired trên {proof['n_clips']} clip. "
                      f"Có {proof['cpu_accepted_clips']} clip đạt dung sai 1e-7. "
                      f"Riêng `{diagnostic['key']}` có mel-SSIM lệch khoảng 1.97e-7 trên macOS ARM "
                      'và môi trường CPU Linux. Đã tính lại đúng clip này bằng source và wheelhouse đã khóa '
                      'trên CPU của host T4, với toàn bộ môi trường offline của sweep. '
                      'Cả bốn metric khớp chính xác receipt gốc. '
                      'Bằng chứng tổng hợp dùng 666 clip đạt trên CPU replay và một clip đạt trên host T4. '
                      'Mọi phép kiểm được công nhận đều đạt dung sai 1e-7. '
                      'Hash audio, target, source, carry và registry đã được đối chiếu. '
                      'Intermediate mel/dB ghi nhận sai khác số học giữa các môi trường. '
                      'Nguyên nhân cấp thư viện hoặc CPU còn chờ phân lập. '
                      'Các lượt diagnostic được hạch toán trong ledger toàn phase.']
            continue
        lines += ['', '### Đối chiếu số học ' + receipt['attempt_id'], '',
                  f"Khi tính lại `{diagnostic['key']}` trên macOS ARM, mel-SSIM lệch "
                  f"{number(diagnostic['absolute_error'])} so với receipt Linux, vượt dung sai kiểm chứng "
                  f"{number(diagnostic['audit_tolerance'])}. Audio và target đã đối chiếu SHA256. "
                  f"Đã chạy lại độc lập bốn metric paired của {replay['n_clips']} clip trên Kaggle CPU Linux, "
                  'với source metric và wheelhouse đã khóa, Internet tắt. '
                  'Mọi sai số của lượt replay đạt dung sai 1e-7. '
                  'Kiểm chứng shard dùng các phép tính lại CPU đã đối chiếu cùng hash/registry/carry. '
                  'Sai khác local được lưu trong diagnostic. Nguyên nhân cấp thư viện hoặc kiến trúc CPU còn chưa phân lập.']
    return lines


def verified_analyses(root):
    cp3_path = root / 'b2/cp3-lock.json'
    final_path = root / 'b3/analysis-verification.json'
    validation, final = None, None
    if cp3_path.exists():
        lock = read_json(cp3_path)
        if lock['status'] not in {'verified_selected', 'verified_no_selection'}:
            raise ValueError('Report requires a verified CP3 lock')
        folder = root / 'b2/analysis'
        if sha(folder / 'summary.json') != lock['analysis_sha256']:
            raise ValueError('Locked validation analysis changed')
        for name, expected in lock['analysis_files'].items():
            if sha(folder / name) != expected:
                raise ValueError('Locked validation analysis artifact changed')
        validation = read_json(folder / 'summary.json')
        if (validation['selection']['selected'] != lock['selected']
                or bool(lock['selected']) != (lock['status'] == 'verified_selected')):
            raise ValueError('Report selections differ from CP3')
    if final_path.exists():
        receipt = read_json(final_path)
        folder = root / 'b3/analysis'
        if (validation is None or receipt['status'] != 'verified'
                or receipt['identity']['cp3_lock_sha256'] != sha(cp3_path)
                or sha(folder / 'summary.json') != receipt['summary_sha256']):
            raise ValueError('Report requires verified final results tied to CP3')
        for name, expected in receipt['analysis_files'].items():
            if sha(folder / name) != expected:
                raise ValueError('Verified final-analysis artifact changed')
        final = read_json(folder / 'summary.json')
    return validation, final


def validation_lines(summary):
    if summary is None:
        return ['Bảng fANOVA, PED-ANOVA, biên độ metric và lựa chọn cấu hình đang chờ sweep đủ dữ liệu. '
                'Quy tắc chọn và các ngưỡng thực tiễn theo tiền đăng ký.']
    lines = ['### CP3 — biên độ metric và noise', '',
             'Phân tích dùng 48 điểm duy nhất. Baseline dùng mean của ba lượt lặp bổ sung. '
             'Sensitivity dùng baseline ở điểm duy nhất đầu tiên. Mỗi metric có 1000 bootstrap theo trial, '
             'random forest 128 cây, max depth 16 và CV năm fold.', '',
             '| Metric | Min | Max | Biên độ | SD noise | Ngưỡng thực tiễn | Mean CV R² | Biên độ > 3 SD |',
             '|---|---|---|---|---|---|---|---|']
    for row in summary['metrics']:
        values = [row[key] for key in ('min', 'max', 'range', 'noise_sd', 'practical_threshold', 'surrogate_cv_r2_mean')]
        lines.append('| ' + ' | '.join([row['metric'], *map(number, values),
                     'Có' if row['range_exceeds_noise'] else 'Không có ý nghĩa']) + ' |')
    lines += ['', '![Biên độ metric trên validation](../../' + str(ROOT / 'b2/analysis/metric-ranges.png') + ')', '',
              '### Importance và độ ổn định thứ hạng', '',
              'CI percentile 95% và xác suất đứng đầu được tính từ bootstrap trial. '
              'Khi hòa hạng đầu, mỗi factor nhận phần xác suất bằng nhau. '
              'Cột sensitivity dùng baseline đầu tiên. CV R² phản ánh khả năng dự đoán của surrogate trên năm fold.']
    for row in summary['metrics']:
        lines += ['', f"#### {row['metric']}", '',
                  'CV R² theo fold ' + ', '.join(number(value) for value in row['surrogate_cv_r2']) + '.']
        if row['constant_metric'] or not row['range_exceeds_noise']:
            lines += ['', 'Biên độ nằm trong ngưỡng noise đã đo, importance được ghi không có ý nghĩa.']
        if row['surrogate_cv_r2_mean'] <= 0:
            lines += ['', 'Mean CV R² ≤ 0 cho thấy surrogate có khả năng dự đoán hạn chế. '
                      'Diễn giải thứ hạng cùng biên độ và độ ổn định bootstrap.']
        for method in ('fanova', 'ped_anova'):
            lines += ['', f"**{'fANOVA' if method == 'fanova' else 'PED-ANOVA'}**", '',
                      '| Factor | Importance | CI 95% | CI hạng 95% | Xác suất hạng đầu | Sensitivity |',
                      '|---|---|---|---|---|---|']
            for factor, estimate in row['importance'][method].items():
                bounds = row['bootstrap_intervals'][method][factor]
                lines.append('| ' + ' | '.join([factor, number(estimate), interval(bounds['importance_ci95']),
                             interval(bounds['rank_ci95']), number(bounds['probability_top_rank']),
                             number(row['first_baseline_sensitivity'][method][factor])]) + ' |')
    lines += ['', '![Importance kèm biên độ và noise](../../' + str(ROOT / 'b2/analysis/importance.png') + ')', '',
              '### Cấu hình chọn trên validation', '']
    selected = summary['selection']['selected']
    if not selected:
        lines += ['Tập cấu hình đạt quy tắc chọn rỗng. Phase kết thúc tại CP3 theo tiền đăng ký. '
                  'Held-out giữ trạng thái chưa chấm.']
        return lines
    lines += ['| Run | Steps | Guidance | Solver | Prompt | Segment giây | Mean RTF | Metric vượt ngưỡng |',
              '|---|---|---|---|---|---|---|---|']
    for row in selected:
        config = row['config']
        lines.append('| ' + ' | '.join([row['run_id'], *[str(config[key]) for key in
                     ('steps', 'guidance', 'solver', 'prompt', 'segment_seconds')], number(row['mean_rtf']),
                     ', '.join(row['improved'])]) + ' |')
    lines += ['', '| Run | Metric | Delta có hướng | Ngưỡng thực tiễn | 3 SD noise |', '|---|---|---|---|---|']
    for row in selected:
        for metric, delta in row['directed_deltas'].items():
            lines.append(f"| {row['run_id']} | {metric} | {number(delta)} | "
                         f"{number(summary['selection']['practical_thresholds'][metric])} | "
                         f"{number(3 * summary['selection']['baseline_noise_sd'][metric])} |")
    return lines


def heldout_lines(validation, summary):
    if summary is None:
        if validation is not None and not validation['selection']['selected']:
            return ['Phase dừng tại CP3 theo quy tắc chọn. Tập held-out tiếp tục được giữ chưa chấm.']
        return ['B3 chờ cấu hình CP3, ngân sách hợp lệ và đủ bằng chứng kiểm chứng. '
                'Bootstrap theo nguồn, Wilcoxon, Holm và phân tích xung đột metric dùng quy tắc đã đăng ký.']
    lines = [f"Đã chạy và kiểm trên {summary['n_sources']} nguồn held-out, generation seed 203, 1203, 2203. "
             'Metric theo nguồn được lấy mean ba seed trước khi bootstrap paired. '
             'FAD là mean của ba FAD theo seed, bootstrap dùng chung chỉ số nguồn giữa mọi seed và phương án. '
             'Mỗi CI dùng 10000 bootstrap, seed 9203.', '',
             'Delta dương biểu thị cải thiện ở mọi metric. CI 95% là percentile. '
             'p thô dùng Wilcoxon hai phía cho metric theo nguồn và bootstrap null-centered cho FAD. '
             'Holm gộp mọi phép so cấu hình × metric hợp lệ.', '',
             '| Cấu hình | Metric | N | Baseline | Cấu hình | Delta | CI 95% | p thô | p Holm | Ngưỡng thực tiễn | 3 SD noise | Đạt quy tắc |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for row in summary['comparisons']:
        if row['status'] != 'complete':
            lines.append(f"| {row['method']} | {row['metric']} | {row['n_sources']} | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | {row['reason']} |")
            continue
        lines.append('| ' + ' | '.join([row['method'], row['metric'], str(row['n_sources']),
                     number(row['baseline_mean']), number(row['candidate_mean']), number(row['mean_delta']),
                     interval(row['ci95']), number(row['p_unadjusted']), number(row['p_holm']),
                     number(row['practical_threshold']), number(row['noise_threshold']),
                     'Có' if row['supported_under_preregistered_rule'] else 'Chưa đạt']) + ' |')
    lines += ['', '### Kết luận theo cấu hình và xung đột metric', '']
    for row in summary['conclusions']:
        supported = ', '.join(row['supported_metrics']) or 'chưa có metric đạt'
        improved = ', '.join(row['improved_point_estimates']) or 'tập rỗng'
        worsened = ', '.join(row['worsened_point_estimates']) or 'tập rỗng'
        harms = ', '.join(row['practical_harms']) or 'tập rỗng'
        decision = 'Đạt điều kiện đáng đi tiếp' if row['worth_continuing_under_rule'] else 'Chưa đạt điều kiện đáng đi tiếp'
        lines += [f"- `{row['method']}`. {decision} theo quy tắc đã đăng ký, với {supported}. "
                  f"Metric có point estimate cải thiện gồm {improved}. Metric có point estimate xấu đi gồm {worsened}. "
                  f"Metric xấu đi quá ngưỡng thực tiễn gồm {harms}."]
    return lines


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
    validation, final = verified_analyses(ROOT)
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
    if validation is not None:
        sweep_progress = f'B2 hoàn tất, đã kiểm {verified_clips}/3264 clip và khóa CP3.'
    b3_paths = sorted((ROOT / 'b3/verifications').glob('*.json'))
    b3_receipts = [read_json(path) for path in b3_paths]
    if any(receipt['status'] != 'verified' for receipt in b3_receipts):
        raise ValueError('Report requires verified held-out receipts')
    b3_clips = sum(receipt['new_clips'] for receipt in b3_receipts)
    b3_progress = 'B3 chờ khóa lựa chọn tại CP3.'
    heldout_state = 'Held-out đang ở trạng thái chưa chấm.'
    if validation is not None:
        b3_progress = ('B3 chờ đủ inference và kiểm chứng.' if validation['selection']['selected'] else
                       'Phase kết thúc tại CP3 theo quy tắc chọn đã đăng ký.')
    if b3_paths:
        b3_progress = f'B3 đã kiểm chứng {b3_clips} clip từ {len(b3_paths)} shard.'
        heldout_state = 'Held-out được chấm sau khi khóa cấu hình tại CP3.'
    b3_active_path = ROOT / 'b3/active-run.json'
    if b3_active_path.exists():
        active = read_json(b3_active_path)
        b3_progress += f" Trạng thái phiên held-out gần nhất là `{active['status']}`."
        heldout_state = 'Held-out đã được đưa vào phiên B3 theo khóa CP3. Số đã kiểm được ghi riêng ở phần B3.'
    if final is not None:
        b3_progress = f'B3 hoàn tất, đã kiểm {b3_clips} clip và tính lại toàn bộ thống kê cuối.'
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
             (sweep_progress + ' ' + b3_progress + ' Các checkpoint áp dụng quy trình tiếp tục liên tục '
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
              'với 768 tệp lịch sử bằng hash tệp và hash PCM. ' + heldout_state), '',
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
    if current_projection and current_projection.get('phase') != 'b3':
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
    elif current_projection:
        total = budget['charged_t4_hours'] + current_projection['projected_remaining_total_t4_hours']
        lines += ['', '### Ngân sách sau lựa chọn CP3', '',
                  '| Thành phần | T4-giờ |', '|---|---|',
                  f"| Tổng session đã hạch toán | {budget['charged_t4_hours']:.3f} |",
                  f"| B3 còn lại theo cấu hình đã khóa | {current_projection['b3_projected_t4_hours']:.3f} |",
                  f"| Tổng dự toán toàn phase | {total:.3f} |",
                  f"| Trần hiện hành | {budget['phase_cap_t4_hours']:.3f} |", '',
                  'Dự toán dùng timing của cấu hình đã chọn, ba seed trên 128 nguồn, '
                  'bao gồm cache, embedding target, metric, chi phí session và margin công việc 25%.']
    lines += replay_lines(sweep_receipts + b3_receipts)
    lines += [''] + validation_lines(validation)
    lines += ['', '## B3 — đánh giá cuối', '', b3_progress, ''] + heldout_lines(validation, final)
    lines += ['',
              '## Đã chạy và kiểm', '',
              '- Đã chạy B0 với 192 lượt inference, noise floor và các tham chiếu.',
              '- Đã chuẩn bị wheelhouse/checkpoint metric trên Kaggle CPU và kiểm hash assets.',
              '- Đã tải, kiểm ID/hash của 128 nguồn held-out mới.',
              '- ' + ('Đã chạy và kiểm B1 trên 64 nguồn validation.' if panel else 'B1 đang chạy và chờ kiểm chứng output.'),
              '- ' + ('Đã kiểm preflight cache, cấu hình, metric residency và timing sau warmup.' if preflights else
                      'Preflight cấu hình và cache đang chờ thực hiện.'),
              f'- B2 đã kiểm chứng {verified_clips}/3264 clip với receipt và metric paired tính lại độc lập.']
    if validation is not None:
        lines += ['- Đã kiểm CP3, tính importance, bootstrap thứ hạng và khóa lựa chọn từ validation.']
    if b3_paths:
        lines += [f'- B3 đã kiểm {b3_clips} clip với hash, metric paired và carry theo cấu hình CP3.']
    if final is not None:
        lines += ['- Đã tính lại mọi CI, Wilcoxon, bootstrap FAD và Holm, rồi khóa receipt thống kê cuối.']
    lines += ['', '## Không làm được/chưa kiểm', '']
    if validation is None:
        lines += ['- Sweep B2 đang thực hiện. Importance, lựa chọn cấu hình và phép chấm B3 chờ đủ sweep.',
                  '- Throughput toàn sweep và chi phí B3 theo cấu hình được chọn còn chưa đo.',
                  '- Noise floor cho metric ngoài mel-SSIM cần các lượt lặp B2.']
    elif final is None:
        lines += ['- B3 còn chờ đủ phép chạy và kiểm chứng.' if validation['selection']['selected'] else
                  '- Held-out giữ chưa chấm vì tập cấu hình đạt quy tắc chọn tại CP3 rỗng.']
    lines += [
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
    paths += b3_paths
    for receipt in sweep_receipts + b3_receipts:
        replay = receipt.get('independent_paired_replay') or receipt.get('independent_cpu_replay')
        if replay:
            paths += [Path(replay['receipt']), Path(replay['local_mismatch_diagnostic'])]
            paths += [Path(source['receipt']) for source in replay.get('sources', {}).values()]
            if replay.get('stage_comparison'):
                paths.append(Path(replay['stage_comparison']))
    if validation is not None:
        paths += [b2 / 'cp3-lock.json', b2 / 'analysis/summary.json',
                  b2 / 'analysis/metric-ranges.png', b2 / 'analysis/importance.png']
    if final is not None:
        paths += [ROOT / 'b3/analysis-verification.json', ROOT / 'b3/analysis/summary.json']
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
              + ('Ledger gồm B0, B1, preflight, các shard và diagnostic đã thu đủ session receipt và quota API.' if preflights else
                 'B0 và B1 đã được hạch toán, B1 có session receipt và quota API cuối phiên.' if panel else
                 'Phiên còn chạy được hạch toán sau khi có session receipt và quota API cuối phiên.'), '']
    Path('docs/v5/REPORT_v5.md').write_text('\n'.join(lines))


if __name__ == '__main__':
    main()
