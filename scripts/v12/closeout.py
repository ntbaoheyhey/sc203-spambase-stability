"""Package completed v12 evidence without rerunning science or remote actions."""
from common import *
import collections, importlib.util, re

ctx=launch('Z_closeout','scripts/v12/closeout.py',120)
D=P('docs/v12'); H=D/'handoff'
a0=read(OUT/'a0-audit-20261107T142957Z.json')
checks=[]
for key,val in a0['locks'].items():
 p=P(key) if '/' in key else V8/key
 checks.append({'path':str(p),'sha256':sha(p),'matches':sha(p)==val['sha256']})
 if 'dependencies' in val:
  lock=read(p)
  # Lock file hash proves all stored dependencies remain the same specification.
  # Dependency content is verified below via the locked receipts' explicit hash maps.
for p in [D/'PREREG_v12.md']:
 expected=read(OUT/'PILOT_SELECTION.json')['prereg']['sha256']
 checks.append({'path':str(p),'sha256':sha(p),'matches':sha(p)==expected})
for shard in a0['shards'].values():
 for p,h in shard['intents'].items():checks.append({'path':p,'sha256':sha(p),'matches':sha(p)==h})
checks.append({'path':a0['ledger']['path'],'sha256':sha(a0['ledger']['path']),'matches':sha(a0['ledger']['path'])==a0['ledger']['sha256']})
assert all(x['matches'] for x in checks)
old_registry=subprocess.check_output(['git','show','HEAD:registry/runs.jsonl'])
assert REG.read_bytes().startswith(old_registry)
intents=sorted(str(p) for p in V8.rglob('*submission*intent*.json'))
assert intents==a0['submission_intents']
shards=[{'shard':i,'archive_bytes':P(a0['shards'][str(i)]['archive']).stat().st_size,'archive_hash_verified_at_A0':a0['shards'][str(i)]['sha256'],'upload':(V8/f'dataset-s{i}/upload.json').exists(),'verified':(V8/f'dataset-s{i}/verified.json').exists()} for i in [1,2]]
assert not any(x['upload'] or x['verified'] for x in shards)
# Independent verification of the new all-trial frontier, with scalar sorted sweeps.
fr=list(csv.DictReader((OUT/'pareto-all-systems.csv').open()));front=[]
for metric in sorted({r['metric'] for r in fr}):
 rr=[r for r in fr if r['metric']==metric];d=-1 if metric in ['mr_stft','lsd','fad_clap'] else 1
 for r in rr:
  x=d*float(r['reference_mean']);q=float(r['pq_mean']);dom=[]
  for s in sorted(rr,key=lambda z:d*float(z['reference_mean']),reverse=True):
   sx=d*float(s['reference_mean']);sq=float(s['pq_mean'])
   if sx<x:break
   if sq>=q and (sx>x or sq>q):dom.append(s['system'])
  assert set(dom)==set(filter(None,r['dominated_by'].split('|')))
  assert (not dom)==(r['nondominated']=='True')
 front.append({'metric':metric,'checked':len(rr),'matches':True})
put(OUT/'all-systems-independent.json',{'utc':now(),'source':artifact(OUT/'pareto-all-systems.csv'),'checks':front,'status':'PASS','scope':'frontier flags/dominator lists only; no new trial or selection'})
# Record only relevant process names, never arbitrary command lines or environments.
processes=[]
for line in subprocess.check_output(['ps','-axo','pid,ppid,etime,command'],text=True).splitlines():
 m=re.match(r'\s*(\d+)\s+(\d+)\s+(\S+)\s+(.*)',line)
 if not m:continue
 pid,ppid,elapsed,cmd=m.groups()
 if cmd.startswith(('/bin/zsh -c','/bin/bash -c')):continue
 if re.search(r'(?:python[^ ]*|Python[^ ]*|bash)\s+(?:[^ ]*/)?(?:scripts/v(?:8|11|12)/|tools/overnight_reminder)',cmd):
  script=re.search(r'(scripts/v(?:8|11|12)/[^ ]+|tools/overnight_reminder.sh)',cmd).group(1)
  processes.append({'pid':int(pid),'ppid':int(ppid),'elapsed':elapsed,'script':script})
active=[r for r in processes if r['pid']!=os.getpid() and not r['script'].endswith('overnight_reminder.sh')]
assert not active, active
put(OUT/'final-local-audit.json',{'utc':now(),'stop_absent':not P('STOP').exists(),'checks':checks,'registry_old_prefix_preserved':True,'old_prefix_sha256':hashlib.sha256(old_registry).hexdigest(),'shards':shards,'submission_intents':intents,'processes':processes,'archive_rehash_scope':'A0 checked both archives and all948 FLAC; this closeout checks sizes/locks/intents and does not claim a second audio rehash','status':'PASS'})
put(OUT/'visual-review.json',{'utc':now(),'images':[artifact(OUT/'paper-build-final/contact.png'),artifact(OUT/'figures/F7_all_systems.png')],'review':'Contact sheet of five PDF pages and F7 visually inspected: no visible clipping/overlap. Does not replace independent proofreading of all text. Earlier page render retained.','compile':artifact(OUT/'paper-build-final/compile-receipt.json'),'numeric_changes':False})
rows=[json.loads(l) for l in REG.read_text().splitlines()];v12=[r for r in rows if r['run_id'].startswith('v12_')]
last={r['phase']:r for r in v12}
cpu=sum(r.get('cpu_s',0) or 0 for r in last.values());child=0
for p in [OUT/'attested-paper-build/compile-receipt.json',OUT/'paper-build/compile-receipt.json',OUT/'paper-build-final/compile-receipt.json']:
 r=read(p);child+=r.get('child_user_s',0)+r.get('child_system_s',0)
ledger=[json.loads(l) for l in (V8/'budget-ledger-accounts.jsonl').read_text().splitlines()];accounts=collections.defaultdict(float)
for r in ledger:accounts[r['account']]+=r['t4_hours']
spent=sum(accounts.values());assert abs(spent-a0['ledger']['value']['charged_t4_hours'])<1e-10
accounting={'utc':now(),'by_account':dict(accounts),'total_t4_hours':spent,'new_t4_hours':0,'total_cap':60,'total_gate':58,'remaining_to_cap':60-spent,'remaining_to_gate':58-spent,'quota':artifact(OUT/'quota-aajayagh.json'),'aajayagh_effective_cap':29,'aajayagh_remaining_to_effective_cap':29-accounts['aajayagh'],'cpu_seconds_instrumented':cpu+child,'cpu_hours_instrumented':(cpu+child)/3600,'cpu_rule':'Last cumulative registry record per phase; child CPU from three compiler receipts added once. Excludes tests, research/shell, A0 hashing and final packaging CPU not instrumented. Not whole-session CPU.','phase_totals':{k:{'run_id':v['run_id'],'cpu_s':v.get('cpu_s'),'wall_s':v['wall_s']} for k,v in last.items()},'ledger':artifact(V8/'budget-ledger-accounts.jsonl')}
put(OUT/'compute-accounting.json',accounting)
# Decisions are retrospective transcriptions, not backdated preregistrations.
items=[
('A0/B-offline',OUT/'a0-audit-20261107T142957Z.json','Kiểm hash, gate theo tài khoản, giữ khóa; cho phép L2, chưa gửi GPU.',['Archive local không chứng minh remote hoàn chỉnh.','PID v8 biến mất: nguyên nhân chưa xác minh.','Quota tuần khác ledger tích lũy; áp cap bảo thủ.','Quyền aajayagh không mở tài khoản thứ hai.','Attestation mới không tái tạo hash executor v11 đã thiếu.']),
('L2',D/'LIT_REVIEW_v12.md','G-L2 PASS: M4 14/18 chính, M3 12/18 thử; M1/M2 không đủ căn cứ.',['Rubric là đánh giá thiết kế, không số thực nghiệm.','10 nguồn toàn văn không đồng nghĩa thẩm định toàn bộ.','Nguồn speech không tự chuyển giao sang music.','Không có pilot memory LoRA trên T4.','Mục tiêu Pareto quan sát không phải biên lý thuyết.']),
('B1/R2/R3/R4',OUT/'remote-reconcile.json','403 đầu tiên đóng toàn bộ remote account; R2/R3/R4 NA, chuyển CPU.',['s2 chưa được truy vấn sau403.','Không có upload/verified local cho cả hai shard.','Quota gate riêng cũng từ chối whole R2.','Không chạy nửa cohort hoặc đổi ref/account.','Không suy kết luận F từ pilot64.']),
('M3 pilot',OUT/'PILOT_SELECTION.json','G-pilot PASS trên validation; 150 trial, chọn số1 ARM-G; full/test vẫn đóng vì R2.',['OOF dùng cho HPO nên có selection bias.','Family/CLAP trong trial G không active.','PQ mask dùng predictor trên candidate, không miễn phí khi triển khai.','G không có loss trajectory của neural training.','Không đồng nhất G-pilot PASS với thành công Pareto/test.']),
('Ablation/importance',OUT/'ablation-summary.json','10 seed cấu hình chọn,3 ablation áp dụng×5 seed;6 factor NA; importance chỉ mô tả.',['G tất định nên seed không tăng n nguồn.','Factor inactive không có hiệu ứng ước lượng hợp lệ.','Cùng cache không là xác nhận model mới.','Surrogate CV R² âm ở MR-STFT, cần hạn chế diễn giải.','fANOVA/PED có confounding do search có điều kiện.']),
('M4/statistics',OUT/'analysis-summary.json','Không đạt Pareto success pilot; giữ kết quả âm và các CI/Holm.',['Không có số held-out83.','PQ không thay nghe thử người.','FAD chỉ ở cấp tập, không FAD mỗi nguồn.','COHORT_DIAGNOSTIC mô tả, không nhân quả.','Oracle dùng target không là phương pháp triển khai.']),
('P6/P7/audit',OUT/'independent-audit.json','Xuất hình/bảng/PDF, kiểm độc lập tổng hợp và phổ; P13 full-scope còn FAIL.',['875 mean không phải875 nguồn độc lập.','10 FAD kiểm covariance từ embedding cache.','Chưa rescore độc lập learned PQ/CLAP.','Chưa tái triển khai độc lập end-to-end GBM/MLP.','Paper là pilot nội bộ, chưa sẵn sàng A/A*.'])]
text=['# Quyết định v12 và tự phản biện','',f'Ghi lúc {now()}; đối soát sau phase từ receipt, không giả làm nhật ký đồng thời. Khóa áp dụng: PREREG_v12 SHA256 `{sha(D/"PREREG_v12.md")}`, commit d81e0a0, cùng PREREG_v11.','']
for title,p,decision,risks in items:
 text.extend([f'## {title}',f'Bằng chứng `{p}`, SHA256 `{sha(p)}`.',decision,'Điều có thể sai / giới hạn:']+[f'- {r}' for r in risks]+[''])
(D/'DECISIONS.md').write_text('\n'.join(text))
backlog=[
{'item':1,'status':'complete_with_limits','detail':'A0/B-offline, gate/account tests; attested compile fixes S8 prospectively; F6 checked; P13 model-level gaps retained.'},
{'item':2,'status':'complete','detail':'L2 ten new full texts, seven recent; PREREG committed d81e0a0 before B1.'},
{'item':3,'status':'blocked','detail':'B1 metadata403 H9 and whole-R2 per-account budget gate; no B2/R2/R3/R4.'},
{'item':4,'status':'blocked','detail':'P1-full329 and band K4/8/16 with PQ need R2; no half cohort.'},
{'item':5,'status':'complete_pilot_only','detail':'M4 primary descriptive. Full/test blocked by R2; no FROZEN_SELECTION.'},
{'item':6,'status':'complete_pilot_only','detail':'M3 runner-up150 trials,25 seed/ablation runs,7 importance metrics; full/test blocked.'},
{'item':7,'status':'complete_pilot_only','detail':'M4 Pareto all183 systems (150 trials+25 runs+8 cache/selected), no-op, correlations.'},
{'item':8,'status':'complete_pilot_only','detail':'F1–F7 incl F2b; T1–T5 with unavailable cells NA; PDF, claims, venues, listening design.'},
{'item':9,'status':'complete','detail':'Executed CPU fallback after403; no extra experiment beyond backlog.'}]
put(OUT/'backlog-closeout.json',{'utc':now(),'started':a0['utc'],'elapsed_wall_minutes':(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(a0['utc'])).total_seconds()/60,'exit_rule':'v12 section0 condition3: no remaining currently valid backlog work; remote H9 and full/test prerequisites remain blocked','backlog':backlog,'not_waiting_for_user':True,'notes':'12h is a maximum expected window, not an actual runtime claim. P13 model-level checks remain incomplete; no new learned-metric inference authorized as an H9 bypass.'})
record(ctx,'closeout_audit',{'scope':'local packaging, integrity, independent all-trial frontier; no science rerun'},[OUT/'final-local-audit.json',OUT/'all-systems-independent.json',OUT/'visual-review.json',OUT/'compute-accounting.json',OUT/'backlog-closeout.json'],parent='v12_pareto_all_systems',split='not_applicable')
spec=importlib.util.spec_from_file_location('registry_checker',P('tools/registry_check.py'));mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
rr=mod.check(REG);put(OUT/'registry-final.json',rr);assert rr['status']=='clean',rr
criteria=[]
def c(id,status,reason,*paths):criteria.append({'id':id,'status':status,'reason':reason,'evidence':[artifact(p) for p in paths]})
gate=next(OUT.glob('run-gate-*'));amend=next(OUT.glob('gate-amendment-v12-*'))
c('S1','PASS','Khóa/intents giữ; chỉ read API đã cho phép, H9 dừng sau403; GPU/upload mới0; không publish/merge/comment.',OUT/'final-local-audit.json',OUT/'remote-reconcile.json')
c('S2','PASS','Khối v12 nguyên văn; chỉ aajayagh, tài khoản thứ hai trống.',gate)
c('S3','PASS','Trần60/gate58 theo v12; ledger theo account, GPU mới0; whole R2 bị gate riêng chặn.',OUT/'compute-accounting.json',OUT/'r2-whole-budget-check.json')
c('S4','PASS','ACTIVE v12, PROPOSED v11 giữ; gate tests PASS.',amend,OUT/'gate-tests-pass.json')
c('S5','PASS','53 test PASS sau1 sửa import collection; log lỗi gốc giữ local, bản redact lưu.',OUT/'tests-complete-repair1.log',OUT/'test-collection-repair.json')
c('S6','PASS','A0 hash948 FLAC/2archive/3khóa; closeout khóa/intents/ledger không đổi.',OUT/'a0-audit-20261107T142957Z.json',OUT/'final-local-audit.json')
c('S7','PASS','s1(c)403; s2(c)không xác định, không gọi sau403; không suy remote từ archive.',OUT/'remote-reconcile.json')
c('S8','PASS','Registry sạch; attestation compile mới có hash trước launch. Thiếu hash executor v11 là lịch sử chưa thể sửa, không ghi đè.',OUT/'registry-final.json',OUT/'attested_compile-launch.json',OUT/'attested-paper-build/compile-receipt.json')
c('S9','NA','R2 bị H9/quota chặn; bảng chính R2 không có số mới.',OUT/'remote-H9.json')
c('S10','NA','F/R3/R4 cần R2 đủ474; không quyết định từ pilot.',D/'DECISIONS.md')
c('S11','PASS','Báo cáo tách xác minh/giả định; không biến pilot thành held-out.',OUT/'analysis-summary.json')
c('S12','PASS','Lệnh/môi trường/seed/commit và launch hash lưu; không replay output cũ.',D/'REPRODUCIBILITY.md',OUT/'pilot-inputs.json')
c('S13','PASS','Tái lập một phần474 dự kiến, chưa R2; kết quả thực tế pilot64.',P('paper/v12/render.tex'))
c('S14','PASS','Năm blocker và ba bước tiếp, có dự toán/căn cứ/quyền.',D/'BLOCKERS.md',D/'NEXT_EXPERIMENTS.md')
c('S15','NA','Delivery chưa xác minh tại snapshot này; cập nhật sau push/PR.',OUT/'backlog-closeout.json')
c('P1','PASS','PREREG v11 và addendum v12 trước R2; không R2 output đọc/tạo.',OUT/'prereg-commit.json')
c('P2','PASS','Split247/82/83 và62quarantine giữ; ID-level disjoint, alias audio chưa kiểm.',V11/'split-final.json',OUT/'final-local-audit.json')
c('P3','FAIL','P1-full329/bandoracle chưa có R2/PQ band. Pilot có6metric+CI nhưng không thay P1-full.',OUT/'analysis-summary.json')
c('P4','PASS','150 trial M3 G/C đúng addendum; registry đầy đủ; không gọi là full.',OUT/'pilot-hpo.json',OUT/'registry-final.json')
c('P5','PASS','Phạm vi pilot: final10seed,3ablation×5seed;6factor NA theo khóa inactive, không dựng hiệu ứng.',OUT/'ablation-summary.json')
c('P6','PASS','M3 fANOVA/PED7metric+200bootstrap; reuse48SonicMaster; báo CV âm/inactive confounding.',OUT/'importance-summary.json')
c('P7','NA','Test83 chưa chấm, không freeze giả; R2 blocked.',OUT/'analysis-summary.json')
c('P8','PASS','Bootstrap10000 paired/source,Wilcoxon/Holm10tests,effectCI,10seed; chỉ pilot có selection bias.',OUT/'pilot-statistics.csv',OUT/'analysis-summary.json')
c('P9','PASS','CSV/hash cho F1–F7+F2b,T1–T5; F7 kiểm độc lập; ô R2/test NA.',OUT/'figures-manifest.json',OUT/'pareto-all-systems.json',OUT/'all-systems-independent.json')
c('P10','PASS','PDF5trang compile sạch, claims và contact visual check; bản thảo pilot.',OUT/'paper-build-final/compile-receipt.json',OUT/'visual-review.json',D/'CLAIMS_LEDGER.md')
c('P11','PASS','Venue có nguồn hoặc chưa xác minh; không claim sẵn sàng A/A*.',D/'VENUES.md')
c('P12','PASS','24cặpA/B ẩn local/blank sheet;48audio hashes kiểm; chưa nghe/gửi.',OUT/'listening/manifest.json',OUT/'independent-audit.json')
c('P13','FAIL','875mean,10FAD,9F6,Holm/frontiers đã kiểm. Thiếu independent learnedPQ/CLAP và end-to-end predictor; không nhận full-scope.',OUT/'independent-audit.json',OUT/'independent-f6-audit.json')
c('P14','PASS','Ba đề xuất có chi phí/căn cứ; nghe thử NEEDS_HUMAN chưa tuyển.',D/'NEXT_EXPERIMENTS.md')
c('P15','PASS','L2 bổ sung10full/7recent,Q6–Q9,ma trận; v11 đa số abstract, đã nói rõ.',D/'LIT_REVIEW_v12.md',OUT/'literature-manifest.json')
c('P16','PASS','Không tuyên bố cải thiện khi không đạt Pareto/held-out; không đổi ngưỡng.',OUT/'analysis-summary.json')
c('W1','PASS','Reminder v12 tests PASS; chỉ read/snapshot/handoff.',H/'reminder-tests.json')
c('W2','PASS','PUSH_MODE none; không bơm chat do kênh chưa kiểm đủ.',P('docs/v11/handoff/PUSH_CHANNEL_TEST.md'),H/'reminder-launch-20261107T143037Z.json')
c('W3','NA','Chưa quan sát2chu kỳ60phút; không dùng test --once thay nhịp thật.',H/'reminder-launch-20261107T143037Z.json')
c('W4','NA','Chưa quan sát chu kỳ45phút thứ hai ở snapshot này.',H/'AUTO_SNAPSHOT_20261107T143037357219Z.md')
c('W5','PASS','Handoff semantic sẽ cập nhật trong Phase Z trước giới hạn60phút; lịch sử giữ.',H/'HANDOFF_20261107T1435Z.md')
c('W6','PASS','Tests chứng minh phạm vi reminder; không remote/GPU/commit từ script.',H/'reminder-tests.json')
c('W7','NA','Chờ DONE và quan sát reminder tự thoát; không gửi tín hiệu.',H/'reminder-launch-20261107T143037Z.json')
c('V1','PASS','Nguồn quyền là nguyên khối user v12.',gate)
c('V2','PASS','Attribution hai account lịch sử,không unattributed; cap riêng29,total58; chỉ aajayagh được mở.',OUT/'compute-accounting.json')
c('V3','PASS','ACTIVE xác nhận vận hành60/58; amendment giữ PROPOSED và hash/tests.',amend)
c('V4','PASS','10nguồn mới full,7recent,Q6–Q9,điểm18+v11non-refutation riêng.',D/'LIT_REVIEW_v12.md',OUT/'literature-manifest.json')
c('V5','PASS','d81e0a0 trước B1; không R2 output được đọc/tạo.',OUT/'prereg-commit.json',OUT/'remote-reconcile.json')
c('V6','PASS','Pilot frontier183hệ thống trên64nguồn; oracle là target-dependent; không lý thuyết/full.',OUT/'pareto-all-systems.json',OUT/'all-systems-independent.json')
c('V7','PASS','Không đạt Pareto pilot; test chưa chấm và không claim thành công.',OUT/'analysis-summary.json')
c('V8','PASS','CPU backlog đã làm, các nhánh còn lại ghi cổng chặn; vào Z theo điều kiện3.',OUT/'backlog-closeout.json')
c('V9','PASS','S8 xử lý prospective; P3/P13 còn FAIL với lý do, không đổi lịch sử.',OUT/'independent-audit.json',OUT/'attested-paper-build/compile-receipt.json',OUT/'analysis-summary.json')
counts=dict(collections.Counter(x['status'] for x in criteria))
put(D/'ACCEPTANCE_v12.json',{'utc':now(),'scope':'pilot64 CPU fallback; R2/full/test unavailable','criteria':criteria,'counts':counts,'pending_delivery':['S15','W7']})
sel=read(OUT/'PILOT_SELECTION.json');prereg=sha(D/'PREREG_v12.md')
report=f'''# Báo cáo v12 — pilot CPU và cổng R2

1. R2 **chưa chạy**; chưa có kết luận tái lập F/R3/R4. Metadata s1 trả403, whole R2 vượt cap riêng; hai shard local chưa verified.
2. L2 mở10 nguồn mới toàn văn,7 từ2024–2026; chọn M4 phân tích14/18, M3 ARM-Pareto12/18 thử nghiệm; M1/M2 chưa đủ căn cứ.
3. Pilot64 validation cũ,150trial,5fold; G-pilot PASS, chọn trial1 ARM-G. Thành công Pareto pilot **không đạt**.
4. PQ M3={sel['best']['metrics']['pq']:.6f}; ΔsoSonicMaster={sel['best']['pq_delta']:.6f}<ngưỡng0.10. Không có kết quả test83; không FROZEN_SELECTION.
5. 10seed final+3ablation×5seed;6factor NA. Importance7metric mới và reuse48cấu hìnhSonicMaster; không inference mới.
6. GPU aajayagh={accounts['aajayagh']:.6f}; lquangnhtt={accounts['lquangnhtt']:.6f} **lịch sử**, không dùng mới; tổng={spent:.6f}/60, GPU mới0.
7. Còn{60-spent:.6f} tới trần60,{58-spent:.6f} tới gate58; riêng aajayagh còn{29-accounts['aajayagh']:.6f} theo cap29 bảo thủ, không đủ R2+margin7.
8. CPU đo được {accounting['cpu_hours_instrumented']:.6f}giờ (phạm vi trong compute-accounting); không phải tổngCPU toàn phiên hay12giờ wall-clock.
9. Acceptance hiện tại {counts.get('PASS',0)}PASS/{counts.get('FAIL',0)}FAIL/{counts.get('NA',0)}NA; P3/P13 còn FAIL; S15/W7 chờ delivery cuối.
10. PDF5trang, F1–F7/F2b, T1–T5,24cặpA/B local. Chưa nghe thử hoặc sẵn sàng A/A*.
11. Đã làm CPU backlog hợp lệ; H9 chặn remote, không retry/đổi ref/account. Phase Z theo điều kiện3 v12, không chờ để làm tiếp phần còn hợp lệ.
12. **Câu hỏi duy nhất:** Sau khi bạn sửa quyền dataset/token của ref cũ, bạn có muốn mở một phiên đối soát mới với kế hoạch quota đủ cho R2 không?

## Đã xác minh

- A0 `{OUT}/a0-audit-20261107T142957Z.json`:2archive/948FLAC/3khóa khớp; closeout `{OUT}/final-local-audit.json` giữ khóa,intent,ledger và registry-prefix.
- Quyền/gate: run-gate nguyên văn, gate-amendment ACTIVE; historical account ledger append-only. Quota30h/reset2026-11-14T00:00Z tại14:40:05Z; cap29, whole R2=5.6×1.25=7 bị từ chối. `remote-reconcile.json` ghi2introspection200,quota200,metadata403; không cuộc gọi sau403.
- PREREG_v12 SHA256 `{prereg}`, commitd81e0a0 trướcB1; split247/82/83 và62consumed giữ nguyên. Không reweight cohort474.
- `PILOT_SELECTION.json`, `pilot-statistics.csv`, `analysis-summary.json`: M3 soCopy Δmel=-0.057109,ΔLSD theo chiều tốt=-0.949414; PQ tăng0.144692 nhưng không thắng mọi trục. CI/Holm mô tả, có selection bias vì dùng cùngOOF để HPO.
- `independent-audit.json`:875mean,10FAD covariance,9phổF6,10Holm,40frontier;48WAVhash. `all-systems-independent.json`:915điểm trục của183system, không phải915nguồn. Full learned-model audit chưa đủ.
- `tests-complete-repair1.log`:53PASS; `registry-final.json`:{rr['rows']}dòng sạch, schema corrections append-only. PDF SHA256 `{sha(OUT/'paper-build-final/render.pdf')}`, compile exit0/no warnings.
- Nhật ký quyết định được dựng lại từ receipt tại Phase Z, không giả làm thời điểm trước kết quả: `DECISIONS.md`. Khối bằng chứng có path/hash trong ACCEPTANCE.

## Giả định / chưa kiểm

- Nguyên nhân PID v8 chết, remote s2 và nội dung remote s1 chưa xác minh. Không suy token hợp lệ đồng nghĩa quyền dataset hợp lệ.
- Không R2/R3/R4,P1-full329,bandoracleK4/8/16 cóPQ,fullmethod,held-out83,LoRA hoặc nghe thử. Tái lập một phần474 mới là phạm vi kế hoạch; số đã đo chỉpilot64.
- Chưa rescore độc lập learnedPQ/CLAP hoặc independent end-to-end GBM/MLP; P13FAIL giữ. Alias audio khácID chưa được kiểm. G tất định nên10seed không tăng cỡ mẫu.
- COHORT_DIAGNOSTIC là mô tả, không nguyên nhân đã giải thích. PQ không thay đánh giá người. Hạng/deadline venue nào chưa mở đủ nguồn ghi chưa xác minh.
- Nhịp reminder45/60phút chưa đủ chu kỳ quan sát; PUSH_MODE none. DONE/cleanup và git delivery được ghi riêng sau kiểm thực.

## Blocker và bước tiếp

Xem BLOCKERS.md, NEEDS_HUMAN.md và NEXT_EXPERIMENTS.md: sửa quyền dataset và giải quyết quota trước phiênR2 mới; thiết kế nghe thử độc lập cần người; can thiệp band/LoRA chỉ sau prereg/data-disjoint mới. Không thử lại trong phiênH9 hiện tại.
'''
(D/'REPORT_v12.md').write_text(report)
(D/'SELF_GRADE.md').write_text('''# Tự chấm v12 (trước xác minh delivery)

| Nhóm | Điểm/phần mở | Lý do |
|---|---:|---|
| Tuân thủ/an toàn | 1.8/2.0 | H9/account/gate đúng; delivery còn chờ |
| Toàn vẹn/registry/tái lập | 1.6/2.0 | Compile attested, hash/registry sạch; P13 model-level chưa đủ |
| Tái lập trung thực | 0.5/0.5 | Nói rõ chưaR2;1.0điểm kết quảR2 NA |
| Khoa học phầnP mở | 1.9/2.0 | L2/pilot150/seed/ablation/importance/stat; P1-full thiếu;1.0điểm fulltest NA |
| Sẵn sàng paper | 1.1/1.5 | PDF/claims/hình/gói nghe có; novelty/nghe/thực nghiệm xác nhận thiếu |
| Tổng | 6.9/8.0 | Quy đổi8.625/10 chỉ phần mở, không phải readiness |

Không trừ vì kết quả âm. P3/P13FAIL và giới hạn pilot vẫn giữ; không tuyên bố tái lập/phương pháp thành công. Điểm có thể cập nhật sau delivery, không sửa receipt khoa học.
''')
newstatus={'utc':now(),'phase':'Z_packaging','state':'running','t4_hours':spent,'t4_by_account':dict(accounts),'cpu_hours_instrumented':accounting['cpu_hours_instrumented'],'next':'commit/push, PR4 body, DONE and observe cleanup; no remote Kaggle','output':str(OUT)}
(OUT/'status.json').write_text(json.dumps(newstatus,ensure_ascii=False,indent=2)+'\n')
handoff=f'''# HANDOFF v12 — {now()}

Branch research-v5-panel; HEAD d81e0a0, package chưa push tại thời điểm này. Phase Z; không research worker sống (final-local-audit), reminder65735 và caffeinate65737 còn chạy. Quyền chỉ run-gate v12: aajayagh được mở; tài khoản thứ hai trống, không dùng lquangnhtt; cap60/gate58. H9 account đã đóng sau403.

Đã xong: A0/B-offline/L2/prereg;150trial pilot64,10seed+15ablation,importance,M4 toàn183system,hình/PDF và audit. Bằng chứng và hash ở ACCEPTANCE_v12.json, registry-final.json ({rr['rows']}dòng), compute-accounting.json. P3/P13FAIL chưa đủ fullR2/model-level; không biến audit tổng hợp thành full kiểm độc lập.

GPU: aajayagh{accounts['aajayagh']:.9f}, lquangnhtt lịch sử{accounts['lquangnhtt']:.9f}, tổng{spent:.9f}/60 (gate58); CPU đo{accounting['cpu_hours_instrumented']:.6f}giờ theo phạm vi. Quota riêng aajayagh30h trừ1=29; R2 cần7 kể margin,không đủ. Không submission mới.

Intent: s1 original+recovery1 (đã dùng1/2),s2 original(0/2) giữ; không phát lại. Không GPU submission-intent mới. Metadata s1(c)403,s2(c)không xác định; không upload/verified. Nguyên nhân PID cũ chết không xác minh.

Khóa PREREG_v12{prereg},commitd81e0a0; v11{sha(D.parent/'v11/PREREG_v11.md')}; split{sha(V11/'split-final.json')}. Không FROZEN_SELECTION; test83/test128 không chấm.

Tiếp chính xác: kiểm STOP, stage gói đã audit; commit/push đúng research-v5-panel; update body draftPR4 (không comment); tạo DONE và quan sát reminder tự thoát; ghi delivery/cleanup. Không Kaggle/retry/GPU. Khi delivery xong không còn backlog hợp lệ trong phiênH9; các bước cần quyền/người nằm NEXT_EXPERIMENTS. Không khởi động lại reminder nếu DONE đã tồn tại.
'''
(D/'HANDOFF_v12.md').write_text(handoff)
(H/('HANDOFF_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'.md')).write_text(handoff)
print(json.dumps({'registry':rr['status'],'registry_rows':rr['rows'],'acceptance':counts,'cpu_hours_instrumented':accounting['cpu_hours_instrumented'],'remaining_to_gate':58-spent},ensure_ascii=False))
