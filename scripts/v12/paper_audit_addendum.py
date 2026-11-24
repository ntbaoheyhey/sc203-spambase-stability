"""Append a receipt-generated PDF audit page; preserve the original paper pages."""
from continuation_common import *
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader, PdfWriter
import html

def main():
    ctx=begin('paper_audit_addendum','scripts/v12/paper_audit_addendum.py',60);mutex=guard()
    dest=CONT/'paper-addendum';dest.mkdir()
    original=OUT/'paper-build-final/render.pdf'
    predictor=read(CONT/'predictor-audit.json');wave=read(CONT/'waveform-audit.json')
    pq=read(CONT/'learned-pq-repair1/learned-pq-audit.json')
    clap=read(CONT/'learned-clap-blocker.json')['result']
    identity=read(CONT/'audio-identity-repair1/audio-identity-audit.json')
    dependencies=[CONT/'predictor-audit.json',CONT/'waveform-audit.json',CONT/'learned-pq-repair1/learned-pq-audit.json',CONT/'learned-clap-blocker.json',CONT/'audio-identity-repair1/audio-identity-audit.json']
    fontdir=P(os.sep)/'System'/'Library'/'Fonts'/'Supplemental'
    pdfmetrics.registerFont(TTFont('AuditText',str(fontdir/'Arial.ttf')))
    pdfmetrics.registerFont(TTFont('AuditBold',str(fontdir/'Arial Bold.ttf')))
    style=ParagraphStyle('Body',fontName='AuditText',fontSize=10,leading=15,spaceAfter=10)
    title=ParagraphStyle('Title',parent=style,fontName='AuditBold',fontSize=17,leading=22,spaceAfter=16)
    small=ParagraphStyle('Small',parent=style,fontSize=8,leading=11)
    lines=[
      ('Bổ sung kiểm chứng v12',title),
      ('Kết quả pilot trong năm trang trước giữ nguyên. Đây là kiểm chứng bổ sung trên CPU, không phải thí nghiệm phương pháp mới hoặc đánh giá test.',style),
      (f'ARM: {predictor["runs"]} lượt, {predictor["predictions_checked"]} dự đoán đối chiếu khớp; {predictor["mean_values_checked"]} trung bình có sai lệch tối đa {predictor["max_mean_error"]:.3g}. Đường suy luận cây/MLP, nhãn và fold được cài độc lập; phần fit vẫn dùng cùng sklearn.',style),
      (f'Waveform: {wave["metric_values"]} giá trị tham chiếu trên {wave["waveforms"]} waveform, gồm 4 nguồn và tất cả 6 alpha cộng target. Bao phủ 6,25% nguồn/candidate. Sai lệch lớn nhất {max(wave["max_errors"].values()):.6g}, dưới ngưỡng 1e-7 đã ghi trước khi tính.',style),
      (f'Audiobox PQ: {pq["waveforms"]}/{pq["waveforms"]} mẫu đạt, sai lệch tối đa {pq["max_error"]:.6g}, ngưỡng 1e-4. Checkpoint pin khớp hash, toàn bộ 103.859.112 tham số chạy CPU. Dùng kiến trúc và toán tử mạng gốc, đường nạp/chuẩn bị tensor/tổng hợp viết riêng.',style),
      (f'CLAP: KHÔNG ĐẠT. Mẫu {clap["source_id"]}, alpha {clap["role"]}, sai lệch thành phần embedding tối đa {clap["abs_error"]:.12g} vượt ngưỡng {clap["tolerance"]:.4g}. Dừng tại mẫu thứ hai, không retry hoặc nới ngưỡng. Đã nạp strict 287 tensor audio và 4 tensor projection từ checkpoint pin. Nguyên nhân chưa xác minh; không kết luận số cũ sai và không thay cache/FAD.',style),
      (f'Toàn vẹn split: tính lại SHA256 file và PCM của {identity["files_checked"]} FLAC thuộc {identity["sources"]} nguồn. Không có nhóm trùng PCM chính xác khác nguồn hoặc khác split. Split 247/82/83 và 62 nguồn cách ly giữ nguyên. Chưa loại trừ trùng gần, đổi gain hoặc crop khác.',style),
      ('P13 vẫn FAIL do kiểm CLAP chưa đạt. R2/R3/R4, P1-full và test 83 chưa chạy vì H9 403 và quota riêng. GPU mới bằng 0; kết quả âm pilot giữ nguyên. Việc dừng trước khi hết phần CPU hợp lệ được ghi nhận là V8 FAIL, không xóa lịch sử.',style),
      ('Bằng chứng',ParagraphStyle('Section',parent=style,fontName='AuditBold',spaceBefore=8)),
    ]
    story=[Paragraph(html.escape(t),s) for t,s in lines]
    for p in dependencies:
        story.append(Paragraph(html.escape(p.name+' | SHA256 '+sha(p)),small))
    appendix=dest/'audit-appendix.pdf'
    assert not appendix.exists()
    doc=SimpleDocTemplate(str(appendix),pagesize=A4,leftMargin=45,rightMargin=45,topMargin=40,bottomMargin=40,title='SC203 v12 - kiểm chứng bổ sung',author='SC203')
    def footer(c,d):
        c.setFont('AuditText',9);c.drawRightString(A4[0]-45,23,'Bổ sung kiểm chứng - trang 6')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    before=PdfReader(original);extra=PdfReader(appendix);assert len(extra.pages)==1
    writer=PdfWriter();writer.append(before);writer.append(extra)
    combined=dest/'paper-v12-with-audit.pdf'
    with combined.open('xb') as f:writer.write(f)
    final=PdfReader(combined)
    assert len(final.pages)==len(before.pages)+1
    assert all(final.pages[i].extract_text()==before.pages[i].extract_text() for i in range(len(before.pages)))
    receipt={'utc':now(),'status':'PASS_text_preserved_pending_visual_QA','original':artifact(original),'appendix':artifact(appendix),'combined':artifact(combined),'original_pages_preserved_textually':len(before.pages),'pages':len(final.pages),'dependencies':[artifact(p) for p in dependencies],'source':artifact('scripts/v12/paper_audit_addendum.py'),'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start']}
    put(dest/'build-receipt.json',receipt)
    record(ctx,'continuation_paper_addendum',{'scope':'append audit, preserve original five pages and all experiment values'},[dest/'build-receipt.json',combined],parent='v12_paper_final_render',split='not_applicable')
    print('PDF',len(final.pages),'pages; original text preserved',flush=True)

if __name__=='__main__':
    logged('paper_audit_addendum')
    try:main()
    except Exception:traceback.print_exc();raise SystemExit(1)
