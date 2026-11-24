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
    base='https://github.com/bazelbuild/bazel/releases/download/5.1.0/bazel-5.1.0-linux-x86_64'
    checksum=urllib.request.urlopen(base+'.sha256',timeout=60).read().decode().split()[0]
    bazel=download(base,root/'bazel-5.1.0',checksum);bazel.chmod(0o755)
    command([bazel,'--batch','--output_user_root='+str(root/'bazel-cache'),
             'build',':visqol','-c','opt','--jobs=2','--local_ram_resources=5000'],cwd=vis)
    binary=vis/'bazel-bin/visqol'
    model=vis/'model/libsvm_nu_svr_model.txt'
    assert sha(model)==payload['visqol']['model_sha256']
    checkpoint=payload['checkpoint']
    weights=download('https://huggingface.co/'+checkpoint['repo']+'/resolve/'+checkpoint['revision']+'/'+checkpoint['filename'],
                     root/'audiobox-checkpoint.pt',checkpoint['sha256'])
    return binary,model,weights,dict(bazel_version='5.1.0',bazel_sha256=checksum,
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

import base64,gzip
payload_bytes=gzip.decompress(base64.b85decode('ABzY8000000u$|BU2hw?lKm?KKgTkQERx0S(<0cny}&H)%K(c&V0W`^ZDh$;lJkK<{`;P4`9s~UB#NVJ3vfI@MryLV`E{yJ6|1Pf&uW@pm(^uyrZ=<2+1oP{O9_p{wqmXf)pbox2syXLNzPG12&mH1*_*SP@9vS>7#mB|GC6YANbPGEQ)x=BavR%NS<^Pr;huK(d2_oe>$A82`}f&;dAq91bk^V*#LhVDQRP$qsO5j3z0-eg^5zP~E$+EGUvKhdxyZN8Y<Y2a!?Y=v?&949cj4akRkl8$epPX6THi!8J0_cQv9)9CGka%kQ{~!3ZY(oVvet6z3hGo%X);k2Ykk(<*0rmAt<6I}oiXO2+N!jum-GMSFZuH7VqII~&Oh34{()}hx9e@w&u?b)<>q`vXJ6l({dIWv{u*|#HbOaC-*6iemn!C_)J+{t65G_37zs@ymCKph7|_G2siX=Vo3=zl?isrG&*`#lce;32akgm7sx0cg{p{`;_7w{$WEYyYc4BhMo=bKV>)e>y_$D{8&8d{69|L*k0woiTsj(_O=j!Nvedxllzl)#m?qb+m>$o;7l`k;|>m0Fg8<Tgn7|y9_1Lew56N9nEw3u>Z+s0?~x5avXuHOFXclvro-|y$2e%Q-Y8(X*R4WS~XKvhW<)s#b(y)8*h#f>Z3G&xq;kd+qyl~AH2ZZaRKm(HBuxBdLabX`N=R?AP{lTWivx$a%-I*Ed2d7V3X_;Fe1IWAnTmbW+f{?84@W~sL>Zf-Zz`^)S5%XxK;ukZBJe0I4gcy^oT>w>0~%b6~#vrkvcc|nB_vqiJ>6|h@v&faQ2H_Mx@+a?A5dV6!T)S|!fjJv6sKGxp7*1NCHi)Pm3&2Hu0YrV=lgT1{l&zIA6zP_33ReZn1cucSJroOuC(btETZAY+PUSFesZ_cjQ1$RueY1ex1L|27(K6qxw!T8-af3wPVM5n8~nJu*j)|R(|MHZML6S&{;AJx69k*oEztX9j_T?6OKPt(W8lm)csmxl@aFu$wyVLts#Sb=w6ugiS8Ue7Skq+i#w>AG1>=iNei>pY_~HhL4i6Z8l#SvU8kclU2rvsx!*bK5D$#|NH43G15KzWnjq&A)cPeVncTwR|j}vV53g=$F$!-~EGvYV&!%c`SBl{91voPl*$ONX1|WZ#j6ekB{R?bd~^6e}8RSua-B8pPiz;AK!m{b5anyD!F+?7*_vf+3bOs#OTw{BkcaRLjZPP_a0yO-;W6|E7r#ll0+Ax^Lz0%t}_A+TNdvvISIxAI^RXuxbibX%uZs69FssVIG;`rV!%WYkExD62=9Z~i2-JlXY+3ZM#OFv@ZpN-{+7eF)BPPkR8j2Y=o-ox2*nhQCuU4h+y|j?oe?UuhK)uTq&13s7eS-C&j%n*69C7;oTB87oFIUrOF|sIB0S1z0O(Kuo7GKBfWQ~y5+s`y33dlV1X*W6Et1ZeeG<!qDuGE$ku4=cy<cZ}L>_<@he!Izl;ki(!QO<CW`l{qC<&4DF*YuJM2MNdb|q`XqrYPDWr)CYn!sT4NjO>)TykD|7^E<<)~2L`Nfc8&0Ys9uE?J#BlH?zs=O&OLiIW6(_cx-CPBo&#;PV^Q7Kps$66hnku3nDt{?x$y8u()jLKuHcrj3zR2|S?GyO0=Q7O!5lr_o6$NUUGH!6z(^*k`3rq>}{Ai)994C6FW9vIC)<EcCYVfqil&#sQQ^r9CK{NaRw`7aJ(cJx~@4Q5Doj;aSb9A(UMLb_^%)pm9$C$`HXRVvxzR@opE%k{DB9<kax^I_W8v5|&Q#uyoWDA0H5ERTxVMl1L0RkbfFowW^??L7~lcEregEs{~F7)EhN`l4S~qA~ZmSnh>!d(J_dWK0?Q(J%mD0Dn>mdjqVVP5DJKUkPcPZAiXM+`Uv$vFjO!FVluj@UmT*)vjX{Mz-+wRamXkEHUUEcUHtqQ-EIT?=D=A0fTgk_02CU79)T$lK(PVJ(RsG}?Z^X2uxK4H?BGCck3xc-Za+Zo!>aNJQ(!RtZWShQ1j90*z~j<gRQf<hxh<>$2pF{!2B>rs<D$wRNEOfzH)6mXqpov(4PN3-z^mh_8$^gptI~Lf0YkDl7vuK`FiaY?1e5?nc6$&me6(IylDt1bFux8C4Dtt=AG)RH;|>P~XVs|&Lb+poPvgLjz_6fZNjSK091aYqz?up+sB`gfD6@wsQQBZ20>Ti=!_ol-20~*<s(OssXU#%AJC%jrP>QHGqQEgk)Cm^U0V3!GIB>xHvHF>U<vs;=M3zqwkgt;j3kX{WL?04$Hs8Ij1tm5~tyo;PiJs`Qbp|%BJ_VfGMPT&^EEo$NLc>BfFp#4P{7^d;Ivf}Y23n!hBYit{Sh@>R*z1rriAb5eabu8%31l24Rmyl$v?F~RZ0B=wx^bD*XZ6Aug+vbO21K*bqtw&41R`Tz!U^1khWw_$AY?(c1@s;!0>o#>4eS9r1|ecW!PDKqiXYHFPtk_sxPdLC2wIjRnszWGBV<TWZoo;r8A5VY+V=uOus~nO$X@*{V;^wB2&4qV)G&088);3*5k|+X%0GE|r3uyw#*Pjv6_y?#b+TbyhwWed76bOy-7{dpM_98yl1tvcKRqbF8UhSGiV5|q0fz+G5EMR1+;7Pq%76(I3?;07nxipbtTiLa=%&+8a9}kwAqPAgv1!DC2c>&BFm%6z2zB40z!q#mtveup9|hKs1$D2V!iLWG88CS{Jw(1zH?YTgx6#9JQkAI8?7`jSO!QEamNmANpUQxZV7e1lrC43szs`TrT+mVA8EuAyIGq1Rv=v=4=yA9E+vmT-(!Lj1K(`?nAdMiE{2nhbRFuL`VGf%=jdol`H=kKmT#%P{Hzng8B(GD6V{96@fFUR23%G#)`ptbOhN34dMp&j`xnOww2uQEtG!E8Z@KM6k+`s16+3vX34*?iJ24G@?ss^k3zpk8{p2K%o!Fts2eGn%71CancK`qi~D<)2q1H|B5&@ENpXS@Q&9DNs(1l`2p1eBzWHhBQZL3r9Yh(m%Q4N~z9!n>`3+ryi?%Ixk!X2E$Qy+1MVz6Q2Si6nH6Q_rBiJBl<wv9XU}b{fDWPh`912<&!GwI5>FPoTR2D6oMLRqci$c=y)W3tku1PFBy$7`)&KK(E(02P{k;f*0yped)x3@aY8hYry8w4-LRdVFX@{%snv-zD|CtX+s*vt@PHh2I$?Rl63=-gTtbXOizq*FuzV{$F+V4$*8t9tY2@paFZb-_f^;jNc2i$+=;rr4FHKJXxKth!*Z-mz3xr3hiwlW&<SW$CD<@IRm)>ahk%Si^mVKjgSCnHCz46GHz;21IGMCGR5xt_i3!1FC(wE^N8Dnn5~zs{rq{A>tK?!EvXNq9$yL)5nhZm0n638Ex@Su!-R<6A<CH_HGG|j#T`H0W%Qb0=rJ&zcz$$WekQS?<fxT2Hab4pEC%z57@Hpl0-_X57lSy~`xi^`#P;Kg5S(hr#Ew@}!YHb~>(nMVFO{tO?bTAZ(P30?YVzTIDofG+gLtlR>nRL+IaWZLJflY$GMA+&@qz<Vmu7%kzZH=W&k(=xq@le54m1}`afy8P-W|{^|_?de9!(`IkevXq#OC;bj<jU99VFIyiVa>x#@)p)i9U2o#<5FpJN|lSnH#XU}G&RP+*KKp8Uj9rn>BB2_D8o)CzegGV>wiXcp<2x@uQtCEN%yAdkYVFsT)O0-Mez7Nj9^clk<!Onf(0hvv0nHGsidR2&zPpe6Adf2FdWeWe_~lWGO-%HA3Z~3${<Mbh?%4>hp$(aMM?%}@gnMk)tz_Ri>*<eF<yf8K5+2lVQka)u{EswjM#D$kWrZQ;P%pmOPm<EK-^iNyra6jtve_M?&YBJ%JWCN9SQNAl17<J+P4$4r_R_K)h$FoOPy0cz|OGh^FhZ6EICeIH}j*}2Kk>Bc32Y#qX{;3s_Esi^E-94+u*aLl+62thema(?`R*dxn@yfQ1AcVV7`NxosUif`81V_d^iTRL#d{)IlP>Mbla~7h8y6iViKV@(3Qi8+hJjUFOxYWm~UvGlaV7fOf*_Zk~6HCF~f8gJLwMhuwV$@s5$lGcr>tCEeESfcKFl_Hc%1}672~XifX@_E@WQV;R|=MLlnv3>ibhd@M~a-MgwC4<A2~J)a7g315<<Co$hC1Im_PjM-E|*Dies*iwnW+#2tY;b_rBo;~Pk$6m=K<FziNXkEmx=B?;E0K_tSsv>z%2$_6!WHMEM&XcN>=U^OM^Ak)R{j^Qg^cmv=aNaffGWTSa!&|TmT(zTZ`8WoPw$|-^Ib#hT%jzPEO0eA*63$nvb8QOr2h@P0^=*jF<66mJ0woB-WzfMmfOGLA-ZG;V`iZC9mTdhW|k%qGiv#O7tavhcS@Tpm^8pjZm^C%u~t6-p_-Uz!eGRqL3raRn+&~A1vh8I__E`p(m#(6{&O+TSqBUP+>W_<om6n)T{$pKIvAO{aiYAQV_MA9@;D5e0h3O@T(!mG!$2IB<E)$>vKF5!WYAfj<+AtgFIzLxa3o}{sgCV6XzN!-KIzS1NRf7a7QEKJK0D0$+whfzpFXzeh14@wiZMFKw&O~aIzr@WXr08*t}3e;1X8X3lqr-JnvFZhC&E#t-N(eqNUa7ZA&-=7$UUkm5;dLU7Np%smFJ<h9Bl!C^Xh;>gUy#eAoX&gR)%tzt8Fc|?MQYb}tID8=+41>sfjf{~PhMad;I^euen#SXWV84#`a^3)90TTj>DuprU1!vZS4WL@xHu(PKIj@DZavJ?(2b>qP72Jv8@s-kE7c^eaLi9(x-9KiqK)o__Y;u5rOF_>Cc?#==9QW$$6oIuC=tudXhtOU<Z%M<3VNI!ib%*DN2HXb=+-U5q8RdtLN_*!qh<b#?>T9Xv8-0Y59+CnhA*!ndq-2E9DBamhhSWnxFYi>cnxAiV3^ne*m%##Q1fd$kvm^9(YUtL@s|!ibJOIn}Jtr>+uZE_BDne1%Cp&pr&jS*u<|v&*;s{P&tM;*Q;^aWM+`*hTbdm>v(-SpEUfxk@-_7fw@1R{AEL9qxs}Rt7s{$^eujoY_`FT~kISq{jpR_N}c_Gc90x&DivK_d2b+6Uiy8}{WKluf_Frg#ARy}LoVJR3F^$@>5EiAt#@~h|b7|q8Rl3&s+q!7f$Un9SmY@f)6<FQ}ZUC~56tkU?OqrZuwYR?p8AN}1e-9vw!mJ_LiZ9n~u7&%BG7x&R$jdUgjyFU^7tGj3flT?f!@?Q(_d|HTntzKVe^t2C!B17gTx8wEI<1AS$US)lEy1)~?zN{Qu58;S>6sNDgRTTWB#|<5>YCZIaH+rmKG7@>Xp*k$>`+N<o)1=uu0xh#AlwK1{LGT$A*}@F<Bd4!Ab0Rqx)CYb7K3~Y0q`OQQ7w-FfnN_UP^WyV&W@xuaEq7`&rW9P*Jsz73h%d}hOHLIcr>Bx%OQbQO2`@8p9EY!-Kh2szPO8ZC{L2GXCe*72Zdi4Wkql1l9GCWzTZ|gNR?kX`(AlGNb@c#1*blmsgM0PxupS~KWLGy(dLkLv$;*3uDJK0rH9d+nQO_LJ%qG@jytjY*4oA_gb=;+%-;M-0OK<cltXq-ij&*qTd7`>+6O)E3!D@l=K|ALgk<k?80D7srZib%9eJvCbjA0FfipSu+){6=S)bXU}cO9%&lZNClYq)}U-EQYDh{vUU5MznLij{~pE@|ZU)uVO69lRc)s7~_00}xw13<aZ@)FE~P7A%lz6ns&SMo$9}8}DK|At=65%4<juMuv3~HC9Mc<lQ)2SghWG|3J;!r-$L{f)(YFHg$U)zf5}7Sk}E>XgddO_7kTTF|06P8?e?xq5UA#VO-kBr-9-m14YXodU%9Snc!~LV?9+351hV14+%m8oF0!45fERV^<vUom&`h1y$tmlZIrL?zrKHSwgil3i#(s^+s)N-HQly*yXbE)Z)gA6tp2<Gc=6BWVpjhn>ztjJj~zI5!Ob@MW0j4m@s`rU-i2Mz=DJR{2D8o*U8RAlXi2DaQ|2z;O`mY93uAFnK5tgJ-b_DihX+f1y`J2BLEYPxcK>R#xmmxxxLD;+lgruW>bAOFmsP!7Y|3IYK^rc<(ZY*En{{zeYaTN1OapxvT5%;8pGqsfp{mYxsv*9MbxxyxT!S^%=8&q=5|>m*U$@+tlm*YKzHB-^4T7q{N6PWvKFq}Vb|(JV&cq*E5&9p0ES8%;-qFQ7{v)H(m-TF|jjCrDg;|T0Rz8>dcGJnbJ7D13yjyzDHjv#L2g79>DRo^e;H$?og}Q(jxm-h}P|G&AVr<i7HZVu4wvbOXS5TF;hDg@zcZLg!#%Oxs8lcOo>8Gnw=G#2On_Pd$mpY2`S+!cOHHq_MS*^F?U;S_sGg?vY46+ri#b__CmgsIXS*|WG?w+;2sQg8hFY4fG4Mb?#Qn+>uL?uQOl@EjxsBjJrokPE@t*cmZtv|nuE{VIiYt8w#1?M+k-1%a;DCc?cW%B82-u*W4yeuI3ADjN2%8zTX(jTR$xov_}ZOb);sz|O%h;?YhR9<2+g^I1)%H-TwR~RhJ8_u!Knt-}HXjn!cW}EZbwSMi7ob?m?(<4_m7pc0aU6Xyt#J=^mZUSXA7BbW~A=}iTF|NV{S9MCRs@NA{XrnsCCh^6#Nz<-L=i6qS*Ef#b-M`lumHBLO`*~`o6sMmhOao6IuEL<>`-`K2KKipCe}Nfu(CDw$`nrU~TqUNuEsgHjHzI8=6{RXyt~9RU%B!`PTMyY_xgm~c5X%1#s6is>pLzfQ'))
assert hashlib.sha256(payload_bytes).hexdigest()=='0f6b4d17cd6c8e63cbcff2a353cf611dd36f1876a1a7a773c89e210c4a429b76'
run_c4_scalar(json.loads(payload_bytes))
