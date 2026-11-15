"""Private per-listener K1 ABX and MUSHRA-lite kits, keys outside each ZIP."""
import json
from pathlib import Path
import random
import shutil
import time


def main(spec):
    assert Path('/kaggle/input').exists()
    import soundfile as sf
    from metric_runtime import sha
    from kit import build
    started=time.perf_counter();out=Path('k1-kits');out.mkdir()
    gen=[p for p in Path('/kaggle/input').rglob('k1-inference/result.json') if sha(p)==spec['inference_sha256']]
    stage=[p for p in Path('/kaggle/input').rglob('k1-stage/result.json') if sha(p)==spec['stage_sha256']]
    assert len(gen)==len(stage)==1
    generated=json.loads(gen[0].read_text());staged=json.loads(stage[0].read_text())
    exports={r['item_id']:r for r in generated['rows']};items=[];hashes=[]
    scratch=Path('/kaggle/temp/k1-kit-audio');scratch.mkdir()
    for item in staged['rows']:
        files={}
        for arm in ['C','X','S_on','S_off','S_fix']:
            if arm in ['C','X']:path=stage[0].parent/item[arm+'_file'];expected=item[arm+'_sha256']
            else:pin=exports[item['id']]['arms'][arm];path=gen[0].parent/pin['file'];expected=pin['sha256']
            assert sha(path)==expected
            wave,sr=sf.read(path,always_2d=True,dtype='float64');assert sr==44100 and wave.shape==(1323000,2)
            # One common valid support prevents the 46 ms pad from revealing an arm.
            path2=scratch/(item['id']+'-'+arm+'.wav');sf.write(path2,wave[:1320960],sr,subtype='FLOAT')
            files[arm]=str(path2);hashes.append(dict(item_id=item['id'],arm=arm,parent_sha256=expected,kit_input_sha256=sha(path2),valid_frames=1320960))
        items.append(dict(id='ABX-'+item['id'],mode='ABX',versions={k:files[k] for k in ['S_on','S_off']},pair=['S_on','S_off'],
            region=[20,1320960/44100],prompt=item['prompt'],degradation=item['group']))
        if item['variant_stratum']=='single':
            items.append(dict(id='MUSHRA-'+item['id'],mode='MUSHRA-lite',versions=files,reference='C',anchor='X',
                region=[20,1320960/44100],prompt=item['prompt'],degradation=item['group']))
    assert len(items)==36 and sum(r['mode']=='ABX' for r in items)==24
    kits=[]
    for index,listener in enumerate(['R1','R2','R3']):
        kit_id='v25-K1-'+listener;public=out/kit_id;key=out/'private-keys'/(kit_id+'.json')
        ordered=list(items);random.Random(20261114+index).shuffle(ordered)
        result=build(dict(kit_id=kit_id,listener=listener,seed=20261114+index,dry_run=False,items=ordered),public,key)
        (public/'HUONG_DAN.txt').write_text('K1: 24 ABX +12 MUSHRA-lite, khoảng20 phút.\n'
            'Mở index.html offline bằng Chrome; kiểm dry-run T4 trước.\n'
            'Vùng mặc định20–29.954s là support thật chung. Âm lượng đã match; giữ volume thiết bị cố định.\n'
            'ABX: chọn X giống A hay B. MUSHRA-lite: so các lựa chọn với REF và chấm0–100.\n'
            'Export CSV rồi lưu vào /Users/bao/Documents/ChatGPT/sc203/labels_v24/v25/.\n'
            'Không mở private-keys hoặc thư mục plots trước khi nộp; không thảo luận lựa chọn trước khi mọi người nộp.\n')
        archive=Path(shutil.make_archive(str(out/kit_id),'zip',root_dir=public))
        import zipfile
        with zipfile.ZipFile(archive) as z:assert not any('key' in n.lower() for n in z.namelist())
        kits.append(dict(listener=listener,zip_file=str(archive.relative_to(out)),sha256=sha(archive),bytes=archive.stat().st_size,n_abx=24,n_mushra=12,
            key_file=str(key.relative_to(out)),key_sha256=sha(key),n_audio=result['audio_files']))
        print('K1_KIT_READY',listener,archive.stat().st_size,flush=True)
    (out/'input_hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
    result=dict(status='COMPLETE_K1_PRIVATE_KITS',kits=kits,n_items=36,inference_sha256=spec['inference_sha256'],
        stage_sha256=spec['stage_sha256'],wall_s=time.perf_counter()-started,gpu_h=0,
        listening_support_frames=1320960,manual_T4_acceptance='PENDING_R1',labels_received=False)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
