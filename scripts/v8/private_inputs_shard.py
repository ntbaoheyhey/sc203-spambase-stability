"""Create or reconcile exactly one personal private input dataset."""
import os,zipfile,argparse
from pathlib import Path
from sonic_refine.common import read_json,write_json,sha,now
from sonic_panel.kaggle_accounts import authenticate
OUT=Path('outputs/v8_20261107T051659Z')
def main(index):
    assert index in [1,2]
    folder=OUT/f'dataset-s{index}';payload=folder/'payload'
    assert not Path('STOP').exists()
    check=read_json(OUT/f'inputs/verification-s{index}.json');assert check['status']=='verified'
    assert read_json(OUT/'original-clap-download.json')['status']=='verified'
    payload.mkdir(parents=True,exist_ok=True);archive=payload/'SC203_v8_inputs.bin';build=folder/'build.json'
    if not build.exists():
        assert not archive.exists()
        files=dict(check['files']);files['630k-audioset-best.pt']=read_json(OUT/'original-clap-pin.json')['sha256']
        with zipfile.ZipFile(archive.with_suffix('.part'),'w',zipfile.ZIP_STORED,allowZip64=True) as z:
            for name,h in sorted(files.items()):
                p=OUT/'inputs'/name;assert sha(p)==h;z.write(p,name)
        archive.with_suffix('.part').replace(archive)
        write_json(build,{'utc':now(),'sha256':sha(archive),'bytes':archive.stat().st_size,'files':files})
        write_json(payload/'dataset-metadata.json',{'id':f'aajayagh/sc203-v8-inputs-20261107-s{index}','title':f'SC203 v8 inputs 20261107 s{index}','licenses':[{'name':'other'}],'description':'Private research inputs. SonicMasterDataset pinned revision; original source licenses apply. CLAP checkpoint from LAION. No sharing.'})
    b=read_json(build);assert sha(archive)==b['sha256']
    api=authenticate('aajayagh');ref=f'aajayagh/sc203-v8-inputs-20261107-s{index}'
    if not (folder/'upload.json').exists():
        if (folder/'upload-intent.json').exists():
            status=api.dataset_status(ref);write_json(folder/'upload.json',{'utc':now(),'reconciled_status':status})
        else:
            write_json(folder/'upload-intent.json',{'utc':now(),'dataset':ref,'public':False,'build_sha256':sha(build)})
            response=api.dataset_create_new(str(payload),public=False,quiet=True,convert_to_csv=False)
            if response.error:raise RuntimeError('Dataset creation rejected; reconcile before retry')
            write_json(folder/'upload.json',{'utc':now(),'response':response.to_dict()})
    status=api.dataset_status(ref)
    if status!='ready':print({'status':status,'next':'reconcile metadata when ready'},flush=True);return
    info=read_json(api.dataset_metadata(ref,str(folder/'remote')));info=info.get('info',info)
    assert info['isPrivate'] and info['ownerUser']+'/'+info['datasetSlug']==ref
    files=api.dataset_list_files(ref,page_size=100).to_dict()['datasetFiles']
    assert {x['name']:x['totalBytes'] for x in files}=={'SC203_v8_inputs.bin':b['bytes']}
    if not (folder/'verified.json').exists():write_json(folder/'verified.json',{'utc':now(),'status':'verified_private','dataset':ref,'build_sha256':sha(build),'sha256':b['sha256'],'bytes':b['bytes'],'scope':'Local SHA256, remote owner/privacy/inventory. Remote transport must verify content SHA256 before inference.'})
    print({'status':'verified_private','dataset':ref},flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--index',type=int,required=True);a=p.parse_args();main(a.index)
