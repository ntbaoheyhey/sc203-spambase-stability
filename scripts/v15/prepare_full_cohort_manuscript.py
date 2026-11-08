"""Build a new manuscript from audited fixed-baseline results, preserving v2.

No inference, metric computation, fitting, or source selection occurs here.
Every new displayed value is bound to an immutable source in evidence.json.
"""
import argparse
from pathlib import Path

import common as c


def table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(headers) + ' |',
                      '| ' + ' | '.join(['---'] * len(headers)) + ' |',
                      *['| ' + ' | '.join(row) + ' |' for row in rows]])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--version', required=True, type=int)
    args = parser.parse_args()
    assert args.version >= 3
    ctx = c.launch(f'paper-draft-v{args.version}-full-cohort',
                   'scripts/v15/prepare_full_cohort_manuscript.py', device='local-report')
    guard = c.mutex('paper-draft')
    audit_path = c.OUT / 'verify-full-aggregates-baseline.json'
    audit = c.read(audit_path)
    assert audit['status'] == 'PASS' and audit['stage'] == 'baseline'
    for pin in audit['evidence']:
        assert c.sha(pin['path']) == pin['sha256']
    report_path = c.OUT / 'report-full-baseline.json'
    report = c.read(report_path)
    assert report['status'] == 'complete' and report['stage'] == 'baseline'
    assert c.sha(report['report']['path']) == report['report']['sha256']
    prior_path = Path('paper/v15/draft-v2/evidence.json')
    prior = c.read(prior_path)
    for pin in [prior['manuscript'], *prior['inputs']]:
        assert c.sha(pin['path']) == pin['sha256'], pin['path']
    dest = Path(f'paper/v15/draft-v{args.version}')
    assert not dest.exists()
    inputs = {p['path']: p for p in prior['inputs']}
    bindings = []

    def document(path):
        path = Path(path)
        inputs[str(path)] = c.artifact(path)
        return c.read(path)

    def value(path, pointer, fmt=None):
        raw = document(path)
        for key in pointer:
            raw = raw[key]
        if raw is None:
            display = 'không xác định'
        else:
            display = str(raw) if fmt is None else format(float(raw), fmt)
        bindings.append({'kind': 'json', 'source': str(path), 'pointer': pointer,
                         'raw': raw, 'format': fmt, 'display': display,
                         'none_display': 'không xác định'})
        return display

    def interval(path, pointer):
        obj = document(path)
        for key in pointer:
            obj = obj[key]
        if obj is None:
            return value(path, pointer)
        assert len(obj) == 2
        return '[' + '; '.join(value(path, [*pointer, j], '.4f') for j in [0, 1]) + ']'

    for path in [audit_path, report_path, prior_path]:
        document(path)
    paper_receipt = document(c.V8 / 'sources/sonicmaster-published.pdf.receipt.json')
    assert paper_receipt['http_status'] == 200
    assert c.sha(paper_receipt['path']) == paper_receipt['sha256']
    inputs[paper_receipt['path']] = c.artifact(paper_receipt['path'])
    paper_input_ssim = value(c.V8 / 'paper-numbers.json', ['table3', 'all', 'mel_ssim', 'input'], '.3f')
    paper_model_ssim = value(c.V8 / 'paper-numbers.json', ['table3', 'all', 'mel_ssim', 'baseline'], '.3f')
    root = c.OUT / 'r2-alt-analysis-adapter/r2-analysis'
    summary_path = root / 'summary.json'
    summary = document(summary_path)
    assert summary['n_sources'] == 474
    adapter = document(root.parent / 'adapter.json')
    assert adapter['inference_device'] == 'mps' and adapter['metric_device'] == 'cpu'
    for shard in [1, 2]:
        result = document(c.OUT / f'mps-shard-s{shard}/completion.json')
        assert result['completed'] == result['expected'] == 237
        assert result['gpu_t4_hours'] == 0
    rows = []
    for metric, label in [('mel_ssim', 'mel-SSIM ↑'), ('mr_stft', 'MR-STFT ↓'),
                          ('lsd', 'LSD ↓'), ('si_sdr', 'SI-SDR ↑'), ('pq', 'PQ ↑'),
                          ('kl', 'KL × 1000 ↓'), ('fad_original', 'FAD gốc ↓'),
                          ('fad_v5', 'FAD-CLAP v2 ↓')]:
        pin = summary['summaries']['all-' + metric]
        assert c.sha(pin['path']) == pin['sha256']
        cell = document(pin['path'])
        assert cell['n_sources'] == 474
        path = Path(pin['path'])
        rows.append([label,
                     value(path, ['input', 'mean'], '.4f') + ' ' + interval(path, ['input', 'ci95']),
                     value(path, ['baseline', 'mean'], '.4f') + ' ' + interval(path, ['baseline', 'ci95'])])
    scores = table(['Metric', 'Copy: trung bình [CI 95%]', 'SonicMaster: trung bình [CI 95%]'], rows)
    rows = []
    for name in ['table1', 'table2', 'table3']:
        cells = summary['decisions'][name]
        rows.append([name, value(summary_path, ['decisions', name, 'level']),
                     (value(summary_path, ['decisions', name, 'cells_within_tolerance']) + '/' +
                      value(summary_path, ['decisions', name, 'cells_total'])) if 'cells_total' in cells else 'NA',
                     (value(summary_path, ['decisions', name, 'directions_match']) + '/' +
                      value(summary_path, ['decisions', name, 'directions_total'])) if 'directions_total' in cells else 'NA'])
    verdicts = table(['Bảng bài gốc', 'Verdict đã khóa', 'Ô khớp dung sai', 'Chiều khớp'], rows)
    n = value(summary_path, ['n_sources'])
    new_section = f'''## Kết quả baseline cố định trên cohort khóa

Phạm vi: **partial reproduction on the locked {n}-source cohort**. Hai shard đã hoàn tất suy luận trên Mac MPS; metric được tính trên CPU. Nhãn **DEVICE DEVIATION** áp dụng cho mọi số ở phần này. Kaggle R2 vẫn unavailable vì chưa xác minh được hash archive từ xa. Kết quả local không thay thế thực thi Kaggle.

{scores}

**Bảng R2-A.** Trung bình và CI bootstrap theo nguồn trên toàn cohort cố định. FAD gốc dùng HTSAT-tiny và tiền xử lý worker gốc; FAD-CLAP v2 dùng HTSAT-base theo protocol CPU riêng. Không gộp hai phiên bản. CI của chênh lệch hai baseline và bảng single/multi được giữ trong REPRODUCTION_REPORT_v3 và output phân tích.

{verdicts}

**Bảng R2-B.** Verdict theo từng bảng của bài gốc; giữ nguyên quy tắc dung sai và hạ mức khi có sai lệch thiết bị. Hoàn tất phép tính không đồng nghĩa khớp bài gốc. Các bảng thiếu metric bắt buộc không được tự gán verdict đạt.

Chỉ baseline Copy/SonicMaster cố định cùng target tham chiếu được phép đo trên toàn cohort trước freeze. Các nguồn test và consumed không được dùng để chọn mô hình, alpha, K hoặc threshold. Kết quả mô tả này chưa phải kiểm định phương pháp mới ngoài mẫu; không suy thứ tự metric thành sở thích người nghe.

<!-- PAGEBREAK -->
'''
    manuscript = Path(prior['manuscript']['path']).read_text()

    def replace(old, new):
        nonlocal manuscript
        assert manuscript.count(old) == 1, old
        manuscript = manuscript.replace(old, new)

    replace('## Kiểm toán đánh giá phục hồi nhạc trên validation tái sử dụng',
            '## Kiểm toán đánh giá phục hồi nhạc trên cohort khóa và validation tái sử dụng')
    replace('**BẢN THẢO NỘI BỘ V2 - CHƯA CÓ KIỂM ĐỊNH ĐỘC LẬP HOẶC KẾT QUẢ NGHE**',
            f'**BẢN THẢO NỘI BỘ V{args.version} - CHƯA KIỂM ĐỊNH PHƯƠNG PHÁP MỚI TRÊN TEST HOẶC CÓ KẾT QUẢ NGHE**')
    replace('Bản thảo chưa có dữ liệu người nghe và chưa hoàn tất tái lập trên cohort khóa.',
            'Baseline cố định trên cohort khóa đã có phân tích R2-alt, với suy luận MPS và metric CPU; '
            'verdict từng bảng được báo riêng. Đây là khác biệt thiết bị, chưa thay Kaggle R2. '
            'Bản thảo chưa có dữ liệu người nghe hoặc kiểm định phương pháp mới trên test.')
    replace('Giá trị dự kiến ở đây là bằng chứng có truy vết, công bố cả kết quả âm và ranh giới giữa các loại kết luận.',
            f'Bài SonicMaster gốc cũng đã báo mel-SSIM đầu vào {paper_input_ssim} cao hơn đầu ra mô hình '
            f'{paper_model_ssim} trong Bảng 3, cột All của snippet evaluation [R8]. '
            'Vì vậy, riêng quan sát identity đạt điểm mel-SSIM cao hơn không phải phát hiện mới. '
            'Giá trị cần chứng minh nằm ở kiểm toán độ vững của phép đo, đối chiếu nhiều mô hình, '
            'phạm vi tái lập có truy vết và liên hệ với người nghe khi có dữ liệu thực.')
    replace('Tập phân tích hiện tại là cùng 64 nguồn validation tái sử dụng, không phải một tập test mới.',
            'Các bảng validation và mô hình bổ sung dùng cùng 64 nguồn đã tái sử dụng, không phải một tập test mới. '
            'Phần R2-alt riêng dùng baseline cố định trên đủ 474 nguồn của cohort khóa; hai phạm vi không được gộp thành các mẫu độc lập.')
    before = ('R2-alt trên Mac đã được phép, đạt kiểm tương đương 8/8 và đang suy luận tuần tự hai shard, '
              'với nhãn DEVICE DEVIATION. Snapshot này chưa có metric toàn cohort hoặc P1-full hoàn tất.')
    replace(before, 'R2-alt trên Mac đạt kiểm tương đương 8/8 theo protocol, hoàn tất suy luận hai shard và chấm baseline toàn cohort, '
            'với nhãn DEVICE DEVIATION. Kiểm tương đương trên mẫu không chứng minh toàn cohort bitwise-equivalent. '
            'P1-full dùng riêng train và validation; bản thảo này không nhận oracle là phương pháp triển khai.')
    replace('## Kết quả mô tả: baseline và chuyển miền', new_section + '## Kết quả mô tả: baseline và chuyển miền')
    replace('| Tái lập bài gốc trên cohort khóa đã hoàn tất | Chưa hoàn tất; thiếu output cả cohort |',
            '| Baseline cố định trên cohort khóa đã được phân tích | Verified cho R2-alt; verdict từng bảng riêng, DEVICE DEVIATION; Kaggle R2 unavailable |')
    replace('| M3 là phương pháp cải thiện Pareto đã xác nhận | Chưa được hỗ trợ; chờ R2, P1-full và test sau freeze |',
            '| M3 là phương pháp cải thiện Pareto đã xác nhận | Chưa được hỗ trợ; phụ thuộc gate P1 và kiểm định sau freeze, không suy từ oracle |')
    replace('R2-alt cần đủ đầu ra và kiểm tra theo protocol; pilot cần người thật;',
            'Kết quả R2-alt cần được đọc cùng verdict và giới hạn thiết bị; pilot cần người thật;')
    replace('Danh mục toàn văn, hash và phần đã đọc được lưu trong literature/reviewed.json và các receipt fulltext.',
            '[R8] Melechovsky, Mehrish và Herremans. SonicMaster: Towards Controllable All-in-One Music '
            'Restoration and Mastering. ICML 2026, PMLR 306. ' + paper_receipt['url'] + '\n\n'
            'Danh mục toàn văn, hash và phần đã đọc được lưu trong literature/reviewed.json, '
            'các receipt fulltext và receipt bản SonicMaster đã xuất bản. Bảng 3 trang 8 được đối chiếu trực quan.')
    # Preserve the prior numeric tables verbatim; no historical metric replacement.
    old_tables = [s for s in Path(prior['manuscript']['path']).read_text().splitlines() if s.startswith('|')]
    unchanged = [s for s in old_tables if not s.startswith(('| Tái lập bài gốc', '| M3 là phương pháp'))]
    assert all(s in manuscript.splitlines() for s in unchanged)
    dest.mkdir()
    target = dest / 'manuscript_vi.md'
    with target.open('x') as stream:
        stream.write(manuscript)
    evidence = dest / 'evidence.json'
    c.put(evidence, {'utc': c.now(), 'status': 'draft_generated_pending_review',
                    'supersedes': c.artifact(prior_path), 'inputs': list(inputs.values()),
                    'numeric_bindings': [*prior['numeric_bindings'], *bindings],
                    'new_bindings_count': len(bindings), 'prior_bindings_count': len(prior['numeric_bindings']),
                    'references': [*prior['references'], {'id': 'sonicmaster-published',
                        'url': paper_receipt['url'], 'pdf_sha256': paper_receipt['sha256'],
                        'page_visually_reviewed': 8}], 'manuscript': c.artifact(target),
                    'new_inference': False, 'new_metric_computation': False,
                    'new_method_test_scored': False, 'selection_on_test': False, 'human_data': False,
                    'scope': 'fixed baseline474 R2-alt plus historical validation64; DEVICE DEVIATION'})
    c.record(ctx, f'v15_paper_draft_v{args.version}_full_cohort', [target, evidence])
    print(target)
    guard.close()


if __name__ == '__main__':
    main()
