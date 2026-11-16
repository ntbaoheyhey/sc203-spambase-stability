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


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    budget=load();states=Counter(json.loads(p.read_text())['status'] for p in budget['paths'])
    summaries={};origins={}
    for path in sorted(Path('outputs/v25/jobs').glob('a-analysis-*/manifest.json')):
        manifest=json.loads(path.read_text());result=path.parent/'collected/a-analysis/result.json'
        if manifest['status']!='COMPLETE' or not result.exists():continue
        data=verified(result,manifest)
        assert data['official_split']=='train' and not data['fresh_test_accessed'] and not data['selection']
        for cid in data['complete_configs']:
            p=result.parent/(cid+'.json');summary=verified(p,manifest)
            assert summary['n_sources']==64
            if cid in summaries:assert summaries[cid]['absolute']==summary['absolute']
            summaries[cid]=summary;origins[cid]=str(p)
    joint=sum(cid.startswith('J') for cid in summaries)
    lines=['# Phase A — tiến độ và số mô tả đã kiểm',
        '',f'Cập nhật {datetime.now(timezone.utc).isoformat()}. Đã kiểm allocation: {dict(states)}. '
        f'Đã phân tích {len(summaries)} cấu hình đủ64TRAINsources; joint={joint}/40. '
        'Chưa chọn cấu hình tốt nhất; chưa có method WIN hoặc kết luận nhân quả.',
        '', '## Hợp đồng giữ nguyên',
        '62configs×64official-TRAIN nguồn source-disjoint;22OFAT gồm O00 và40joint. '
        'Matrix SHA `ab9b615d6fd2691b95ad6d7b53ae5415207a03074d463f2e5da421d74877f1fb`. '
        'EXACT FP32 là reference; pinned CPU FP32 evaluator, T8 NOT ADOPTED. '
        'Inference chỉ haiowner đã cóAinputs; metadata analysis được chép private sang ownerCPU trống, không retry audio staging sáuowner.',
        '',f'Reservation bảo thủ hiện **{budget["total_cap_quota_hours"]}/32Kaggle quota-hours**, '
        'gồm pilot/failures/smoke/repair; không phải actual spend. Manifest giữfreshquota trước/sau vàphạmvi accountdelta. '
        'Pilot4đãchấm khớp duy nhấtO00 bằngparams/item/waveformSHA; O01là5steps. '
        'Reuse-score-r1 SUPERSEDED_PRE_SUBMIT; r2 chấm32O01–08cònthiếu, không inference hoặc chấm lại4O00.',
        '', '## Số mô tả đã tính trên Kaggle',
        'CI95% paired-sourcebootstrap10.000scalar/2.000FAD; chưa điều chỉnh multiplicity, không phải WIN gate. '
        'FAD set-level hữu hạn n; bootstrap không loại bias. Mỗi hàng gồm64TRAINsources.',
        '', '| Config | PQ [CI95] | ViSQOL [CI95] | FAD [CI95] | Bằng chứng |',
        '|---|---|---|---|---|']
    def interval(value):return f'{value["mean"]:.6f} [{value["ci95"][0]:.6f}; {value["ci95"][1]:.6f}]'
    for cid,summary in sorted(summaries.items()):
        v=summary['absolute']['output']
        lines.append(f'| {cid} | {interval(v["pq"])} | {interval(v["visqol"])} | {interval(v["fad"])} | `{origins[cid]}` |')
    lines+=['','## Cổng phân tích còn thiếu',
        f'- O00 đủ64 tronganalysis: {"có" if "O00" in summaries else "chưa có"}; chưa OFAT vsO00 vàseed0–4noise floor đầy đủ.',
        f'- fANOVA/PED-ANOVA pending, n joint={joint}/40. Không fit importance từpartialjoint.',
        '- Runtime từngconfig làoutcome; coverage và bảng measurementwall đã kiểm nằm ở mục runtime bên dưới; không suy sessionthroughput từ latency.',
        '- H-A1–H-A7 chưa đủevidence; nhánh cần detector ghi INCONCLUSIVE khi tai chưavalidated. Không dùng TEST/192đểfit.',
        '', '## Dụng cụ đã kiểm và bước tiếp',
        'A-stats6/6PASS; identity8/8PASS gồm ambiguous-match rejection; importance7/7PASS trênKaggle '
        '(9.483965825s, Optuna4.5.0/sklearn1.7.2/numpy2.2.6/scipy1.15.3). '
        'Fixture PASS kiểm dụng cụ, không phải importance thực. Sourcehash nằm trongmanifest tươngứng.',
        '', 'Khóa fullimportance: categorical levels nguyênmatrix;40configs là40trials; RF64/depth64/seed20261116; '
        'LOOCV theo config, baseline mean39; chỉ diễn giải nếu MSE vàMAE đều tốt hơnbaseline, khôngtune. '
        'PED top25% gồm ties, globalspace vàdirection đúngoutcome; lưu raw/normalized riêng. '
        'Seedfloor=95thpercentile của10absolute paired-source mean differences giữa5seeds. '
        'Effect dướiseedfloor ghi chưa phát hiện vượtseednoise, khôngequivalence.',
        '', 'R1cutoff:19/11/2026 18:00VN. Kết quả saucutoff làaddendum cóngày; khôngsửaim lặng. '
        'Phương pháp vànguồn: `docs/v25/learn/{A,A_FINAL}.md`; hypotheses:`docs/v25/HYPOTHESES.md`. '
        'Giả định chưa kiểm: surrogate đủ predictive vàcácknob tạoeffect vượtseednoise.']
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
        lines+=['',f'Đã kiểm {len(data["complete_configs"])}/62 configs đủ64TRAIN, {data["n_rows"]} timing rows. '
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
