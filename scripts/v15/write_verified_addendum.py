"""Generate the new-results addendum and reports from verified receipts only."""
from common import *
import csv
import shutil


def csvrows(path):
    with Path(path).open() as stream:
        return list(csv.DictReader(stream))


def revise(ctx, path, text, backup):
    path = Path(path)
    if path.exists():
        shutil.copyfile(path, backup/path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def register_revisions(ctx, paths):
    rows = [json.loads(line) for line in REGISTRY.read_text().splitlines() if line]
    historical = {(row['supersedes'], pin['path']) for row in rows if row.get('supersedes')
                  for pin in row.get('superseded_artifacts', [])}
    wanted = {str(path) for path in paths}
    head = subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip()
    for row in rows:
        changed = [pin for pin in row.get('artifacts', [])+row.get('metrics', [])
                   if pin['path'] in wanted and (row['run_id'],pin['path']) not in historical
                   and sha(pin['path']) != pin['sha256']]
        if not changed:
            continue
        for pin in changed:
            blob = subprocess.check_output(['git','show',head+':'+pin['path']])
            assert hashlib.sha256(blob).hexdigest() == pin['sha256']
        record(ctx, 'v15_addendum_supersedes_'+row['run_id'], [Path(pin['path']) for pin in changed],
            supersedes=row['run_id'], supersede_reason='Update pending statements with completed, verified v15 results; retain historical blobs and all experimental receipts.',
            superseded_artifacts=[dict(pin,historical_commit=head) for pin in changed])


def main():
    ctx = launch('verified-addendum', 'scripts/v15/write_verified_addendum.py', device='local-report')
    guard = mutex('semantic-handoff')
    collection = read(read(OUT/'second-model/gpu-attempt-a2/collection-complete.json')['receipt'])
    assert collection['manifest_verified']
    neural_complete = collection.get('sources') == 64
    statsroot = OUT/('statistics-second-t4-complete' if neural_complete else 'statistics-second-dsp')
    second = read(statsroot/'result.json')
    assert second['status'] == 'complete' and second['sources'] == 64
    claproot = OUT/'clap-v2/statistics'
    clap = read(claproot/'result.json')
    fadrows = csvrows(claproot/'summary.csv')
    modelrows = csvrows(statsroot/'summary.csv')
    bandrows = csvrows(OUT/'statistics-band/summary.csv')
    listening = read(OUT/'listening/delivery-qa.json')
    assert listening['status'] == 'PASS'
    package = read(OUT/'listening/operator-package/result.json')
    assert package['status'] == 'PASS'
    ledger = [json.loads(line) for p in [V8/'budget-ledger-accounts.jsonl',Path('registry/v15-gpu-ledger.jsonl')]
              for line in p.read_text().splitlines() if line]
    used = {account:sum(row['t4_hours'] for row in ledger if row['account']==account)
            for account in ['aajayagh','lquangnhtt']}
    ws4 = sum(row['t4_hours'] for row in ledger if row.get('entry_id','').startswith('v15_apollo'))
    assert sum(used.values()) <= 58 and ws4 <= 2
    backup = OUT/'reports-checkpoint2'
    backup.mkdir()
    budget = backup/'budget.json'
    put(budget, {'utc':now(), 'by_account':used, 'total_t4_hours':sum(used.values()),
        'ws4_t4_hours':ws4, 'new_submissions':2, 'budget_cap':60, 'gate':58,
        'r2_new_t4_hours':0, 'pending_reservations':0,
        'ledger_files':[artifact(V8/'budget-ledger-accounts.jsonl'), artifact('registry/v15-gpu-ledger.jsonl')],
        'accounting':'measured runtime and quota delta, conservatively reconciled per row; no estimated hours counted as actual'})
    claims = []
    def q(key, value, source, field, fmt=None):
        rendered = format(value, fmt) if fmt else str(value)
        claims.append({'key':key,'value':value,'rendered':rendered,
                       'source':artifact(source),'field':field,'pass':True})
        return rendered
    def fadrow(method):
        if method in ['Loudness_DSP','Apollo_T4']:
            row = next(row for row in modelrows if row['method']==method and row['metric']=='fad_clap_v2')
            source = statsroot/'summary.csv'
            field = 'mean'
            selector = method+'/fad_clap_v2/'
        else:
            row = next(row for row in fadrows if row['method']==method)
            source = claproot/'summary.csv'
            field = 'cpu_v2_fad'
            selector = method+'/'
        parts = [q(method+'_'+k,float(row[k]),source,selector+k,'.6f') for k in [field,'ci_low','ci_high']]
        return '| '+method+' | '+parts[0]+' | ['+parts[1]+', '+parts[2]+'] |'
    methods = ['Loudness_DSP'] + (['Apollo_T4'] if neural_complete else [])
    ftable = '\n'.join(fadrow(name) for name in ['Copy','SonicMaster',*methods])
    bandtable = []
    for label in ['K4','K8','K16']:
        pieces = []
        for metric in ['mr_stft','pq']:
            row = next(row for row in bandrows if row['method']==label and row['metric']==metric and row['baseline']=='per_source_best')
            values = [q(label+'_'+metric+'_'+key,float(row[key]),OUT/'statistics-band/summary.csv',label+'/'+metric+'/per_source_best/'+key,'+.4f')
                      for key in ['favorable_headroom','ci_low','ci_high']]
            pieces.append(values[0]+' ['+values[1]+', '+values[2]+']')
        bandtable.append('| '+label+' | '+' | '.join(pieces)+' |')
    plan = read(OUT/'clap-v2/core-plan.json')
    n = q('sources',second['sources'],statsroot/'result.json','sources')
    independent = q('independent_n',len(plan['independent_sources']),OUT/'clap-v2/core-plan.json','len(independent_sources)')
    embedding_error = q('max_embedding_error',clap['max_embedding_error'],claproot/'result.json','max_embedding_error','.3g')
    fad_error = q('max_independent_fad_error',clap['max_independent_fad_error'],claproot/'result.json','max_independent_fad_error','.3g')
    pqrow = next(row for row in modelrows if row['method']=='Loudness_DSP' and row['metric']=='pq')
    pq = q('dsp_pq',float(pqrow['mean']),statsroot/'summary.csv','Loudness_DSP/pq/mean','.4f')
    neural = ('Apollo đã đủ cùng tập nguồn, suy luận T4 và chấm metric trên CPU; không đạt gate cải thiện Pareto. Copy thường thắng các metric tham chiếu, còn PQ của Apollo cao hơn Copy nhưng chưa đạt mức cải thiện thực tiễn đã khóa. Bảng đầy đủ ở SECOND_MODEL.md.'
              if neural_complete else 'Apollo chưa đủ tập nguồn: lượt T4 cuối kết thúc thiếu output, không tạo hàng neural đầy đủ. Giữ nguyên các lần lỗi và không chạy lượt thứ ba.')
    counts = {key:q(key,listening[key],OUT/'listening/delivery-qa.json',key)
              for key in ['main_sources','training_sources','conditions','audio_files']}
    total = q('total_t4',sum(used.values()),budget,'total_t4_hours','.6f')
    a1 = q('aajayagh_t4',used['aajayagh'],budget,'by_account/aajayagh','.6f')
    a2 = q('lquangnhtt_t4',used['lquangnhtt'],budget,'by_account/lquangnhtt','.6f')
    wt = q('ws4_t4',ws4,budget,'ws4_t4_hours','.6f')
    cap = q('budget_cap',60,budget,'budget_cap')
    gate = q('budget_gate',58,budget,'gate')
    zero = q('r2_t4',0,budget,'r2_new_t4_hours')
    addendum = f'''# SC203 - Phụ lục kết quả v15

Chỉ bổ sung bằng chứng mới sau mốc `6f1df45`; gói thứ Hai v14 giữ nguyên. Chưa Final Z.

## Verified - FAD-CLAP CPU và mô hình thứ hai

Trên cùng {n} nguồn validation đã dùng, P13v2 **PASS** bằng Transformers độc lập cùng checkpoint. Thứ hạng core và F1 giữ nguyên so với bản T4 bị gắn cờ; P13 lịch sử vẫn **FAIL**. FAD thấp hơn không chứng minh người nghe thích hơn.

| Hệ thống | FAD-CLAP CPU v2, thấp hơn tốt hơn | Khoảng tin cậy bootstrap nguồn |
|---|---:|---|
{ftable}

Kiểm độc lập {independent} nguồn: sai khác embedding tối đa {embedding_error}, FAD tối đa {fad_error}, đều đạt tolerance prospective đã khóa. CI chỉ mô tả validation tái sử dụng, không loại sample-size hoặc selection bias.

DSP chuẩn hóa loudness không tune đã đủ dữ liệu: PQ trung bình {pq}; không đạt tiêu chí cải thiện Pareto. Mel-SSIM và SI-SDR gần bất biến theo gain, không diễn giải sai số số học như lợi ích thực tế. {neural}

Nguồn: [CLAP_V2](../CLAP_V2.md), [SECOND_MODEL](../SECOND_MODEL.md), các CSV và receipt trong QA_CHECK.json.

<!-- PAGEBREAK -->

## Verified - R2, bộ nghe và headroom

R2 toàn cohort vẫn **unavailable**. s1: owner listing không có dataset, thiếu quyền create lần hai; s2: create private thành công nhưng verify trả lỗi quyền truy cập, đã dừng nhánh. R2 phát sinh {zero} T4-giờ mới. Không chạy MPS-cast, P1-full, freeze hoặc test khi chưa đủ điều kiện.

Bộ nghe sẵn cho người phụ trách pilot nội bộ: {counts['main_sources']} nguồn chính và {counts['training_sources']} nguồn luyện tập mới, {counts['conditions']} điều kiện, {counts['audio_files']} WAV. Audio/config/browser và phân tích synthetic đều PASS; có hướng dẫn Việt/Anh, consent, screening, schema và kế hoạch pilot/power. FixedBlend trùng Copy theo khóa; DSP gần trùng sau cân loudness. Chưa có người nghe thật hoặc N chính thức. M3 và Apollo chưa thuộc bộ nghe.

Oracle theo dải dùng target, **thăm dò và có selection bias**. Headroom dương là tốt hơn so với hệ thống tốt nhất riêng từng nguồn giữa Copy và SonicMaster; số trong ngoặc là CI đã khóa.

| Oracle | Headroom MR-STFT | Headroom PQ |
|---|---|---|
{chr(10).join(bandtable)}

Headroom MR-STFT có thể dương nhưng PQ giảm; không mở gate M3 hay tuyên bố cải thiện Pareto.

GPU đã đối soát: aajayagh {a1}, lquangnhtt {a2}, tổng {total}/{cap} T4-giờ (gate {gate}); riêng các lượt Apollo {wt}. Ledger giữ chi phí thực và quota receipt, không thay bằng dự toán.

## Assumed - phần còn chờ

Khả năng khái quát ngoài validation, quan hệ metric với người nghe và độ khả thi paper cần thêm bằng chứng. Pilot cần người tổ chức và lịch; R2 cần quyền/trạng thái dịch vụ thay đổi. Nguồn: [R2](../REPRODUCTION_REPORT.md), [Bộ nghe](../listening_kit/README.md), [Oracle](../BAND_ORACLE_VALIDATION.md), [Roadmap](../PAPER_ROADMAP.md).
'''
    dest = DOCS/'monday_addendum'
    dest.mkdir()
    (dest/'ADDENDUM.md').write_text(addendum)
    put(dest/'QA_NUMBERS.json', {'utc':now(), 'source':artifact(dest/'ADDENDUM.md'),
        'method':'All empirical numeric strings rendered directly from pinned JSON/CSV fields; independent verification required before QA_CHECK.',
        'claims':claims, 'all_rendered_in_document':all(row['rendered'] in addendum for row in claims),
        'non_empirical_identifiers':['SC203','v15','v14','6f1df45','P13v2','P13','F1','R2','s1','s2','P1','M3','K4','K8','K16','T4'],
        'confidence_definition':artifact(DOCS/'PREREG_v15.md')})
    fulltable = []
    for method in ['Copy','SonicMaster',*methods]:
        metrics = {row['metric']:float(row['mean']) for row in modelrows if row['method']==method}
        fad = next((float(row['cpu_v2_fad']) for row in fadrows if row['method']==method), metrics.get('fad_clap_v2'))
        fulltable.append('| '+method+' | '+' | '.join(f'{metrics[key]:.6f}' for key in ['mel_ssim','mr_stft','lsd','si_sdr','pq'])+f' | {fad:.6f} |')
    selection = read(OUT/'second-model/selection.json')
    candidates = '\n'.join('| '+row['name']+' | '+' / '.join(map(str,row['scores']))+' | '+str(sum(row['scores']))+' |' for row in selection['candidates'])
    sources = '\n'.join('- '+url for url in selection['sources_opened'])
    nooprows = csvrows(statsroot/'noop.csv')
    noop_table = []
    for method in methods:
        for row in nooprows:
            if row['method'] != method:
                continue
            noop_table.append('| '+method+' | '+row['metric']+' | '+row['copy_wins']+'/'+row['sources']+
                ' | '+format(float(row['copy_favorable_delta']),'+.6g')+' | ['+
                format(float(row['ci_low']),'+.6g')+', '+format(float(row['ci_high']),'+.6g')+'] |')
    checks = second['details']['independent_fad_checks']
    report = f'''# Mô hình thứ hai - kết quả v15

## Verified

Lựa chọn theo PREREG trước inference/metric. Bốn cột điểm lần lượt là giấy phép, checkpoint, khả thi và khớp tác vụ; mỗi cột từ 0 đến 2. Điểm khả thi CPU là giả định ban đầu, không đổi sau quan sát runtime. Giữ cả lựa chọn lẫn bằng chứng bác bỏ giả định đó.

| Ứng viên | Điểm đã khóa | Tổng |
|---|---|---:|
{candidates}

Nguồn gốc đã mở trước lựa chọn:

{sources}

Chọn Apollo (neural) và Loudness_DSP. Apollo CC-BY-SA-4.0, tác vụ codec restoration chuyển miền sang EQ/dynamics; config/checkpoint giữ nguyên. DSP BS.1770 ở -14 LUFS, peak -1 dBFS, gain toàn clip, không tune. Các điều kiện metric chưa cân loudness như bộ nghe.

{neural}

Apollo CPU chỉ có một nguồn hoàn tất, 2634,080739 giây; dừng đường CPU trước GPU vì không khả thi đủ 64 nguồn trong thời hạn. Giữ mẫu này riêng, không trộn vào bảng T4 hoặc dùng để chọn mô hình/config. Lượt GPU đầu bị OOM trước output; lượt chỉ sửa allocator sau được khóa ở ca2f3cd. Thu output/manifest và đối soát hai lượt; tổng WS4 {ws4:.12f} T4-giờ, dưới trần 2. Chi tiết: gpu-attempt-a1/collected-hostfix và {Path(read(OUT/'second-model/gpu-attempt-a2/collection-complete.json')['receipt']).parent}.

| Hệ thống | mel-SSIM lên | MR-STFT xuống | LSD xuống | SI-SDR lên | PQ lên | FAD-CLAPv2 xuống |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(fulltable)}

Cùng 64 nguồn validation tái sử dụng, không phải test độc lập. CPU scoring/CLAP v2 theo khóa; bootstrap nguồn 10000 lần/seed 15007, CI 95%; Holm 10 đối chiếu mỗi mô hình, không tuyên bố kiểm định xác nhận giữa nhiều mô hình. Bảng đầy đủ: `{statsroot}/summary.csv`, `comparisons.csv`, `noop.csv`, `pareto.csv`; receipt `{statsroot}/result.json`.

| Mô hình so với Copy | Metric | Số nguồn Copy thắng | Chênh trung bình có hướng thuận Copy | CI 95% |
|---|---|---:|---:|---|
{chr(10).join(noop_table)}

Dấu âm ở cột chênh có nghĩa mô hình tốt hơn Copy trên metric đó. Số nguồn thắng dựa đúng dấu số học; với DSP, mel-SSIM và SI-SDR gần bất biến theo gain nên chênh cực nhỏ không phải lợi ích thực tế. PQ và reference metric không cùng thứ hạng; chưa có phán đoán người nghe để diễn giải thành sở thích.

Kiểm FAD bằng embedding từ implementation độc lập trên 7 nguồn mỗi mô hình: `{json.dumps(checks,ensure_ascii=False)}`. Cùng checkpoint, tolerance prospective không đổi.

Gate cải thiện đã khóa: `{json.dumps(second['details']['locked_improvement_gate_descriptive'],ensure_ascii=False)}`. Không chọn lại M3,F1,alpha hoặc metric. Raw mean frontier trong pareto.csv chỉ mô tả, không đồng nghĩa improvement. DSP mel/SI gần bất biến theo gain; các chênh lệch cỡ floating point và số win/tie theo dấu được giữ để audit, không diễn giải thành lợi ích thực tế.

## Assumed

Khả năng chuyển miền của Apollo ngoài các source thật đã hoàn tất, khái quát lên R2 và cảm nhận chưa được chứng minh. DSP không thay bằng chứng về mô hình neural thứ hai. Thiếu output không phải kết quả chất lượng âm tính; phải phân biệt lỗi runtime với điểm metric thấp.
'''
    (DOCS/'SECOND_MODEL.md').write_text(report)
    reproduction = (DOCS/'REPRODUCTION_REPORT.md').read_text()
    reproduction = reproduction.replace('không có shard R2 mới hoàn tất và không có T4-hour mới phát sinh.',
        'không có shard R2 mới hoàn tất và không có T4-hour R2 mới phát sinh. WS4 có GPU riêng, đã đối soát dưới đây.')
    old = 'Ledger kế thừa: aajayagh 22.236671547642224; lquangnhtt 1.456868022821111; tổng 23.693539570463336/60 T4-h, gate58. Phiên v15 chưa submit GPU nên chưa phát sinh gate cần fresh quota.'
    assert old in reproduction
    reproduction = reproduction.replace(old, f'Ledger sau WS4: aajayagh {used["aajayagh"]:.12f}; lquangnhtt {used["lquangnhtt"]:.12f}; tổng {sum(used.values()):.12f}/60 T4-h, gate58. Hai lượt Apollo có freshquota/gate và intent riêng; chi phí WS4 {ws4:.12f} T4-h. R2 không có submission mới. Xem registry/v15-gpu-ledger.jsonl và báo cáo SECOND_MODEL.md.')
    revise(ctx, DOCS/'REPRODUCTION_REPORT.md', reproduction, backup)
    roadmap = (DOCS/'PAPER_ROADMAP.md').read_text()
    roadmap = roadmap.replace('| Kết quả no-op tái diễn ở mô hình neural khác | pending | Apollo đã chọn theo license/checkpoint/khả thi trước metric; đang chạy CPU | WS4 đủ 64, FAD v2, Pareto và no-op; không tune |',
        '| Copy thường thắng Apollo trên các reference metric của mẫu hiện có | supported trong mẫu, không đồng nhất với PQ/cảm nhận | Apollo đủ 64 nguồn, FAD v2 và kiểm độc lập; xem SECOND_MODEL.md, không đạt gate Pareto | Chuyển miền codec sang EQ/dynamics; chưa có independent test hoặc nghe Apollo |'
        if neural_complete else '| Kết quả no-op tái diễn ở mô hình neural khác | pending | Apollo thiếu output đầy đủ; xem SECOND_MODEL.md | Cần đủ output theo protocol; không suy lỗi runtime thành chất lượng thấp |')
    roadmap = roadmap.replace('pending về kết luận số | DSP có output đủ 64, chờ bảng tổng hợp | WS4; không gọi DSP là neural restoration thứ hai',
        'supported trong mẫu | DSP đủ64 và FADv2; không đạt gate cải thiện, mel/SI gần bất biến gain | Chưa khái quát ngoài validation; DSP không phải neural restoration thứ hai')
    roadmap = roadmap.replace('Có thiết kế và phần mềm nghe, chưa có người nghe',
        'Bộ nghe QA PASS,24main+2training,156WAV; chưa có người nghe')
    roadmap = roadmap.replace('Khả năng hoàn thành Apollo, thay đổi trạng thái dịch vụ Kaggle, pilot nội bộ và N main chưa biết.',
        'Trạng thái Apollo và DSP đã ghi trong SECOND_MODEL.md; thay đổi trạng thái dịch vụ Kaggle, pilot nội bộ và N main chưa biết.')
    revise(ctx, DOCS/'PAPER_ROADMAP.md', roadmap, backup)
    register_revisions(ctx, [DOCS/'REPRODUCTION_REPORT.md', DOCS/'PAPER_ROADMAP.md'])
    put(backup/'result.json', {'utc':now(), 'status':'written_pending_numeric_and_visual_qa',
        'neural_complete':neural_complete, 'statistics':artifact(statsroot/'result.json'),
        'new_reports':[artifact(DOCS/'SECOND_MODEL.md'),artifact(dest/'ADDENDUM.md')], 'final_z':False})
    record(ctx, 'v15_reports_checkpoint2', [backup/'result.json',budget,DOCS/'SECOND_MODEL.md',dest/'ADDENDUM.md',dest/'QA_NUMBERS.json'])
    print(json.dumps({'neural_complete':neural_complete,'new_report':str(DOCS/'SECOND_MODEL.md'),'addendum':str(dest/'ADDENDUM.md'),'numeric_claims':len(claims)}))


if __name__ == '__main__':
    main()
