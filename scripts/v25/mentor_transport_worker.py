"""Copy pinned mentor inputs inside Kaggle using short-lived private URLs."""
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import urlparse


def main(spec):
    assert Path('/kaggle/input').exists()
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    start=time.monotonic();out=Path('mentor-transport');out.mkdir()
    descriptors=[p for p in Path('/kaggle/input').rglob('transport-descriptor.json')
                 if hashlib.sha256(p.read_bytes()).hexdigest()==spec['descriptor_sha256']]
    assert len(descriptors)==1
    descriptor=json.loads(descriptors[0].read_text())
    assert descriptor['owner']==spec['account'] and descriptor['pins']==spec['pins']
    session=requests.Session()
    session.mount('https://',HTTPAdapter(max_retries=Retry(total=3,connect=3,read=3,
        backoff_factor=1,status_forcelist=[408,429,500,502,503,504],allowed_methods=['GET','PUT'])))
    rows=[]
    for i,(pin,urls) in enumerate(zip(spec['pins'],descriptor['urls'],strict=True)):
        for url in urls.values():
            parsed=urlparse(url)
            assert parsed.scheme=='https' and parsed.hostname in {
                'storage.googleapis.com','www.kaggleusercontent.com','www.googleapis.com'},'Unexpected transport host'
        file=out/f'payload-{i:04d}.bin';digest=hashlib.sha256();size=0
        with session.get(urls['get'],stream=True,timeout=(30,120)) as response:
            assert response.status_code==200, 'Source HTTP '+str(response.status_code)
            with file.open('wb') as stream:
                for chunk in response.iter_content(1048576):
                    size+=len(chunk);assert size<=pin['bytes']
                    digest.update(chunk);stream.write(chunk)
        assert size==pin['bytes'] and digest.hexdigest()==pin['sha256']
        with file.open('rb') as stream:
            response=session.put(urls['put'],data=stream,headers={'Content-Length':str(size)},timeout=(30,180))
        assert response.status_code in [200,201], 'Target HTTP '+str(response.status_code)
        row=dict(**pin,uploaded=True)
        rows.append(row)
        with (out/'files.jsonl').open('a') as stream:stream.write(json.dumps(row)+'\n')
        print('MENTOR_TRANSPORT_FILE',i+1,len(spec['pins']),size,flush=True)
    result=dict(status='COMPLETE_MENTOR_TRANSPORT',owner=spec['account'],n_files=len(rows),
        total_bytes=sum(r['bytes'] for r in rows),files=rows,wall_s=time.monotonic()-start,gpu_h=0,
        descriptor_sha256=spec['descriptor_sha256'],mac_audio_bytes=0,mac_model_bytes=0,
        inference_calls=0,sharing_changes=False)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print('MENTOR_TRANSPORT_COMPLETE',len(rows),flush=True)
