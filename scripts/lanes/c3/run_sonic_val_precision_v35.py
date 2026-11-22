"""C1-165 design-only CPU analysis from DEV_FIT scalars and metadata-only VAL counts."""
import argparse
import csv
import fcntl
import hashlib
import json
from pathlib import Path

from devfit32_inputs_v34 import OUT, ROOT
from kaggle_v34 import collect, program, submit

H = 'IAD_PLABELS_VSTEM_SONIC_w0500'
BLEND = ['S','BLEND_A005','BLEND_01','BLEND_A015','BLEND_02','BLEND_A025','BLEND_03','BLEND_A035',
         'BLEND_04','BLEND_A045','BLEND_05','BLEND_06','BLEND_07','BLEND_08','BLEND_09','X']
BASE = OUT / 'devfit32_v34'
MODELS = ['htdemucs','scnet_small','melband_kj']
R2_WORKER_PIN = '6a5ccbca8558e2561d9b37b7e6b40b6d456e82dd'
R2_WORKER_SHA = '5b2f4c05cb5918bf6c59d64d1c8192ee6003aab18f424fb735bbfd1cb574f4b9'
R2_PILOT_SHA = 'a93b53893a5a9e1bd3a52ad226eeab3f33cf635cf317d15983b34b817b346390'


def table(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def specification():
    methods = [H,*BLEND]
    hc = table(BASE/'sc203-c3-v34-hc1-operating-quality32-k4-r1/round_two_source_arm_metric.csv')
    blend = table(BASE/'sc203-c3-v34-e3-blend16-full32-r1/focus_source_arm_metric.csv')
    whole = table(BASE/'sc203-c3-v34-e3-blend16-full32-r1/source_arm_metric.csv')
    profiles, distances = {}, {}
    for scope, baseline in [('FOCUS_union',blend),('vocal_panel',whole)]:
        records = [r for r in hc if r['scope']==scope and r['arm']==H]
        ids = {r['source_id'] for r in records}
        records += [r for r in baseline if r['arm'] in BLEND and r['source_id'] in ids]
        data = {s:{} for s in ids}
        for row in records:
            if row['metric'] in ('pq','mel_ssim','mmsnr') and row.get('complete','True')=='True' and row['value']:
                data[row['source_id']].setdefault(row['arm'],{})[row['metric']]=float(row['value'])
        assert len(ids)==(28 if scope=='FOCUS_union' else 17)
        assert all(set(arms)==set(methods) and all(set(m)=={'pq','mel_ssim','mmsnr'} for m in arms.values()) for arms in data.values())
        profiles[scope]=data
    for slug in ('vocal-hc1-prompt32-r1','vocal-blend-m132-resume-r1','vocal-post-mid32-r1','vocal-method32-resume-r2'):
        with (BASE/('sc203-c3-v34-'+slug)/'distances.jsonl').open() as f:
            for line in f:
                r=json.loads(line);a=r['arm']
                if a not in methods:continue
                key=(r['source_id'],r['row_id'],a,r['model'])
                if key in distances and distances[key]!=r['distance']:
                    raise ValueError('Conflicting pilot distance')
                distances[key]=r['distance']
    assert {k[0] for k in distances}==set(profiles['vocal_panel'])
    assert len(distances)==17*7*17*3 and all(v is not None for v in distances.values())
    counts={r['panel']:int(r['n_sources']) for r in table(OUT/'sonic_val_v35/panel_counts.csv') if r['history']=='held_out_for_design'}
    return dict(arms=methods,models=MODELS,profiles=profiles,distances=[[*k,v] for k,v in distances.items()],counts=counts)


def panel_sizes(rows):
    effects=('dark','xband','comp','volume')
    panels={'all':list(rows),'focus_union':[r for r in rows if r['focus_union']],
            'vocal':[r for r in rows if r['vocal_label']=='vocal']}
    panels['vocal_any_focus_single']=[r for r in panels['vocal'] if r['focus_fault'] in effects]
    for fault in effects:
        panels[fault]=[r for r in rows if r['focus_fault']==fault]
        panels['vocal_'+fault]=[r for r in panels['vocal'] if r['focus_fault']==fault]
    return ({k:len({r['source_id'] for r in v}) for k,v in panels.items()},
            {k:len(v) for k,v in panels.items()})


def amended_design(owner,name):
    from run_sonic_val_analysis_v35 import ANALYSIS_SHA, EVALUATION_SHA, analysis_registration
    from sonic_val_population_v35 import git
    spec=specification()
    original,ids=analysis_registration()
    execution,_=panel_sizes(original)
    if execution!=spec['counts']:
        raise ValueError('R2 sample sizes differ on the original registration')
    payload={k:v for k,v in spec.items() if k!='counts'}
    pilot_hash=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
    source=git('show',R2_WORKER_PIN+':src/lanes/c3/sonic_val_precision_v35.py')
    if pilot_hash!=R2_PILOT_SHA or hashlib.sha256(source).hexdigest()!=R2_WORKER_SHA:
        raise ValueError('DEV_FIT observations or worker bytes differ from the issued r2 run')
    effective=set(ids)
    spec['counts'],variants=panel_sizes([r for r in original if r['row_id'] in effective])
    spec.update(ref=owner+'/'+name,analysis_manifest_sha256=ANALYSIS_SHA,execution_manifest_sha256=EVALUATION_SHA,
                original_r2_ref='cementtttt/sc203-c3-v34-sonic-val-precision-r2',pilot_sha256=pilot_hash,
                r2_worker_sha256=R2_WORKER_SHA,panel_variant_counts=variants,
                modules=dict(frozen_precision_r2=source.decode(),
                             independent_ext=git('show','73d41d1bdef4306c9626213e697d4da771f9cf36:src/lanes/c3/ext_summary_v35.py').decode()))
    return spec


def publish_amended_design(owner, name):
    folder=OUT/'sonic_val_v35'/name
    files={'matched_precision.csv','primary_precision_k4.csv','localisation_scenarios.csv','result.json'}
    state,fetched=collect(owner,name,files,'val_design',folder,include_failed=True,
                          optional_on_failure=files,allow_empty_failure=True)
    if state not in ('COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'):
        return
    ref=owner+'/'+name
    observation=state+'. Lần chạy chưa giao đủ kết quả độc lập.'
    path='https://www.kaggle.com/code/'+ref+'/log'
    if state=='COMPLETE':
        from run_sonic_val_analysis_v35 import ANALYSIS_SHA, C1_186_PIN
        result=json.loads((folder/'result.json').read_bytes())
        verification=result['independent_check']
        if (fetched!=files or result['ref']!=ref or result['release']!='C1-187'
                or result['analysis_manifest_sha256']!=ANALYSIS_SHA or result['opened_val_outcomes']!=0
                or result['pilot_sha256']!=R2_PILOT_SHA or result['r2_worker_sha256']!=R2_WORKER_SHA
                or (verification['matched_rows_checked'],verification['primary_rows_with_nested_check'],
                    verification['localisation_scenarios_checked'])!=(60,5,30)):
            raise ValueError('Unexpected design scope or incomplete independent checks')
        primary=table(folder/'primary_precision_k4.csv')
        scenarios=table(folder/'localisation_scenarios.csv')
        def number(x,places=5):
            return f'{float(x):.{places}f}'.replace('.',',')
        def bounds(a,b,places=5):
            return number(a,places)+' đến '+number(b,places)
        labels=dict(mel_ssim='Mel-SSIM',mmsnr='Multi-Mel-SNR (dB)',htdemucs='HTDemucs',
                    scnet_small='SCNet-small',melband_kj='Mel-Band RoFormer')
        if len(primary)!=5 or len(scenarios)!=30 or {r['endpoint'] for r in primary}!=labels.keys():
            raise ValueError('Missing primary estimate or localisation scenario')
        widths={r['endpoint']:number(r['conditional_half_width']) for r in primary}
        lead=(f"Trên cỡ mẫu C1-186, pilot DEV_FIT dự báo nửa rộng CI95 có điều kiện là {widths['mel_ssim']} "
              f"Mel-SSIM và {widths['mmsnr']} dB Multi-Mel-SNR với 275 bài. Với 211 bài vocal, nửa rộng "
              f"lần lượt là {widths['htdemucs']}, {widths['scnet_small']} và {widths['melband_kj']} cho ba bộ tách.")
        lines=[lead,'','| Endpoint | Bài pilot / thiết kế | Nửa rộng | Có giao / thiếu trong 10.000 lượt | Pilot ngoài dùng được / 200 |',
               '|---|---:|---:|---:|---:|']
        for row in primary:
            lines.append(f"| {labels[row['endpoint']]} | {row['n_pilot_sources']} / {row['n_design']} | "
                         f"{number(row['conditional_half_width'])} | {row['n_cross']} / {row['n_no_cross']} | "
                         f"{row['outer_pilots_with_sd']} / 200 |")
        lines+=['','Mỗi pilot ngoài lấy lại bài từ tập DEV_FIT, rồi thực hiện 500 lượt trong ở cỡ mẫu thiết kế. '
                'Khoảng phân vị 2,5–97,5% và khoảng nhỏ nhất đến lớn nhất được tính trên độ rộng có đủ hai lượt giao. '
                'Tỷ lệ có giao dùng cả 200 pilot. [Năm hàng cùng kiểm độc lập](primary_precision_k4.csv)',
                '','| Endpoint | Phân vị nửa rộng | Min–max nửa rộng | Phân vị tỷ lệ có giao | Min–max lượt có giao / 500 |',
                '|---|---:|---:|---:|---:|']
        for row in primary:
            lines.append(f"| {labels[row['endpoint']]} | {bounds(row['outer_half_width_low'],row['outer_half_width_high'])} | "
                         f"{bounds(row['outer_half_width_min'],row['outer_half_width_max'])} | "
                         f"{bounds(row['outer_cross_fraction_low'],row['outer_cross_fraction_high'],3)} | "
                         f"{row['outer_cross_draws_min']} đến {row['outer_cross_draws_max']} |")
        lines+=['','Với A−B, mỗi ô dưới đây ghi nửa rộng CI95 và power hai phía ở mức 5%, '
                'giả định hiệu thật 0,05 và SD của hiệu theo bài như trên đầu cột. Các kịch bản áp riêng cho từng bộ tách.',
                '','| Panel | Bài | SD 0,05 | SD 0,10 | SD 0,15 | SD 0,25 | SD 0,40 |','|---|---:|---:|---:|---:|---:|---:|']
        for panel in dict.fromkeys(r['panel'] for r in scenarios):
            group=sorted((r for r in scenarios if r['panel']==panel),key=lambda r:float(r['assumed_paired_song_sd']))
            cells=[number(r['expected_half_width'])+' / '+number(100*float(r['gaussian_paired_t_power']),2)+'%' for r in group]
            lines.append('| '+' | '.join([panel,group[0]['n_available'],*cells])+' |')
        lines+=['','Đây là ước lượng thiết kế theo bài từ 28 bài FOCUS và 17 bài vocal của DEV_FIT. '
                'VAL chỉ cung cấp danh sách row_id để xác định cỡ mẫu. Seed là 20261120. '
                'Bộ kiểm độc lập đã tái tạo 60 hàng độ chính xác, 200 × 500 lượt cho mỗi panel chính và 30 kịch bản A−B. '
                'Phần power dùng tích phân chuẩn có điều kiện theo biến chi bình phương để kiểm phép tính F không trung tâm. '
                '[Mọi cỡ mẫu và endpoint](matched_precision.csv) · [Power và nửa rộng từng kịch bản](localisation_scenarios.csv) · [Nguồn r2, hai digest và sai khác lớn nhất](result.json)']
        (folder/'SUMMARY.md').write_text('\n'.join(lines)+'\n')
        observation=lead+' K4 khớp 60 hàng, 5 endpoint lồng pilot và 30 kịch bản. 0 điểm VAL.'
        path=str((folder/'result.json').relative_to(ROOT))
    with (OUT/'RUNS.csv').open('a+',newline='') as stream:
        fcntl.flock(stream,fcntl.LOCK_EX);stream.seek(0);reader=csv.DictReader(stream)
        if not any(row['kaggle_ref']==ref for row in reader):
            csv.DictWriter(stream,fieldnames=reader.fieldnames).writerow(dict(
                id=name,purpose='C1-187, thiết kế độ chính xác ở cỡ mẫu C1-186',
                configuration='CPU v1, 10.000 lượt theo bài, 200 pilot ngoài × 500 lượt trong',
                commit='Worker r2 '+R2_WORKER_PIN+', C1-186 541cd94dc9',dataset='DEV_FIT 28/17 bài và metadata VAL C1-186',
                key_result=observation,gpu_hours=0,claim_id='C3,H-C1',n_sources=28 if state=='COMPLETE' else '',
                kaggle_ref=ref,result_path=path))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('submit','collect'));p.add_argument('owner');p.add_argument('name')
    p.add_argument('--c1-187',action='store_true',help='Use C1-186 row intersections and verify the design independently')
    a=p.parse_args()
    if a.action=='submit':
        spec=amended_design(a.owner,a.name) if a.c1_187 else specification()
        worker='sonic_val_precision_k4_v35.py' if a.c1_187 else 'sonic_val_precision_v35.py'
        submit(a.owner,a.name,program(Path('src/lanes/c3')/worker,spec,'val_design'),timeout=1800)
    elif a.c1_187:
        publish_amended_design(a.owner,a.name)
    else:
        collect(a.owner,a.name,{'matched_precision.csv','localisation_scenarios.csv','result.json'},'val_design',OUT/'sonic_val_v35'/a.name,include_failed=True)
