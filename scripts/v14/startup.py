"""Khởi tạo v14; không đọc khóa bí mật, không gọi API/GPU."""
import datetime as dt, hashlib, json, os, subprocess
from pathlib import Path
now=dt.datetime.now(dt.timezone.utc); stamp=now.strftime('%Y%m%dT%H%M%SZ')
out=Path('outputs')/('v14_'+stamp); out.mkdir()
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,d):
 with Path(p).open('x') as f: json.dump(d,f,ensure_ascii=False,indent=2); f.write('\n')
def git(*a): return subprocess.check_output(['git',*a],text=True).strip()
assert not Path('STOP').exists()
assert git('branch','--show-current')=='research-v5-panel'
subprocess.run(['git','merge-base','--is-ancestor','eb63c7c','HEAD'],check=True)
# Attachment path is provided at launch, never copied into an artifact.
import sys
request=Path(sys.argv[1]).read_text(); block=request.split('```',2)[1].strip('\n')
Path('docs/v14/OUTPUT').write_text(str(out)+'\n')
Path('docs/v14/PROMPT_v14.md').write_text(request)
locks={'docs/v11/PREREG_v11.md':'5771de80a3870902e44db1c7fd21214ae5510e6652b2266bbf8fce81ce709232','docs/v12/PREREG_v12.md':'fc2502d78cfba18952fc8c4a9fee93f12da9a2d5d57e93d3ed30973d9f680359','outputs/v11_20261107T134644Z/split-final.json':'7ea91bab684e62cedd53aaba3063a2f6aeb0ab69b3bdc9395e72e3a783f7b022'}
checked=[{'path':p,'expected':v,'actual':sha(p),'pass':sha(p)==v} for p,v in locks.items()]
write(out/('run-gate-'+stamp+'.json'),{'utc':now.isoformat(),'confirmation_block_verbatim':block,'pid':os.getpid(),'script':'scripts/v14/startup.py','script_sha256_at_launch':sha(__file__),'head':git('rev-parse','HEAD'),'ancestor_eb63c7c':True,'stop':False,'locks':checked,'remote_head_verified':'eb63c7c6c8f3dea32624eed4dcd62737ebb33d96','remote_pr':{'number':4,'draft':True,'open':True,'merged':False},'starting_state_discrepancy':'Local v13 commit 041d0e2 exists; three uncommitted registry rows and two untracked receipts preserved. Remote remains eb63c7c. v14 wins.','opening_t4_by_account':{'aajayagh':22.236671548,'lquangnhtt':1.456868023},'opening_total_t4_hours':23.693539570463336,'deadline_utc':'2026-11-08T15:00:00Z','new_gpu_submissions':0})
assert all(c['pass'] for c in checked)
write(out/'inherited-local-state.json',{'utc':now.isoformat(),'registry_sha256':sha('registry/runs.jsonl'),'registry_rows':len(Path('registry/runs.jsonl').read_text().splitlines()),'preserve_uncommitted_registry':True,'note':'One inherited uncommitted row contains a local absolute path. Do not stage original registry until a compliant route exists; preserve all bytes. v14 uses a linked append-only segment.','git_status':git('status','--short')})
# Graceful handoff: the existing v13 reminder observes its own DONE, no signal.
p=Path('docs/v13/handoff/DONE')
if not p.exists():p.write_text('Chuyển quyền nhắc việc sang v14; không phải hoàn tất nghiên cứu. '+now.isoformat()+'\n')
# Keep old DONE evidence; do not move registry-pinned artifacts.
old=Path('docs/v12/handoff/DONE')
pinned={a['path'] for l in Path('registry/runs.jsonl').read_text().splitlines() for r in [json.loads(l)] for a in r.get('artifacts',[])+r.get('metrics',[])}
if old.exists() and str(old) not in pinned:old.rename(old.with_name('DONE_v12_'+stamp))
Path('docs/v14/HANDOFF_v14.md').write_text(f"""# Bàn giao ngữ nghĩa v14 — đang thực hiện

UTC: {now.isoformat()}. HEAD bắt đầu: {git('rev-parse','HEAD')}.

## Verified — Đã xác minh

Ba khóa v11/v12/split khớp SHA256. Không có STOP. Local có commit v13 041d0e2; remote PR #4 vẫn tại eb63c7c, draft/open/unmerged. Không gọi Kaggle, không upload/GPU mới. Registry local có ba dòng v13 chưa commit; giữ nguyên, một dòng có đường dẫn tuyệt đối nên chưa đưa registry local lên Git.

Ledger kế thừa: aajayagh 22,236671548; lquangnhtt 1,456868023; tổng chính xác trong ledger 23,693539570463336/60 T4-giờ, gate 58. Quota mới chưa đọc. Intent kế thừa: s1 original + recovery1; s2 original; chưa có submission GPU local (cần đối chiếu lại toàn bộ intent trước hành động).

Reminder v13 được yêu cầu tự thoát qua DONE; chưa khẳng định đã thoát. Run-gate: `{out}/run-gate-{stamp}.json`.

## Assumed — Chưa xác minh

Nguyên nhân 403 là token mặc định chưa được chứng minh. Bản đồ v13 cho thấy bearer SC203 riêng, không có kaggle.json; cần kiểm tra helper cũ và quyền sở hữu trước khi coi điều kiện H9 thay đổi. Kết quả khoa học kế thừa cần trỏ đúng receipt trước báo cáo mới.

## Bước tiếp theo chính xác

Kiểm tra reminder cũ đã tự thoát; mở hỗ trợ v14, kiểm thử và chạy duy nhất một reminder dưới caffeinate. Hoàn tất WS1.1–1.2 qua bằng chứng supersede v13 và scanner. Đối chiếu TOKEN_MAP, helper token cũ; khóa PREREG_v14 trước mọi kết quả R2/R2-alt/near-duplicate. Tiếp tục backlog đến 08/11/2026 22:00 Việt Nam hoặc STOP.
""")
print(json.dumps({'output':str(out),'locks':'PASS','head':git('rev-parse','HEAD')},ensure_ascii=False))
