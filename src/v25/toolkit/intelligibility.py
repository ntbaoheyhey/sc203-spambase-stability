"""Frozen ASR transcript-instability ear and TRAIN masking injection."""
import hashlib
from pathlib import Path
import time
import unicodedata


def normalize(text):
    text = unicodedata.normalize('NFC', text).lower()
    return ' '.join(''.join(' ' if unicodedata.category(c)[0] in 'PS' else c for c in text).split())


def distance(reference, candidate):
    previous = list(range(len(candidate)+1))
    for i, a in enumerate(reference, 1):
        current = [i]
        for j, b in enumerate(candidate, 1):
            current.append(min(current[-1]+1, previous[j]+1, previous[j-1]+int(a != b)))
        previous = current
    return previous[-1]


def transcript_scores(reference, candidate):
    a, b = normalize(reference), normalize(candidate)
    chars_a, chars_b = ''.join(a.split()), ''.join(b.split())
    words_a, words_b = a.split(), b.split()
    eligible = len(words_a)>=5 or len(chars_a)>=20
    return dict(eligible=eligible, reference_words=len(words_a), reference_characters=len(chars_a),
        cer=distance(chars_a,chars_b)/len(chars_a) if eligible and chars_a else None,
        wer=distance(words_a,words_b)/len(words_a) if len(words_a)>=5 else None,
        reason=None if eligible else 'short_or_empty_C_pseudotranscript')


def mask_vocal(wave, level, seed, sr=44100):
    import numpy as np
    assert level in [0,1,2] and np.isfinite(wave).all()
    block=sr//4; count=(len(wave)+block-1)//block
    rng=np.random.default_rng(seed); permutation=rng.permutation(count)
    selected=set(permutation[:int(np.ceil(count*[.05,.15,.30][level]))].tolist())
    noise_rng=np.random.default_rng(seed+1000000)
    result=wave.copy(); mask=np.zeros(len(wave),dtype=np.uint8)
    for index in range(count):
        lo,hi=index*block,min((index+1)*block,len(wave))
        noise=noise_rng.normal(size=(hi-lo,wave.shape[1]))
        if index in selected:
            rms=float(np.sqrt(np.mean(wave[lo:hi]**2)))
            noise*=rms/max(float(np.sqrt(np.mean(noise**2))),1e-12)
            result[lo:hi]+=noise;mask[lo:hi]=1
    return result,dict(seed=seed,coverage_requested=[.05,.15,.30][level],
        coverage_actual=float(mask.mean()),window_samples=block,selected_windows=sorted(selected),
        mask_sha256=hashlib.sha256(mask.tobytes()).hexdigest(),noise_rms_rule='local_vocal_RMS')


class WhisperEar:
    def __init__(self, model_root, device='cpu'):
        assert Path('/kaggle/input').exists(), 'Kaggle-only model execution'
        import torch
        from transformers import WhisperProcessor, WhisperForConditionalGeneration
        torch.manual_seed(20261115);torch.set_num_threads(2)
        torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
        self.torch=torch;self.device=device
        self.processor=WhisperProcessor.from_pretrained(str(model_root),local_files_only=True)
        self.model=WhisperForConditionalGeneration.from_pretrained(str(model_root),local_files_only=True,
            torch_dtype=torch.float32,attn_implementation='eager').to(device).eval().requires_grad_(False)
        self.model.generation_config.forced_decoder_ids=None

    def features(self, wave):
        import numpy as np
        from scipy.signal import resample_poly
        assert wave.ndim==2 and wave.shape[1]==2 and len(wave)<=30*44100
        assert np.isfinite(wave).all()
        audio=resample_poly(wave.mean(1),160,441).astype(np.float32)
        inputs=self.processor(audio,sampling_rate=16000,return_tensors='pt',return_attention_mask=True)
        return {k:v.to(self.device) for k,v in inputs.items()}

    def language(self, clean):
        inputs=self.features(clean)
        with self.torch.inference_mode():
            token=int(self.model.detect_language(input_features=inputs['input_features'])[0])
        mapping={value:key for key,value in self.model.generation_config.lang_to_id.items()}
        return mapping[token]

    def transcribe(self, wave, language):
        began=time.perf_counter();inputs=self.features(wave)
        with self.torch.inference_mode():
            tokens=self.model.generate(**inputs,task='transcribe',language=language,
                do_sample=False,num_beams=1,max_new_tokens=256,return_timestamps=False,use_cache=True)
        ids=tokens[0].tolist()
        text=self.processor.batch_decode(tokens,skip_special_tokens=True,clean_up_tokenization_spaces=False)[0]
        return dict(text=text,normalized=normalize(text),language=language,
            text_sha256=hashlib.sha256(text.encode()).hexdigest(),token_ids=ids,
            truncated=self.model.generation_config.eos_token_id not in ids,
            wall_s=time.perf_counter()-began)
