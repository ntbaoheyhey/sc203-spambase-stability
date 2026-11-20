import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest

import torch
from iad.data import file_hash
from iad.feature_matching import WaveCritic, critic_step, load_objective
from iad.losses import ReconstructionLoss


class PerceptualOption(unittest.TestCase):
    def test_control_gradient_and_training_release(self):
        torch.manual_seed(20333)
        clean=torch.randn(1,2,4096)*0.1
        synth=clean+0.02*torch.randn_like(clean)
        critic=WaveCritic()
        opt=torch.optim.AdamW(critic.parameters(),lr=1e-4)
        with self.assertRaises(ValueError):
            critic_step(critic,opt,clean,synth,split='DEV_FIT')
        critic_step(critic,opt,clean,synth,split='POOL_TRAIN')
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'critic.pt'
            torch.save(dict(split='POOL_TRAIN',manifest_sha256='a',split_lock_sha256='b',state=critic.state_dict()),path)
            args=SimpleNamespace(feature_weight=0.2,critic_state=str(path),critic_sha256=file_hash(path),
                                 manifest_sha256='a',split_lock_sha256='b')
            objective=load_objective(args)
            predicted=synth.clone().requires_grad_(True)
            target=clean.clone().requires_grad_(True)
            total,parts=objective(predicted,target)
            base,_=objective.base(predicted,target.detach())
            feature_grad=torch.autograd.grad(total-base,predicted,retain_graph=True)[0]
            self.assertTrue(torch.isfinite(feature_grad).all())
            self.assertGreater(feature_grad.abs().sum().item(),0)
            self.assertGreater(parts['feature_matching'].item(),0)
            total.backward()
            self.assertTrue(torch.isfinite(predicted.grad).all())
            self.assertIsNone(target.grad)
            self.assertTrue(all(p.grad is None and not p.requires_grad for p in objective.critic.parameters()))
            self.assertEqual(objective(clean,clean)[1]['feature_matching'].item(),0)
            args.manifest_sha256='other'
            with self.assertRaises(ValueError):
                load_objective(args)

    def test_original_objective(self):
        self.assertIsInstance(load_objective(SimpleNamespace()),ReconstructionLoss)
        with self.assertRaises(ValueError):
            load_objective(SimpleNamespace(feature_weight=1.0))
