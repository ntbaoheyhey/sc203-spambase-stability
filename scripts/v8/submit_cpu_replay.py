"""Submit one private CPU-only independent replay after shard hash collection."""
import argparse,base64,io,subprocess,zipfile
from pathlib import Path
from sonic_refine.common import read_json,write_json,sha,now
from sonic_panel.kaggle_accounts import authenticate
OUT=Path('outputs/v8_20261107T051659Z')
OLD=Path('outputs/v5_panel_20261106T025157Z')

def main(index,push):
    assert not Path('STOP').exists()
    parent=OUT/f'r2-s{index}';folder=parent/'cpu-replay';folder.mkdir(parents=True,exist_ok=True)
    if (folder/'submission-intent.json').exists():raise ValueError('Reconcile existing CPU submission; no duplicate')
    collection=read_json(parent/'collection.json');evidence=Path(collection['evidence'])
    if not (evidence/'completion.json').exists():raise ValueError('Incomplete GPU shard; preserve before deciding resume')
    spec=read_json(evidence/'spec.json');selection=read_json(OUT/'r2-replay-selection.json')
    files=[Path(x) for x in subprocess.check_output(['git','ls-files'],text=True).splitlines() if x.startswith(('src/sonic_refine/','src/sonic_panel/','vendor/sonicmaster/'))]
    files+=list(Path('src/sonic_v8').glob('*.py'))
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED) as z:
        for p in files:z.write(p,str(p))
        z.write(OUT/'r2-replay-selection.json','selection.json')
    (folder/'bundle.zip').write_bytes(stream.getvalue())
    source=Path('scripts/v8/kaggle_cpu_replay.py').read_text()
    asset=OLD/'b1/assets-status/outputs'/OLD.name/'b1/offline-assets/manifest.json'
    values={'__BUNDLE__':base64.b64encode(stream.getvalue()).decode(),'__BUNDLE_SHA__':sha(folder/'bundle.zip'),'__OUT_REL__':str(folder/'result'),'__ASSET_SHA__':sha(asset),'__INPUT_SHA__':read_json(OUT/f'dataset-s{index}/verified.json')['sha256'],'__SPEC_SHA__':sha(evidence/'spec.json'),'__EVIDENCE_MANIFEST_SHA__':sha(evidence/'artifact-manifest.json')}
    for k,v in values.items():source=source.replace(k,v)
    compile(source,'run.py','exec');(folder/'run.py').write_text(source)
    ref=f'aajayagh/sc203-v8-replay-20261107-s{index}'
    kernel=read_json(parent/'identity-verified.json')['kernel']
    meta={'id':ref,'title':f'SC203 v8 replay 20261107 s{index}','code_file':'run.py','language':'python','kernel_type':'script','is_private':True,'enable_gpu':False,'enable_internet':False,'dataset_sources':[read_json(OUT/f'dataset-s{index}/verified.json')['dataset']],'kernel_sources':['aajayagh/sc203-v5-offline-assets-20261106-a1',kernel],'competition_sources':[]}
    write_json(folder/'kernel-metadata.json',meta)
    write_json(folder/'build.json',{'utc':now(),'script_sha256':sha(folder/'run.py'),'sources':{str(p):sha(p) for p in files},'selection_sha256':sha(OUT/'r2-replay-selection.json'),'spec_sha256':sha(evidence/'spec.json'),'gpu_enabled':False})
    if not push:return
    api=authenticate('aajayagh')
    write_json(folder/'submission-intent.json',{'utc':now(),'kernel':ref,'script_sha256':sha(folder/'run.py'),'gpu_enabled':False})
    response=api.kernels_push(str(folder),timeout='7200')
    write_json(folder/'submission.json',{'utc':now(),'response':response.to_dict()})
    actual='/'.join(response.to_dict()['url'].split('/')[-2:]);assert actual.split('/')[0]=='aajayagh'
    remote=folder/'remote';api.kernels_pull(actual,str(remote),metadata=True);m=read_json(remote/'kernel-metadata.json')
    assert m['is_private'] and not m['enable_gpu'] and not m['enable_internet']
    assert sorted(m['dataset_sources'])==sorted(meta['dataset_sources']) and sorted(m['kernel_sources'])==sorted(meta['kernel_sources'])
    assert sha(remote/m['code_file'])==sha(folder/'run.py')
    write_json(folder/'identity-verified.json',{'utc':now(),'kernel':actual,'status':'verified_private_cpu_offline','script_sha256':sha(folder/'run.py')})
    print({'kernel':actual,'status':api.kernels_status(actual).status.name},flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--index',type=int,required=True);p.add_argument('--push',action='store_true');a=p.parse_args();main(a.index,a.push)
