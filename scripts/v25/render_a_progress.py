"""Render only committed or hash-verified Kaggle summaries; no local statistics."""
from collections import Counter
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
from a_budget import load


def verified(path,manifest):
    assert manifest['status']=='COMPLETE'
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    assert any(o['path']==str(path) and o['sha256']==digest for o in manifest['outputs'])
    return json.loads(path.read_text())


def importance_section():
    snapshots=[]
    for path in sorted(Path('outputs/v25/jobs').glob('a-importance-*/manifest.json')):
        manifest=json.loads(path.read_text());result=path.parent/'collected/a-importance/result.json'
        if manifest['status']!='COMPLETE' or not result.exists():continue
        data=verified(result,manifest)
        assert data['status']=='COMPLETE_A_IMPORTANCE_FULL40'
        assert data['n_configs']==40 and data['n_sources']==64 and data['official_split']=='train'
        assert not data['fresh_test_accessed'] and not data['selection'] and not data['causal_claim']
        cutoff=manifest['scoring_cutoff_evidence']
        assert cutoff['eligible'] and cutoff['score_identities']==2560
        assert cutoff['n_configs']==40 and cutoff['n_sources_per_config']==64
        snapshots.append((manifest['end_utc'],result,manifest,data,cutoff))
    if not snapshots:return []
    _,result,manifest,data,cutoff=max(snapshots,key=lambda row:row[0])
    lines=['','## Importance đủ 40 joint — kết quả đã tính trên Kaggle',
        f"Đủ 40 cấu hình × 64 nguồn TRAIN; 2.560 định danh scoring được thu trước cutoff {cutoff['cutoff_utc']}. "
        f"Lần thu muộn nhất: {cutoff['latest_collection_utc']}. Bằng chứng: `{result}` và manifest cùng job.",
        'Bảng chỉ chép kết quả đã kiểm hash. LOOCV giữ riêng từng cấu hình; chỉ diễn giải importance khi cả MSE và MAE của forest tốt hơn baseline mean39. '
        'Không tune surrogate, không chọn phương pháp từ TEST, không kết luận nhân quả. Importance là độ phụ thuộc trong không gian và ma trận đã khóa.',
        '', '| Outcome | R² forest | MSE forest / baseline | MAE forest / baseline | Đủ điều kiện diễn giải |',
        '|---|---:|---|---|---|']
    details=[]
    for name in ['ssim','kl_x1000','pq','visqol','fad','engine_wall_s']:
        path=result.with_name(name+'.json');outcome=verified(path,manifest)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==data['evidence'][path.name]
        assert outcome['outcome']==name and outcome['n_configs']==40
        assert outcome['status']==data['outcomes'][name]['status']
        reliable=outcome['reliable_for_interpretation']
        assert reliable==data['outcomes'][name]['reliable_for_interpretation']
        cv=outcome['cross_validation']
        if cv is None:
            assert outcome['status']=='NA_CONSTANT_OUTCOME' and not reliable
            lines.append(f'| {name} | NA | NA | NA | Không: outcome hằng |')
        else:
            assert cv['n_folds']==40 and not cv['tuned'] and cv['unit']=='config'
            assert reliable==cv['reliable_for_interpretation']
            forest=cv['forest'];base=cv['baseline_mean39']
            lines.append(f'| {name} | {forest["r2"]:.6g} | {forest["mse"]:.6g} / {base["mse"]:.6g} | '
                f'{forest["mae"]:.6g} / {base["mae"]:.6g} | '+('Có' if reliable else 'Không: không qua gate dự đoán')+' |')
        details+=['',f'### {name}',f'Artifact gốc, gồm raw/normalized và từng fold: `{path}`.']
        if not reliable:
            details+=['Không trình bày thứ hạng yếu tố vì chưa qua điều kiện diễn giải; các số gốc vẫn giữ nguyên trong artifact.']
            continue
        details+=[f"Chiều outcome: {outcome['direction']}; PED top 25% gồm {outcome['ped_anova']['n_top_including_ties']} cấu hình khi có ties. "
            'fANOVA là phần phương sai theo từng yếu tố của surrogate; PED có định nghĩa riêng, không cộng hoặc so trực tiếp raw giữa hai phương pháp.',
            '', '| Yếu tố (thứ tự tên) | fANOVA raw | fANOVA normalized | PED raw | PED normalized |',
            '|---|---:|---:|---:|---:|']
        for factor in outcome['factor_order']:
            values=[]
            for method in ['fanova','ped_anova']:
                for field in ['raw','normalized']:
                    mapping=outcome[method][field]
                    values.append('NA' if mapping is None else f'{mapping[factor]:.6g}')
            details.append('| '+' | '.join([factor,*values])+' |')
    return lines+details


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    budget=load();states=Counter(json.loads(p.read_text())['status'] for p in budget['paths'])
    summaries={};origins={}
    analysis_paths=list(Path('outputs/v25/jobs').glob('a-analysis-*/manifest.json'))+list(Path('outputs/v25/jobs').glob('a-ofat-*/manifest.json'))
    seed_snapshots=[];hypothesis_snapshots=[]
    for path in sorted(analysis_paths):
        manifest=json.loads(path.read_text());root='a-ofat' if path.parent.name.startswith('a-ofat-') else 'a-analysis'
        result=path.parent/'collected'/root/'result.json'
        if manifest['status']!='COMPLETE' or not result.exists():continue
        data=verified(result,manifest)
        assert data['official_split']=='train' and not data['fresh_test_accessed'] and not data['selection']
        for cid in data['complete_configs']:
            p=result.parent/(cid+'.json');summary=verified(p,manifest)
            assert summary['n_sources']==64
            if cid in summaries:assert summaries[cid]['absolute']==summary['absolute']
            summaries[cid]=summary;origins[cid]=str(p)
        floor=result.parent/'seed_floors.json'
        if floor.exists():
            noise=verified(floor,manifest)
            if noise['status']=='COMPLETE_SEED_FLOORS':seed_snapshots.append((manifest['end_utc'],str(floor),noise))
        hypothesis=result.parent/'hypotheses.json'
        if hypothesis.exists():
            hypothesis_snapshots.append((manifest['end_utc'],str(hypothesis),verified(hypothesis,manifest)))
    joint=sum(cid.startswith('J') for cid in summaries)
    importance_lines=importance_section()
    missing_ofat=sorted({f'O{i:02d}' for i in range(22)}-set(summaries))
    lines=['# Phase A — tiến độ và số mô tả đã kiểm',
        '',f'Cập nhật {datetime.now(timezone.utc).isoformat()}. Đã kiểm allocation: {dict(states)}. '
        f'Đã phân tích {len(summaries)} cấu hình, mỗi cấu hình đủ 64 nguồn TRAIN; joint = {joint}/40. '
        'Chưa chọn cấu hình tốt nhất; chưa có method WIN hoặc kết luận nhân quả.',
        '', '## Hợp đồng giữ nguyên',
        '62 cấu hình × 64 nguồn official TRAIN, tách biệt theo nguồn; 22 cấu hình OFAT gồm O00 và 40 cấu hình joint. '
        'Matrix SHA `ab9b615d6fd2691b95ad6d7b53ae5415207a03074d463f2e5da421d74877f1fb`. '
        'EXACT FP32 là reference; pinned CPU FP32 evaluator, T8 NOT ADOPTED. '
        'Audio suy luận và chấm điểm chỉ ở hai tài khoản đã có dữ liệu Phase A. Metadata phân tích được chép riêng tư '
        'sang tài khoản còn chỗ chạy CPU; không thử lại staging audio trên sáu tài khoản đã loại.',
        '',f'Reservation lịch sử bảo thủ là **{budget["total_cap_quota_hours"]} Kaggle quota-hours**, '
        'gồm pilot, thất bại và các phép kiểm sửa lỗi; không phải thời gian thực đã dùng. '
        'Theo REQUEST_v25j_FOCUS.md, trần 32 giờ và các trần quota dự án theo pilot/session đã được bỏ. '
        'Mỗi lần mở GPU vẫn phải đọc quota thật, giữ tối đa 2 GPU và 5 CPU đang chờ hoặc đang chạy trên mỗi tài khoản. '
        'Manifest giữ quota trước/sau và phạm vi chênh lệch toàn tài khoản.',
        '', 'Bốn đầu ra pilot đã chấm khớp duy nhất với O00 theo tham số, item và SHA waveform; O01 dùng 5 bước. '
        'Reuse-score-r1 đã bị thay thế trước khi gửi; r2 chấm 32 đầu ra O01–O08 còn thiếu, không suy luận hoặc chấm lại bốn đầu ra O00.',
        '', '## Số mô tả đã tính trên Kaggle',
        'CI 95% dùng bootstrap theo cặp nguồn: 10.000 lần cho scalar và 2.000 lần cho FAD; chưa điều chỉnh multiplicity, không phải WIN gate. '
        'FAD đo trên tập hữu hạn; bootstrap không loại sai lệch do cỡ mẫu. Mỗi hàng gồm 64 nguồn TRAIN.',
        '', '| Config | PQ [CI95] | ViSQOL [CI95] | FAD [CI95] | Bằng chứng |',
        '|---|---|---|---|---|']
    def interval(value):return f'{value["mean"]:.6f} [{value["ci95"][0]:.6f}; {value["ci95"][1]:.6f}]'
    for cid,summary in sorted(summaries.items()):
        v=summary['absolute']['output']
        lines.append(f'| {cid} | {interval(v["pq"])} | {interval(v["visqol"])} | {interval(v["fad"])} | `{origins[cid]}` |')
    lines+=['','## Cổng phân tích còn thiếu',
        f'- O00 đủ 64 nguồn trong phân tích: {"có" if "O00" in summaries else "chưa có"}; OFAT còn thiếu: '+(', '.join(missing_ofat) or 'không')+'. Seed 0–4: '+('đủ 5 × 64 nguồn, đã phân tích.' if seed_snapshots else 'chưa đủ.'),
        ('- fANOVA/PED-ANOVA đủ 40/40 đã thu và kiểm hash; gate dự đoán từng outcome nằm bên dưới.' if importance_lines else
            f'- fANOVA/PED-ANOVA đang chờ, n joint = {joint}/40. Không fit importance từ phần joint chưa đủ.'),
        '- Runtime từng cấu hình là một outcome; coverage và bảng thời gian đã kiểm nằm bên dưới. Không suy thông lượng phiên từ độ trễ từng item.',
        '- Các nhánh cần detector giữ INCONCLUSIVE khi tai chưa qua kiểm chứng. Verdict đã có từ các batch nằm bên dưới; không dùng TEST hoặc panel 192 để fit.',
        '', '## Dụng cụ đã kiểm và bước tiếp',
        'A-stats 6/6 PASS; identity 8/8 PASS, gồm từ chối match không duy nhất; importance 7/7 PASS trên Kaggle '
        '(9,483965825 giây, Optuna 4.5.0 / sklearn 1.7.2 / numpy 2.2.6 / scipy 1.15.3). '
        'Fixture PASS kiểm dụng cụ, không phải importance thực. Hash mã nguồn nằm trong manifest tương ứng.',
        '', 'Khóa full importance: giữ các mức categorical trong matrix; 40 cấu hình là 40 trials; RF 64 cây / depth 64 / seed 20261116. '
        'LOOCV theo cấu hình, baseline là trung bình 39 cấu hình còn lại; chỉ diễn giải nếu MSE và MAE đều tốt hơn baseline, không tune. '
        'PED xét top 25%, gồm ties, trên global space và đúng chiều outcome; lưu raw và normalized riêng. '
        'Seed floor là percentile 95 của 10 chênh lệch trung bình tuyệt đối theo cặp nguồn giữa 5 seeds. '
        'Seed floor làm tròn bằng 0 cho mọi metric ở cấu hình này. Engine dùng VAE mode và inference_flow bắt đầu Euler từ latent đã mã hóa; dòng khởi tạo latent ngẫu nhiên bị comment. '
        'Vì vậy seed không cung cấp một noise estimate cho đường suy luận này; độ bất định cần diễn giải là CI bootstrap theo nguồn. Giữ nguyên các giá trị raw rất nhỏ của evaluator.',
        '', 'Mốc chốt R1: 19/11/2026 lúc 18:00 VN. Chỉ chạy fANOVA/PED-ANOVA nếu đủ 40/40 joint trước mốc này. '
        'Kết quả đến muộn thuộc phụ lục bổ sung có ngày; không sửa âm thầm bản đã chốt. '
        'Phương pháp và nguồn: `docs/v25/learn/{A,A_FINAL}.md`; giả thuyết: `docs/v25/HYPOTHESES.md`. '
        'Giả định chưa kiểm: surrogate dự đoán đủ tốt; không dùng seed floor bằng 0 để suy ý nghĩa thực tế của hiệu ứng.']
    audit_manifest=Path('outputs/v25/jobs/a-analysis-seed-bytes-r1/manifest.json')
    if audit_manifest.exists():
        audit_m=json.loads(audit_manifest.read_text())
        audit_path=audit_manifest.parent/'collected/a-seed-bytes/result.json'
        if audit_m['status']=='COMPLETE' and audit_path.exists():
            audit=verified(audit_path,audit_m)
            assert audit['status']=='COMPLETE_A_SEED_BYTES_AUDIT' and audit['inference_calls']==audit['metric_calls']==0
            lines+=['','## Định danh dữ liệu mẫu giữa các seed — đã kiểm trên Kaggle',
                f"Kiểm RIFF trên {audit['n_files']} WAV: {audit['all_five_identical_samples']}/{audit['all_five_sources']} nguồn đủ năm seed có cùng bytes định dạng và dữ liệu mẫu; "
                f"{audit['all_available_seeds_identical_samples']}/{audit['n_sources']} nguồn giống nhau trên toàn bộ seed sẵn có (ít nhất seed 1–4). "
                f"SHA toàn container không giống nhau ở nguồn nào; các chunk khác nhau: {', '.join(audit['differing_chunk_names'])}. "
                'PEAK là metadata, có trường timestamp; khác SHA toàn file không chứng minh audio khác. '
                'Bốn baseline pilot nằm ở owner khác, nên không khẳng định kiểm trực tiếp đủ năm seed cho bốn nguồn này. '
                'Không inference hoặc chấm metric lại. Bằng chứng: `'+str(audit_path)+'`.']
    if seed_snapshots:
        _,origin,noise=max(seed_snapshots,key=lambda r:r[0])
        assert noise['n_sources']==64 and noise['config_ids']==['O00','O09','O10','O11','O12']
        lines+=['','## Mức dao động giữa năm seed — đã kiểm trên Kaggle',
            'Năm seed 0–4 trên cùng 64 nguồn; 10 cặp seed. Pinned inference_flow giữ latent đầu vào, không khởi tạo random latent; với VAE mode, seed không tạo một lần lấy mẫu ngẫu nhiên mới. '
            'Seed floor là 0 ở độ chính xác báo cáo và không phải ước lượng nhiễu. Bảng dưới giữ raw float: PQ khoảng 1,49e-8, FAD khoảng 1,70e-9; ba metric còn lại bằng 0. '
            'CI bootstrap theo nguồn mới là độ bất định của hiệu ứng. Không suy kết luận này sang cấu hình VAE sample hoặc mô hình khác.',
            '', '| Outcome | Percentile 95 của chênh lệch tuyệt đối | Đơn vị |','|---|---:|---|']
        for name,value in noise['outcomes'].items():
            lines.append(f'| {name} | {value["floor95"]:.12g} | '+('FAD của cùng tập 64 nguồn' if name=='fad' else 'chênh lệch trung bình theo cặp nguồn')+' |')
        lines+=['','Mức dao động gần 0 không tự làm hiệu ứng có ý nghĩa thực tế. Không chia hiệu ứng cho mức 0; vẫn báo CI và giới hạn thiết kế. '+
            'Thiếu cấu hình hoặc detector không xóa một điều kiện bác bỏ đã đo được. Bằng chứng: `'+origin+'`.']
    if hypothesis_snapshots:
        _,latest_origin,latest_hypotheses=max(hypothesis_snapshots,key=lambda r:r[0])
        lines+=['','## Giả thuyết — verdict đã tính trong từng batch',
            'Chép trực tiếp verdict từ Kaggle. Mỗi batch chỉ dùng các cấu hình nó chứa; INCONCLUSIVE ở batch thiếu cấu hình không phủ định bằng chứng FALSIFIED của batch khác. '
            'H-A5 là claim precision không đáng kể: chỉ một contrast vượt tolerance đã khóa cũng đủ bác bỏ. Các nhánh cần tai hợp lệ tiếp tục INCONCLUSIVE.',
            '', 'Các nhánh cần tai trong batch mới nhất: '+
            '; '.join(hid+' = '+latest_hypotheses[hid]['verdict'] for hid in ['H-A1','H-A2','H-A3','H-A4','H-A6'])+
            '. Bằng chứng: `'+latest_origin+'`; thiếu phép đo từ tai được chấp nhận, không thay bằng metric chất lượng tổng quát.',
            '', '| Batch / giả thuyết | Verdict | Phạm vi và bằng chứng |','|---|---|---|']
        for _,origin,hypotheses in sorted(hypothesis_snapshots):
            for hid in ['H-A5','H-A7']:
                if hid in hypotheses:
                    row=hypotheses[hid]
                    lines.append(f'| {Path(origin).parts[-4]} / {hid} | {row["verdict"]} | {row["reason"]}; `{origin}` |')
        for _,origin,hypotheses in sorted(hypothesis_snapshots):
            row=hypotheses.get('H-A7',{})
            if not row.get('contrasts'):
                continue
            lines+=['','## Chuẩn hóa đầu vào và độ lệch RMS — H-A7',
                'Endpoint đã khóa là |20 log10(RMS đầu ra / RMS bản sạch)| trên các nguồn Amplitude/clip, '
                'không phải điểm chất lượng hoặc độ lệch có dấu. Chênh lệch dưới đây là cấu hình chuẩn hóa trừ O00; '
                'số dương nghĩa là độ lệch tuyệt đối lớn hơn.',
                '',f'Đã kiểm {row["n_valid"]}/{row["n_eligible"]} nguồn đủ RMS dương hữu hạn; '
                f'seed floor trên đúng tập con = {row["seed_floor"]["floor95"]:.12g} dB. '
                'Nguồn được khóa bằng metadata, không chọn lại từ kết quả.',
                '', '| Config | Δ độ lệch tuyệt đối [CI95], dB | Đạt dự đoán giảm |',
                '|---|---|---|']
            for cid,value in sorted(row['contrasts'].items()):
                lines.append(f'| {cid} | {interval(value)} | '+('có' if value['supports_reduction'] else 'không')+' |')
            lines+=['',f'Verdict Kaggle: **{row["verdict"]}**. CI95 mô tả theo nguồn, chưa điều chỉnh multiplicity; '
                'không phải method WIN hoặc suy rộng ngoài tám nguồn này. Bằng chứng: `'+origin+'`.']
    ofat = {cid:summary for cid,summary in summaries.items()
            if summary.get('config',{}).get('family')=='OFAT'
            and summary['config'].get('factor')!='seed' and cid!='O00'}
    if ofat:
        lines+=['','## Hiệu ứng đổi một yếu tố so với O00',
            'Chỉ chép paired contrasts và diễn giải đã tính trên Kaggle; không tính lại thống kê trên Mac. '
            'CI95 chưa điều chỉnh multiplicity. Dấu dương tốt hơn cho PQ/ViSQOL/SSIM; dấu âm tốt hơn cho KL/FAD. '
            'Vì đường suy luận đã khóa không lấy random latent, seed floor bằng 0 không phải noise estimate; chỉ diễn giải CI theo nguồn và độ lớn hiệu ứng.',
            '', '| Config / yếu tố | ΔPQ [CI95] | ΔViSQOL [CI95] | ΔFAD [CI95] |',
            '|---|---|---|---|']
        for cid,summary in sorted(ofat.items()):
            delta=summary['contrasts']['S_O00'];cfg=summary['config'];factor=cfg['factor']
            value=cfg['params'].get(factor,factor)
            lines.append(f'| {cid}: {factor}={value} | {interval(delta["pq"])} | {interval(delta["visqol"])} | {interval(delta["fad"])} |')
        lines+=['', '| Config | ΔSSIM [CI95] | ΔKL×1000 [CI95] | CI theo nguồn (nhãn raw giữ trong JSON) |',
            '|---|---|---|---|']
        for cid,summary in sorted(ofat.items()):
            delta=summary['contrasts']['S_O00']
            labels='; '.join(k+': '+({'DETECTED_ABOVE_SEED_NOISE':'CI không chứa 0; không suy seed noise',
                'INCONCLUSIVE_CI_INCLUDES_ZERO':'CI chứa 0'}.get(v,v)) for k,v in summary.get('seed_interpretation',{}).items())
            lines.append(f'| {cid} | {interval(delta["ssim"])} | {interval(delta["kl_x1000"])} | {labels} |')
    lines+=importance_lines
    runtime_snapshots=[]
    for path in Path('outputs/v25/jobs').glob('a-analysis-runtime-*/manifest.json'):
        manifest=json.loads(path.read_text());result=path.parent/'collected/a-runtime/result.json'
        if manifest['status']!='COMPLETE' or not result.exists():continue
        data=verified(result,manifest)
        if data['status']=='COMPLETE_A_RUNTIME_SNAPSHOT':
            assert data['official_split']=='train' and not data['selection'] and not data['primary_timing_changed']
            runtime_snapshots.append((manifest['created_utc'],str(result),data))
    lines+=['','## Runtime inference — mô tả từ metadata đã khóa',
        'Primary là raw `record.wall_s`, gồm lazy VAE load nếu có; preload ngoài loop, đọc input, export và queue không nằm trong primary. '
        'Mean/median và CI source-bootstrap có điều kiện trên các phiên đã chạy, không đo biến thiên giữa nhiều phiên hoặc chứng minh speedup nhân quả. '
        'Không bỏ cold rows, không gọi latency là session throughput. Learn: `docs/v25/learn/A_RUNTIME.md`.']
    if runtime_snapshots:
        _,origin,data=max(runtime_snapshots,key=lambda r:r[0])
        lines+=['',f'Đã kiểm {len(data["complete_configs"])}/62 cấu hình đủ 64 nguồn TRAIN, {data["n_rows"]} dòng thời gian. '
            f'Bằng chứng `{origin}`; baseline runtime {data["baseline_status"]}. '
            'Config thiếu nguồn chỉ ghi coverage; không điền CI hoặc extrapolate. Session wall và cumulative model-load riêng trong JSON; overhead chưa đo là NA.',
            '', '| Config | n/64 | Raw wall s: mean [CI95] | Median s | Load mean s | Export mean s |',
            '|---|---|---|---|---|---|']
        for cid,summary in sorted(data['configs'].items()):
            if summary['status']=='COMPLETE':
                wall=summary['engine_wall_s']
                lines.append(f'| {cid} | 64 | {interval(wall)} | {wall["median"]:.6f} | '
                    f'{summary["load_s"]["mean"]:.6f} | {summary["export_s"]["mean"]:.6f} |')
            else:
                lines.append(f'| {cid} | {summary["n_sources"]} | pending | NA | NA | NA |')
    else:
        lines+=['','Chưa có aggregate runtime được collect; acceptance CPU Kaggle phải PASS trước bảng thật. '
            'Gói `a-analysis-runtime-tests-r1` kiểm8fixtures, không phải runtime outcome hoặc importance.']
    Path('docs/v25/HYPERPARAM_IMPORTANCE.md').write_text('\n'.join(lines)+'\n')
    print('A_PROGRESS_RENDERED',len(summaries),joint)


if __name__=='__main__':main()
