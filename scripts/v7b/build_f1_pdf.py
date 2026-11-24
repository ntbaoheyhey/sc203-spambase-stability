"""Render a concise, fully Vietnamese F1 review package from verified receipts."""

import argparse
import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path('outputs/v5_panel_20261106T025157Z')
INK = colors.HexColor('#183044')
TEAL = colors.HexColor('#087e8b')
PALE = colors.HexColor('#edf4f6')
WIDTH = A4[0] - 80
METRICS = ['mel_ssim', 'mr_stft', 'lsd', 'si_sdr', 'fad_clap', 'pq']
LABELS = ['mel-SSIM', 'MR-STFT', 'LSD', 'SI-SDR', 'FAD-CLAP', 'PQ']


def read(path):
    return json.loads(path.read_text())


def main(out, font_dir):
    for suffix, name in [('Regular', 'Body'), ('Bold', 'Bold')]:
        pdfmetrics.registerFont(TTFont(name, str(font_dir / ('NotoSans-' + suffix + '.ttf'))))
    pdfmetrics.registerFontFamily('Body', normal='Body', bold='Bold')
    styles = {
        'title': ParagraphStyle('title', fontName='Bold', fontSize=24, leading=31, textColor=INK, spaceAfter=12),
        'h': ParagraphStyle('h', fontName='Bold', fontSize=17, leading=23, textColor=INK, spaceAfter=12),
        'body': ParagraphStyle('body', fontName='Body', fontSize=10, leading=15, textColor=INK, spaceAfter=9),
        'small': ParagraphStyle('small', fontName='Body', fontSize=8.5, leading=12, textColor=INK, spaceAfter=7),
        'cell': ParagraphStyle('cell', fontName='Body', fontSize=8.3, leading=11.5, textColor=INK),
        'head': ParagraphStyle('head', fontName='Bold', fontSize=8.3, leading=11.5, textColor=colors.white),
    }
    story = []
    def p(text, style='body'):
        story.append(Paragraph(text, styles[style]))
    def title(label, text):
        p(label.upper(), 'small')
        p(text, 'h')
    def table(headers, rows, widths):
        content = [[Paragraph(escape(str(x)), styles['head']) for x in headers]]
        content += [[Paragraph(escape(str(x)), styles['cell']) for x in row] for row in rows]
        tab = Table(content, colWidths=widths, repeatRows=1, hAlign='LEFT')
        tab.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), TEAL),
                                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]),
                                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                                ('TOPPADDING', (0, 0), (-1, -1), 6),
                                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                                ('LINEBELOW', (0, -1), (-1, -1), 0.4, TEAL)]))
        story.extend([tab, Spacer(1, 10)])
    comparisons = read(out / 'comparisons.json')
    importance = read(ROOT / 'b2/analysis/summary.json')
    consistency = read(out / 'importance-consistency.json')
    blends = read(out / 'blends.json')
    subgroups = read(out / 'subgroups.json')
    corr = read(out / 'correlations.json')
    ledger = read(ROOT / 'b2/budget-ledger.json')
    proof = read(out / 'blend-verification.json')
    assert proof['status'] == 'verified'
    p('SC203 / SONICMASTER FROZEN / 07.11.2026', 'small')
    p('F1: hoàn tất B2<br/>và gói CP3', 'title')
    p('<b>Không có cấu hình đủ điều kiện.</b> Đã kiểm đủ 3.264/3.264 clip. '
      'Cả 48 điểm sweep không cải thiện metric nào vượt ngưỡng thực tiễn so với baseline. '
      '0/48 điểm thắng copy-input trên ít nhất hai metric tham chiếu.')
    table(['Đã kiểm', 'Kết quả'], [
        ['B2', '48 cấu hình + 3 baseline repeat, mỗi lượt 64 validation'],
        ['A6', '414 clip cuối; 1.656 giá trị paired tính lại; mel sai số tối đa 3,1314e-8'],
        ['So sánh', '576 dòng delta + CI: 48 cấu hình × 2 tham chiếu × 6 metric'],
        ['Blend', '6 alpha × 64 nguồn, đủ 6 metric; oracle validation theo nguồn'],
        ['Ngân sách', f"{ledger['charged_t4_hours']:.4f}/36 T4-giờ; còn {ledger['remaining_phase_t4_hours']:.4f}"],
        ['Held-out', 'Chưa chấm; chưa chọn nhánh; chưa tạo gói nghe thử'],
    ], [110, WIDTH - 110])
    p('<b>Điểm dừng:</b> chờ nhóm trả lời “F1: OK”. Đây là checkpoint bắt buộc của yêu cầu v7b, mục 2.7. '
      'Sau đó mới lập cổng quyết định và dự toán F2; B3 cần “F2: OK - chạy B3”.')
    p('B0: 32/32 nguồn trùng SHA256 qua sáu lượt, đổi generation seed không đổi output. '
      'B2: 256/256 waveform baseline (một điểm + ba repeat × 64 nguồn) trùng B1; SD mean sáu metric bằng 0. '
      'Phạm vi tất định chỉ kết luận cho cấu hình đã lặp, không khái quát mọi cấu hình.', 'small')
    p('Gói này chỉ là F1 trên validation. Không thay báo cáo cuối F3 và không phải bằng chứng trên held-out.', 'small')
    story.append(PageBreak())
    title('01 / So sánh', 'Baseline, copy-input và 48 cấu hình')
    p('Delta có hướng: dương là tốt hơn. CI percentile 95% dùng 10.000 bootstrap paired theo nguồn, '
      'seed 9203; cùng chỉ số lấy mẫu cho mọi metric/cấu hình. FAD được tính lại trên tập ở từng bootstrap.')
    rows = []
    for metric, label in zip(METRICS, LABELS):
        r = comparisons['baseline_vs_copy_input'][metric]
        rows.append([label, f"{r['directed_delta']:.4f}", f"[{r['ci95'][0]:.4f}; {r['ci95'][1]:.4f}]", f"{r['practical_threshold']:.3f}"])
    table(['Baseline so với input', 'Delta', 'CI 95%', 'Ngưỡng'], rows, [126, 74, 220, WIDTH - 420])
    p('Baseline kém copy-input ở năm metric. PQ tăng <b>0,0923</b>, CI dương nhưng dưới ngưỡng <b>0,10</b>. '
      'Khoảng PQ(target) - PQ(baseline) chỉ <b>0,1024</b>; target là tham chiếu nội bộ, chưa phải trần “hoàn hảo”.')
    table(['Số metric tham chiếu thắng copy-input', 'Số cấu hình'],
          [[str(i), str(sum(r['n_reference_wins_copy_input'] == i for r in comparisons['comparisons']))] for i in range(5)],
          [WIDTH - 110, 110])
    p('Bốn metric tham chiếu: mel-SSIM, MR-STFT, LSD, FAD-CLAP. Thắng khi delta vượt ngưỡng và cận dưới CI > 0. '
      'FAD dùng max(0,01; 10% tham chiếu); kiểm thêm ngưỡng baseline 0,0362259 cho kết luận không đổi.')
    p('CI là pointwise, có nhiều so sánh trên validation dùng để khảo sát. Các metric tham chiếu có phụ thuộc thống kê, '
      'nhất là nhóm đo phổ. Chưa có kiểm độc lập trên held-out. Bảng đầy đủ: comparisons.csv và comparisons.json.', 'small')
    story.append(PageBreak())
    title('02 / Độ nhạy', 'Importance lớn không đồng nghĩa cải thiện')
    rows = []
    for r in importance['metrics']:
        rows.append([LABELS[METRICS.index(r['metric'])], f"{r['min']:.3f} / {r['max']:.3f}",
                     f"{r['range']:.3f}", f"{r['practical_threshold']:.3f}", f"{r['surrogate_cv_r2_mean']:.3f}"])
    table(['Metric', 'Min / max', 'Biên độ', 'Ngưỡng', 'CV R²'], rows, [83, 154, 96, 91, WIDTH - 424])
    rows = [[LABELS[METRICS.index(r['metric'])], r['top']['fanova'], r['top']['ped_anova'], f"{r['spearman']:.2f}"] for r in consistency['metrics']]
    table(['Metric', 'Top fANOVA', 'Top PED-ANOVA', 'Spearman'], rows, [83, 163, 167, WIDTH - 413])
    p(f"Top-1 trùng {consistency['top1_agreement_count']}/6 metric. Mọi biên độ đều vượt ngưỡng thực tiễn, "
      'nhưng không có điểm nào cải thiện quá ngưỡng so với baseline. Phần lớn độ biến thiên đến từ các cấu hình làm xấu metric.')
    p('fANOVA: Optuna 4.2.1, random forest 128 cây, max_depth 16, seed 8203. PED: quantile 0,25. '
      'Mỗi metric có 1.000 bootstrap trial; CV 5 fold và sensitivity baseline đầu. CI importance/thứ hạng đầy đủ trong F1_PACKAGE.md.', 'small')
    p('<b>Giới hạn segment:</b> 10/20 giây được zero-pad lên 30 giây rồi hard-concat. '
      'Factor segment_seconds lẫn độ dài với padding/ghép đoạn; không được diễn giải như hiệu ứng độ dài thuần.')
    story.append(PageBreak())
    title('03 / Blend', 'Cả sáu metric trên 64 validation')
    table(['Alpha', *LABELS], [[str(r['alpha']), *[f"{r['metrics'][m]:.3f}" for m in METRICS]] for r in blends['curves']],
          [45, 76, 76, 76, 76, 84, WIDTH - 433])
    story.append(Image(str(out / 'blend-curves.png'), width=WIDTH, height=WIDTH * 0.9))
    p('Alpha 0 tái dùng copy-input khi waveform trùng; các alpha khác chấm offline với recipe/model pinned. '
      'Công thức float32 giữ giá trị vượt [-1,1]. Alpha 0 = 0,9242 mel-SSIM trên 64 nguồn; '
      '0,910 trong báo cáo trước thuộc cohort B0 32 nguồn.', 'small')
    p('Alpha 0 trùng hash input 64/64. Alpha 1 khác hash baseline 64/64 do phép toán float32, nên đã chấm riêng.', 'small')
    story.append(PageBreak())
    title('04 / Oracle và nhóm', 'Cận trên validation, chưa phải quy tắc triển khai')
    rows = [[LABELS[METRICS.index(m)], f"{r['own_metric_mean']:.4f}", ', '.join(f'{a}: {n}' for a, n in r['alpha_counts'].items())]
            for m, r in blends['oracle_by_metric'].items()]
    table(['Metric chọn alpha', 'Mean tốt nhất', 'Số nguồn theo alpha'], rows, [111, 96, WIDTH - 207])
    selected = blends['oracle_by_metric']['mel_ssim']['all_metrics']
    table(LABELS, [[f'{selected[m]:.4f}' for m in METRICS]], [WIDTH / 6] * 6)
    p('Bảng thứ hai là oracle chọn alpha riêng từng nguồn bằng mel-SSIM, rồi chấm cả sáu metric. '
      'Oracle dùng target validation và chỉ là cận trên của grid đã khảo sát. Không dùng oracle này để chọn bằng target held-out.')
    p(f"Alpha chung tốt nhất theo FAD: {blends['fad_best_global_alpha']['alpha']}; theo mean mel-SSIM: "
      f"{blends['validation_best_global_alpha_by_mel_ssim']['alpha']}. Quy tắc áp dụng cho dữ liệu mới sẽ trình ở F2. "
      'Chưa tối ưu FAD trên toàn bộ tổ hợp alpha theo nguồn.', 'small')
    rows = []
    for r in subgroups['groups']:
        if r['group'].startswith(('group_', 'severity_')) or r.get('wins'):
            rows.append([r['group'], r['n_sources'], ', '.join(r.get('wins', [])) or 'Không', ', '.join(r.get('reference_wins', [])) or 'Không'])
    table(['Nhóm', 'N', 'Metric thắng', 'Tham chiếu thắng'], rows, [175, 40, 145, WIDTH - 360])
    p('Mức suy giảm dựa LSD(input,target), chia 22/21/21 nguồn. Nhóm punch có PQ thắng (n=8), mud có SI-SDR thắng (n=4); '
      'đây là thăm dò với nhóm nhỏ, CI pointwise và chưa điều chỉnh đa nhóm. Airy/clarity mỗi nhóm chỉ một nguồn. '
      'Đầy đủ 12 thuộc tính, ID, ranh giới mức suy giảm và delta/CI: subgroups.json.', 'small')
    story.append(PageBreak())
    title('05 / Metric', 'Tương quan và các hướng đánh giá trái nhau')
    story.append(Image(str(out / 'metric-correlations.png'), width=WIDTH, height=WIDTH / 3))
    p('Năm metric theo nguồn đều đổi hướng thành cao hơn tốt hơn. FAD là metric của cả tập, nên hàng/cột thứ sáu N/A. '
      'Không thay FAD bằng một khoảng cách embedding theo nguồn.')
    negatives = [[key, ' / '.join(r['metrics']), f"{r['spearman']:.5f}"]
                 for key in ['baseline', 'copy_input', 'directed_delta'] for r in corr[key]['negative_pairs']]
    table(['Dữ liệu', 'Cặp Spearman âm', 'Rho'], negatives, [128, 270, WIDTH - 398])
    p('Giá trị âm rất gần 0 không cho thấy mâu thuẫn mạnh. Số nguồn có delta trái dấu giúp nhìn rõ xung đột ở mức quyết định:', 'small')
    table(['Cặp metric', 'Số nguồn trái dấu /64'],
          [[' / '.join(r['metrics']), r['n_sources']] for r in corr['opposite_delta_signs']], [WIDTH - 130, 130])
    p('PQ và mel-SSIM đánh giá chiều thay đổi trái nhau ở 36/64 nguồn. Không nên dùng chỉ một metric để kết luận chất lượng cảm nhận.', 'small')
    story.append(PageBreak())
    title('06 / Audit', 'Sai khác số học, ngân sách và điểm dừng')
    p('Clip config_39/1222343_deg1, cùng hash audio/target/source. Mel-SSIM gốc: 0,1787926380553737. '
      'Dung sai giữ nguyên 1e-7.')
    table(['Môi trường', 'Sai số tuyệt đối'], [
        ['macOS 27.2 ARM', '1,9691020003431703e-7'],
        ['Kaggle Linux x86_64 CPU', '1,969478035102057e-7'],
        ['CPU trên host T4, đầy đủ môi trường pinned', '0 (cả bốn metric khớp chính xác)'],
    ], [WIDTH - 190, 190])
    p('NumPy 1.26.4, SciPy 1.14.1, librosa 0.11.0, scikit-image 0.25.2; SoundFile local 0.14.0, Linux 0.13.1. '
      'Host T4 dùng Intel Xeon 2 GHz. Paired metric vẫn chạy CPU. Thử default 1/2 thread và ba kernel OpenBLAS '
      'vẫn lệch khoảng 1,97e-7; chỉ replay môi trường đầy đủ trên host T4 khớp số gốc.', 'small')
    p('Intermediate dB lệch tối đa 1,5259e-5 (output) và 7,6294e-6 (target). '
      '<b>Chưa phân lập được nguyên nhân cấp thư viện/lệnh CPU.</b> Giữ receipt mismatch; không sửa kết quả cũ hoặc nới dung sai.')
    table(['Hạch toán', 'T4-giờ'], [
        ['Trước a6', '21,646903'],
        ['A6 thực tế', f"{ledger['attempts']['sweep-a6']['charged_t4_hours']:.6f}"],
        ['Blend F1 thực tế', f"{ledger['attempts']['v7b-blend-a1']['charged_t4_hours']:.6f}"],
        ['Tổng / trần', f"{ledger['charged_t4_hours']:.6f} / 36"],
    ], [WIDTH - 150, 150])
    p('Trần 36 do người dùng phê duyệt trong chat: “Nâng trần lên 36 T4-giờ, dự toán lại B3 sau khi chọn cấu hình”. '
      'Bằng chứng và định danh mục hỏi ở AMENDMENTS A11. Dự toán B3 chờ F2.', 'small')
    p('<b>F1: chờ “F1: OK”.</b> Không có cấu hình đủ điều kiện; không tự nới quy tắc hoặc chọn nhánh. '
      'Held-out, đánh giá người nghe và báo cáo cuối F3 còn chưa thực hiện.')
    p('Bằng chứng: F1_PACKAGE.md; comparisons.csv/json; blends.json; subgroups.json; correlations.json; '
      'numerical-a5.json; importance-consistency.json; f1-lock.json và SHA256SUMS.json. '
      'Mọi tệp thuộc outputs/v7b_20261107T042646Z; receipt sweep/importance gốc giữ trong output v5.', 'small')
    p('PDF nhúng các bảng CSV/JSON và bản phân tích đầy đủ dưới dạng tệp đính kèm; có thể trích xuất bằng trình đọc PDF hỗ trợ attachments. '
      'Khóa hash độc lập nằm trong thư mục gói F1.', 'small')
    def footer(canvas, doc):
        canvas.setStrokeColor(TEAL)
        canvas.line(40, 34, A4[0] - 40, 34)
        canvas.setFont('Body', 8)
        canvas.setFillColor(INK)
        canvas.drawString(40, 22, 'SC203 v7b | F1 / validation | Chờ nhóm duyệt')
        canvas.drawRightString(A4[0] - 40, 22, str(doc.page))
    doc = SimpleDocTemplate(str(out / 'SC203_v7b_F1.pdf'), pagesize=A4, leftMargin=40, rightMargin=40,
                            topMargin=35, bottomMargin=48, title='SC203 v7b - F1 / CP3', author='SC203')
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    from pypdf import PdfReader, PdfWriter
    pdf_path = out / 'SC203_v7b_F1.pdf'
    writer = PdfWriter()
    writer.clone_document_from_reader(PdfReader(pdf_path))
    for name in ['F1_PACKAGE.md', 'comparisons.csv', 'comparisons.json', 'subgroups.json', 'correlations.json',
                 'blends.json', 'numerical-a5.json', 'importance-consistency.json']:
        writer.add_attachment(name, (out / name).read_bytes())
    temporary = out / 'F1-with-attachments.pdf'
    with temporary.open('wb') as stream:
        writer.write(stream)
    temporary.replace(pdf_path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--font-dir', type=Path, required=True)
    args = parser.parse_args()
    main(args.out, args.font_dir)
