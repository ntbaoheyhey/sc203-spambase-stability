"""Build a synthetic-only player fixture. Never a B1 listening delivery."""
from common import *
import shutil
import numpy as np
import soundfile as sf
import argparse
import yaml


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',default='listening-ui-fixture-v4')
    args=parser.parse_args();assert re.fullmatch('listening-ui-fixture[-a-z0-9]*',args.name)
    ctx=launch(args.name,__file__,device='local-development',parameters=dict(
        synthetic=True,human_sessions=0,real_dataset_audio=False,collection=False))
    dest=OUT/args.name;dest.mkdir()
    root=OUT/'local-only'/args.name;root.mkdir()
    old=Path('outputs/v15_20261107T234821Z/local-only/listening-kit-v3/public')
    public=root/'public'
    def ignore_top_level(directory,names):
        return [n for n in names if n in {'audio','configs','audio-manifest.json'}] if Path(directory)==old else []
    shutil.copytree(old,public,ignore=ignore_top_level)
    (public/'audio').mkdir();(public/'configs').mkdir()
    extension=Path('scripts/v16/listening_supplementary.js')
    shutil.copyfile(extension,public/'sc203-supplementary.js')
    index=public/'index.html';html=index.read_text()
    marker='<script src="lib/webmushra/pages/MushraPage.js"></script>'
    assert html.count(marker)==1
    index.write_text(html.replace(marker,marker+'\n    <script src="sc203-supplementary.js"></script>'))
    sr=44100;t=np.arange(sr*10)/sr;rng=np.random.default_rng(20261108);audio=[]
    for i in range(7):
        wave=.03*np.sin(2*np.pi*(220+55*i)*t)+rng.normal(0,.001,len(t))
        stereo=np.stack([wave,.9*wave],axis=1)
        p=public/'audio'/f'synthetic{i}.wav';sf.write(p,stereo,sr,subtype='PCM_24')
        audio.append(artifact(p))
    for language in ['vi','en']:
        page=dict(type='mushra',id='t0000000000000001',
            name='SYNTHETIC UI TEST — '+language,
            content='Synthetic tones only. This is not a B1 listening kit. No human data are collected.',
            reference='audio/synthetic0.wav',stimuli={f'C{i}':f'audio/synthetic{i}.wav' for i in range(1,7)},
            createAnchor35=False,createAnchor70=False,randomize=True,showWaveform=True,
            enableLooping=True,showConditionNames=False,sc203Supplementary=True,sc203Language=language)
        config=dict(testname='Synthetic v16 UI fixture',testId='sc203_v16_training_'+language,
            bufferSize=2048,stopOnErrors=True,showButtonPreviousPage=True,remoteService='/collect',
            pages=[dict(type='generic',id='instructions',name='SYNTHETIC TEST',
                        content='Software test fixture; no participant result.'),page,
                   dict(type='finish',name='Finish synthetic test',content='No data collected.',
                        showResults=False,writeResults=False,questionnaire=[])])
        with (public/'configs'/f'synthetic_{language}.yaml').open('x') as stream:
            yaml.safe_dump(config,stream,allow_unicode=True,sort_keys=False)
    result=dict(utc=now(),status='BUILT_PENDING_BROWSER_QA',synthetic=True,
        real_dataset_audio=False,real_B1_audio=False,human_sessions=0,
        public_root=str(public),collection=False,audio=audio,
        extension=artifact(extension),configs=[artifact(public/'configs'/f'synthetic_{l}.yaml') for l in ['vi','en']])
    put(dest/'result.json',result)
    record(ctx,'v16_'+args.name.replace('-','_'),[dest/'result.json'],status=result['status'],split='synthetic',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k not in ['audio','configs']}))


if __name__=='__main__':main()
