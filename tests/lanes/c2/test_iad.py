"""Numerical mechanics only; run on Kaggle, never as TRAIN quality evidence."""
import json
from pathlib import Path
import tempfile
import torch
from diffusers import AutoencoderOobleck
from iad.model import IADDecoder
from iad.losses import ReconstructionLoss
from iad.checkpoint import save_checkpoint, load_checkpoint
from iad.data import AudioManifest, assert_source_disjoint, file_hash
from iad.train import evaluate_probes


def tiny(no_x=False, checkpointing=False):
    torch.manual_seed(41)
    vae = AutoencoderOobleck(encoder_hidden_size=4, decoder_channels=4,
        decoder_input_channels=2, channel_multiples=[1,2], downsampling_ratios=[2,4])
    return IADDecoder(vae, width=4, no_x=no_x, gradient_checkpointing=checkpointing)


def inputs():
    g = torch.Generator().manual_seed(203)
    return torch.randn(1,2,16,generator=g)*0.1, torch.randn(1,2,128,generator=g)*0.1


def one_step(model, optimizer, z, x):
    optimizer.zero_grad()
    y = model(z, None if model.no_x else x)
    loss = (y-x).square().mean()
    loss.backward(); optimizer.step()
    return float(loss.detach())


def test_zero_and_off():
    m=tiny(); z,x=inputs()
    with torch.no_grad():
        expected=m.vae.decoder(z)
        assert torch.equal(expected,m(z,x)), "Zero-init changed original decoder"
        for a in m.adapters:
            a.out.weight.fill_(0.01)
        assert torch.equal(expected,m(z,None,w=0)), "w=0 failed exact reference bypass"
        assert not torch.equal(m(z,x),m(z,-x)), "Trained residual ignores X"
    return {"zero_max_abs":0.0,"off_max_abs":0.0}


def test_gradient_and_no_x():
    z,x=inputs(); m=tiny(checkpointing=True)
    (m(z,x)-x).square().mean().backward()
    assert all(p.grad is None for p in m.vae.parameters())
    assert all(a.out.weight.grad is not None and a.out.weight.grad.abs().sum()>0 for a in m.adapters)
    d=tiny(no_x=True)
    d(z).square().mean().backward()
    assert any(p.grad is not None for p in d.vae.decoder.parameters())
    assert all(p.grad is None for p in d.vae.encoder.parameters())
    try: d(z,x)
    except ValueError: pass
    else: raise AssertionError("No-X accepted X")
    return {"frozen_base":True,"adapter_gradients":True,"no_x_is_decoder_ft":True}


def test_checkpoint_parity():
    z,x=inputs()
    a=tiny(checkpointing=False); b=tiny(checkpointing=True)
    # Identical post-init learned weights exercise gradients through every block.
    for m in (a,b):
        for adapter in m.adapters:
            torch.nn.init.constant_(adapter.out.weight,0.01)
    ya=a(z,x); yb=b(z,x)
    assert torch.equal(ya,yb)
    ya.square().mean().backward(); yb.square().mean().backward()
    err=max(float((pa.grad-pb.grad).abs().max())
            for pa,pb in zip(a.trainable_parameters(),b.trainable_parameters()))
    assert err<1e-7, err
    return {"gradient_max_abs":err}


def test_resume_and_loss():
    z,x=inputs(); m=tiny(); opt=torch.optim.AdamW(m.trainable_parameters(),lr=0.01)
    scaler=torch.amp.GradScaler("cuda",enabled=False)
    losses=[one_step(m,opt,z,x) for _ in range(12)]
    with tempfile.TemporaryDirectory() as directory:
        p=Path(directory)/"resume.pt"; recipe={"test":"synthetic-only","seed":41}
        progress={"initial_probe":{"mean_loss":1.0},"probes":[{"source_id":"synthetic"}]}
        save_checkpoint(p,m,opt,scaler,recipe=recipe,step=12,elapsed_seconds=1,progress=progress)
        expected=one_step(m,opt,z,x)
        state=m.learned_state()
        other=tiny(); oo=torch.optim.AdamW(other.trainable_parameters(),lr=0.01)
        ss=torch.amp.GradScaler("cuda",enabled=False)
        restored={}
        step,elapsed=load_checkpoint(p,other,oo,ss,recipe=recipe,expected_sha256=file_hash(p),progress=restored)
        assert restored==progress
        actual=one_step(other,oo,z,x)
        assert step==12 and elapsed==1
        assert expected==actual, (expected,actual)
        assert all(torch.equal(v,other.learned_state()[k]) for k,v in state.items())
        try: load_checkpoint(p,other,oo,ss,recipe={"changed":True},expected_sha256=file_hash(p))
        except ValueError: pass
        else: raise AssertionError("Changed recipe accepted")
    assert losses[-1]<losses[0],losses
    return {"synthetic_loss_first":losses[0],"synthetic_loss_last":losses[-1],
            "resume_loss_abs_error":abs(expected-actual),"not_train_smoke":True}


def test_loss_finite():
    z,x=inputs(); y=x.clone().requires_grad_()
    loss,parts=ReconstructionLoss((16,32))(y,x)
    assert float(loss)==0
    loss.backward(); assert torch.isfinite(y.grad).all()
    silence=torch.zeros_like(x,requires_grad=True)
    loss,_=ReconstructionLoss((16,32))(silence,torch.zeros_like(x))
    loss.backward(); assert torch.isfinite(silence.grad).all()
    return {"identity_loss":0.0,"silence_gradients_finite":True}


def test_manifest_guards():
    import numpy as np
    import soundfile as sf
    with tempfile.TemporaryDirectory() as directory:
        root=Path(directory); audio=root/"clean.wav"
        sf.write(audio,np.zeros((8192,2),dtype=np.float32),44100,subtype="FLOAT")
        row={"source_id":"synthetic-1","variant_id":"0","group":"synthetic",
             "degradations":["synthetic"],"support_samples":8192,
             "clean":{"path":"clean.wav","sha256":file_hash(audio)},
             "degraded":{"path":"missing-X.wav","sha256":"0"*64}}
        spec={"owner":"C3","schema":1,"split":"POOL_TRAIN","sample_rate":44100,
              "latent_hop":2048,"rows":[row]}
        p=root/"manifest.json";p.write_text(json.dumps(spec))
        train=AudioManifest(p,file_hash(p),"POOL_TRAIN",root)
        values,_=train.sample(3,5,frames=2,latent_source="oracle",no_x=True)
        assert values[1] is None and values[0].shape==(2,4096)
        a,ca=train.sample(3,5,frames=2,latent_source="oracle",no_x=True)
        b,cb=train.sample(3,5,frames=2,latent_source="oracle",no_x=True)
        assert ca==cb and torch.equal(a[0],b[0])
        spec["split"]="DEV_FIT";p.write_text(json.dumps(spec))
        dev=AudioManifest(p,file_hash(p),"DEV_FIT",root)
        try: assert_source_disjoint(train,dev)
        except ValueError: pass
        else: raise AssertionError("Source leakage accepted")
        spec["split"]="DEV_GATE";p.write_text(json.dumps(spec))
        try: AudioManifest(p,file_hash(p),"DEV_GATE",root)
        except ValueError: pass
        else: raise AssertionError("DEV_GATE accepted by C2")
    return {"no_x_loader_does_not_read_X":True,"source_overlap_rejected":True,
            "gate_rejected":True,"stateless_sampling":True}


def test_c3_release_and_fixed_probe():
    import hashlib
    import numpy as np
    import soundfile as sf
    with tempfile.TemporaryDirectory() as directory:
        root=Path(directory); item=root/"items"/"synthetic_deg1";item.mkdir(parents=True)
        audio=item/"C.flac"
        sf.write(audio,np.zeros((8192,2),dtype=np.float32),44100,subtype="PCM_16")
        decoded,_=sf.read(audio,dtype="float32",always_2d=True)
        lock="a"*64
        record=dict(source_id="synthetic",row_id=item.name,split="POOL_TRAIN",inner_split="train",
            sample_rate=44100,channels=2,frames=8192,score_support=[0,8192],split_lock_sha256=lock,
            types=["synthetic"],groups=["synthetic"],C_flac_sha256=file_hash(audio),
            C_pcm_float32_sha256=hashlib.sha256(decoded.tobytes()).hexdigest(),
            X_flac_sha256="0"*64,X_pcm_float32_sha256="0"*64,
            files=[dict(name="C.flac",sha256=file_hash(audio),bytes=audio.stat().st_size),
                   dict(name="X.flac",sha256="0"*64,bytes=1)])
        spec=dict(status="COMPLETE",campaign="v33",rows=[record],failures=[],n_requested=1,
                  n_complete=1,split_lock_sha256=lock)
        p=root/"result.json";p.write_text(json.dumps(spec))
        data=AudioManifest(p,file_hash(p),"POOL_TRAIN",root,split_lock_sha256=lock)
        probes=data.fixed_probes(20333,2)
        assert probes==data.fixed_probes(20333,2)
        model=tiny(no_x=True); model.train()
        objective=ReconstructionLoss((16,32))
        before={k:v.clone() for k,v in model.state_dict().items()}
        a=evaluate_probes(model,objective,data,probes,"oracle",True,0,"cpu")
        b=evaluate_probes(model,objective,data,probes,"oracle",True,0,"cpu")
        assert a==b and a["n_sources"]==1 and model.training
        assert all(torch.equal(v,model.state_dict()[k]) for k,v in before.items())
        try: AudioManifest(p,file_hash(p),"DEV_FIT",root,split_lock_sha256=lock)
        except ValueError: pass
        else: raise AssertionError("Wrong split accepted")
        try: AudioManifest(p,file_hash(p),"POOL_TRAIN",root,split_lock_sha256="b"*64)
        except ValueError: pass
        else: raise AssertionError("Wrong split lock accepted")
        record["C_pcm_float32_sha256"]="0"*64;p.write_text(json.dumps(spec))
        invalid=AudioManifest(p,file_hash(p),"POOL_TRAIN",root,split_lock_sha256=lock)
        try: invalid.sample(1,1,frames=2,latent_source="oracle",no_x=True)
        except ValueError: pass
        else: raise AssertionError("Wrong decoded waveform hash accepted")
    return {"c3_stage_schema":True,"no_x_does_not_open_X":True,"fixed_probe_repeatable":True,
            "probe_preserves_weights_and_mode":True,"split_and_pcm_hash_guards":True}


def run_all():
    torch.set_num_threads(2)
    tests=[test_zero_and_off,test_gradient_and_no_x,test_checkpoint_parity,
           test_resume_and_loss,test_loss_finite,test_manifest_guards,test_c3_release_and_fixed_probe]
    rows=[]
    for test in tests:
        try: rows.append({"test":test.__name__,"pass":True,"details":test()})
        except Exception as e: rows.append({"test":test.__name__,"pass":False,"error":repr(e)})
    return rows
