"""Assemble the F1 evidence package; never authorize F2 or held-out scoring."""

import argparse
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from sonic_panel.analysis import FACTORS, METRICS
from sonic_panel.v7b_analysis import PAIRED
from sonic_refine.common import now, read_json, sha, write_json

ROOT = Path('outputs/v5_panel_20261106T025157Z')
LABELS = {'mel_ssim': 'mel-SSIM', 'mr_stft': 'MR-STFT', 'lsd': 'LSD', 'si_sdr': 'SI-SDR', 'fad_clap': 'FAD-CLAP', 'pq': 'PQ'}


def fmt(value):
    return f'{value:.4f}' if isinstance(value, (float, np.floating)) else str(value)


def interval(values):
    return '[' + ', '.join(fmt(x) for x in values) + ']'


def table(headers, rows):
    return ['| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join(['---'] * len(headers)) + ' |',
            *['| ' + ' | '.join(map(str, row)) + ' |' for row in rows], '']


def figures(out, importance, blends, correlations):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(3, 2, figsize=(10, 9), constrained_layout=True)
    for axis, metric in zip(axes.flat, METRICS):
        values = [r['metrics'][metric] for r in blends['curves']]
        axis.plot([r['alpha'] for r in blends['curves']], values, 'o-', color='#21618c')
        axis.set_title(LABELS[metric] + (' (higher better)' if metric in ['mel_ssim', 'si_sdr', 'pq'] else ' (lower better)'))
        axis.set_xlabel('Blend alpha; 0 = copy-input')
        axis.grid(alpha=0.2)
    fig.savefig(out / 'blend-curves.png', dpi=180)
    plt.close(fig)
    fig, axes = plt.subplots(3, 2, figsize=(12, 10), constrained_layout=True)
    factors = list(FACTORS)
    for axis, result in zip(axes.flat, importance['metrics']):
        x = np.arange(len(factors))
        for shift, method, color in [(-0.18, 'fanova', '#21618c'), (0.18, 'ped_anova', '#d68910')]:
            estimates = [result['importance'][method][factor] for factor in factors]
            axis.barh(x + shift, estimates, 0.34, label=method, color=color)
            for i, factor in enumerate(factors):
                bounds = result['bootstrap_intervals'][method][factor]['importance_ci95']
                axis.plot(bounds, [i + shift, i + shift], color='#333333', linewidth=0.8)
        axis.set_yticks(x, factors)
        axis.set_xlim(0, 1)
        axis.invert_yaxis()
        axis.set_title(f"{LABELS[result['metric']]}: range {result['range']:.3g}; threshold {result['practical_threshold']:.3g}")
    axes.flat[0].legend(fontsize=8)
    fig.savefig(out / 'importance-practical.png', dpi=180)
    plt.close(fig)
    fig, axes = plt.subplots(1, 3, figsize=(15, 5), constrained_layout=True)
    for axis, key in zip(axes, ['baseline', 'copy_input', 'directed_delta']):
        matrix = np.array([[correlations[key]['matrix'][m][n] for n in METRICS] for m in METRICS], dtype=float)
        heat = axis.imshow(np.ma.masked_invalid(matrix), vmin=-1, vmax=1, cmap='RdBu_r')
        axis.set_xticks(range(6), [LABELS[m] for m in METRICS], rotation=65, ha='right')
        axis.set_yticks(range(6), [LABELS[m] for m in METRICS])
        axis.set_title(key)
        for i in range(6):
            for j in range(6):
                axis.text(j, i, 'N/A' if np.isnan(matrix[i, j]) else f'{matrix[i,j]:.2f}',
                          ha='center', va='center', fontsize=7,
                          color='white' if np.isfinite(matrix[i,j]) and abs(matrix[i,j]) > 0.7 else 'black')
    fig.colorbar(heat, ax=axes, shrink=0.6, label='Spearman rho; all metrics directed higher = better')
    fig.savefig(out / 'metric-correlations.png', dpi=180)
    plt.close(fig)


def main(out):
    importance = read_json(ROOT / 'b2/analysis/summary.json')
    comparisons = read_json(out / 'comparisons.json')
    subgroups = read_json(out / 'subgroups.json')
    correlations = read_json(out / 'correlations.json')
    blends = read_json(out / 'blends.json')
    numerical = read_json(out / 'numerical-a5.json')
    ledger = read_json(ROOT / 'b2/budget-ledger.json')
    selection = importance['selection']
    assert importance['status'] == 'complete_pending_checkpoint_review'
    assert read_json(out / 'blend-verification.json')['status'] == 'verified'
    assert 'v7b-blend-a1' in ledger['attempts']
    assert ledger['charged_t4_hours'] <= ledger['phase_cap_t4_hours'] == 36
    assert not selection['selected'], 'Report wording must be revised if selections are present'
    assert comparisons['n_configurations_winning_at_least_two_reference_metrics'] == 0
    consistency = []
    for metric in importance['metrics']:
        estimates = metric['importance']
        top = {method: max(FACTORS, key=lambda factor: estimates[method][factor]) for method in estimates}
        rho = float(spearmanr([estimates['fanova'][f] for f in FACTORS], [estimates['ped_anova'][f] for f in FACTORS]).statistic)
        consistency.append({'metric': metric['metric'], 'top': top, 'top1_agreement': len(set(top.values())) == 1,
                            'spearman': rho, 'range_to_practical_threshold': metric['range'] / metric['practical_threshold'],
                            'interpretation': 'không có ý nghĩa' if metric['range'] < metric['practical_threshold'] else 'biên độ vượt ngưỡng; không suy ra có cải thiện'})
    write_json(out / 'importance-consistency.json', {'utc': now(), 'metrics': consistency,
               'top1_agreement_count': sum(r['top1_agreement'] for r in consistency),
               'n_metrics': 6, 'segment_warning': 'segment duration confounded with zero-padding to 30 seconds and hard concatenation'})
    figures(out, importance, blends, correlations)
    lines = ['# SC203 v7b — gói F1 / CP3', '',
             '**F1 hoàn tất, chờ “F1: OK”. Không có cấu hình đủ điều kiện. Held-out chưa chấm.**', '',
             'B2 đã thu hồi và kiểm đủ 3264/3264 clip: 48 cấu hình duy nhất và ba baseline repeat trên 64 nguồn validation. '
             'Cả 48 cấu hình không cải thiện metric nào vượt ngưỡng thực tiễn so với baseline; 0/48 thắng copy-input trên ít nhất hai metric tham chiếu. '
             'Không nới ngưỡng, không tự chọn nhánh hoặc chạy B3.', '',
             '## 1. Bằng chứng và ngân sách', '',
             f"A6: 414 clip mới, 1656 giá trị paired tính lại; sai số tuyệt đối mel-SSIM lớn nhất 3.131421810742552e-8, dưới dung sai 1e-7. "
             f"Chi phí a6 {ledger['attempts']['sweep-a6']['charged_t4_hours']:.6f} T4-giờ. "
             f"Phiên blend {ledger['attempts']['v7b-blend-a1']['charged_t4_hours']:.6f} T4-giờ. "
             f"Tổng toàn phase **{ledger['charged_t4_hours']:.6f}/36 T4-giờ**, còn **{ledger['remaining_phase_t4_hours']:.6f}**.", '',
             'Người phê duyệt trần là người dùng trong chat SC203, nguyên văn: “Nâng trần lên 36 T4-giờ, dự toán lại B3 sau khi chọn cấu hình”. '
             'Định danh mục hỏi `["request_user_input_async","call_a2888298e57f458fbff186db49a5cbdd",0]`; không có message ID riêng/tên cá nhân trong context. '
             'A3 ghi lần nâng 12→30, A5 và A11 ghi 30→36. Dự toán B3 sẽ làm ở F2.', '',
             'B0 có 32/32 nguồn trùng hash qua sáu lượt, đổi seed không đổi output. B2 có 256/256 waveform baseline '
             '(điểm baseline và ba repeat × 64 nguồn) trùng B1; SD mean của sáu metric qua ba repeat bằng 0. '
             'Đây là bằng chứng cho cấu hình đã lặp, không phải kiểm tất định mọi cấu hình với nhiều seed.', '',
             '## 2. Sai khác số học a5', '',
             '`config_39/1222343_deg1`, cùng hash audio/target và source metric. Giá trị gốc mel-SSIM 0.1787926380553737.']
    lines += table(['Môi trường', 'mel-SSIM tính lại', 'Sai số tuyệt đối'],
                   [[r['name'], f"{r['mel_ssim']:.17g}", f"{r['absolute_error']:.17g}"] for r in numerical['environments']])
    lines += ['macOS 27.2 ARM; Linux x86_64 kernel 6.18.55+, glibc 2.39; NumPy 1.26.4, SciPy 1.14.1, '
              'librosa 0.11.0, scikit-image 0.25.2. SoundFile local 0.14.0, Linux 0.13.1. '
              'CPU host T4 là Intel Xeon 2 GHz, dùng toàn bộ môi trường pinned của sweep. '
              'Paired metrics chạy trên CPU của host T4. Bốn metric khớp chính xác khi replay trong môi trường đầy đủ này.', '',
              'Thử CPU default 1/2 thread, Prescott, Sandybridge, Haswell vẫn lệch mel-SSIM 1.96948e-7–1.97109e-7. '
              'Intermediate mel lệch tối đa 3.5527e-15 ở output và 2.9802e-8 ở target; dB lệch 1.5259e-5 và 7.6294e-6. '
              'Bằng chứng xác nhận nhạy với môi trường số học; chưa phân lập được thư viện/lệnh CPU gây ra. '
              'Receipt CPU mismatch được giữ nguyên. Kết quả khớp do replay cùng môi trường host, không phải sửa số cũ hoặc nới dung sai. '
              'Chi tiết và hash: `numerical-a5.json`.', '',
              '## 3. So sánh với baseline và copy-input', '',
              'Delta có hướng: dương = tốt hơn. CI percentile 95%, 10.000 bootstrap paired theo nguồn, seed 9203, '
              'cùng vector lấy mẫu cho mọi cấu hình/metric. FAD được tính lại trên tập nguồn ở từng bootstrap. '
              'CI là pointwise trên validation dùng để khảo sát, chưa phải kiểm chứng độc lập/đã điều chỉnh 48 điểm.', '',
              'Một metric thắng khi delta > ngưỡng thực tiễn và cận dưới CI > 0. FAD dùng max(0.01, 10% metric tham chiếu), '
              'đồng thời báo sensitivity với ngưỡng FAD baseline 0.0362258566; kết luận số cấu hình thắng không đổi.', '',
              'Baseline so với copy-input:']
    lines += table(['Metric', 'Delta', 'CI 95%', 'Ngưỡng', 'Thắng'],
                   [[LABELS[m], fmt(r['directed_delta']), interval(r['ci95']), fmt(r['practical_threshold']), 'Có' if r['practical_win'] else 'Không']
                    for m, r in comparisons['baseline_vs_copy_input'].items()])
    lines += ['PQ tăng 0.092296, CI [0.011059, 0.181613], nhưng dưới ngưỡng 0.10. '
              'PQ(target) − PQ(baseline) chỉ 0.102353 điểm; target là tham chiếu nội bộ, không phải trần chất lượng đã xác lập.', '',
              'Tập metric tham chiếu theo yêu cầu: mel-SSIM, MR-STFT, LSD, FAD-CLAP. Chúng không được giả định độc lập thống kê; '
              'mel/STFT/LSD có chung tín hiệu phổ và tương quan theo nguồn. Đếm dưới đây dùng bốn metric đã định, kèm giới hạn phụ thuộc này.', '']
    lines += table(['Số metric tham chiếu thắng copy-input', 'Số cấu hình'],
                   [[str(n), str(sum(r['n_reference_wins_copy_input'] == n for r in comparisons['comparisons']))] for n in range(5)])
    lines += ['Bảng đủ **48 × 2 tham chiếu × 6 metric = 576 dòng** delta/CI/ngưỡng nằm trong `comparisons.csv`; '
              'cấu hình và các cờ quyết định nằm trong `comparisons.json`.', '',
              '## 4. Importance và biên độ', '',
              'fANOVA: Optuna 4.2.1, 128 cây, max_depth 16, seed 8203. PED-ANOVA: quantile 0.25. '
              '48 điểm duy nhất, thay điểm baseline bằng mean ba repeat; sensitivity chỉ dùng baseline đầu. '
              'Mỗi metric 1000 bootstrap trial, thứ hạng/importance có CI; surrogate CV 5 fold. '
              'Đánh giá ý nghĩa biên độ bằng ngưỡng thực tiễn theo v7b, không dùng tỷ số với noise bằng 0.', '']
    lines += table(['Metric', 'Min', 'Max', 'Biên độ', 'Ngưỡng', 'Biên độ/ngưỡng', 'CV R² mean'],
                   [[LABELS[r['metric']], fmt(r['min']), fmt(r['max']), fmt(r['range']), fmt(r['practical_threshold']),
                     fmt(r['range'] / r['practical_threshold']), fmt(r['surrogate_cv_r2_mean'])] for r in importance['metrics']])
    lines += table(['Metric', 'Top fANOVA', 'Top PED', 'Spearman importance', 'Top-1 trùng'],
                   [[LABELS[r['metric']], r['top']['fanova'], r['top']['ped_anova'], fmt(r['spearman']), 'Có' if r['top1_agreement'] else 'Không'] for r in consistency])
    lines += [f"Top-1 nhất quán {sum(r['top1_agreement'] for r in consistency)}/6 metric. "
              'Biên độ lớn đo độ nhạy trong sweep, không tự chứng minh còn dư địa cải thiện: các điểm xấu hơn baseline làm biên độ tăng. '
              'CV kém/CI thứ hạng rộng phải được xem là giới hạn của importance. '
              'Sensitivity baseline trùng kết quả vì các repeat có metric trùng.', '',
              '**Segment 10/20 s zero-pad lên 30 s rồi hard-concat. Factor `segment_seconds` lẫn độ dài với padding/ghép đoạn; '
              'không diễn giải như hiệu ứng độ dài thuần.**', '',
              '![Importance với CI và ngưỡng thực tiễn](importance-practical.png)', '',
              '## 5. Blend và oracle validation', '',
              'Grid alpha 0, 0.25, 0.5, 0.75, 1, 1.25, công thức float32 input + alpha × (baseline − input). '
              'Đủ sáu metric trên 64 validation; alpha 0 tái dùng copy-input khi waveform trùng, các alpha khác chấm offline với model/recipe pinned. '
              '384 waveform được tái dựng và 1536 giá trị paired tính lại local. CLAP/PQ được kiểm source/model/receipt/embedding và aggregate, '
              'chưa tính lại model learned độc lập trên thiết bị khác.', '']
    lines += table(['Alpha', *[LABELS[m] for m in METRICS]],
                   [[str(r['alpha']), *[fmt(r['metrics'][m]) for m in METRICS]] for r in blends['curves']])
    lines += ['Alpha 0 trùng hash waveform input ở 64/64 nguồn. Alpha 1 không trùng hash baseline ở 64/64 nguồn '
              'do thứ tự phép toán float32, nên được chấm riêng thay vì chép metric baseline. Bằng chứng `blend-endpoint-hashes.json`. '
              'Con số mel-SSIM alpha 0 ≈ 0.910 ở báo cáo ban đầu thuộc 32 nguồn B0; '
              'không dùng lẫn hai cohort.', '', '![Đường cong blend](blend-curves.png)', '',
              'Oracle chọn alpha tốt nhất theo từng nguồn, hòa chọn alpha nhỏ hơn. Mỗi metric theo nguồn có oracle riêng; '
              'oracle chính chọn bằng mel-SSIM và báo cả sáu metric. Đây là cận trên có dùng target của grid validation, '
              'không phải phương pháp triển khai trên held-out.', '']
    lines += table(['Metric tối ưu oracle riêng', 'Mean metric tốt nhất', 'Số nguồn theo alpha'],
                   [[LABELS[m], fmt(r['own_metric_mean']), ', '.join(f'{a}: {n}' for a, n in r['alpha_counts'].items())] for m, r in blends['oracle_by_metric'].items()])
    lines += table(['Oracle theo mel-SSIM', *[LABELS[m] for m in METRICS]],
                   [['64 validation', *[fmt(blends['oracle_by_metric']['mel_ssim']['all_metrics'][m]) for m in METRICS]]])
    lines += [f"Alpha chung tốt nhất theo FAD: {blends['fad_best_global_alpha']['alpha']}; "
              f"alpha chung tốt nhất theo mean mel-SSIM: {blends['validation_best_global_alpha_by_mel_ssim']['alpha']}. "
              'Đây là kết quả validation. Quy tắc áp dụng cho held-out sẽ trình và khóa tại F2. '
              'Chưa tối ưu FAD trên toàn bộ tổ hợp alpha theo nguồn.', '',
              '## 6. Nhóm dữ liệu và tính hợp lệ metric', '',
              'Mức suy giảm dựa LSD(input,target), xếp tăng dần và chia 22/21/21 nguồn, hòa theo source_id. '
              'Bootstrap trong từng nhóm; các khoảng là thăm dò, chưa điều chỉnh đa nhóm. '
              'FAD của nhóm ít nguồn có bất định lớn; airy và clarity chỉ một nguồn nên không suy luận/FAD.', '']
    lines += table(['Nhóm', 'N', 'LSD input-target min–max', 'Metric baseline thắng copy-input', 'Metric tham chiếu thắng'],
                   [[r['group'], r['n_sources'], f"{r.get('input_target_lsd_min', float('nan')):.3f}–{r.get('input_target_lsd_max', float('nan')):.3f}" if r['n_sources'] > 1 else 'N/A',
                     ', '.join(r.get('wins', [])) or ('Chưa suy luận' if r['n_sources'] < 2 else 'Không'),
                     ', '.join(r.get('reference_wins', [])) or 'Không'] for r in subgroups['groups']])
    lines += ['Không có thắng thực tiễn có CI dương trên bốn metric tham chiếu trong EQ, Dynamics hoặc ba mức suy giảm. '
              'Có thắng ở nhóm hẹp: PQ trong punch (n=8), SI-SDR trong mud (n=4); chỉ là kết quả thăm dò, '
              'không đủ để khẳng định model hữu ích chung. Bảng đầy đủ delta/CI và ID ở `subgroups.json`.', '',
              'Ma trận Spearman tính theo nguồn sau đổi hướng tất cả metric thành “cao hơn tốt hơn”. '
              'Báo riêng mức baseline, mức copy-input và delta baseline−copy-input. FAD là thống kê tập, '
              'hàng/cột thứ sáu N/A; không thay bằng khoảng cách embedding rồi gọi là FAD.', '',
              '![Spearman của năm metric theo nguồn; FAD N/A](metric-correlations.png)', '',
              'Các cặp Spearman âm:']
    negatives = [[key, '/'.join(r['metrics']), fmt(r['spearman'])] for key in ['baseline', 'copy_input', 'directed_delta'] for r in correlations[key]['negative_pairs']]
    lines += table(['Dữ liệu', 'Cặp metric', 'Spearman'], negatives or [['Không', '—', '—']])
    lines += ['Spearman gần 0 không phải bằng chứng mâu thuẫn mạnh. Báo thêm số nguồn có delta trái dấu:', '']
    lines += table(['Cặp metric', 'Số nguồn delta trái dấu /64'],
                   [[' / '.join(r['metrics']), str(r['n_sources'])] for r in correlations['opposite_delta_signs']])
    lines += ['## 7. Lựa chọn và điểm dừng', '',
              '**Không có cấu hình đủ điều kiện.** Cả 48 điểm không có metric nào cải thiện quá ngưỡng thực tiễn so với baseline. '
              'Ngưỡng giữ nguyên: mel 0.02; MR-STFT 0.05; LSD 0.5; SI-SDR 1.0; FAD max(0.01, 10% baseline); PQ 0.10. '
              'Không chọn winner vì biến động nhỏ hoặc thay tiêu chí sau khi xem số.', '',
              'F1 dừng chờ **“F1: OK”** theo yêu cầu v7b mục 2.7 và A11. Chưa lập quyết định chọn nhánh, '
              'chưa chấm held-out, chưa tạo gói nghe thử, chưa sửa báo cáo cuối F3. Sau F1 được duyệt mới lập GATE.md '
              'và dự toán F2; B3 cần câu “F2: OK — chạy B3”.', '',
              '## 8. Importance chi tiết và giới hạn', '',
              'Mỗi ô: importance; CI 95% importance; CI 95% thứ hạng. Toàn bộ bootstrap trial, CV từng fold '
              'và sensitivity giữ ở output B2/analysis, hash trong khóa F1.', '']
    detail = []
    for metric in importance['metrics']:
        for factor in FACTORS:
            cells = []
            for method in ['fanova', 'ped_anova']:
                boot = metric['bootstrap_intervals'][method][factor]
                cells.append(fmt(metric['importance'][method][factor]) + '; ' + interval(boot['importance_ci95']) + '; rank ' + interval(boot['rank_ci95']))
            detail.append([LABELS[metric['metric']], factor, *cells])
    lines += table(['Metric', 'Factor', 'fANOVA', 'PED-ANOVA'], detail)
    lines += ['Giới hạn: validation 64 nguồn; bootstrap pointwise và nhiều so sánh thăm dò; 48 điểm thưa trên không gian categorical; '
              'nhiều metric tham chiếu phụ thuộc nhau và ưu tiên gần target/giữ input; PQ không có trần “hoàn hảo”; '
              'oracle dùng target; chưa có đánh giá người nghe hoặc kiểm held-out. Root cause số học a5 chưa phân lập. '
              'Không suy từ biên độ importance lớn sang kết luận có cấu hình tốt hơn baseline.', '']
    (out / 'F1_PACKAGE.md').write_text('\n'.join(lines))
    print({'report': str(out / 'F1_PACKAGE.md'), 'selected': [], 'status': 'awaiting_F1_OK'})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    main(parser.parse_args().out)
