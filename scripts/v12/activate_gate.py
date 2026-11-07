from common import *
from budget import decide
ctx=launch('gate_activation','scripts/v12/activate_gate.py',60)
old=V8/'budget-ledger.json';b2=P(read(old)['source_ledger']);assert sha(b2)==read(old)['source_ledger_sha256'];b1=P(read(b2)['source_ledger']);assert sha(b1)==read(b2)['source_ledger_sha256'];b0=P(read(b1)['previous_ledger']);assert sha(b0)==read(b1)['previous_ledger_sha256']
items=[('B0',read(b0)['charged_t4_hours'],read(b0),b0),('B1',read(b1)['b1_charged_t4_hours'],read(b1),b1)]+[(k,v['charged_t4_hours'],v,b2) for k,v in read(b2)['attempts'].items()]
rows=[]
for key,h,r,source in items:
 account=r.get('account',r.get('kernel','/').split('/')[0]) or 'unattributed'
 # Attribution is receipt-level, not an unverified assumption from filenames.
 assert account in ('aajayagh','lquangnhtt','unattributed')
 rows.append({'entry_id':'historical_'+key,'utc':now(),'account':account,'t4_hours':h,'kind':'historical_attribution','evidence':artifact(source),'kernel':r.get('kernel'),'session_sha256':r.get('session_sha256'),'verification':'local ledger receipt identity; remote not rechecked'})
assert abs(sum(r['t4_hours'] for r in rows)-read(old)['charged_t4_hours'])<1e-10
ledger=V8/'budget-ledger-accounts.jsonl'
with ledger.open('x') as f:
 for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
inventory=[]
for p in sorted(P('scripts/v8').glob('*.py')):
 for n,line in enumerate(p.read_text().splitlines(),1):
  if any(w in line.lower() for w in ('budget','ledger','gate','cap','58','60')):inventory.append({'path':str(p),'line':n,'text':line.strip()})
files={str(p):{'before_sha256':sha(p),'after_sha256':sha(p),'changed':False} for p in P('scripts/v8').glob('*.py')}
files.update({str(p):{'before_sha256':None,'after_sha256':sha(p),'change':'new account gate, no scientific changes'} for p in [P('scripts/v12/budget.py'),P('scripts/v12/activate_gate.py')]})
r={'utc':now(),'status':'ACTIVE','reason':'người dùng nâng trần lên 60 vì có 2 tài khoản, tin nhắn 14:23:50Z; ô 1c trống nên chỉ aajayagh được phép','before_authorized':{'cap':36,'gate':34},'after_authorized':{'cap':60,'gate':58,'reserve':2},'operational_note':'Mã và ledger v8 vốn 60/58: đây là xác nhận vận hành, không phải thay số. Bản PROPOSED v11 giữ nguyên. Legacy launcher không được launch trực tiếp; mọi submission v12 phải qua budget.decide và H9 controller.','legacy_ledger':artifact(old),'account_extension':artifact(ledger),'account_totals':{a:sum(x['t4_hours'] for x in rows if x['account']==a) for a in sorted({x['account'] for x in rows})},'default_account_cap':28,'quota':'not yet read; fallback 28 applies','authorized_accounts':['aajayagh'],'unattributed_rule':'Count once total and against each account cap','files':files,'inventory':inventory,'test_status':'pending; no submission before tests PASS','locks':{str(p):sha(p) for p in V8.glob('*lock.json')}}
put(OUT/('gate-amendment-v12-'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'.json'),r)
record(ctx,'gate_activation',{'cap':60,'gate':58,'account_fallback_cap':28,'new_gpu':0},[ledger],split='not_applicable')
print(json.dumps(r['account_totals']))
