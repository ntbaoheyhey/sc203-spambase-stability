"""Independent raw PQ/ViSQOL audit from original package/API documentation.

Execute only on Kaggle. No C1 analysis/scorer module is imported or invoked.
"""
import csv
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import urllib.request


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):
            h.update(block)
    return h.hexdigest()


def download(url,path,digest=None):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with urllib.request.urlopen(url,timeout=120) as response, path.open('wb') as out:
        while block:=response.read(1024*1024):
            out.write(block)
    if digest is not None:
        assert sha(path)==digest, path.name
    return path


def command(args,cwd=None):
    subprocess.run([str(a) for a in args],cwd=cwd,check=True)


def environment(payload,root):
    wheel_dir=root/'wheels';wheel_dir.mkdir(exist_ok=True)
    wheels=[]
    for pin in payload['wheels']:
        wheels.append(download(pin['url'],wheel_dir/pin['filename'],pin['sha256']))
    command([sys.executable,'-m','pip','install','--no-deps','--no-index',*wheels])
    vis=root/'visqol-source'
    command(['git','clone','--filter=blob:none','--no-checkout','https://github.com/google/visqol.git',vis])
    command(['git','checkout','--detach',payload['visqol']['source_commit']],cwd=vis)
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=vis,text=True).strip()==payload['visqol']['source_commit']
    # Only the transport URL changes: the original archive SHA remains binding.
    workspace=vis/'WORKSPACE';original_workspace=workspace.read_bytes()
    old='http://sourceforge.net/projects/arma/files/armadillo-9.860.2.tar.xz'
    mirror='https://distfiles.macports.org/armadillo/armadillo-9.860.2.tar.xz'
    archive_sha='d856ea58c18998997bcae6689784d2d3eeb5daf1379d569fddc277fe046a996b'
    assert original_workspace.decode().count(old)==1 and archive_sha in original_workspace.decode()
    workspace.write_text(original_workspace.decode().replace(old,mirror))
    base='https://github.com/bazelbuild/bazel/releases/download/5.1.0/bazel-5.1.0-linux-x86_64'
    checksum=urllib.request.urlopen(base+'.sha256',timeout=60).read().decode().split()[0]
    bazel=download(base,root/'bazel-5.1.0',checksum);bazel.chmod(0o755)
    # The pinned Abseil relies on a transitive cstdint include unavailable in
    # the observed compiler headers. Explicitly include it for C++ only;
    # retain all dependency versions, source bytes and optimization settings.
    header_flags=['--cxxopt=-include','--cxxopt=cstdint',
                  '--host_cxxopt=-include','--host_cxxopt=cstdint']
    compiler_version=subprocess.check_output(['g++','--version'],text=True).splitlines()[0]
    print(json.dumps(dict(event='C3_BUILD_HEADER_REMEDY',remedy_number=2,
        compiler=compiler_version,flags=header_flags)),flush=True)
    command([bazel,'--batch','--output_user_root='+str(root/'bazel-cache'),
             'build',':visqol','-c','opt','--jobs=2','--local_ram_resources=5000',
             *header_flags],cwd=vis)
    binary=vis/'bazel-bin/visqol'
    model=vis/'model/libsvm_nu_svr_model.txt'
    assert sha(model)==payload['visqol']['model_sha256']
    checkpoint=payload['checkpoint']
    weights=download('https://huggingface.co/'+checkpoint['repo']+'/resolve/'+checkpoint['revision']+'/'+checkpoint['filename'],
                     root/'audiobox-checkpoint.pt',checkpoint['sha256'])
    return binary,model,weights,dict(bazel_version='5.1.0',bazel_sha256=checksum,
        workspace_original_sha256=hashlib.sha256(original_workspace).hexdigest(),
        workspace_mirror_sha256=sha(workspace),armadillo_archive_sha256=archive_sha,
        armadillo_url=mirror,build_change='Checksum-identical URL mirror and explicit cstdint include',
        build_remedy_number=2,build_header_flags=header_flags,compiler=compiler_version,
        visqol_source_commit=payload['visqol']['source_commit'],visqol_binary_sha256=sha(binary),
        visqol_model_sha256=sha(model),audiobox_checkpoint_sha256=sha(weights))


def find_waveform(pin):
    base=Path.cwd().parent/'input'
    matches=[]
    for candidate in base.rglob(Path(pin['path']).name):
        if candidate.is_file() and candidate.as_posix().endswith('/'+pin['path']):
            if sha(candidate)==pin['sha256']:
                matches.append(candidate)
    assert matches, 'Pinned waveform not mounted: '+pin['path']
    return matches[0]


def score_visqol(reference,candidate,sample_rate,binary,model,folder,whole):
    import numpy as np
    import librosa
    import soundfile as sf
    # Official audio mode requires48kHz mono. The declared PCM16 transport
    # and three equal whole-clip crops are preserved.
    ref=np.asarray(reference,dtype=np.float64).mean(axis=1)
    deg=np.asarray(candidate,dtype=np.float64).mean(axis=1)
    boundaries=np.linspace(0,len(ref),4,dtype=int) if whole else [0,len(ref)]
    values=[]
    for index,(left,right) in enumerate(zip(boundaries[:-1],boundaries[1:])):
        a=librosa.resample(ref[left:right],orig_sr=44100,target_sr=48000,res_type='soxr_hq')
        b=librosa.resample(deg[left:right],orig_sr=44100,target_sr=48000,res_type='soxr_hq')
        p=folder/('r'+str(index)+'.wav');q=folder/('d'+str(index)+'.wav')
        sf.write(p,np.clip(a,-1,1),48000,subtype='PCM_16');sf.write(q,np.clip(b,-1,1),48000,subtype='PCM_16')
        output=folder/('visqol-'+str(index)+'.csv')
        command([binary,'--reference_file',p,'--degraded_file',q,
                 '--similarity_to_quality_model',model,'--results_csv',output])
        with output.open() as stream:
            rows=list(csv.DictReader(stream))
        assert len(rows)==1
        values.append(float(rows[0]['moslqo']))
    return float(np.mean(values)),values


def run_waveforms(payload):
    assert Path.cwd().parts[:3]==('/','kaggle','working'),'Kaggle only'
    start=time.monotonic()
    out=Path('c3-waveforms');out.mkdir(exist_ok=True)
    root=(Path.cwd()/'c3-independent-env').resolve();root.mkdir(exist_ok=True)
    os.environ['CUDA_VISIBLE_DEVICES']=''
    os.environ['TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD']='1'
    binary,model,weights,receipt=environment(payload,root)
    import numpy as np
    import soundfile as sf
    import torch
    from audiobox_aesthetics.infer import initialize_predictor
    torch.set_num_threads(2)
    predictor=initialize_predictor(str(weights))
    assert predictor.device.type=='cpu'
    predictor.model.float()
    predictor.model.precision=torch.float32
    predictor.model.enable_autocast=False
    assert importlib.metadata.version('audiobox-aesthetics')=='0.0.4'
    receipt.update(python=platform.python_version(),versions={name:importlib.metadata.version(name)
        for name in ['numpy','scipy','soundfile','torch','torchaudio','audiobox-aesthetics','librosa','soxr']},
        device='cpu',dtype='float32',independent_visqol_build=True,
        c1_modules_imported=False,resampler='librosa.resample soxr_hq float64 mono',
        transport_inspected_after_independent_commit='0f5c7bdbcd',
        scope='Eight prespecified sources; S_on/S_off; raw whole/tail only')
    (out/'environment.json').write_text(json.dumps(receipt,indent=2)+'\n')
    rows=[];waveform_proofs=[]
    for item in payload['items']:
        waves={}
        for arm,pin in item['waves'].items():
            path=find_waveform(pin);wave,sr=sf.read(path,dtype='float32',always_2d=True)
            assert sr==44100 and wave.shape[1]==2 and len(wave)>=1320960 and np.isfinite(wave).all()
            waves[arm]=wave
            waveform_proofs.append(dict(source_id=item['source_id'],arm=arm,sha256=sha(path),frames=len(wave),sr=sr))
        for arm in ['S_on','S_off']:
            for region,left,right in [('whole',0,1320960),('tail',882000,1320960)]:
                reference=waves['C'][left:right];candidate=waves[arm][left:right]
                folder=root/(item['source_id']+'-'+arm+'-'+region);folder.mkdir()
                pq_input=folder/'candidate-float.wav'
                sf.write(pq_input,candidate,44100,subtype='FLOAT')
                pq=float(predictor.forward([dict(path=str(pq_input))])[0]['PQ'])
                visqol,crops=score_visqol(reference,candidate,44100,binary,model,folder,region=='whole')
                expected=item['expected'][arm][region]
                comparisons={}
                for metric,value in [('pq',pq),('visqol',visqol)]:
                    target=expected[metric]
                    difference=abs(value-target)
                    comparisons[metric]=dict(recomputed=value,expected=target,absolute_difference=difference,
                        relative_tolerance=1e-9*max(abs(value),abs(target)),
                        status='MATCH_INDEPENDENT' if difference<=1e-9*max(abs(value),abs(target)) else 'MISMATCH')
                rows.append(dict(source_id=item['source_id'],arm=arm,region=region,aligned=False,
                    start=left,stop=right,comparisons=comparisons,visqol_crops=crops))
                (out/'partial.json').write_text(json.dumps(rows,indent=2,allow_nan=False)+'\n')
                print(json.dumps(dict(source_id=item['source_id'],arm=arm,region=region,
                    statuses={k:v['status'] for k,v in comparisons.items()})),flush=True)
    result=dict(status='COMPLETE_C3_WAVEFORM_VERIFICATION',compute_location='Kaggle',rows=rows,
        waveform_proofs=waveform_proofs,environment=receipt,source_ids=payload['source_ids'],
        sample_sha256=payload['sample_sha256'],independent_metric_installation=True,
        transport_compared_after_independent_source_push=True,aligned_rescored=False,
        c1_verdict_changed=False,wall_s=time.monotonic()-start,
        discrepancy_policy='Third minimal Kaggle calculation and preprocessing diagnosis required before FINDING')
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')

"""Independent author-recipe Mel-SSIM/KL on C4's fixed TRAIN fixtures.

The numerical function is written from the original author's public recipe and
library documentation; C1/C4 implementation modules are not imported.
"""


def independent_mel_scores(reference,candidate):
    import librosa
    import numpy as np
    from skimage.metrics import structural_similarity
    pictures=[]
    for wave in [reference,candidate]:
        mono=np.asarray(wave,dtype=np.float32).mean(axis=1)
        mel=librosa.feature.melspectrogram(y=mono,sr=44100,n_fft=2048,hop_length=512,
            n_mels=128,power=2.,win_length=2048,window='hann',center=True,pad_mode='constant',
            fmin=0.,fmax=22050.,htk=False,norm='slaney')
        pictures.append(librosa.power_to_db(mel,ref=np.max,amin=1e-10,top_db=80.))
    a,b=pictures
    assert a.shape==b.shape
    distributions=[]
    for picture in pictures:
        profile=picture.mean(axis=1)
        distributions.append(profile/(profile.sum()+1e-10))
    # The pinned C1/C4 profile calls the author's directional function with
    # candidate first and clean second. Disclosed after independent source push.
    q,p=distributions
    kl=float(np.sum(p*np.log((p+1e-10)/(q+1e-10))))
    normalized=[(x-x.min())/(x.max()-x.min()+1e-8) for x in pictures]
    similarity=float(structural_similarity(*normalized,data_range=1.,win_size=7,
        gaussian_weights=False,use_sample_covariance=True,K1=.01,K2=.03))
    assert np.isfinite([kl,similarity]).all()
    return dict(kl=kl,mel_ssim=similarity)


def c4_comparison(value,expected,metric):
    import numpy as np
    assert np.isfinite([value,expected]).all()
    difference=abs(value-expected)
    c3_bound=1e-9*max(abs(value),abs(expected))
    absolute={'pq':1e-5,'visqol':1e-5,'mel_ssim':1e-6,'kl':1e-7}[metric]
    # Preserve the C3 strict relative criterion and report C4's technical bound
    # independently. The latter does not replace the C3 status or any gate.
    return dict(recomputed=value,expected=expected,absolute_difference=difference,
        c3_relative_bound=c3_bound,status='MATCH_INDEPENDENT' if difference<=c3_bound else 'MISMATCH',
        c4_absolute_tolerance=absolute,c4_relative_tolerance=1e-6,
        c4_absolute_pass=difference<=absolute,c4_relative_pass=difference<=1e-6*abs(expected),
        c4_combined_bound_pass=difference<=absolute+1e-6*abs(expected),
        c2_extra_kl_1e8_pass=(difference<=1e-8 if metric=='kl' else None))


def run_c4_scalar(payload):
    assert Path.cwd().parts[:3]==('/','kaggle','working'),'Kaggle only'
    import numpy as np
    import soundfile as sf
    assert np.__version__=='2.1.3'
    root=(Path.cwd()/'c3-c4-independent').resolve();root.mkdir(exist_ok=True)
    wheels=[download(p['url'],root/p['filename'],p['sha256']) for p in payload['scalar_wheels']]
    command([sys.executable,'-m','pip','install','--no-deps','--no-index','--force-reinstall',*wheels])
    assert importlib.metadata.version('librosa')=='0.11.0'
    assert importlib.metadata.version('scikit-image')=='0.25.2'
    rows=[];waveforms=[]
    for fixture in payload['fixtures']:
        waves={}
        for arm,pin in fixture['waves'].items():
            path=find_waveform(pin);wave,sr=sf.read(path,dtype='float32',always_2d=True)
            assert sr==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
            waves[arm]=wave;waveforms.append(dict(source_id=fixture['source_id'],arm=arm,sha256=sha(path)))
        for expected in fixture['rows']:
            support=expected['support'];arm=expected['arm']
            assert not expected['aligned'] and support['lag_samples']==0 and not support['gain_match']
            reference=waves['C'][support['reference_start']:support['reference_stop']]
            candidate=waves[arm][support['candidate_start']:support['candidate_stop']]
            assert reference.shape==candidate.shape and len(reference)==support['frames']
            got=independent_mel_scores(reference,candidate)
            rows.append(dict(source_id=fixture['source_id'],arm=arm,region=expected['region'],
                support=support,aligned=False,comparisons={k:c4_comparison(v,expected[k],k) for k,v in got.items()}))
    assert len(rows)==30
    result=dict(status='COMPLETE_C3_C4_ORIGINAL_RECIPE_CHECK',compute_location='Kaggle',
        c1_merged_pin=payload['c1_merged_pin'],c4_pin=payload['c4_pin'],
        original_author_metric=payload['original_author_metric'],rows=rows,waveform_proofs=waveforms,
        versions={k:importlib.metadata.version(k) for k in ['numpy','scipy','librosa','scikit-image','soundfile']},
        c1_c4_modules_imported=False,aligned_verified=False,scope='Raw Mel-SSIM/KL only;30 fixed rows',
        kl_direction='candidate_to_clean',transport_read_after_independent_commit='9f4b2fac2478c7f96c023398ed6b84f56b30e3ce',
        limitations=['Metric recipe uses the original author source; discrepancies require transport diagnosis and third calculation',
                    'No FAD/PQ/ViSQOL/vocal/full harness or baseline FREEZE/confirm certification'])
    out=Path('c3-c4-scalar');out.mkdir(exist_ok=True)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(status=result['status'],rows=len(rows))),flush=True)

"""Independent raw PQ/ViSQOL on the same two fixed C4 TRAIN fixtures."""


def run_c4_pq_visqol(payload):
    assert Path.cwd().parts[:3]==('/','kaggle','working'),'Kaggle only'
    root=(Path.cwd()/'c3-c4-pq-visqol-env').resolve();root.mkdir()
    out=Path('c3-c4-pq-visqol');out.mkdir()
    os.environ['CUDA_VISIBLE_DEVICES']=''
    os.environ['TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD']='1'
    binary,model,weights,receipt=environment(payload,root)
    import numpy as np
    import soundfile as sf
    import torch
    from audiobox_aesthetics.infer import initialize_predictor
    torch.set_num_threads(2)
    predictor=initialize_predictor(str(weights))
    assert predictor.device.type=='cpu'
    predictor.model.float();predictor.model.precision=torch.float32
    predictor.model.enable_autocast=False
    assert importlib.metadata.version('audiobox-aesthetics')=='0.0.4'
    receipt.update(python=platform.python_version(),device='cpu',dtype='float32',
        versions={name:importlib.metadata.version(name) for name in ['numpy','scipy','soundfile','torch','torchaudio','audiobox-aesthetics','librosa','soxr']},
        c1_c4_modules_imported=False,independent_metric_installation=True)
    (out/'environment.json').write_text(json.dumps(receipt,indent=2)+'\n')
    rows=[];waveforms=[]
    for fixture in payload['fixtures']:
        waves={}
        for arm,pin in fixture['waves'].items():
            path=find_waveform(pin);wave,sr=sf.read(path,dtype='float32',always_2d=True)
            assert sr==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
            waves[arm]=wave;waveforms.append(dict(source_id=fixture['source_id'],arm=arm,sha256=sha(path)))
        for expected in fixture['rows']:
            support=expected['support'];arm=expected['arm'];region=expected['region']
            assert not expected['aligned'] and support['lag_samples']==0 and not support['gain_match']
            reference=waves['C'][support['reference_start']:support['reference_stop']]
            candidate=waves[arm][support['candidate_start']:support['candidate_stop']]
            assert reference.shape==candidate.shape and len(reference)==support['frames']
            folder=root/(fixture['source_id']+'-'+arm+'-'+region);folder.mkdir()
            pq_file=folder/'candidate-float.wav';sf.write(pq_file,candidate,44100,subtype='FLOAT')
            pq=float(predictor.forward([dict(path=str(pq_file))])[0]['PQ'])
            visqol,crops=score_visqol(reference,candidate,44100,binary,model,folder,region=='whole')
            rows.append(dict(source_id=fixture['source_id'],arm=arm,region=region,aligned=False,support=support,
                comparisons={k:c4_comparison(v,expected[k],k) for k,v in [('pq',pq),('visqol',visqol)]},visqol_crops=crops))
            (out/'partial.json').write_text(json.dumps(rows,indent=2,allow_nan=False)+'\n')
            print(json.dumps(dict(source_id=fixture['source_id'],arm=arm,region=region)),flush=True)
    assert len(rows)==30
    result=dict(status='COMPLETE_C3_C4_PQ_VISQOL',compute_location='Kaggle',rows=rows,waveform_proofs=waveforms,
        environment=receipt,c1_merged_pin=payload['c1_merged_pin'],c4_pin=payload['c4_pin'],
        independent_metric_installation=True,c1_c4_modules_imported=False,aligned_verified=False,
        scope='Raw PQ/ViSQOL on30 fixed C4 rows; no full harness/FAD/vocal/FREEZE/confirm certification',
        discrepancy_policy='Third minimal Kaggle calculation before numerical FINDING; locked relative tolerance unchanged')
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')

import base64,gzip
payload_bytes=gzip.decompress(base64.b85decode('ABzY8000000u$|BU2hw?lKm?KKSvTjiez#2X))Nhy}&HyWq?H>@T+az*p{y(&m=p@f8SFre@NY$L~(p=0geaANNRSAMe<agDppZ{ofSR5YOC{B=QoS%v!BmYXw6p+T_(y(mr``~KBZ1sPARbW9!)xZ_U^3E-922CGNILuwAI!qF0R-RTWu+)E_5Lq)zx5ePq+BExm~sO+0Xy`*V%e`yDDwIsCb4ZtE_Qo@@M)(uK#uRi~MtwHW#?u;hu}hdXvuEEZx?{a&~vaytZ>Y`(=u|aPRse8RyYHXX;evYCyL`G%+<(EE$)`Sz~HWMFpycNb6{fq0Tn6$+gv_bq+<Ib+C8cDqTtUAg5JIJv3Xj4((F<XZn=RFJ|jvl%4!x{N#haxx8I(yFR&DTrM}0l|K9Y?(FyD#ru6IUQw)5Fs@SPBefh-ZKal=BAZ$=EB3W=wkhc@cu1IQ=Ikldt_7v-3yAmIeA#t7BHlGzTz75NuFF9=`+J76Vj=lteeH^6m11(#lGUN4s)}+o)zGEbT9lVwJ8Qj;DkxR3DjlW#?6N+HFqHTD+r_;eN^2|?MVws=$s21mF?At2TUb$wwevb<t84JeG}U3smFcQWkhjBneko~xbvv?N=r7Cps~bugi!!Anr!*Ss=yh%}>!Op-$(a^eWvaF%Ra3}GX~P}<YrX}JR1-aulvYjd`#!l*y=ahawfyr-`f0IgS9_oJLgGSQUZq|i{;@3S5+9tembW)}|Jw#*vy@w}Z*Dj9`;XW6AE(t7-u@!5E*Iz54bSe<<+`CO?R+82>g>;p<z+*I4~y%%^A@mMZO(ocIXBCjUThV;yuH1-S<0oq@Qk~unLoDP{cP{PlCJBbrp<2S-Ou(K?+o_#gUfV2U#F{^OZgP<&oLhJtF$Q>cM^Sm=-GAz%kt_9^1VB|S~uJ=m9AaMy;E5g&N}aiEP3U2`~0^}wj(-UrOjd~EwHwnVJtFF1f4+pf`6^;U5k|0^R`+oS9cw}T>d$Kd`!EB_5AcOVIMB<T79^jf7DokcW<xS<$S$fV4k(ST`%VAx|(113*~3)2*Q})RB)Cd5x!(y@2}q7zgaDcOv>iAH;#`FJcALIHM9Nl$9FgX+I{!OV*Rh><Mlc5hdG9RIsf&Se`qh({4(7<Ubg7`T7WK32~&nj#bA49$U8QVkE3a@MgySk{<C>mEpG%rJC_c=eE<2~NkQzQrTU04tp4-1IRG&Z!NqS!*!^wC0PMc)J-+VWKPS8l8yCEf9IOx49mLnT%?LDPh@CUqvR4++`69x`jb9LAW*U5;5E*vCx_EjJ113B>Om%Rc=@7(D3^1Ftxcqy-Fq^FbKHf0h-*UWly1(PACW<USyM<B;N-+lIG!dpK9D>le%?K6J!UV+x(i)h*h@es1mje*RDS%_(PU+|rpCEvOjjSm+L3rTP0MM`Q2dkSZ4~5UlMrby}?9C2_G<2N-wTLoj=1D9MrUWjn4rFxHX!rdrPiqIjvc)4^ARYNQM8V&LlV-dMz^G=ec^_lrtB(j#Q~0jhD0YyS4c-h9IMGu$OfE77qr8pQ@g4@XpBiIgl)=<G#Bc(L)W+CoWbQOa_xL<Jg${`n+1tCn5q-2`5iJIv-k~)^<wYAoA0fI#IsE%m1M^$pkHNFX_+v6n2qZ?}0j19RNB}cCiK;z~PQpN9{o)&3#Nr71tn`U=Qp56MnSod_^oaEANGL}GyRDoj7p)3m0OiruJt(W7wT)iBSix8xfHE7XDlah#N8(lup==|tqbNEHi+ci4h6;`WgRC7XXLpgzkuU{{PYsW6lb&KJVd+E%Pe&s0;Q^sWlrekHQL};ta!;eHMhp}zD6F}x1^@kYRfAIk^-3I|Xh{2G5$a(=l@C~u5DY41AED!`dkBT06pT7(8rdNjArugIARS_|L3%|e?IY9y!7#zvYtl*<^{Yb^c9x;v6qt>(I{_IXz{+DNV2fWKquXtO9~>C#AFvcQ1c1U~=tp3308osFakP%iVL$Q+63o&D4BJ~!+h-xcR<<9Y_u*B!qbV?$e!mJMID#S`P~h>^T~s=+m2g{l1yC^JCk#+&r^*J=KhP?mA9lomDFj*P@-_Gpdje4%r~5&Kx-_DVcNj1<i?tzqi2%c;5l=t}Fm$&A;lfMfWF_(Y69n_y;J_e%(D}Y!YA)<>U~pEMY9N$)*7r0HY&94b%&cbe);|vi22|ipdE+Ixcs!KJL6rz?P*4GW2<73`0R;v^gO6f*lse?i!aQ5ig-+=h&~8M5gAZuq4X6WD&<Sv0kNG2sGkHV%6xeEQ=mY`zHc2ppu=PN6KI-1*ySKHV#43sxi;qpzPmI}G1s_+Q0#0oMu=)%v7z-Ur!$3C>kRt~CSU(ju92oHmR-v~e`+n;1>Mls(uS3^Ft%b=eI|iwrLdWSSMj1~EW@K-@>0?e-HZG&YtX>(T(8ylGfao?PihK4}gUG1Y2m<%1AwMWE2$>ga0lSBZ0P)!g13Q3@K!}KO;pt&u!4K%4)4}-X2?HBw5%equbnR$J2Ivqk+<+oGHH75o>V6a$iUsyM1acB*8OMMlMj%Ewrix&5?8s_Dj}QbiqW}2yjV4$t7&`<OD$IL;l*xv7?YDp7?-;N%_MQPVUc#GoLEGre`_qH+n<2okqnJ=97H~*_m4?CB91eT3$1-4z35F4tIL)&$V5~L8QOTy$H*jEaG@%C^DK>G$fd^L)aA4Se3l(brjshF73GwcL{6iF2QWhk<ehM2pUuMAC@#!J*jfR08*1HJ~j+2-~VP+5ECaZ#jku)T^rSwz=tQgZBu`1cf(*Az_i|&Gs0?+6(G{o`zH=wT&NkQU%_jjNF4zKP<ff;lgiUHaPTFD)V0>eZJ`~>Fk`QvEEm1Xmp#Kd`i{cuxM&O-BA(KyP)K?oRnGQ2_v`1c>&cdB%78jBI0DOfHT9z6omNji;%_vc+;|FrP0`hK=MZuM0FdXNFQ*r2N3$o{Ww6SWuc9X2oyE!;i`qx^wL0G^;0akLc^rosV&x7N#+s@rG048|N>pOOUIME(SfqzNWE0LVglnlQ*if+G!5@i&Bb+XA=ycXy4+-lfcf^9KF?#K8L&*shM6eIGb=1lqe}NIeW2xd3J-2~7M%wyU0j-5zN6RqVPcY&QS}HsFJpT|Wfx!4?O>YlHa75_uVe7d!#zb&}_Rg-Jv3!aPeXU6a>%bprb}VDpee60o8lfmbqfPYi=^liy0&kmPX-y|p9>diSU#*+3+3u_y!SCuTXQ?<ch5R$ql=5Z@Z!uQOY?@eq-R8XN*7q>>zWt$W!9fW#9dZ6S(dIku)w_NK|fw+9aN30PAh*l;<;%4150fDEkl=doGz#zaluP)xeLLGWtE#iXt3Qo9Bc<GoFmVf8`^xJBjWbqy8MYshsu+R*u=xT(-muAN4g;b;x3)gF5HV#TDp;{84@In+5(QZ1I2HCHUxC?%E*xwFSAvc+?U)llItH65uG++f*t-ZdJR9R3@`JGPi~SI&dQq)iu9QZ_bbN*#67V(d%_xz&IVTx~hBf`Gp1P_xTaLo^Vwq^RA$LDugoCLM@7E+*|V*d*vnfUn+|i;uP04sJhp1xr~6s>xP%Fu^&e!q6$uSRKertysb@B<)v=Nq6NO7n8Q2flHsVE5>31v25YZ!%cDq-c0dT`BrUgU5YW=&|EdqbgdSQfh%2oCMmzAnDpT*b|}M+kYAz<|Mfp3x{z0k^NY=oLehg}I$Dvka4v1Mup)T;0Y-43&B*9uEx`k0@L0$6l~U4C+ZQa;p{b-58#s>WfjhA(9iAG=-VcsoF?o=r_>7gLuZOQURYj^5(BhaS2rE19`XIJOZN_-<#yL;kX$NOpe;HfDwl9b+I|UhqOAl_(eY(VnfeXZ)7{)tD$lKVXO5k1(DsQ}gwBM0nM=?s4ImbggF$da=y;0dh1hgbL^%d+4o4y=$EW?wd=wvfLsBMz}X<>(?fG{X;VsDyWA3HxvNBa#vqlJ<=7xB;_LG>N$<D}LsaPSiSKbXvS6ti=|N+O?>a%tzEgWBP$l(1QRIeG54Uyn>Tz*AX84QXI2hZ(oSi~D<-L_WfOL;oy~0<nH7*+LwxBB_iSma~{?f4GMMLvTvmsaMCNg3oHm8!58GtG#3cApt(>0|`Sx{8!bd%rjZMp+0v=2W|1``%^;jTVRSx5@S5!f8Zp#uh+N-rX;yr+0Vps=7Z;t9K#$%Cul8ETqthK_8F*SUqIy~zd=iuqU@p{hur|{5#+3@$llmE$V3=l-A@$)WrLYFl3GP-v<d2_@R}lQkm_@G$MEGoy#es{TJ+cnRHHeoATDqR?YdVm8U&8P@F{`uZE{grj$XFq0eAv2^Sr}O3D$rVvz(Y?^^@5tN6<}cOkdCyzMq~#m#|b_n*bk73}HChwi?M=(~{24L}EVnjO*y?9zLb&Rq_}@v<{cY+bS5SAUDD<3`9J{r|J*)(dai>8~m%AR~x`kSn@oA3TnTgTQXIQePMk5C=`9Lnb87J4j=~)i{dIh7(^{)q%ce#Y88C;sf1UKY4yr7jH{z(;kz0Sga%>BJM%H><MV5^9M=;iS5ZZ0%&>@icy-@sY7l>t(?twi%MmDP>O{i8T2g4uFnbS16TU?RKVd1u<kzRXm^c7Zv|IFg&tytw7(Jc}w$FIM7aVUHFIJD7mx6_(8S4A}iDCGya9$?|5_vdUK^eQpd1Z>CmmCu|_Q|BzLw!fd!v~P*SvW6TMnFgll!84TzR(SdK;)fd#&GaM&O5w1;Jh%J%Ha#aeyu*pc|C{)TnHGd=*OHFoLLSwfN8bc<onm>yaw9JO7@Q#a9+%ow<m_jH%fc0mwY_~)gSQf?y-Ue=9OS$qXh(P^l~o9Q&=zbxRY2XGrTpgzg8c54DFTkmLzQ$-jvu^dwhMU$9?d?mE_K<QGMv>>fU(_ED<3#^0m6>8~X^=a!3lCgdm|7kdhHX1NUbyDJ>B?{rW*ABlY=4#!&M9_bOPRji6M6e{qEVC=K0)d1WEVnFnCGZZF6S!Yiripo%aQ=E*@`lJkHVra5pQka&h5uMz*4DN?i`T=r<r>wC=uz{!c4qbTp_>VBBl!rsBUSa_;>e6E5=?~N$92w5RT7{z%-yIDz%1fMjo&v~KEU;;2J){q&5d1bHFnY#m0_%QheyHLI-zeXZ!{b4B>7l{zRKP@c3CGsoh^C+pu7?NKtRY=~m3ExM4G1)F^<DZZH!tV+y$YGVreH;CaI*9d*o)6LA-Kz)aua)asOMvY#{S6p7XdxR8(O=1Q)&h2SBJ@{w(KK9AR&L0D4b<~#A@Z$8eXWwyJ_L#cog3{=)K`wPBsTae<NDJDo*4Bd;n;ErN1$g3`pUPmfM3gTL&uw12m9fa94i<V2O4gu4zKRVd=<RYDAhX*D{~-~UJ6S=@Cg*zzzubypsxgTg0|L64EzLQzR)vKc9}3Pv>)>&61A#d7N0*VL;FQ)s5hG-MsNM@@z`2{_`)4E+KNG>_*C+1w3eLEh%Zz8JON)hf10F#T#F%-^DmDynJ}-CxM3tXrg?B`=lJSgaf=e?*T`8(0XBPduC5#a2>(HLa&WI49=3<b0NvFOl$=NgcJlfWUmc?So|+s*8ugw#DwRzn$9Ql54jqmnTkE(>BELNeutvX=PvPA%zjUs{o39g<eVY&^T?t+boDaQozL8c^qU=F0W!FvVr*dBdLj-47(xAd~@LuCslmgl~E$4R~ZC0bC<Pb@^g0uZ@=ProHSNB1TB?>Q=1J*dlQP@|G)&+NPa)hD;$vq7~Y~(N$jAE34*a>*BK&le(1vwf$4nVA&4e^Aa_(mzO(sD2|yptfgLL39_=HbF)br$>wX4X7C4ObQ{3y(Ch-|P5p(ksrg?DfLhSy;1gIJJo2g#p`uwHylV2B{9?tNZv=Fq~S!(2|249^sRxxSQlyPcg%Tps$xhg3tjg$Kyi<gx6=im^9lLvyNCV!Mp|&`1AYE@86v*0i(rrx}2xm&Bbyx-}ZaE=x;D@Xa8AO|K0sD`)zr>DE~+@XOs3v4^CNdi;etPWmN^=(mMFN@C&+BN;Cz`I&rXB5>?R?pJh|#uHH?aa4QSrde%N}R;g^}AGX7TCB9xyZ$6>z?MlSI*lcdrKhI{X^yl<^vAMX-x9hel%j-?M-b~Sl+28bVc5Jt1NA>2R@=jIQJKwQwskzuXc2(z+N-R*{%~&g0Kel3xb;-xvI!!H>;7UhT#l(14{<P`&Gzh9B9|_0*`C%p|+nM-jI}<-`Rp@{GbiLgC^oySTLO&%m`m|oGrBh{rQCM_XY3*Yxx0_zy-2nsdF8ihTVguQK<6yW<<yJ~FfUg|S<VyoDvZ+9&=#EV4SeaTADY&D#Yud#^8K$yGiew?TGh8q<O3Dk@09{(m|Ga4Ja$9G3lgfv5E~9w4$gAaAia7shtMyj>OB`;hMk}gYK)0f|813teCB&`M<?4KP_pJ3SyID@N;%$*cgxa-6#S#z|30)LE;G5TtlD7~Jav4){$W-L#cOeqn*<EiY+a64AKH16j^14mZ^{45d7nl8S17EglX#U5pf1&Z?8qD&e6otC#Id>fuC{^Z^n-9fTR@rfAs_AA*msLvD*hXMsPEiV7k^<D-LBlfou-Hr%SMqj$<cyn|Zyvc)XED!;t;zYM$#u?@>UBbAp+jBu$;67z*o+CzB}SVwxyA%*RAQ)+X4@{!`z}qk-I$actL@#tR~VJc#r5sSxtZ%Q|HyvsY5MRf96GxHa5T`*{_MwJV8$F&`PEuinvX;|k}h4VvSVMFyVSCdIc3|bt(2X3d#Q8K4Th?wa3(7GURD3KGZA)*{~l|0A5?F#DVau*o9Y5IjZsF9&xr)(pHz-mvntmb1w~LUt55UCzE&(7u+{83pX9V#sqq4Ht(Yz#8!JbCMgkUCqGixzovpRvAElGExd||@mQ}3U{S$S=6Qu0e=Fa+BTwy0a7tu*Hx5E;!x`Qw3bp#i|@>N~wKuTI6t`-_X%vZT+<-^T#alP5GLC`oYFP9&-rO|o$agy44bI~@7B3f|OFl5_tidk1E99O%Tx&S@h*g`ttK3%gJQaN8+_4^Cr@k^&So89?L6s=AnDP3%nZ5Jy))LR++R*Qni3Wid|3(i(Ucd;#U1Sx~TR7(9J2=^7<x98CA=OW1rs(028-Fh;)7i}^*Alqzxoo?0_%guUrtYEW!Summp)#OfhCg{!p^w#(4a%Y5g+RxE`vTbunM}4EF$g^B$8ivF*Rb4cdD3n~3oSfQK+hJW3d_zs5G%&uMivWuJ_;pS-`j%(McWu4+Kga@8rFt^^@LSs%_AFH$s>`-hA-hllw-BowIRfjX7+RqKXn_;-F4R>jReo_iO6j4HwcDHZX4TS_(5D1;pB_O$vT$6bz@$=BCMPg&IU6WjNeDOc)9aF%(Vys*D0CPAEG%M%ChYX%kFxKK>dmK{#daL=Vm6q|*>(VC|6F4>_x1c?`0UO+c=G<l-`_HSyk*ii`~JE2b{5S{XW7t7)wQ4!!=S=P$g%@e;P>YOspQxjmq9op!PIFeBbXB?Jzr<v)VuBUTZS^;JxC#fm-u25=!R;xbkL~qP&ANT*m6$fvlbT(jHD|HOsLfW#F27xn0os1?1T9v>$@&GfLBt=o$E-6kru0m?~*hwC`iWg2qk&b92}4aCy;8y;{W>WA5t6r5FA<n>)Q;wvDoa*x}Lh;w(MHSyLOZQ+V@X&%`;ZBsG3T^GkmR1_DO1UoD~_Uwj3*#Z`H0^Vju*33*@171#B}X@7nC^UE0oXaMYhV`#1wdc70S$+H|e|twc$HtstePWS{W`5k#eNfnh_BYzv*3P-kk<A-XTmFDOmJ{ROHQexEjpU1%OuA0`7-5W+NIyu{2NOS~qix8_p_8SD%k;fVRYmwVRBeK)D^KmR|e(XMdCf&c&'))
assert hashlib.sha256(payload_bytes).hexdigest()=='1852a65e463c359f6bb3f248a6826bca0c293e0fc7554f2316dbc5d160bb37d3'
run_c4_pq_visqol(json.loads(payload_bytes))
