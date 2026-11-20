"""Optional TRAIN-fitted, frozen multiscale waveform features for round two."""
from collections.abc import Mapping
import math
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F

from .data import file_hash
from .losses import ReconstructionLoss


class ScaleCritic(nn.Module):
    def __init__(self):
        super().__init__()
        self.blocks = nn.ModuleList([
            nn.Conv1d(2,16,15,padding=7),
            nn.Conv1d(16,32,17,stride=4,padding=8),
            nn.Conv1d(32,64,17,stride=4,padding=8)])
        self.score = nn.Conv1d(64,1,3,padding=1)

    def forward(self,wave):
        features=[]
        for block in self.blocks:
            wave=F.leaky_relu(block(wave),negative_slope=0.2)
            features.append(wave)
        return self.score(wave),features


class WaveCritic(nn.Module):
    def __init__(self):
        super().__init__()
        self.scales = nn.ModuleList(ScaleCritic() for _ in range(3))

    def forward(self,wave):
        if wave.ndim != 3 or wave.shape[1] != 2:
            raise ValueError('Expected native stereo B,C,T')
        logits, features = [], []
        for i,model in enumerate(self.scales):
            if i:
                wave = F.avg_pool1d(wave,kernel_size=4,stride=2,padding=1)
            score, hidden = model(wave)
            logits.append(score)
            features.extend(hidden)
        return logits,features


def critic_step(model,optimizer,clean,synthesis,*,split):
    if split != 'POOL_TRAIN' or clean.shape != synthesis.shape:
        raise ValueError('Fit the critic only on paired SonicMaster TRAIN crops')
    optimizer.zero_grad(set_to_none=True)
    real,_ = model(clean.detach())
    fake,_ = model(synthesis.detach())
    loss = torch.stack([F.relu(1-r).mean()+F.relu(1+f).mean() for r,f in zip(real,fake)]).mean()
    if not torch.isfinite(loss):
        raise FloatingPointError('Nonfinite critic objective')
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(),1.0,error_if_nonfinite=True)
    optimizer.step()
    return loss.detach()


class FeatureMatchingObjective(nn.Module):
    def __init__(self,critic,weight):
        super().__init__()
        if not math.isfinite(weight) or weight <= 0:
            raise ValueError('Expected a finite positive feature weight')
        self.base = ReconstructionLoss()
        self.critic = critic.eval().requires_grad_(False)
        self.weight = weight

    def forward(self,predicted,target):
        loss, parts = self.base(predicted,target.detach())
        with torch.autocast(device_type=predicted.device.type,enabled=False):
            with torch.no_grad():
                _,refs = self.critic(target.detach().float())
            _,generated = self.critic(predicted.float())
            fm = torch.stack([(x-y).abs().mean() for x,y in zip(generated,refs)]).mean()
        return loss+self.weight*fm, dict(parts,feature_matching=fm.detach())


def load_objective(args):
    weight = getattr(args,'feature_weight',0.0)
    path = getattr(args,'critic_state',None)
    digest = getattr(args,'critic_sha256',None)
    if weight == 0 and path is None and digest is None:
        return ReconstructionLoss()
    if not path or not digest or weight <= 0 or not math.isfinite(weight) or file_hash(path) != digest:
        raise ValueError('Feature matching needs a positive weight and a hash-bound TRAIN critic')
    stored = torch.load(Path(path),map_location='cpu',weights_only=True)
    if (not isinstance(stored,Mapping) or stored.get('split') != 'POOL_TRAIN'
            or stored.get('manifest_sha256') != args.manifest_sha256
            or stored.get('split_lock_sha256') != args.split_lock_sha256):
        raise ValueError('Critic training release differs from the decoder TRAIN release')
    critic = WaveCritic()
    critic.load_state_dict(stored['state'],strict=True)
    return FeatureMatchingObjective(critic,weight)
