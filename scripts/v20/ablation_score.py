"""Complete-source CPU scoring, reusing all prior sealed requests."""
import collections
import json
from pathlib import Path
import shutil
import subprocess
import time
import numpy as np
import soundfile as sf
from metric_runtime import Metrics, FRAMES, sha, write
from dev_worker import imported_cache
from ablation_metrics import Extras, all_metrics, import_extra, latent_distance
from sensitivity_worker import perturbations
from audit_metric_cache import snapshot, closeout


def inventory(pattern, key, value):
    result={}
    for path in Path('/kaggle/input').rglob(pattern):
        record=json.loads(path.read_text())
        ident=key(record)
        if ident in result:
            assert result[ident][1]==record, 'Conflicting input evidence'
        result[ident]=(path.parent,record)
    return result


def main(spec):
    start=time.monotonic();out=Path('ablation-scored');out.mkdir(exist_ok=False)
    assert all(r['official_split']=='train' for r in spec['rows'])
    imported=imported_cache();extra_imported=import_extra()
    imported_seals=snapshot()
    engine=Metrics(spec);extra=Extras(engine,spec)
    prepared={}
    for p in Path('/kaggle/input').rglob('prepared-audio/result.json'):
        summary=json.loads(p.read_text());assert summary['status']=='COMPLETE'
        for r in summary['rows']:
            if r['role'].startswith('dev-'):prepared[r['id']]=(p.parent/r['id'],r)
    original=inventory('generated/*/receipt.json',lambda r:r['id'],None)
    codec=inventory('codec-generated/*/receipt.json',lambda r:r['source_id'],None)
    ablated=inventory('ablation-generated/*/receipt.json',lambda r:r['source_id'],None)
    comparisons=inventory('codec-comparison/*/receipt.json',lambda r:r['source_id'],None)
    ms_cpu=inventory('codec-ms-cpu/*/receipt.json',lambda r:r['source_id'],None)
    grouped=collections.defaultdict(list)
    for r in spec['rows']:grouped[r['source_id']].append(r)
    ffmpeg=shutil.which('ffmpeg');assert ffmpeg
    write(out/'run-lock.json',dict(metric_binding=engine.binding,visqol=spec['visqol'],
        manifest_sha256=spec['manifest_sha256'],official_split='train',
        ffmpeg_sha256=sha(ffmpeg),ffmpeg_version=subprocess.check_output([ffmpeg,'-version'],text=True).splitlines()[0]))
    records=[];latents=[];sources=[]
    for source,rows in sorted(grouped.items()):
        assert len(rows)==7 and len({r['id'] for r in rows})==7
        folder=out/source;folder.mkdir()
        pp,pr=prepared[rows[0]['id']];cp=pp/'C.wav'
        assert sha(cp)==pr['hashes']['C']['wav_sha256']
        c,sr=sf.read(cp,always_2d=True);assert sr==44100 and c.shape==(1323000,2)
        c=c[:FRAMES];ref=folder/'reference.wav';sf.write(ref,c,44100,subtype='PCM_16')
        ap,ar=ablated[source];assert ar['clean_sha256']==sha(cp)
        cv,cr=codec[source];assert cr['input_sha256']==sha(cp)
        assert sha(cv/'Cv.wav')==cr['sha256']
        ec=np.load(ap/'EC.npy',allow_pickle=False);assert sha(ap/'EC.npy')==ar['latent_sha256']
        sample_records=[]
        def score(key,row,path,attrs=(),**metadata):
            record=dict(source_id=source,key=key,row=row,official_split='train',
                audio_sha256=sha(path),clean_sha256=sha(ref),
                scores=all_metrics(engine,extra,path,ref,list(attrs)),**metadata)
            write(folder/(key+'.json'),record);records.append(record);sample_records.append(record)
            print(json.dumps(dict(source_id=source,completed_records=len(records),row=key)),flush=True)
        # Common support makes R0/R1 identical because source WAVs are PCM16.
        score('R0','R0',ref);score('R1','R1',ref)
        score('R2','R2',cv/'Cv.wav')
        assert sha(ap/'Cv-MS.wav')==ar['ms_sha256']
        score('R2-MS-GPU','R2-MS-GPU',ap/'Cv-MS.wav',generation_device='cuda',lr_generation_device='cpu')
        mp,mr=ms_cpu[source]
        assert mr['clean_sha256']==sha(cp) and mr['device']=='cpu'
        assert sha(mp/'Cv-MS.wav')==mr['sha256']
        score('R2-MS','R2-MS',mp/'Cv-MS.wav',generation_device='cpu',lr_generation_device='cpu')
        for p in sorted(ap.glob('*/receipt.json')):
            jr=json.loads(p.read_text());jp=p.parent;row=jr['row']
            for name,digest in jr['hashes'].items():assert sha(jp/name)==digest
            if row!='R7':score(jr['key'],row,jp/'pcm16.wav',seed=jr['seed'],steps=jr['steps'])
            if row in ('R3','R7','R3-steps25'):
                score(jr['key']+'-float',row+'-float',jp/'float.wav',seed=jr['seed'],steps=jr['steps'],
                    out_of_range_fraction=jr['out_of_range_fraction'],
                    pcm16_bit_identical=jr.get('pcm16_bit_identical'))
                z=np.load(jp/'Z.npy',allow_pickle=False)
                lr=dict(source_id=source,key=jr['key'],row=row,z_vs_ec=latent_distance(z,ec))
                if row=='R7':
                    ex=np.load(jp/'EX.npy',allow_pickle=False)
                    lr.update(ex_vs_ec=latent_distance(ex,ec),pcm16_bit_identical=jr['pcm16_bit_identical'])
                latents.append(lr);write(folder/(jr['key']+'-latent.json'),lr)
        for r in sorted(rows,key=lambda r:r['id']):
            pp,pr=prepared[r['id']];gp,gr=original[r['id']]
            assert pr['source_id']==gr['source_id']==source
            assert pr['hashes']['C']['wav_sha256']==sha(cp)
            for code,name,p,pin in [('R5','X',pp/'X.wav',pr['hashes']['X']['wav_sha256']),
                ('R6','V',gp/'V.wav',gr['hashes']['V']),('R7','S',gp/'S.wav',gr['hashes']['S'])]:
                assert sha(p)==pin
                wave,sr=sf.read(p,always_2d=True);assert sr==44100 and len(wave)>=FRAMES
                target=folder/(r['id']+'-'+name+'.wav');sf.write(target,wave[:FRAMES],44100,subtype='PCM_16')
                score(code+'-'+r['id'],code,target,r['specifics'],sample_id=r['id'])
        # The complete source owns sensitivity requests too; no overlapping
        # source job may score its reference or perturbations concurrently.
        import hashlib
        seed=int.from_bytes(hashlib.sha256(('20261110:'+source).encode()).digest()[:8],'big')
        conditions=list(perturbations(c,seed))
        for encoder,ext in (('libmp3lame','mp3'),('aac','m4a')):
            encoded=folder/('encoded.'+ext);decoded=folder/('decoded-'+ext+'.wav')
            subprocess.run([ffmpeg,'-v','error','-nostdin','-i',str(ref),'-c:a',encoder,'-b:a','128k',str(encoded)],check=True)
            subprocess.run([ffmpeg,'-v','error','-nostdin','-i',str(encoded),'-c:a','pcm_f32le',str(decoded)],check=True)
            wave,sr=sf.read(decoded,always_2d=True);assert sr==44100 and len(wave)>=FRAMES
            conditions.append((ext+'-128kbps',wave[:FRAMES]))
        assert len(conditions)==14
        for name,wave in conditions:
            target=folder/('sensitivity-'+name+'.wav')
            write(folder/('sensitivity-'+name+'-intent.json'),dict(seed=seed,reference_sha256=sha(ref),condition=name))
            sf.write(target,np.clip(wave,-1,1),44100,subtype='PCM_16')
            score('sensitivity-'+name,'sensitivity:'+name,target,
                out_of_range_fraction=float(np.mean(np.abs(wave)>1)))
        bp,br=comparisons[source];assert br['clean_sha256']==sha(cp)
        for name,pin in br['codecs'].items():
            assert sha(bp/(name+'.wav'))==pin['sha256']
            score('codec-'+name,'codec:'+name,bp/(name+'.wav'))
        source_result=dict(source_id=source,records=sample_records,
            latents=[r for r in latents if r['source_id']==source])
        write(folder/'result.json',source_result);sources.append(source_result)
    audit=closeout(imported_seals)
    write(out/'metric-audit.json',audit)
    write(out/'result.json',dict(status='COMPLETE',sources=len(grouped),rows=records,latents=latents,
        metric_audit_sha256=sha(out/'metric-audit.json'),
        imported_metric_results=imported,imported_extra_results=extra_imported,
        official_split='train',wall_s=time.monotonic()-start))
