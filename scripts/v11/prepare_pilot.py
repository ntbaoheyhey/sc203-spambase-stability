"""Metadata-only split and immutable continuation receipt; no metric reads."""
import collections, datetime as dt, hashlib, json, pathlib, subprocess
P = pathlib.Path
OUT = P('outputs/v11_20261107T134644Z')
def sha(p): return hashlib.sha256(P(p).read_bytes()).hexdigest()
def put(p, value):
    with P(p).open('x') as f: json.dump(value, f, ensure_ascii=False, indent=2); f.write('\n')
def rows(p): return [json.loads(x) for x in P(p).read_text().splitlines() if x]
if __name__ == '__main__':
    assert not P('STOP').exists()
    v5 = P('outputs/v5_panel_20261106T025157Z/b1')
    paths = [P('outputs/v8_20261107T051659Z/r2-manifest.jsonl'), v5/'validation-manifest.jsonl', v5/'heldout-manifest.jsonl']
    cohort, val, old = map(rows, paths)
    ids = [set(r['source_id'] for r in x) for x in (cohort,val,old)]
    assert len(cohort)==len(ids[0])==474 and len(val)==len(ids[1])==64 and len(old)==len(ids[2])==128
    excluded = ids[1] | ids[2]
    groups = collections.defaultdict(list)
    for r in cohort:
        if r['source_id'] not in excluded: groups[(r['group'],tuple(sorted(r['specifics'])))].append(r)
    split = []
    for group, rs in sorted(groups.items()):
        rs.sort(key=lambda r: hashlib.sha256((r['source_id']+'sc203-v11').encode()).hexdigest())
        n = len(rs); nt = int(.6*n); nv = int(.2*n)
        for i,r in enumerate(rs): split.append({**r,'v11_split':'train' if i<nt else 'val' if i<nt+nv else 'test'})
    split += [{**r,'v11_split':'quarantine_consumed'} for r in cohort if r['source_id'] in excluded]
    pilot = []
    for group in sorted({r['group'] for r in val}):
        rs=sorted((r for r in val if r['group']==group),key=lambda r:sha_bytes(r['source_id']) if False else hashlib.sha256((r['source_id']+'sc203-v11').encode()).hexdigest())
        pilot += [{**r,'fold':i%5} for i,r in enumerate(rs)]
    put(OUT/'split-metadata.json',{'inputs':{str(p):sha(p) for p in paths},'cohort':474,'overlap_v5_validation':sorted(ids[0]&ids[1]),'overlap_consumed_test':sorted(ids[0]&ids[2]),'rule':'hash(source_id + sc203-v11), stratified by group and sorted specifics; floor 60/20, residual test; consumed sources quarantined for all P splits, R2 unchanged','counts':dict(collections.Counter(r['v11_split'] for r in split)),'attribute_counts':{s:dict(collections.Counter(r['group']+':'+a for r in split if r['v11_split']==s for a in r['specifics'])) for s in ['train','val','test']},'small_test_group_rule':'individual attributes n<8 reported under parent group; if parent n<8, Other; descriptive only','rows':split,'pilot_folds':pilot})
    stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    ps=subprocess.check_output(['ps','-p','52964','-o','pid=,etime=,comm='],text=True).strip()
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    text=f'''# RESUME {stamp}
Đã đọc v11, v11b, HANDOFF và AUTO_SNAPSHOT; snapshot mới hơn handoff, đã đối chiếu log/receipt.
Đã xác minh: branch research-v5-panel, HEAD {head}; không STOP; reminder PID 52964 sống ({ps.split()[1]} elapsed). Không khởi động lại reminder.
Gate gốc: mọi ô trống → KHÔNG; không Kaggle API/upload/GPU/recovery. Ledger local 23.693539570463336; gate cũ 60/58 chỉ được PROPOSED.
Bằng chứng A0: a0-audit-20261107T134644Z.json SHA256 {sha(OUT/'a0-audit-20261107T134644Z.json')}; tests-20261107T1354Z.log SHA256 {sha(OUT/'tests-20261107T1354Z.log')} ghi 36 passed.
Không submission-intent R2 theo A0; upload-intent s1/s2 và recovery-1 s1 còn nguyên, không gửi lại.
Giả định/chưa kiểm: nguyên nhân process lịch sử biến mất; remote dataset; nhịp 45/60 phút; lợi ích ARM.
Bước tiếp: khóa PREREG/split, chạy pilot CPU trên 64 validation; không đọc metric test 128 hoặc R2.
'''
    P(f'docs/v11/handoff/RESUME_{stamp}.md').write_text(text)
    print(json.dumps({'overlap_val':len(ids[0]&ids[1]),'overlap_old_test':len(ids[0]&ids[2]),'counts':dict(collections.Counter(r['v11_split'] for r in split))}))
