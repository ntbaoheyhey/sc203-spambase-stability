"""Render verified Kaggle verdicts; no local statistical calculations."""
from datetime import datetime,timezone
from collections import Counter
import hashlib
import json
from pathlib import Path
from prepare_ear_pair import resolve_job
from ear_adoption import review_ear


def verified(folder,relative):
    m=json.loads((folder/'manifest.json').read_text());p=folder/'collected'/relative
    assert m['status']=='COMPLETE' and p.exists()
    assert any(o['path']==str(p) and o['sha256']==hashlib.sha256(p.read_bytes()).hexdigest() for o in m['outputs'])
    return json.loads(p.read_text()),p


def number(value):return 'NA' if value is None else f'{value:.4f}'


def main():
    path=Path('docs/v25/MACHINE_LISTENING_VALIDATION.md')
    legacy=[line for line in path.read_text().splitlines() if '| pYIN_microvariation v1 |' in line or '| cepstrum_2040 v1 |' in line]
    stamp=datetime.now(timezone.utc).isoformat()
    lines=['# Validation machine-listening — bảng hiện hành', '',
        f'Cập nhật {stamp}. Đã kiểm từ manifest/hash; không có human listening. V1 dưới đây là lịch sử, không dùng làm ngưỡng W2 v2.', '',
        'Ô “chưa có tổng hợp” nghĩa là chưa có thống kê validation đầy đủ đã kiểm hash; không phải số lượng raw records hoặc checkpoint đã thu. Kết quả continuation từng phần chưa đủ để xét adoption.', '',
        '| Domain | Code | Ear / version | Substrate | n paired | AUC medium [CI95] | Swap | Self FA | Harmless FA | Verdict / thiếu |',
        '|---|---|---|---|---:|---|---:|---:|---:|---|',
        *[line if line.startswith('| vocal | ') else line.replace('| ','| vocal | ',1) for line in legacy]]
    adopted_by_domain={'vocal':{},'no_vocal':{}};details=[];confusion=[];evidence=[]
    pairs_by_domain={'vocal':[],'no_vocal':[]}
    entries=[('vocal',f'E{i}',f'ear-pair-e{i}-v2-r1','ear-pair',['primary_DSP','ViSQOL_shared_headroom']) for i in range(1,10)]
    entries += [('no_vocal',f'E{i}',f'ear-pair-e{i}-novocal-v2-r1','ear-pair',['primary_DSP','ViSQOL_shared_headroom']) for i in range(2,10)]
    corrected=Path('outputs/v25/jobs/ear-pair-intelligibility-cap-analysis-r1/collected/asr-cap-analysis/result.json')
    asr_job='ear-pair-intelligibility-cap-analysis-r1' if corrected.exists() else 'ear-pair-intelligibility-pilot-r3'
    asr_root='asr-cap-analysis' if corrected.exists() else 'intelligibility'
    muted_job='ear-pair-e2m-pilot-r2' if Path('outputs/v25/jobs/ear-pair-e2m-pilot-r2/manifest.json').exists() else 'ear-pair-e2m-pilot-r1'
    muted_full=Path('outputs/v25/jobs/ear-pair-e2m-full-aggregate-r1/manifest.json')
    if muted_full.exists() and json.loads(muted_full.read_text())['status']=='COMPLETE':
        muted_job=muted_full.parent.name
    entries += [('vocal','EINT',asr_job,asr_root,['Whisper_CER','ViSQOL_shared_headroom']),
        ('vocal','E2m',muted_job,'ear-pair',['primary_DSP','ViSQOL_shared_headroom'])]
    for domain,code,job,root,names in entries:
        job=resolve_job(job)
        folder=Path('outputs/v25/jobs')/job
        m=json.loads((folder/'manifest.json').read_text()) if (folder/'manifest.json').exists() else {'status':'NOT_PACKAGED'}
        if m['status']=='COMPLETE' and (folder/'collected'/root/'validation.json').exists():
            validation,vpath=verified(folder,root+'/validation.json');result,rpath=verified(folder,root+'/result.json')
            assert result.get('cohort_kind','vocal')==domain
            evidence.append(dict(job=job,domain=domain,validation_path=str(vpath),result_path=str(rpath),manifest=str(folder/'manifest.json')))
            reviewed={ear:review_ear(v,code) for ear,v in validation.items()}
            if result.get('pair_eligible') and 'pilot' not in job and all(reviewed[n]['accepted'] for n in names):
                assert result['n_sources']==40 and result['official_split']=='train' and code!='E7'
                pairs_by_domain[domain].append(code)
            for ear,v in validation.items():
                accepted=reviewed[ear]['accepted']
                medium=[r for r in v['rows'] if r['level']==1]
                complete=(v['phase']=='validation' and len(medium)==2 and
                    v['calibration'][code]['complete'] and
                    all(r['n_pairs']==r['n_self_valid']==40 for r in medium))
                verdict='ADOPTED' if accepted else 'FAILED' if complete else 'UNVALIDATED'
                if accepted:adopted_by_domain[domain].setdefault(code,[]).append(ear)
                for row in v['rows']:
                    if row['level']!=1:continue
                    ci=row['ci95'];auc=number(row['auc'])+(' ['+', '.join(number(x) for x in ci)+']' if ci else '')
                    suffix='; '.join(reviewed[ear]['reasons']) or 'TRAIN gate PASS; chưa W2 agreement'
                    lines.append('| '+' | '.join([domain,code,ear+' v2',row['substrate'],str(row['n_pairs']),auc,
                        number(row['order_swap_consistency']),number(row['identical_false_alarm_rate']),
                        number(row['harmless_false_alarm_rate']),verdict+' — '+suffix])+' |')
                    assert row['code']==code and row['ear']==ear
                    details.append(dict(row,job=job,domain=domain,v25k_review=reviewed[ear]))
                confusion.extend(dict(ear=ear,target_code=code,job=job,domain=domain,**r) for r in v.get('cross_artifact_confusion',[]))
        else:
            for ear in names:
                for substrate in ['C','Cv']:
                    planned=4 if code in ['EINT','E2m'] else 40
                    lines.append(f'| {domain} | {code} | {ear} v2 | {substrate} | chưa có tổng hợp /{planned} dự kiến | pending | pending | pending | pending | UNVALIDATED — {m["status"]} |')
    for substrate in ['C','Cv']:
        lines.append(f'| not validated | E10 | drift family | {substrate} | 0/40 | pending | pending | pending | pending | UNVALIDATED — chỉ fixtures, chưa music validation |')
    adopted=adopted_by_domain['vocal'];pairs=sorted(pairs_by_domain['vocal'])
    muted_states=Counter(json.loads(p.read_text())['status'] for p in
        Path('outputs/v25/jobs').glob('ear-pair-e2m-full-p[0-5]-r1/manifest.json'))
    lines += ['', '**Tai qua TRAIN gate:** '+(json.dumps(adopted,ensure_ascii=False) if adopted else 'chưa có.'),
        '**Cặp đủ điều kiện chuyển W2 trên vocal-source domain:** '+(', '.join(pairs) or 'chưa có.'),
        '**Cặp đủ điều kiện chuyển W2 trên no-vocal:** '+(', '.join(sorted(pairs_by_domain['no_vocal'])) or 'chưa có.'),
        'Không suy cohort vocal sang no-vocal. E1 không áp dụng cho no-vocal; E7 không ghép mono ViSQOL thành pair spatial.', '',
        'E2m full: giữ 280 pilot records; 36 nguồn còn lại theo 6 shards. Trạng thái hiện hành: '+str(dict(muted_states))+
        '. Chỉ aggregate đủ 40 nguồn đã COMPLETE và kiểm hash mới xét adoption; không gộp AUC/ngưỡng theo shard.', '',
        'Qwen pilot COMPLETE: 80 calls/4 sources, 0 JSON hợp lệ; không chạy full hoặc sửa prompt. Evidence: `machine-listener-pilot-r1/collected/machine-listener/`.',
        'ASR pilot có 200 keys; corrected EOS analysis có 4/4 fixtures PASS, 164/200 CER hợp lệ và 36 capped. Chưa đủ feasibility/full40; không tăng cap hoặc thay nguồn. Giữ raw records/validation.',
        'Gate v25k: AUC medium ≥ 0,85; swap ≥ 0,90; identical và harmless FA ≤ 10%, ít nhất 40 paired sources trên cả C/Cv và đủ controls. Worker verdict gốc được giữ; review adoption kiểm thêm điều kiện harmless đã nêu trong v25k. Không đổi ngưỡng hoặc phép đo.',
        'W2 dùng ngưỡng percentile 95 của C harmless đã khóa; agreement khác family κ ≥ 0,40 hoặc Spearman ≥ 0,50. Cv-only presence chỉ gán codec khi hai tai adopted cùng đồng ý; còn lại NA.',
        'Nguồn: `MACHINE_LISTENING_PROTOCOL_v2.md`, `learn/EARS_V2.md`; per-job hashes trong manifest. Bảng chi tiết: `outputs/v25/ear_validation_table.json`.', '']
    path.write_text('\n'.join(lines))
    Path('outputs/v25/ear_validation_table.json').write_text(json.dumps(dict(updated_utc=stamp,
        adopted_ears=adopted,pair_eligible_vocal_sources=pairs,
        adopted_ears_by_domain=adopted_by_domain,pair_eligible_by_domain=pairs_by_domain,
        no_vocal_transport_validated=bool(pairs_by_domain['no_vocal']),
        medium_rows=details,cross_artifact_confusion=confusion,evidence=evidence,labels_produced=0),indent=2)+'\n')
    print(json.dumps(dict(adopted_ears=adopted,pairs=pairs)))


if __name__=='__main__':main()
