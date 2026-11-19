"""Stage only the 60 locked existing W1 inputs and pinned public assets."""
import hashlib
import json
from pathlib import Path
import shutil
import time
import urllib.request


def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import soundfile as sf
    start=time.perf_counter()
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    cohort=spec['cohort'];assert len(cohort['source_ids'])==60
    assert all(r['official_split']=='test' for r in cohort['rows'])
    roots={}
    for item in cohort['rows']:
        digest=item['audio_result_sha256']
        if digest not in roots:
            hits=[p for p in Path('/kaggle/input').rglob('w1-audio/result.json') if sha(p)==digest]
            assert len(hits)==1,'Require same-owner W1 mount'
            roots[digest]=hits[0].parent
    out=Path('v29-test-stage');out.mkdir(exist_ok=False)
    rows=[]
    for item in cohort['rows']:
        root=roots[item['audio_result_sha256']];arms={}
        for label,pin in item['arms'].items():
            source=root/pin['file'];assert sha(source)==pin['sha256']
            info=sf.info(source)
            assert (info.samplerate,info.channels)==(44100,2)
            assert info.frames>=pin['valid_frames']>=1320960
            target=out/'audio'/item['item_id']/(label+'.wav');target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source,target);assert sha(target)==pin['sha256']
            arms[label]=dict(pin,file=str(target.relative_to(out)))
        rows.append(dict(item,arms=arms))
        print('V29_TEST_STAGED',item['source_id'],len(rows),flush=True)
    assets=[]
    for pin in spec['assets']:
        target=out/pin['path'];target.parent.mkdir(parents=True,exist_ok=True)
        for attempt in range(3):
            try:
                with urllib.request.urlopen(pin['url'],timeout=60) as response,target.open('wb') as f:
                    shutil.copyfileobj(response,f)
                assert target.stat().st_size==pin['bytes'] and sha(target)==pin['sha256']
                break
            except Exception:
                if attempt==2:raise
                time.sleep(5*(attempt+1))
        assets.append(pin)
        print('V29_TEST_ASSET',pin['filename'],flush=True)
    result=dict(status='COMPLETE_V29_TEST_STAGING',source_ids=cohort['source_ids'],rows=rows,assets=assets,
        cohort_sha256=spec['cohort_sha256'],selection_sha256=spec['selection_sha256'],
        prereg_sha256=spec['prereg_sha256'],source_hashes=spec['source_hashes'],
        n_sources=60,support_frames=1320960,new_separator_calls=0,new_metric_calls=0,
        test_outside_subset_accessed=False,wall_s=time.perf_counter()-start)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':raise RuntimeError('Use committed package')
