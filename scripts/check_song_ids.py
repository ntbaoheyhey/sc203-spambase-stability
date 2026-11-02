"""Report missing IDs as UNVERIFIABLE, never as disjoint empty sets."""
import csv,json
from pathlib import Path

root=Path('results/v2/song-ids-20261102');rows=list(csv.DictReader((root/'pilot_clip_to_song.csv').open()))
missing=[r['clip_id'] for r in rows if not r['song_id'] or r['verified']!='True']
validation={r['song_id'] for r in rows if r['split']=='validation' and r['song_id'] and r['verified']=='True'}
test={r['song_id'] for r in rows if r['split']=='test' and r['song_id'] and r['verified']=='True'}
result={'status':'FAIL' if missing or not validation or not test or validation&test else 'PASS',
    'missing_clip_song_ids':missing,'validated_validation_song_count':len(validation),'validated_test_song_count':len(test),
    'observed_overlap_ids':sorted(validation&test) if not missing else None,
    'reason':'Missing original song provenance; empty sets do not prove no overlap' if missing else 'Exact official song IDs compared',
    'confirmation_test_allowed':False,'command':'python scripts/check_song_ids.py'}
(root/'split_check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));raise SystemExit(1 if result['status']=='FAIL' else 0)
