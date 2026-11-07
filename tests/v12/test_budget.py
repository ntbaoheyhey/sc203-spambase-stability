import importlib.util,pathlib
s=importlib.util.spec_from_file_location('budget',pathlib.Path('scripts/v12/budget.py'));b=importlib.util.module_from_spec(s);s.loader.exec_module(b)
def d(rows,**kw):
 args=dict(account='aajayagh',estimate=1,intent='new-unique',authorized_accounts=['aajayagh']);args.update(kw);return b.decide(rows,**args)
def test_total_gate():assert d([{'account':'aajayagh','t4_hours':20},{'account':'historical_other','t4_hours':37}])['reason']=='total_gate'
def test_account_cap():assert d([{'account':'aajayagh','t4_hours':27}])['reason']=='account_cap'
def test_missing_account():assert d([{'t4_hours':1}])['reason']=='missing_account'
def test_unattributed_is_shared_conservatively():
 rows=[{'account':'unattributed','t4_hours':27}]
 assert not d(rows)['allowed'];assert not d(rows,account='second',authorized_accounts=['second'])['allowed']
def test_exact_boundaries():assert d([{'account':'aajayagh','t4_hours':26.75}])['allowed']
def test_margin_and_pending():assert not d([{'account':'aajayagh','t4_hours':26.75}],outstanding=.1)['allowed']
def test_authorization_H9_intent():
 for kw in [dict(account='lquangnhtt'),dict(blocked_accounts=['aajayagh']),dict(intent=None)]:assert not d([],**kw)['allowed']
def test_invalid_numbers():
 for x in [-1,float('nan'),float('inf')]:assert not d([],estimate=x)['allowed']
def test_live_quota_reserve():assert not d([],remote_available=2)['allowed'];assert d([],remote_available=2.25)['allowed']
