"""Expose all paper comparisons and distinguish documented deviations from causes."""
import common as c


def main():
    ctx = c.launch('report-r2-comparison-details', 'scripts/v15/report_r2_comparison_details.py',
                   device='local-report')
    c.stop()
    root = c.OUT / 'r2-alt-analysis-adapter/r2-analysis'
    summary_path = root / 'summary.json'
    summary = c.read(summary_path)
    audit_path = c.OUT / 'verify-baseline-deltas.json'
    audit = c.read(audit_path)
    assert audit['status'] == 'PASS'
    for pin in audit['evidence']:
        assert c.sha(pin['path']) == pin['sha256']
    assert audit['verdicts'] == summary['decisions']
    paper_path = c.V8 / 'paper-numbers.json'
    paper = c.read(paper_path)
    bindings = []

    def number(value):
        return 'không xác định' if value is None else format(float(value), '.6f')

    def cell(row, field):
        value = row[field]
        display = number(value)
        bindings.append({'source': str(summary_path), 'cell': row['name'], 'field': field,
                         'raw': value, 'display': display})
        return display

    lines = ['# R2-alt — đối chiếu đầy đủ và giới hạn giải thích', '', '## Verified', '',
             'Phạm vi: **partial reproduction on the locked 474-source cohort**. '
             '**DEVICE DEVIATION**: suy luận MPS, metric CPU. Bảng dưới chỉ dùng baseline cố định; '
             'không fit, chọn hoặc tune trên test. Giữ nguyên số và quy tắc dung sai đã khóa.', '',
             'Bài gốc đã báo mel-SSIM đầu vào ' + number(paper['table3']['all']['mel_ssim']['input']) +
             ' cao hơn SonicMaster ' + number(paper['table3']['all']['mel_ssim']['baseline']) +
             ' tại Bảng 3, snippet All. Quan sát cùng chiều này không phải phát hiện mới của dự án.', '']
    for table in ('table1', 'table2', 'table3'):
        decision = summary['decisions'][table]
        lines += ['### ' + table + ': ' + decision['level'], '',
                  '| Ô / nhóm | Input bài gốc | Copy R2-alt | Model bài gốc | SonicMaster R2-alt | Chiều khớp |',
                  '|---|---:|---:|---:|---:|---|']
        for row in summary['cells'][table]:
            direction = ('không xác định' if row['missing'] else
                         'có' if row['direction_matches'] else 'không')
            lines.append('| ' + ' | '.join([row['name'], cell(row, 'paper_input'), cell(row, 'input'),
                                            cell(row, 'paper_baseline'), cell(row, 'baseline'), direction]) + ' |')
        lines.append('')
    missing = [row['name'] for rows in summary['cells'].values() for row in rows if row['missing']]
    lines += ['Các ô không xác định: ' + (', '.join(missing) or 'không có') + '.', '',
              'KL và clip ở đúng đơn vị đã công bố (×1000); các scale còn lại theo manifest bảng. '
              '“Chiều khớp” chỉ so dấu model − input, không phải kiểm định hiệu quả hoặc ý nghĩa thực tiễn.', '',
              '## Verified — những khác biệt thiết kế có bằng chứng', '',
              '- Dự án dùng một biến thể mỗi nguồn trong cohort khóa; bài gốc báo toàn bộ các biến thể snippet. '
              'Chọn mẫu theo metadata trước số liệu được ghi ở PREREG_v8 và COHORT_DIAGNOSTIC. '
              'Không đổi trọng số hoặc lấy thêm mẫu để làm số khớp.',
              '- Native mono được lặp kênh trong bộ nhớ theo adapter đã khóa. Common support và '
              'cấu hình suy luận giữ nguyên. Kiểm tương đương MPS chỉ bao phủ mẫu đã tiền đăng ký; '
              'không chứng minh mọi waveform đồng nhất với T4.',
              '- FAD gốc và FAD-CLAP v2 dùng encoder/recipe khác nhau, được báo riêng. '
              'Cỡ mẫu và seed crop đã khóa cho dự án; code tác giả không pin đầy đủ môi trường/crop seed. '
              'P13v2 kiểm độ nhất quán implementation, không loại sai lệch do cỡ mẫu hoặc encoder.',
              '- Copy không đi qua mạng suy luận MPS. Vì vậy chênh lệch ở các ô Copy không thể được '
              'quy trực tiếp cho sửa positional embedding trong mạng; dữ liệu, mẫu, tiền xử lý và phép đo '
              'vẫn là những yếu tố cần phân biệt.', '',
              '## Assumed — chưa xác minh nguyên nhân', '',
              'Các khác biệt nêu trên là giới hạn đã biết, chưa phải bằng chứng nhân quả giải thích '
              'một ô cụ thể. Không phân rã được ảnh hưởng của cohort, RNG, phiên bản checkpoint/môi trường '
              'và thiết bị chỉ từ bảng trung bình hiện tại. Không sửa metric hoặc chạy lại inference '
              'để khớp bài.', '',
              'Cờ yêu cầu rà nguyên nhân theo quy tắc bảng đã khóa: **' +
              ('có' if summary['gate_F_requires_cause_review'] else 'không') + '**. '
              'Các bảng không khớp: ' + (', '.join(summary['unmatched_tables']) or 'không có') + '. '
              'Báo cáo này không tự tuyên bố đã giải thích nguyên nhân, không mở test hoặc xác nhận M3.', '',
              'P1-full theo prompt v15 là phân tích headroom riêng trên train + validation; '
              'mỗi gate và mọi quyết định tiếp theo phải được báo bằng bằng chứng riêng. '
              'Không suy từ việc hoàn tất một phép tính rằng tái lập đúng bài hoặc phương pháp mới tốt hơn.', '',
              'Nguồn gốc: [SonicMaster, bản đã xuất bản](https://raw.githubusercontent.com/mlresearch/v306/main/assets/melechovsky26a/melechovsky26a.pdf), '
              'Bảng 1–3 snippet; [ma trận phạm vi](../v8/REPRO_MATRIX.md); '
              '[cohort diagnostic](../v8/COHORT_DIAGNOSTIC.md); '
              '[quyết định adapter và protocol](../v8/DECISIONS.md).', '']
    path = c.DOCS / 'R2_COMPARISON_DETAILS.md'
    with path.open('x') as stream:
        stream.write('\n'.join(lines))
    receipt = c.OUT / 'report-r2-comparison-details.json'
    evidence = [summary_path, audit_path, paper_path, c.Path('docs/v8/REPRO_MATRIX.md'),
                c.Path('docs/v8/COHORT_DIAGNOSTIC.md'), c.Path('docs/v8/DECISIONS.md')]
    c.put(receipt, {'utc': c.now(), 'status': 'complete', 'report': c.artifact(path),
                    'evidence': [c.artifact(p) for p in evidence], 'bindings': bindings,
                    'cause_explained': False, 'new_metrics_or_inference': False,
                    'selection_on_test': False, 'new_method_test_scored': False})
    c.record(ctx, 'v15_report_r2_comparison_details', [path, receipt])
    print(path)


if __name__ == '__main__':
    main()
