"""Kaggle-only grid and real-method fixtures, with analytic toy velocities."""
from pathlib import Path
import types
import unittest
from schedule_adapter import method_source,scheduled_source,schedule_steps,bind_scheduled,infer_scheduled


class ScheduleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert Path('/kaggle/input').exists()
        import torch
        cls.torch=torch
        cls.model_source=Path('pinned_model_source.txt').read_text()
        cls.source=scheduled_source(cls.model_source)

    def model(self,linear=False):
        torch=self.torch
        class Transformer:
            device='cpu'
            def __init__(self):self.times=[]
            def forward(self,**kw):
                self.times.append(float(kw['timestep'].item()))
                x=kw['hidden_states']
                return (x*.2 if linear else torch.ones_like(x)*.25,)
            def __call__(self,**kw):return self.forward(**kw)
        class Progress:
            def update(self,n):pass
        model=types.SimpleNamespace(transformer=Transformer(),audio_seq_len=2)
        model.encode_duration=lambda duration:torch.ones(1,1,3)
        model.encode_text=lambda prompt:(torch.ones(1,2,3),torch.ones(1,2,dtype=torch.bool))
        model.fc_text=lambda x:x
        model.fc_text_audio=lambda x:x
        namespace=dict(torch=torch,tqdm=lambda *a,**k:Progress())
        exec(compile(method_source(self.model_source),'<pinned-flow>','exec'),namespace)
        model.inference_flow=types.MethodType(namespace['inference_flow'],model)
        return model

    def run_method(self,mesh,linear=False,patched=True):
        model=self.model(linear);model._v26_mesh=mesh
        if patched:model.inference_flow=bind_scheduled(model.inference_flow,self.source,model)
        x=self.torch.arange(6,dtype=self.torch.float32).reshape(1,2,3)/10
        y=model.inference_flow(x.clone(),'test',num_inference_steps=10,guidance_scale=1,duration=30,disable_progress=True)
        return x,y,model.transformer.times

    def test_uniform_real_method_identity(self):
        for linear in [False,True]:
            _,a,ta=self.run_method('U10',linear,False);_,b,tb=self.run_method('U10',linear)
            self.assertTrue(self.torch.equal(a,b));self.assertEqual(ta,tb)

    def test_endpoints_positive_widths_and_ten_evaluations(self):
        for mesh in ['T10','R10']:
            t,dt=schedule_steps(10,mesh)
            self.assertEqual(len(t),10);self.assertEqual(float(t[0]),1.)
            self.assertEqual(float(t[-1]-dt[-1]),0.)
            self.assertTrue(bool((dt>0).all()));self.assertAlmostEqual(float(dt.sum()),1.,places=6)
            _,_,actual=self.run_method(mesh);self.assertEqual(actual,t.tolist())

    def test_train_quantiles_match_cdf(self):
        t,_=schedule_steps(10,'T10');q=self.torch.linspace(1.,0.,11)[:-1]
        self.assertTrue(self.torch.allclose(.5*t+.5*t*t,q,atol=1e-7))

    def test_reverse_is_reflected_grid(self):
        a,_=schedule_steps(10,'T10');b,_=schedule_steps(10,'R10')
        full=self.torch.cat([a,self.torch.zeros(1)])
        self.assertTrue(self.torch.allclose(b,(1-full.flip(0))[:-1],atol=1e-7))

    def test_constant_velocity_covers_interval(self):
        for mesh in ['T10','R10']:
            x,y,_=self.run_method(mesh)
            self.assertTrue(self.torch.allclose(y,x+.25,atol=2e-7,rtol=0))

    def test_linear_velocity_uses_each_width(self):
        for mesh in ['T10','R10']:
            x,y,_=self.run_method(mesh,True);_,dt=schedule_steps(10,mesh)
            closed=x*self.torch.prod(1+.2*dt)
            self.assertTrue(self.torch.allclose(y,closed,atol=2e-7,rtol=0))

    def test_restore_after_inference_exception(self):
        model=self.model();original=model.inference_flow;forward=model.transformer.forward
        class Engine:
            def load(self):pass
            def infer(self,*args):raise ValueError('fixture failure')
        engine=Engine();engine.model=model
        config=types.SimpleNamespace(solver='Euler',steps=10,guidance=1,skip_redundant=True,stitch='fix',amp=False,vae_fp16=False)
        with self.assertRaises(ValueError):infer_scheduled(engine,None,None,config,'T10',self.source)
        self.assertEqual(model.inference_flow,original);self.assertEqual(model.transformer.forward,forward)
        self.assertFalse(hasattr(model,'_v26_mesh'))
        with self.assertRaises(SyntaxError):infer_scheduled(engine,None,None,config,'T10','def broken(')
        self.assertEqual(model.inference_flow,original);self.assertEqual(model.transformer.forward,forward)
        self.assertFalse(hasattr(model,'_v26_mesh'))

    def test_patch_fails_closed_on_changed_source(self):
        with self.assertRaises(AssertionError):scheduled_source(self.model_source.replace('timesteps = timesteps[:-1]','timesteps = timesteps[1:]'))
        with self.assertRaises(AssertionError):schedule_steps(10,'adaptive_after_metrics')


if __name__=='__main__':unittest.main()
