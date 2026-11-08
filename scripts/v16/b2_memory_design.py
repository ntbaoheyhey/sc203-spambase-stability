"""Static B2 architecture accounting on meta tensors, no data or training."""
from common import *
import importlib.metadata
import torch


def main():
    ctx=launch('b2-memory-design',__file__,device='cpu_meta',parameters=dict(
        rank=32,latent_context_per_side=16,crop_central_frames=90112,
        mixed_precision_bytes=2,training=False,inference=False))
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
    from diffusers import AutoencoderOobleck
    import diffusers.models.autoencoders.autoencoder_oobleck as implementation
    receipt=read(OUT/'vae-mode-check/result.json')['vae_config']
    assert sha(receipt['path'])==receipt['sha256']
    config=read(receipt['path'])
    with torch.device('meta'):
        model=AutoencoderOobleck.from_config(config)
    count=lambda module:sum(p.numel() for p in module.parameters())
    rank=ctx['parameters']['rank']; channels=[1024,512,256,128,128]
    # Two 1x1 projections C->r->C plus a 64->C edit-conditioned gate per scale.
    adapters=[dict(channels=c,rank=rank,
        residual_parameters=c*rank+rank+rank*c+c,
        gate_parameters=64*c+c) for c in channels]
    shapes=[]
    for frames in [1320960,90112+2*16*2048]:
        latent_frames=frames//2048
        scales=[];length=latent_frames
        for stride,c in zip([8,8,4,4,2],channels):
            length*=stride
            scales.append(dict(channels=c,frames=length,elements=c*length,
                activation_mib_fp16=2*c*length/2**20))
        shapes.append(dict(input_frames=frames,seconds=frames/44100,
            latent_frames=latent_frames,decoder_stage_outputs=scales,
            five_skip_outputs_mib_fp16=sum(s['activation_mib_fp16'] for s in scales)))
    implementation_file=Path(implementation.__file__)
    # Dependency file is local-only; export a package-relative label and its hash.
    result=dict(utc=now(),status='DESIGN_ACCOUNTING_COMPLETE',
        training_launched=False,device_memory_measured=False,config=receipt,
        diffusers_version=importlib.metadata.version('diffusers'),
        implementation=dict(path='diffusers/models/autoencoders/autoencoder_oobleck.py',sha256=sha(implementation_file)),
        base_parameters=dict(total=count(model),encoder=count(model.encoder),decoder=count(model.decoder)),
        fp32_base_weights_mib=4*count(model)/2**20,adapters=adapters,
        total_adapter_parameters=sum(a['residual_parameters']+a['gate_parameters'] for a in adapters),
        shapes=shapes,
        caveats=['Feature tensor sums are not peak GPU memory.',
            'Frozen decoder parameters still require activation gradients when adapters precede decoder layers.',
            'Convolution workspaces, residual units, optimizer state and allocator overhead are excluded.',
            'The context length is a planning assumption from Stable Audio Open, not a verified boundary guarantee for B2.',
            'No T4 training feasibility or throughput is claimed.'])
    dest=OUT/'b2-memory-design';dest.mkdir()
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],config=receipt,
        implementation=result['implementation'],synthetic_meta_only=True))
    put(dest/'result.json',result)
    record(ctx,'v16_b2_memory_design',[dest/'intent.json',dest/'result.json'],status=result['status'],split='not_applicable')
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
