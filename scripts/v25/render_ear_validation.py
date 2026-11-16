"""Render verified Kaggle verdicts; no local statistical calculations."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path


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
        '| Code | Ear / version | Substrate | n paired | AUC medium [CI95] | Swap | Self FA | Harmless FA | Verdict / thiếu |',
        '|---|---|---|---:|---|---:|---:|---:|---|',*legacy]
    adopted={};details=[];confusion=[];evidence=[]
    entries=[(f'E{i}',f'ear-pair-e{i}-v2-r1','ear-pair',['primary_DSP','ViSQOL_shared_headroom']) for i in range(1,10)]
    entries += [('EINT','ear-pair-intelligibility-pilot-r1','intelligibility',['Whisper_CER','ViSQOL_shared_headroom']),
        ('E2m','ear-pair-e2m-pilot-r1','ear-pair',['primary_DSP','ViSQOL_shared_headroom'])]
    for code,job,root,names in entries:
        folder=Path('outputs/v25/jobs')/job;m=json.loads((folder/'manifest.json').read_text())
        if m['status']=='COMPLETE' and (folder/'collected'/root/'validation.json').exists():
            validation,vpath=verified(folder,root+'/validation.json');result,rpath=verified(folder,root+'/result.json')
            evidence.append(dict(job=job,validation_path=str(vpath),result_path=str(rpath),manifest=str(folder/'manifest.json')))
            for ear,v in validation.items():
                accepted=code in v['accepted_codes'] and v['phase']=='validation'
                verdict='ADOPTED' if accepted else 'FAILED' if v['phase']=='validation' else 'UNVALIDATED'
                if accepted:adopted.setdefault(code,[]).append(ear)
                for row in v['rows']:
                    if row['level']!=1:continue
                    ci=row['ci95'];auc=number(row['auc'])+(' ['+', '.join(number(x) for x in ci)+']' if ci else '')
                    suffix='; '.join(row.get('gate_reasons',[])) or 'TRAIN gate PASS; chưa W2 agreement'
                    lines.append('| '+' | '.join([code,ear+' v2',row['substrate'],str(row['n_pairs']),auc,
                        number(row['order_swap_consistency']),number(row['identical_false_alarm_rate']),
                        number(row['harmless_false_alarm_rate']),verdict+' — '+suffix])+' |')
                    assert row['code']==code and row['ear']==ear
                    details.append(dict(row,job=job))
                confusion.extend(dict(ear=ear,target_code=code,job=job,**r) for r in v.get('cross_artifact_confusion',[]))
        else:
            for ear in names:
                for substrate in ['C','Cv']:
                    planned=4 if 'pilot' in job else 40
                    lines.append(f'| {code} | {ear} v2 | {substrate} | 0 observed /{planned} planned | pending | pending | pending | pending | UNVALIDATED — {m["status"]} |')
    for substrate in ['C','Cv']:
        lines.append(f'| E10 | drift family | {substrate} | 0/40 | pending | pending | pending | pending | UNVALIDATED — chỉ fixtures, chưa music validation |')
    pairs=sorted(code for code,ears in adopted.items() if len(ears)==2 and code!='E7')
    lines += ['', '**Tai qua TRAIN gate:** '+(json.dumps(adopted,ensure_ascii=False) if adopted else 'chưa có.'),
        '**Cặp đủ điều kiện chuyển W2 trên vocal-source domain:** '+(', '.join(pairs) or 'chưa có.'),
        'Chưa có no-vocal transport validation; không suy cohort vocal sang no-vocal. E7 không ghép mono ViSQOL thành pair spatial.', '',
        'Qwen pilot COMPLETE80calls/4sources,0validJSON: schemaFAIL; không full/retry prompt. Evidence: `machine-listener-pilot-r1/collected/machine-listener/`.',
        'Gate giữ nguyên AUCmedium≥.85,swap≥.90,selfFA≤.10,≥40paired cảC/Cv và đủcontrols. Pilot không adopted. Hit@10%FPR/confusion giữ đầy đủ trong JSON bảng chi tiết.',
        'W2 áp ngưỡng C-harmless95% đã khóa; agreement khác family κ≥.40 hoặcSpearman≥.50. Cv-only presence chỉgáncodec khi hai adoptedears cùngđồngý; còn lạiNA.',
        'Nguồn: `MACHINE_LISTENING_PROTOCOL_v2.md`, `learn/EARS_V2.md`; per-job hashes trong manifest. Bảng chi tiết: `outputs/v25/ear_validation_table.json`.', '']
    path.write_text('\n'.join(lines))
    Path('outputs/v25/ear_validation_table.json').write_text(json.dumps(dict(updated_utc=stamp,
        adopted_ears=adopted,pair_eligible_vocal_sources=pairs,no_vocal_transport_validated=False,
        medium_rows=details,cross_artifact_confusion=confusion,evidence=evidence,labels_produced=0),indent=2)+'\n')
    print(json.dumps(dict(adopted_ears=adopted,pairs=pairs)))


if __name__=='__main__':main()
