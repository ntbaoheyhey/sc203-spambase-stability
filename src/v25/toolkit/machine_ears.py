"""Blinded pairwise audio-LLM ear. Outputs remain unvalidated until TRAIN gates."""
import hashlib
import json
from pathlib import Path
import time

KEYS=('pitch_steps_or_lost_vibrato','metallic_vocal_timbre','unclear_words',
      'smeared_attacks','attenuated_instrument','lost_high_frequency_detail',
      'longer_reverb_tail','clicks_or_crackle','buzz_or_clipping',
      'tonal_balance_change','stereo_image_change','loudness_or_pumping_change',
      'doubled_attacks_or_comb','timing_drift')
CODE_KEY={'E1':KEYS[0],'E2':KEYS[3],'E3':KEYS[5],'E4':KEYS[6],'E5':KEYS[7],
          'E6':KEYS[9],'E7':KEYS[10],'E8':KEYS[11],'E9':KEYS[12],'E10':KEYS[13]}
SYMMETRIC={KEYS[9],KEYS[10],KEYS[11]}


def parse_verdict(text):
    clean=text.strip()
    if clean.startswith('```') and clean.endswith('```'):
        lines=clean.splitlines();clean='\n'.join(lines[1:-1])
    try:
        obj=json.loads(clean)
        if not isinstance(obj,dict) or set(obj)!=set(KEYS):raise ValueError('schema')
        if not all(v in ['A','B','SAME','NA'] for v in obj.values()):raise ValueError('labels')
        return obj
    except (ValueError,TypeError):return None


def canonical_scores(verdict,candidate_slot):
    if verdict is None:return {key:None for key in KEYS}
    assert candidate_slot in ['A','B']
    result={}
    for key,value in verdict.items():
        result[key]=None if value=='NA' else (0 if value=='SAME' else (
            1 if key in SYMMETRIC or value==candidate_slot else -1))
    return result


class QwenEar:
    def __init__(self,model_root,prompt):
        assert Path('/kaggle/input').exists(),'All model calls are Kaggle-only'
        import torch
        from transformers import AutoProcessor,Qwen2AudioForConditionalGeneration
        assert torch.cuda.device_count()==2
        torch.manual_seed(20261115);torch.cuda.manual_seed_all(20261115)
        self.prompt=prompt;self.torch=torch
        self.processor=AutoProcessor.from_pretrained(str(model_root),local_files_only=True,trust_remote_code=False)
        self.model=Qwen2AudioForConditionalGeneration.from_pretrained(str(model_root),local_files_only=True,
            trust_remote_code=False,torch_dtype=torch.float16,device_map='auto',
            max_memory={0:'11GiB',1:'11GiB'},attn_implementation='sdpa').eval().requires_grad_(False)
        assert all(str(v) not in ['cpu','disk'] for v in self.model.hf_device_map.values()), 'T4-only feasibility failed'
        self.device=self.model.device
        self.prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest()

    def compare(self,recording_a,recording_b,sr=44100):
        import numpy as np
        from scipy.signal import resample_poly
        from math import gcd
        start=time.perf_counter();audios=[]
        target=int(self.processor.feature_extractor.sampling_rate)
        for wave in [recording_a,recording_b]:
            assert wave.ndim==2 and wave.shape[1]==2 and np.isfinite(wave).all()
            assert len(wave)<=30*sr
            factor=gcd(sr,target)
            audios.append(resample_poly(wave.mean(axis=1),target//factor,sr//factor).astype(np.float32))
        content=[dict(type='text',text='Recording A:'),dict(type='audio',audio_url='recording_a'),
                 dict(type='text',text='Recording B:'),dict(type='audio',audio_url='recording_b'),
                 dict(type='text',text=self.prompt)]
        text=self.processor.apply_chat_template([dict(role='user',content=content)],add_generation_prompt=True,tokenize=False)
        inputs=self.processor(text=text,audios=audios,sampling_rate=target,return_tensors='pt',padding=True)
        inputs={k:v.to(self.device,dtype=self.torch.float16) if v.is_floating_point() else v.to(self.device) for k,v in inputs.items()}
        with self.torch.inference_mode():
            generated=self.model.generate(**inputs,max_new_tokens=512,do_sample=False,use_cache=True)
        raw=self.processor.batch_decode(generated[:,inputs['input_ids'].shape[1]:],skip_special_tokens=True,clean_up_tokenization_spaces=False)[0]
        verdict=parse_verdict(raw)
        return dict(verdict=verdict,schema_valid=verdict is not None,raw_response=raw,
            prompt_sha256=self.prompt_sha256,wall_s=time.perf_counter()-start,
            new_tokens=int(generated.shape[1]-inputs['input_ids'].shape[1]),
            peak_vram_bytes=[self.torch.cuda.max_memory_allocated(i) for i in range(2)],
            stereo_limitation='Qwen preprocessing is mono; E7 eligibility still requires independent validation')
