"""Choose owner-local W5 execution routes from sealed identities only."""
from collections import defaultdict
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
from prepare_ear_pair import sha


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    bp=Path('outputs/v25/provenance/w5_asset_bindings_v2.json')
    ip=Path('outputs/v25/cohorts/w5_inventory.json')
    note=Path('docs/v25/learn/W5_TRANSPORT.md')
    data=json.loads(bp.read_text());inventory=json.loads(ip.read_text())
    targets={};sources={};nitems=0;nbindings=0
    for cohort,items in data['cohorts'].items():
        grouped=defaultdict(list)
        for item,row in sorted(items.items()):
            assert item==row['item_id'] and row['official_split']=='train'
            grouped[row['source_id']].append(row)
        assert set(grouped)==set(inventory['cohorts'][cohort]['eligible_sources'])
        assert not set(grouped)&set(inventory['protected_reserve_sources']+inventory['calibration_sources'])
        for sid,rows in sorted(grouped.items()):
            assert len(rows)==7 and len({r['item_id'] for r in rows})==7
            owners={r['arms']['S']['kernel_ref'].split('/')[0] for r in rows}
            assert len(owners)==1,'S owners differ within source: '+sid
            owner=owners.pop();assert owner in ['aajayagh','lquangnhtt','mnhcutephoomaique','tietietie','vientaifjs','sirvesta128','cementtttt','tnpham1710']
            target=targets.setdefault(owner,dict(sources=[],items=[],native_pins={},transfer_pins={}))
            target['sources'].append(sid);canonical={}
            for arm in ['C','Cv']:
                aliases=[r['arms'][arm] for r in rows]
                assert len({r['sha256'] for r in aliases})==1
                canonical[arm]=min(aliases,key=lambda p:(not p['kernel_ref'].startswith(owner+'/'),p['kernel_ref'],p['path']))
            for row in rows:
                route=dict(cohort=cohort,item_id=row['item_id'],source_id=sid,official_split='train',arms={})
                for arm in ['C','X','V','Cv','S']:
                    original=row['arms'][arm];pin=canonical.get(arm,original)
                    assert pin['sha256']==original['sha256'] and pin['frames']==original['frames']
                    assert pin['kernel_ref'].split('/')[1].startswith('sc203-')
                    relative=Path(pin['path']);assert not relative.is_absolute() and '..' not in relative.parts
                    key=hashlib.sha256((pin['kernel_ref']+'\n'+pin['path']).encode()).hexdigest()
                    remote=not pin['kernel_ref'].startswith(owner+'/')
                    bucket=target['transfer_pins'] if remote else target['native_pins']
                    dest='w5-assets/'+key+'.wav' if remote else pin['path']
                    record=dict(source_ref=pin['kernel_ref'],source_path=pin['path'],sha256=pin['sha256'],
                        frames=pin['frames'],path=dest,source_id=sid)
                    assert bucket.setdefault(key,record)==record
                    route['arms'][arm]=dict(pin_id=key,access='private_transfer_required' if remote else 'owner_local',
                        original_ref=original['kernel_ref'],original_path=original['path'],sha256=original['sha256'])
                    nbindings+=1
                target['items'].append(route);nitems+=1
            assert sid not in sources;sources[sid]=dict(cohort=cohort,owner=owner)
    assert len(sources)==154 and nitems==1078 and nbindings==5390
    output=dict(schema='sc203-v25-W5-routing-v1',utc=datetime.now(timezone.utc).isoformat(),
        status='ROUTING_ONLY_NOT_TRANSFERRED',n_sources=len(sources),n_items=nitems,n_bindings=nbindings,
        owners=targets,source_owner=sources,selection='S owner for all seven variants; canonical C/Cv prefers owner-local identical SHA',
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [bp,ip,note]],
        audio_accessed=False,quality_numbers_read=0,reserve_accessed=False,sharing_changes=False,
        adopted_pairs_required=True,detector_scoring_started=False)
    path=Path('outputs/v25/provenance/w5_routing.json');assert not path.exists(),'Do not overwrite a sealed routing plan'
    path.write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({owner:dict(sources=len(r['sources']),items=len(r['items']),native_files=len(r['native_pins']),
        transfer_files=len(r['transfer_pins'])) for owner,r in targets.items()}))


if __name__=='__main__':main()
