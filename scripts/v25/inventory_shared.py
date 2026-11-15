"""Supplement explicit shared views without persisting foreign resource names."""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import ALLOWED, authenticate
from kagglesdk.kernels.types.kernels_api_service import ApiListKernelsRequest, KernelsListViewType
from kagglesdk.datasets.types.dataset_api_service import ApiListDatasetsRequest, DatasetSelectionGroup

account=sys.argv[1]; api=authenticate(account)
target=Path('outputs/v25/provenance')/(account+'_inventory.json')
data=json.loads(target.read_text())
aliases={'lquangnhtt/boost-speed-evaluation','lquangnhtt/audio-triplet-chunk','tietietie/triplet-chunk','tietietie/evaluation-boost','tietietie/boost-v4'}
pattern=re.compile(r'sc203|sonicmaster|sonicboost|sonic[- ]boost',re.I)
for kind,group in [('kernels',KernelsListViewType.COLLABORATION),
    ('datasets',DatasetSelectionGroup.DATASET_SELECTION_GROUP_USER_SHARED_WITH_ME)]:
    kept=dropped=0; seen={r['ref'] for r in data[kind]}
    view=dict(kind=kind,group=group.name,observed_utc=datetime.now(timezone.utc).isoformat())
    try:
        for page in range(1,101):
            with api.build_kaggle_client() as client:
                if kind=='kernels':
                    request=ApiListKernelsRequest(); request.group=group; request.page=page;request.page_size=100
                    rows=client.kernels.kernels_api_client.list_kernels(request).kernels or []
                else:
                    request=ApiListDatasetsRequest();request.group=group;request.page=page
                    rows=client.datasets.dataset_api_client.list_datasets(request).datasets or []
            for row in rows:
                ref=getattr(row,'ref','') or '';title=getattr(row,'title','') or ''
                allowed=ref.split('/')[0] in ALLOWED and (pattern.search(ref+' '+title) or ref in aliases) and 'zaic' not in (ref+' '+title).lower()
                if not allowed:
                    dropped+=1;continue
                kept+=1
                if ref not in seen:
                    data[kind].append(dict(ref=ref,title=title,private=getattr(row,'is_private',None),version=getattr(row,'current_version_number',None)))
                    seen.add(ref)
            if not rows:break
        else:raise RuntimeError('Incomplete pagination')
        view.update(status='COMPLETE',pages=page,kept=kept,dropped_out_of_scope=dropped)
    except Exception as error:
        view.update(status='ENDPOINT_ERROR',error_type=type(error).__name__,http_status=getattr(error,'status',None),kept=kept,dropped_out_of_scope=dropped)
    data['views']=[r for r in data['views'] if not (r['kind']==kind and r['group']==group.name)]+[view]
    print(account,kind,view['status'],kept,dropped,flush=True)
data['shared_view_note']='Explicit COLLABORATION and USER_SHARED_WITH_ME attempted this session; see views for results. Endpoint errors do not imply zero shared resources.'
for kind in ['kernels','datasets']:
    data[kind+'_coverage']=dict(owned=sum(r['ref'].split('/')[0]==account for r in data[kind]),shared_group_owner=sum(r['ref'].split('/')[0]!=account for r in data[kind]))
data['status']='LISTINGS_WITH_EXPLICIT_SHARED_ATTEMPTS'
target.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
