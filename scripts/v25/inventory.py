"""SC203 owned/shared listings; reject foreign metadata before retaining it."""
import json,re,sys
from datetime import datetime,timezone
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import ALLOWED,authenticate
account=sys.argv[1];assert account in ALLOWED
api=authenticate(account)
from kagglesdk.kernels.types.kernels_api_service import ApiListKernelsRequest,KernelsListViewType
from kagglesdk.datasets.types.dataset_api_service import ApiListDatasetsRequest,DatasetSelectionGroup
pattern=re.compile(r'sc203|sonicmaster|sonicboost|sonic[- ]boost',re.I)
aliases={'lquangnhtt/boost-speed-evaluation','lquangnhtt/audio-triplet-chunk','tietietie/triplet-chunk','tietietie/evaluation-boost','tietietie/boost-v4'}
target=Path('outputs/v25/provenance')/(account+'_inventory.json')
previous=json.loads(target.read_text()) if target.exists() else {}
result={'account':account,'observed_utc':datetime.now(timezone.utc).isoformat(),'quota':previous.get('quota'),'quota_reused_from_utc':previous.get('observed_utc'),'kernels':[],'datasets':[],'views':[],'new_submissions':0}
for kind,groups in [('kernels',[KernelsListViewType.PROFILE]),('datasets',[DatasetSelectionGroup.DATASET_SELECTION_GROUP_MY])]:
 seen=set()
 for group in groups:
  kept=dropped=0
  for page in range(1,101):
   with api.build_kaggle_client() as client:
    if kind=='kernels':
     req=ApiListKernelsRequest();req.group=group;req.page=page;req.page_size=100
     rows=client.kernels.kernels_api_client.list_kernels(req).kernels or []
    else:
     req=ApiListDatasetsRequest();req.group=group;req.page=page
     rows=client.datasets.dataset_api_client.list_datasets(req).datasets or []
   for row in rows:
    ref=getattr(row,'ref','') or '';title=getattr(row,'title','') or ''
    in_scope=ref.split('/')[0] in ALLOWED and (pattern.search(ref+' '+title) or ref in aliases) and 'zaic' not in (ref+' '+title).lower()
    if not in_scope:dropped+=1;continue
    kept+=1
    if ref in seen:continue
    seen.add(ref)
    result[kind].append({'ref':ref,'title':title,'private':getattr(row,'is_private',None),'version':getattr(row,'current_version_number',None)})
   if not rows:break
  else:raise RuntimeError('Incomplete pagination')
  result['views'].append({'kind':kind,'group':group.name,'pages':page,'kept':kept,'dropped_out_of_scope':dropped})
  print(account,kind,group.name,'kept',kept,'dropped',dropped,flush=True)
result['status']='COMPLETE_PROFILE_AND_MY_LISTINGS'
result['shared_view_note']='COLLABORATION endpoint trả HTTP 500; PROFILE/MY được phân trang hết và giữ cả owner khác trong tám tài khoản (shared). Không mở resource ngoài SC203.'
for kind in ['kernels','datasets']:
 result[kind+'_coverage']={'owned':sum(r['ref'].split('/')[0]==account for r in result[kind]),'shared_group_owner':sum(r['ref'].split('/')[0]!=account for r in result[kind])}
target.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print(account,'complete',len(result['kernels']),len(result['datasets']),flush=True)
