"""Two TRAIN-only critic updates and two adapter updates, followed by a DEV_FIT forward check."""
from pathlib import Path
import tempfile


def run_feature_smoke(train, dev, vae, device):
    from types import SimpleNamespace
    import torch
    from iad.data import file_hash
    from iad.feature_matching import WaveCritic, critic_step, load_objective
    from iad.model import IADDecoder
    from iad.nct_contract import HOP

    frames, start, halo = 12, 16*HOP, 2*HOP
    train_rows, dev_rows = smoke_rows(train), smoke_rows(dev)
    torch.manual_seed(20333)
    critic=WaveCritic().to(device)
    opt=torch.optim.AdamW(critic.parameters(),lr=1e-4,weight_decay=0)
    for row in train_rows:
        window=slice(start,start+frames*HOP)
        clean=train._read(row['clean'])[:,window][None].to(device)
        synthesis=train._read(row['s_float'])[:,window][None].to(device)
        critic_step(critic,opt,clean,synthesis,split=row['c3_record']['split'])
    with tempfile.TemporaryDirectory(prefix='iad-critic-') as storage:
        weights=Path(storage)/'smoke.pt'
        args=SimpleNamespace(critic_state=str(weights),feature_weight=0.1,manifest_sha256=train.digest,
                             split_lock_sha256=train.spec['split_lock_sha256'])
        torch.save(dict(state=critic.state_dict(),split='POOL_TRAIN',manifest_sha256=train.digest,
                        split_lock_sha256=args.split_lock_sha256),weights)
        args.critic_sha256=file_hash(weights)
        objective=load_objective(args).to(device)
    torch.manual_seed(20333)
    model=IADDecoder(vae,width=32).to(device)
    opt=torch.optim.AdamW(model.trainable_parameters(),lr=1e-4,weight_decay=0)
    for dataset, rows, training in [(train,train_rows,True),(dev,dev_rows,False)]:
        model.train(training)
        for row in rows:
            c,x,z=dataset.crop(row,start=start,frames=frames,latent_source='sonic',no_x=False,chunk_index=0)
            c,x,z=[value[None].to(device) for value in (c,x,z)]
            with torch.set_grad_enabled(training):
                predicted=model(z,x)
                total,parts=objective(predicted[...,halo:-halo],c[...,halo:-halo])
                if predicted.shape!=c.shape or not torch.isfinite(total) or not torch.isfinite(parts['feature_matching']):
                    raise ValueError('Feature-matching smoke produced an invalid native result')
                if training:
                    opt.zero_grad(set_to_none=True)
                    total.backward()
                    torch.nn.utils.clip_grad_norm_(model.trainable_parameters(),1,error_if_nonfinite=True)
                    opt.step()
    if any(p.requires_grad or p.grad is not None for p in objective.critic.parameters()):
        raise ValueError('Frozen critic changed during adapter updates')
    return dict(n_train=len(train_rows),n_dev_fit=len(dev_rows),critic_steps=len(train_rows),adapter_steps=len(train_rows),
                train_ids=[r['row_id'] for r in train_rows],dev_ids=[r['row_id'] for r in dev_rows],
                critic_parameters=sum(p.numel() for p in critic.parameters()),quality_metrics_computed=0,
                scope='Mechanics at smoke weight 0.1; full loss choice depends on E3 DEV_FIT32')
