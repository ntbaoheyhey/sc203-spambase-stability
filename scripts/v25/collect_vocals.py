"""Hash-check and reconcile completed T6 metadata; no audio analysis."""
import csv
from collections import Counter
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path

rows=[];results=[];pending=[]
for path in sorted(Path('outputs/v25/jobs').glob('t6-vocals-*-r*/manifest.json')):
    manifest=json.loads(path.read_text());base=path.parent/'collected/v25-vocals'
    if manifest['status']!='COMPLETE' or not (base/'result.json').exists():
        pending.append(manifest['kernel_ref']);continue
    result=json.loads((base/'result.json').read_text())
    assert result['status']=='COMPLETE_VOCAL_LABELS'
    assert hashlib.sha256((base/'vocal_labels.csv').read_bytes()).hexdigest()==result['labels_sha256']
    table=list(csv.DictReader((base/'vocal_labels.csv').open()))
    assert len(table)==result['n_sources']
    expected={r['source_id']:r for r in manifest['inputs']}
    assert set(expected)=={r['source_id'] for r in table}
    for row in table:
        assert row['clean_sha256']==expected[row['source_id']]['sha256']
        row['job_ref']=manifest['kernel_ref']
    rows+=table;results.append(result)
assert len(rows)==len({r['source_id'] for r in rows}), 'Overlapping source jobs'
assert len(rows)<=1000
with Path('outputs/v25/vocal_labels.csv').open('w',newline='') as stream:
    writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader()
    writer.writerows(sorted(rows,key=lambda r:r['source_id']))
counts=Counter(r['vocal_class'] for r in rows)
report=f'''# T6 — nhãn vocal/no-vocal

Cập nhật UTC: {datetime.now(timezone.utc).isoformat()}. **{len(rows)}/1000 nguồn test**, {len(results)}/5 job đã thu và kiểm hash. T6 chưa DONE: còn train sources và mọi job chưa hoàn tất.

| Nhãn quy tắc | Số nguồn |
|---|---:|
| vocal | {counts['vocal']} |
| no_vocal | {counts['no_vocal']} |
| ambiguous | {counts['ambiguous']} |

Rule khóa ở `docs/v24/VOCAL_LABELS.md`, Demucs 4.0.1/htdemucs FP32, shifts=0, overlap=.25. Mỗi job chạy 4 synthetic tests trước separation; tất cả job đã thu PASS. CSV `outputs/v25/vocal_labels.csv` có SHA256 clean/stem, ref riêng tư và provenance theo source. Ambiguous giữ nguyên; đây là nhãn thuật toán để phân tầng, chưa phải ground truth người nghe.

Tổng thời gian GPU được cấp: {sum(r['gpu_h'] for r in results):.6f} T4-h; thời gian một GPU thực sự chạy separation: {sum(r['active_gpu_h'] for r in results):.6f} h. Worker hiện chỉ dùng một trong hai T4; không gộp hai cách tính. Audio/stems vẫn ở Kaggle private, Mac chỉ thu metadata.

Đang chờ: {', '.join(pending) if pending else 'không còn job test; tiếp tục cohort train'}.
'''
Path('docs/v25/T6_VOCAL_LABELS.md').write_text(report)
print(json.dumps(dict(n_sources=len(rows),distribution=counts,pending=pending)))
