"""Build the four-page D1 snapshot from preserved baseline receipts.

PDF and Markdown have the same content. This script never computes B1 scores.
Font directory is supplied at runtime and is not exported in receipts.
"""
from common import *
import csv
import sys
from html import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer, PageBreak
from pypdf import PdfReader


def main():
    ctx = launch('ta-addendum-d1-v2', __file__, parameters={
        'scope': 'D1 snapshot, not Final Z', 'max_pages': 4,
        'new_methods_scored': False, 'bootstrap_seed': 20261108,
        'bootstrap_resamples': 1000, 'bootstrap_unit': 'source'})
    dest = OUT/'ta-addendum-d1-v2'
    dest.mkdir()
    inputs = [OUT/'baseline-analysis/scalar_bootstrap.csv',
        OUT/'baseline-reports/fidelity_budget.json',
        OUT/'baseline-analysis/device_summary.csv',
        OUT/'baseline-reports/clipping_summary.json',
        OUT/'baseline-analysis/fad_extrapolation.json',
        OUT/'bootstrap-fad/result.json',
        OUT/'step0-summary/result.json',
        OUT/'parity-dispatch-haswell-scalar-v2/result.json',
        DOCS/'LIT_REVIEW_v16.md', DOCS/'NOVELTY_AND_DIRECTION_DECISION.md',
        DOCS/'PREREG_v16_B1.md', DOCS/'PREREG_v16_B1_SUPPORT_AMENDMENT.md']
    put(dest/'intent.json', dict(utc=now(), inputs=[artifact(p) for p in inputs],
        output_pdf='docs/v16/TA_ADDENDUM_DIRECTION_B.pdf',
        output_md='docs/v16/TA_ADDENDUM_DIRECTION_B.md', new_method_claim=False))
    scalar = list(csv.DictReader(inputs[0].open()))
    def scalar_row(branch, metric):
        return next(r for r in scalar if r['subset']=='All' and r['branch']==branch and r['metric']==metric)
    def ci(branch, metric):
        r=scalar_row(branch, metric)
        return f"{float(r['mean']):.4f} [{float(r['ci_low']):.4f}; {float(r['ci_high']):.4f}]"
    pages = []
    def page(title, eyebrow):
        p=[('eyebrow',eyebrow),('title',title)]; pages.append(p); return p
    def p(text): pages[-1].append(('p',text))
    def h(text): pages[-1].append(('h',text))
    def table(headers, rows, widths): pages[-1].append(('table', headers, rows, widths))
    def small(text): pages[-1].append(('small',text))

    page('SonicMaster: tái lập và hướng B', 'SC203 / PHỤ LỤC CHO TA / 09.11.2026 / D1')
    p('<b>Kết luận:</b> đã có tái lập bằng checkpoint trên 1.400 mẫu, với KL, mel-SSIM và PQ gần số paper. Chưa tái lập đầy đủ paper và <b>chưa có bằng chứng B1 tốt hơn SonicMaster</b>. Hai chốt kỹ thuật chưa đạt nên B1 chưa được chấm.')
    h('1. Kết quả chính đã xác minh')
    p('run1400: Kaggle T4 của teammate, 200 nguồn official-test × 7 biến thể; 5.600/5.600 WAV khớp SHA256. Euler 10 bước, guidance 1, seed 0, float32, VAE mode, clamp rồi PCM16. Số baseline được đọc từ bảng gốc, không thay bằng phép chấm mới.')
    table(['Phép đo / All','Paper: SonicMaster','run1400: SonicMaster [CI95%]'],[
        ['KL ×1000 (thấp tốt)','0.888',ci('sonicmaster','kl_x1000')],
        ['mel-SSIM (cao tốt)','0.609',ci('sonicmaster','ssim')],
        ['Audiobox PQ (cao tốt)','7.705',ci('sonicmaster','pq')],
        ['FAD-CLAP (thấp tốt)','0.073','0.109114; xem giới hạn phía dưới']], [128,109,270])
    small('CI scalar: 1.000 bootstrap theo 200 nguồn, giữ các biến thể cùng nguồn, seed 20261108. Số gần paper chưa phải kiểm định tương đương. PQ clean: 7.8910 (paper 7.886). PQ là dự đoán mô hình, chưa phải điểm người nghe.')
    h('2. R2-alt là đối chiếu pipeline trên Mac')
    p('R2-alt dùng MPS suy luận / CPU chấm trên 474 nguồn official-test. Có 98 cặp (source, variant) trùng run1400. Sai khác dưới đây là Mac - GPU, còn trộn yếu tố thiết bị, định dạng, độ dài và bộ chấm; không gọi là hiệu ứng nhân quả riêng của MPS.')
    table(['SonicMaster / 98 nguồn','Chênh trung bình [CI95% theo nguồn]'],[
        ['mel-SSIM','-0.0000203 [-0.0000340; -0.0000074]'],
        ['PQ','-0.0000201 [-0.0002516; +0.0002023]'],
        ['KL ×1000','-0.0006877 [-0.0013159; -0.0000934]']], [173,334])
    h('3. Clipping và FAD: phần còn chưa khớp')
    p('<b>Clipping đã thống nhất:</b> hai implementation cho cùng số trên cùng WAV khi khớp dtype và support. 11 input trùng nhãn clip có chênh đúng 0. Chênh khoảng 14× giữa toàn hai cohort không chứng minh lỗi công thức; thành phần mẫu khác nhau. Giữ metric upstream (proxy spectral flatness, không phải tỷ lệ sample bị clip); mức tuyệt đối của paper vẫn chưa tái lập.')
    p('<b>FAD theo cỡ tập:</b> 5 subset theo nguồn ở n thực 98/203/399/700/1001/1400. Ngoại suy tuyến tính theo 1/n cho SonicMaster intercept 0.119921 (R² 0.8643), không thu hẹp gap tới 0.073. Đây là phân tích nhạy cảm, không phải FAD đã sửa bias. Bootstrap FAD bị bias/rank: khoảng percentile [0.12875; 0.15091] không bao point 0.10911; không dùng nó như CI tổng thể đã hiệu chỉnh.')
    small('Phạm vi chưa hoàn tất: các baseline khác của paper, full-song, 7.000 mẫu, huấn luyện lại từ đầu và nghe có người. Nguồn chi tiết: OVERLAP_1400_vs_474.md; CLIP_EVALUATOR_UNIFIED.md; FAD_SAMPLE_SIZE.md; baseline-analysis/scalar_bootstrap.csv.')

    page('Codec mất gì, restoration lấy lại gì?', 'BẰNG CHỨNG CƠ CHẾ / KHÔNG PHẢI KẾT QUẢ B1')
    p('Ký hiệu: X = input; V = VAE encode→decode của X; S = SonicMaster; C = clean. Bảng dùng mel-SSIM với C từ các baseline gốc. Các chênh cộng lại được, nhưng không phải phân rã nhân quả độc lập.')
    table(['Nhóm / mẫu-nguồn','X / V / S','V - X [CI95%]','S - V [CI95%]'],[
        ['All / 1400-200','0.7793 / 0.5475 / 0.6114','-0.2318\n[-0.2407; -0.2235]','+0.0638\n[+0.0598; +0.0681]'],
        ['Single / 800-200','0.8427 / 0.5772 / 0.6276','-0.2655\n[-0.2762; -0.2555]','+0.0504\n[+0.0463; +0.0553]'],
        ['Double / 400-200','0.7308 / 0.5247 / 0.5992','-0.2062\n[-0.2177; -0.1961]','+0.0746\n[+0.0679; +0.0812]'],
        ['Triple / 200-200','0.6228 / 0.4743 / 0.5704','-0.1485\n[-0.1614; -0.1370]','+0.0961\n[+0.0868; +0.1058]']], [117,142,124,124])
    p('Đủ 19 loại suy giảm có bảng riêng trong FIDELITY_BUDGET.md; không bỏ loại khó. Trên support chung, mel-SSIM(S,V)=0.704738, mel-SSIM(S,X)=0.558255; chênh +0.146483, CI95% [+0.141654; +0.151297]. Điều này ủng hộ việc điều tra đóng góp codec, chưa chứng minh sai số triệt tiêu bằng phép chia.')
    h('4. B1 cố định đã đăng ký trước, chưa chấm')
    p('<b>B1-0:</b> magnitude(Y) = magnitude(X) × magnitude(S) / magnitude(V), giữ phase X. <b>B1-C:</b> Y = X × (S/V) trong STFT phức. Hann 2048, hop 512, clamp ratio [1/30; 30], eps = 1e-8 × max magnitude(V), riêng L/R. Không sửa hằng số sau khi thấy kết quả.')
    table(['Hạng mục','Trạng thái xác minh'],[
        ['Prereg trước metric','11b652c; amendment support 1acbc21; chưa có metric B1.'],
        ['VAE và định dạng','AutoencoderOobleck / SAO; 64 kênh latent, 21.533 Hz. mode lặp lại seed 0/0/1 khớp trên 1 file val/MPS. V/S ngắn 2.040 frames; đã khóa support 1.320.960 frames.'],
        ['Alignment: FAIL','387/1400 có cờ lag, trần 14. Dịch chung L/R clean-free vẫn 142 cờ; không áp dụng. Trên val: 12/64 cờ; 192/192 control delay đạt. Chưa phân biệt hết delay với biến đổi phase.'],
        ['Evaluator parity: FAIL','50 mẫu: SSIM/attributes khớp; KL CPU Kaggle lỗi 139/150, max |Δ KL×1000| 0.00018346. Thử Haswell/scalar vẫn lỗi 137/150. Giữ dung sai relative 1e-6.'],
        ['B1-0, B1-C và đối chứng','CHƯA CHẤM. Chưa có CI, Holm, Pareto hay kết luận thắng/thua cho B1.']], [128,379])
    small('Các đối chứng đã khóa: X, V, S, blend 0.5, blend α=0.1, VRG residual λ=0.25/1; oracle-best-of chỉ là upper bound. Đây là thí nghiệm đang bị chặn kỹ thuật, chưa phải kết quả âm về hiệu quả B1.')
    h('5. Vì sao cần vượt đối chứng residual?')
    p('Pilot của teammate trên val40 nguồn: residual λ=1 tăng SSIM +0.072626 nhưng guard lỗi mục tiêu 0.097522 vượt trần 0.02; PQ nhánh này chưa đo. Blend α=0.1 trên confirmation20 nguồn: ΔSSIM +0.012463, CI [+0.009064; +0.016280]; ΔPQ -0.013567, CI [-0.030014; +0.000863]. Đây là pilot riêng, không phải B1 hay bằng chứng chất lượng nghe tăng.')

    page('Hướng nghiên cứu và giới hạn novelty', '15 NGUỒN MỚI ĐỌC TOÀN VĂN / 11 NGUỒN KHỞI ĐĂNG 2024-2026')
    p('LIT_REVIEW_v16.md và NOVELTY_AND_DIRECTION_DECISION.md đã commit tại f71e0f59: mở gate đọc G-R. Không mở thay gate alignment hoặc parity. Bảng dưới là <b>dự kiến</b>; chưa phải mức tăng đo được hoặc lời hứa bài A/A*.')
    table(['Hướng','Fidelity / rủi ro PQ','Novelty / rủi ro chính','T4-h mới / câu chuyện bài'],[
        ['B1: quotient cố định','Có thể giúp EQ/gain; PQ rủi ro vừa-cao','Mask đã có tiền lệ; riêng cặp S/V cần kiểm. Lag, phase, ratio không ổn định.','0 suy luận với cache; chứng minh giữ edit và chi tiết. 14/21.'],
        ['B1-learned','Chưa đo; PQ/domain mismatch cao','Mask nhỏ không tự là mới; cần ràng buộc codec và kiểm real-S.','Pilot ≤2 đã cho phép, chưa chạy; cần hơn residual/B1. 13/21.'],
        ['B2: decoder có input skip','Trần tiềm năng cao; dễ copy lỗi X','Tiền lệ trực tiếp Asymmetric VQGAN; cần giải pháp edit-aware/stereo.','0 cho thiết kế; train chưa ước lượng chắc. 12/21.'],
        ['C: parametric hybrid','Oracle cao nếu khả nghịch; ước lượng sai gây lỗi','DDSP/inverse effects đã có; thứ tự hiệu ứng, clipping không khả nghịch.','0 CPU oracle val; oracle không là method. 13/21.'],
        ['D: guidance khi sampling','Có thể giảm drift; decoder vẫn giới hạn','Guidance có tiền lệ; cần sửa flow và chọn trên val.','Chưa ước lượng; không chạy quy mô. 9/21.'],
        ['E: phân tích tái lập','Không tạo gain; không thêm rủi ro audio','Có giá trị đo lường; chưa đáp ứng mục tiêu cải tiến method.','0 GPU; 17/21 là tính khả thi, không phải A* readiness.'],
        ['F: tái cấu trúc latent','Chưa đo; rủi ro tương thích cao','Re-Bottleneck đã có; có thể phải train lại downstream.','Chi phí T4 chưa xác minh; ưu tiên thấp. 8/21.']], [89,122,162,134])
    h('Khuyến nghị hiện tại: giữ B1 là giả thuyết cần kiểm')
    p('B1 được 14/21, <b>chưa đạt ngưỡng 15/21</b>. Không nâng điểm để hợp thức hóa hướng. Tiếp tục giải quyết hai chốt và phép kiểm B1 đã được cho phép; C chỉ oracle trên val, B2 chỉ thiết kế khi B1 đang chờ. Chưa khuyến nghị train B1-learned trước khi giải quyết tính khả thi và domain mismatch.')
    p('<b>Claim có thể hướng tới, chưa được chứng minh:</b> cặp restored/roundtrip của một codec âm nhạc cố định ước lượng được thay đổi cần áp vào input, giữ chi tiết mà không hoàn tác sửa lỗi, vượt residual và blend theo các guard đã khóa. Không nhận generative masks, giữ phase input, decoder skip hoặc FAD∞ là ý tưởng mới.')
    h('Các tiền lệ gần nhất phải trích dẫn')
    small('Bando et al., ICASSP 2018 (arXiv:1710.11439): VAE→Wiener mask. Liu et al., AudioSR 2023 (2309.07314), §3.2: thay lại dải input đã xác minh. Zhu et al., 2023 (2306.04632): Asymmetric VQGAN. Evans et al., Stable Audio Open 2024 (2407.14358): codec controls/decoder training. Wang et al., Back to Ear 2025 (2509.14912): fidelity/phase của VAE audio. Bralios et al., 2025 (2507.07867): Re-Bottleneck. Peladeau-Peeters, ICASSP 2024 (2310.11781) và Moliner et al., 2025 (2504.04751): inverse effects. Trích dẫn đầy đủ, URL, mục đã đọc và novelty audit nằm trong LIT_REVIEW_v16.md.')

    page('Protocol, kế hoạch và câu hỏi cho TA', 'TIẾP TỤC ĐẾN 20:00 VN 09.11 / KHÔNG PHẢI FINAL Z')
    h('6. Chọn trên validation, test đúng một lần')
    p('Toàn bộ cohort474 và run1400 đều official-test; 247/82/83/62 của v11 chỉ là chia nội bộ test. <b>P1-full329 chỉ mô tả/thăm dò.</b> Không chọn threshold, route hoặc checkpoint trên bất kỳ nguồn test nào. Val64 mới đã xác minh 256 WAV, không trùng nguồn run1400; chưa chọn B1.')
    p('Sau Step0/parity đạt: B1-0/C cố định được kiểm theo prereg. WS5 chỉ chọn trên official-val, tối đa 150 trials/5 seeds, CV 5-fold theo nguồn; fANOVA + PED-ANOVA trên tham số đã thử. Commit FROZEN_SELECTION_v16.json trước khi chấm cấu hình chọn duy nhất trên test một lần. Hiện chưa có selection, importance hay freeze.')
    h('Tiêu chí thắng đã khóa: phải đạt đồng thời')
    small('1) CI95% Δmel-SSIM(B-S) có cận dưới >0. 2) ΔPQ ≥-0.10, kèm CI. 3) KL(B) ≤1.05×KL(S). 4) Vượt cả X và blend0.5 ở mel-SSIM/MR-STFT/LSD có CI. 5) Báo All và mọi loại suy giảm đã đăng ký. 6) Guard hoàn tác edit: trung bình ≤0.02, mỗi thuộc tính đủ ≥10 mẫu/≥5 nguồn ≤0.05; nhóm nhỏ vẫn báo. Clipping chỉ đưa vào khi evaluator đã thống nhất. 7) Vượt residual λ=1 về SSIM hoặc guard, không thua chỉ tiêu còn lại. Bootstrap theo nguồn, Holm cho các so sánh đã đăng ký. Không nhận “beat SonicMaster” chỉ từ SSIM tăng.')
    h('7. Lộ trình có điều kiện và ngân sách')
    table(['Mốc dự kiến','Công việc / điều kiện','Ngân sách'],[
        ['09/11, trước 07:30 VN','D1 này: MD + PDF 4 trang, kiểm từng trang và push.','0 T4-h'],
        ['09/11, tới 20:00 VN','Ưu tiên gỡ parity/alignment, sau đó B1 core và WS5. Nếu còn chặn: hoàn thiện oracle val, B2 design, paper sections/handoff.','Cache hiện hữu; metric CPU'],
        ['Sau core / dự kiến 10-16/11','B1-learned chỉ sau quyết định hợp lệ: official train, pilot real-S val, đo runtime trước; B2 train còn cần pilot learned vượt B1.','F4 ≤2 T4-h lquangnhtt; gate58'],
        ['Sau bằng chứng hiệu quả','Nghe có người, ablation, quy mô test đủ, protocol đóng băng; chốt lịch paper với TA.','Chưa cam kết ngân sách scale']], [114,287,106])
    small('Ledger bảo thủ: 24.034733 trước v16 + 10.460788 reservation run1400 + 1.000000 WS4 = 35.495520 T4-h, dưới gate58/cap60. WS4 đã hoàn tất; upper runtime estimate 0.742789 T4-h, vẫn giữ reservation1h vì chưa có billed exact. Không đếm Mac/CPU thành T4-h.')
    p('<b>Venue mục tiêu:</b> ICML 2027, mục tiêu A* có điều kiện về đóng góp, chưa đủ bằng chứng để nộp. Đã kiểm trang chính thức 08/11/2026 UTC: lịch họp 31/07-06/08/2027; deadline submission <b>UNVERIFIED / chưa công bố</b>. ICLR2027 đã đóng: abstract18/09 và paper25/09/2026 AoE; không đưa làm hạn nộp tương lai.')
    h('Năm câu hỏi để TA quyết định')
    small('1. run1400 có đủ yêu cầu tái lập của tuần này, với các giới hạn nêu trên?\n2. Bộ tiêu chí thắng đã khóa có đủ cho hướng A/A*, và đóng góp mới cần mạnh thêm ở đâu?\n3. Protocol official-val-only / freeze / one-shot test có chấp nhận được?\n4. Cần bao nhiêu người nghe và thủ tục đạo đức nào? Người dùng tự tuyển; chưa có dữ liệu nghe B1.\n5. Chốt ngân sách, quy mô và lịch sau pilot như thế nào?')
    small('Nguồn chính thức: https://icml.cc/ ; https://icml.cc/Conferences/2027/Dates ; https://iclr.cc/Conferences/2027/CallForPapers . Nguồn nội bộ: docs/v16/ và outputs/v16_20261108T162135Z/. Mọi “gain”, hiệu quả B2/learned và lịch sau core là dự kiến, không phải kết quả xác minh. Các phụ lục v14/v15 được giữ nguyên.')

    fontdir=Path(sys.argv[1])
    for name, filename in [('Report','Arial.ttf'),('ReportBold','Arial Bold.ttf')]:
        pdfmetrics.registerFont(TTFont(name,str(fontdir/filename)))
    pdfmetrics.registerFontFamily('Report',normal='Report',bold='ReportBold')
    styles={
        'eyebrow':ParagraphStyle('eyebrow',fontName='ReportBold',fontSize=8,leading=10,textColor=colors.HexColor('#247C83'),spaceAfter=9),
        'title':ParagraphStyle('title',fontName='ReportBold',fontSize=19,leading=23,textColor=colors.HexColor('#12394B'),spaceAfter=11),
        'h':ParagraphStyle('h',fontName='ReportBold',fontSize=10.5,leading=13,textColor=colors.HexColor('#12394B'),spaceBefore=7,spaceAfter=5),
        'p':ParagraphStyle('p',fontName='Report',fontSize=9,leading=12.2,spaceAfter=6),
        'small':ParagraphStyle('small',fontName='Report',fontSize=7.8,leading=10.2,spaceAfter=6,textColor=colors.HexColor('#354954')),
        'cell':ParagraphStyle('cell',fontName='Report',fontSize=7.7,leading=10),
        'head':ParagraphStyle('head',fontName='ReportBold',fontSize=7.8,leading=10,textColor=colors.white)}
    story=[]; markdown=['# Phụ lục TA: Direction B\n', f"Snapshot UTC: {now()}. Chưa phải Final Z.\n"]
    for index,page_items in enumerate(pages):
        if index: story.append(PageBreak())
        for item in page_items:
            kind=item[0]
            if kind=='table':
                headers, rows, widths=item[1:]
                cells=[[Paragraph(escape(v).replace('\n','<br/>'),styles['head' if n==0 else 'cell']) for v in row] for n,row in enumerate([headers,*rows])]
                tab=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT')
                tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#12394B')),
                    ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#EEF4F6'),colors.white]),
                    ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),
                    ('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),
                    ('BOTTOMPADDING',(0,0),(-1,-1),5),
                    ('LINEBELOW',(0,-1),(-1,-1),.4,colors.HexColor('#C8D9DE'))]))
                story.extend([tab,Spacer(1,6)])
                markdown.append('| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |')
                markdown.extend('| '+' | '.join(v.replace('\n',' ') for v in row)+' |' for row in rows)
                markdown.append('')
            else:
                story.append(Paragraph(item[1].replace('\n','<br/>'),styles[kind]))
                text=item[1].replace('<b>','**').replace('</b>','**')
                prefix={'title':'## ','h':'### ','eyebrow':'','p':'','small':''}[kind]
                markdown.append(prefix+text+'\n')
    pdf=DOCS/'TA_ADDENDUM_DIRECTION_B.pdf'
    md=DOCS/'TA_ADDENDUM_DIRECTION_B.md'
    assert not pdf.exists() and not md.exists(), 'Preserve prior published snapshot; version any revision'
    md.write_text('\n'.join(markdown),encoding='utf-8')
    def footer(canvas, doc):
        canvas.saveState();canvas.setStrokeColor(colors.HexColor('#B5C9D1'))
        canvas.line(44,38,A4[0]-44,38);canvas.setFont('Report',7)
        canvas.setFillColor(colors.HexColor('#48616C'))
        canvas.drawString(44,25,'SC203 | Direction B | D1: baseline verified, B1 not scored')
        canvas.drawRightString(A4[0]-44,25,f'{doc.page} / 4');canvas.restoreState()
    SimpleDocTemplate(str(pdf),pagesize=A4,leftMargin=44,rightMargin=44,
        topMargin=37,bottomMargin=49,title='SC203 - Direction B - TA addendum',author='SC203',
        pageCompression=1).build(story,onFirstPage=footer,onLaterPages=footer)
    reader=PdfReader(pdf)
    count=len(reader.pages)
    result=dict(utc=now(),status='BUILT_AWAITING_VISUAL_QA',pages=count,
        page_limit_pass=count<=4,outputs=[artifact(md),artifact(pdf)],
        input_hashes=[artifact(p) for p in inputs],new_methods_scored=False,
        page_text_lengths=[len(p.extract_text()) for p in reader.pages])
    put(dest/'result.json',result)
    record(ctx,'v16_ta_addendum_d1_v2_build',[dest/'intent.json',dest/'result.json',md,pdf],status=result['status'])
    assert count==4, f'Expected 4 pages, got {count}; revise layout and preserve failed receipt'
    print(json.dumps(result),flush=True)


if __name__=='__main__': main()
