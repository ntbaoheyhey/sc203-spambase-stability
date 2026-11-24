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

import base64,gzip
payload_bytes=gzip.decompress(base64.b85decode('ABzY8000000u#Mj+j3gD68#sR1L)E%wemWja2`)hxpZm8Ol-p#l1xr2|9+OhvDtt<o=L@|DyGcdTk6Z|wU+R=*>?TuzUtMgZD;TQJF}jg7c+Y|-dS=M@0_ucj32*aD|kD8XFYpAKDERW`EUm(iQ~HDjY+fL-_5r9c5|aw+w1H&%-+vzA$BHn5U#|{Tf*bi*%oswu~q6>TJla(F`lIoWn(KjqLQMC8P8tr^mc6Z+tbd+gCF<(C4W|Y{%!W3tM%RZ`BCrh^ycbbJFd(5kNh=%xL$6nGk*Trh51Ljx%sr6ukO0u>s{6PW_7dP&F@EWo4mWmU8k2U^QX32FCP}YYWl%0$8rlSj=LVit-kdU14pSjr_5e`vpEFc)dd?3bMHdlhG2T*m`x0}Br1|T5|U=$-;FSOf7>{EKMlm>kW^4Niq)}Fw%D)sSXhD@aqOBcH5TpO;P<(3<*d=x7E+0&jX-|;2SIFi`NO3E`n_(i51(Gz`){ZF?it-ArB$h&s|hL^y|1CW+I@(WEOK3#y>v$neNKj2u7X<h*0|2TW8?bQM(a-7LsK29@#T7bqvOry&)NI9h|vcZyo+opki46HUTyze-^||oMY7It41y=^^6KX4o*?4U<Y_GL{qZf)S!~<8?}z%|U06^OIg<oUgxjN?EEtjv14D;bI9XU0hOM)PjHi*i$;!zXn?m?LRvt*3plhFGl=2LE4};=up*I#CI|>(}mvc3RT1uq`7co@G81K=T9WTk=NBowJs|krn=z-A&9XO0$qF8!6=uP4{hhB2I=MEHMmIOt`#ZzFTp_IfZwdU*)rL)>htK9@s*x87=)2O4;zZ7~;dq0OB_<>Th-TRhGDOyb=jRApxCBi@j0f*KDd!;xbsw`e=Z3wt}eKqtLIJUx(9dZ+R(#;ga0AS(abp}Ba(2;i`Sn@HY<9h)uGS0q)!GKmV6k~|N19Fp<lgB8>L^!<8v5!K=L=<f#6W!$2F-tI4&oTIz?K2EMQS{Gaa9i^Y8o<1!eIM3+o&kwN6LhGDaHy=#J1r<QLMCN|Uy=;ESL+-awy|)=<So>tRDz)RIT-#-DCbC&E(+O_ip@4=TR<*WQ4&+3XD~n<$i|Gh?Bd``<!)VRo!D2E?$f_R;>8%w!8qCe85nad$%O<OhX7G$dh#B5ADYW>YO19vbcr<}F=I?OYEweAnzd-G_SImt7MKIC_{eygpP-S0N3#d^mqEb`$VZ>RmB~3Dri{o0s^k=3Kx6cdB2X*AS#c9I25;CTvWF=U&&L2687~_KBTtw(IETdf6EGfU`<xITRr1?{@nPMuDR&W!fS#1t5ffxe2}Mh_(4|?_N1sijq!GHqG>acGK@9<uqUaE>$#Q%<FrJ2T4#tMwY!pJ}R@g{0F>33e6o3uWgPGN<_Rt{mu%%`z%tnhfTS2fc{8BJZwtogj7RV6>=?M_V1(dDU+oZ~^W5774YOC?pDs)<OxdutCIqup(?5)2Vj3f?FVkTpQwG%vzZXalQfFhkhB0ygnatUHExtO4oCN~=d$c|nDqY0P+)*1*(i4$T?;C$m^@Xv80hoJ@{qe@W5Q)vsgX~fDYHy-8toEsml>Kk+8VcqB9SYw6Ul#qeA&`nhhv70QeHIuCkoG?w%ABb0h+iE#+4G}}SHsiFuAvd0cat=q-8>q6K*;R*WJNly|s8|y<muv@V`q4I+K2lNM+#&mNb%Y8#X}^{mkGFpYN3b>KgE0joq)~xnO(mlRJ7ZdgKpp!RT<f?&C4!>Fq%1X>R3W>2`v)Eoay^N0eyI3~<^x!O6g>VJNLU*MS`<A2SIE;_!Foe%J_|<py)n!!A^YI=G%=?EPmE*w9A133GV~0#4JZ@CN>0ESts}DWRHz<j`<xpePmA7|8xQM_P0?jAn(i&=Fi{?!*+MV1+>ICRraPZ?@4$lgs-cHM*#+QKL#w$$<K;Kx#*<La!3eg79Ia^1POe&ve)LZq+6Xeo<Q%vPESKpWgbzUgWdv0~9mb<LV*Rz;c)a~HFd8Thjjo8#82@pc$fQuDcLvx}?Op<;Y%EaMoT!+tAbejmdr=tu*MpH^|Iw%Lq1IRvCw&baNY<sxU<5Tfh)fWUu)sS`z&MWbU<uQUrqTKYfS}2EIs}jwWMACFy60}ydKA$>!FonXWqM)+Lmgr~CB~y<UpTn=abEkzSUjxzJTYbr9O3Gjn5DRiUQVX;)S*_LF;GO3A?GWcB?u8Lk`qU@Qd`O(9{Yw^JPGB($*JubUPzPF%z<qRfZ#ZNlH_V{9m)mmEyW0xC<OOHRcl8;pwm?O*JAN_`)62e5fc$oR9c6dO}SOCJqxCv_ZhM!f)+7o3in)M2@&QuYK$Z)w15VEH5PF(gb=J@u<&jZju98h(eR}E*Ev7=gj-Vd;JApN6K;bfWcK`$Oa&zlXP8V1VFD;gNDa*FvtX2Q`Wn4Bz@3Aco;x`_6HfQ+2<Iu?XJ|ZpXY$rq+^_mPE27W_l|(FvF&8+7+zUJl5DJx4ZP(h=W5}?nflVp7yRIFLn{p<lw?pDIkPC-5aEpBuRb50MSw`1Fz{H%$*{p%U@j_fEL6s}mpV9dUBWe}MtN2TCc(nO56aq^P(pkEd6m9eo%okEcYa;ig0XywhVICdVS~}TMM*3kcQ={t2t5N9Po?1|D2tqkR5-kj%9t;TP;`s>}Q5^C|!|DNZCkLSe+VTPh9V!3_d7wNbPsi)paR7^lpD$=Un;;B>1f`xPdkxNw)7KO1J*9Z|{r9Kqzs)}D{dP4rHuDSo8>v5_vaWA$SG)bUcsV<zBx-u>mYi|W>pW%yXH#I@$&}Uxc+2W8-+z7jzO#%HIL4IhAt!@7ktt8q7)}XJufk-&3kx3VQVyy6)*AjZa7$1%j7Q$C8`|yZ8&t&;f;N2IJ=7<p949|~6@*N8wRzi7EWmTL3q#g|Od@)Pq<M9FZC9_ge%!2Ace{~*d)=(}UzJrY>-EP&OP2Lt^Q_z5weD7Ri*4L1Qg+BwDz-Hlrxhvp2vefs5gpc}uD&2D4ozFYU43<<cllOF79ST~Y<3g2r{ryp<BMJo2aI9MPE(WdwH72AG&raqqZ1_Qty(xBI862;);5Ald;-?>rw<=icOOP1%j-{Nxli48KK~Kge10Le<@PRbw%6<3cKO=CmeW{}(J$AEmG<9CZ*u(zWKXv<$9AyKr(QD)9~Nesp`+`saQ*yn&3yCK&+pcEI?s1s7hkS#aMP#zn{oYax7og5F2^Ibi_O>F_4@95y#>q{>-!JOhmCBPwJb|p+6*PArZJ2SQLLq+84dU5JNg=94;HTl)I@w|m|*HTX~`{N8ZKYIwe9MEh=oG{10J6blnP2{Ha0H48wmJVqi9SGLL4w}Mlg9QfCh?z`UZmGt6DAapYY*r1ijhr?ls?D-Rds4yvt9ZpwT$oKu=_{8doyLLxk`x=%MIbwzdqXJH9QonPMNuOWlw_SOU@Y5%fn{-F)4w4td0z<w-4<hXgGD*rJ+)$)Boz89v9AHw&5;{>Lp>Pq)nXm;HS0gI^}Mv<0)9a$}7qiw2Av2sSaXiuh6ym4$O*NNt}8rV-{RkAobg(3bybcZc$OF=UPpo|AG4)nynbqaHRcXJ{k~WLNQ0GKFFx!N#FyuLfE|TLj|BFu~a5m#beZ>|cPHWq=n#aBw>zHcUsf5!P~pDS8Asq3?5WI((Lr7itO3|M%6uG&c4rxYPjKPX)ZO+D)o%7rf_|qpJV7ZodEQ=S$tnQp_?LH5qsY7x%!?HHC#T<S^PwYG~hPxp@*GL_%v2_Pr(u_#9Z5f4`+eeIrxw$A>2sX3ZMYvW5IhHZYC9>}iS*Y6%4kB;T@11+igAUSl5=%C1!#6Te*F97J(HlxCv@L68M*FVsH%HYgU*DdvcCL-GW)c!SV`EXpw!HOloh_5Bg|av%3YQGfsbe>w%`Z5<^500'))
assert hashlib.sha256(payload_bytes).hexdigest()=='6aeab85a22f651c62c7b0835fb9c9b96ea2d7ce720bff540571c89c0931f885b'
run_waveforms(json.loads(payload_bytes))
