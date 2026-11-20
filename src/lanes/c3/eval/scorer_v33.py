"""Pinned DEV_FIT scoring API; arrays and learned metrics execute on Kaggle."""
import json
from pathlib import Path
import tempfile

API_VERSION = 'c3-v33-devfit-v1.1'
FRAMES = 1320960
RATE = 44100


def configure_runtime(account, *, full=False):
    assert (Path('/')/'kaggle/input').is_dir(), 'Scientific computation only on Kaggle'
    from .c1_runtime import materialize
    base=Path('src/lanes/c3/eval')
    bundle=json.loads((base/'c1_sources.json').read_text())
    pins=json.loads((base/'c1_metric_pins.json').read_text())
    materialize(bundle,Path.cwd())
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(dict(pins['offline_bootstrap'],account=account))
    (Path('/')/'kaggle/temp').mkdir(parents=True,exist_ok=True)
    if full:
        from stage_metric_cache import main as stage
        stage(pins)
    return pins


from .manifest_v33 import validate_identity


class Scorer:
    """Input arrays are frame-major stereo float32, full30s or common support.

    C/X/S representation must be verified by the transport worker before calling.
    Full returns declared missing vocal status until a pinned separator is supplied.
    Neither profile authorizes a DEV_GATE, CONFIRM or OFFICIAL event.
    """
    def __init__(self, pins, *, profile='fast', vocal_extractor=None):
        assert (Path('/')/'kaggle/input').is_dir()
        assert profile in {'fast','full'}
        from metric_runtime import Metrics
        self.engine=Metrics(pins,learned=profile=='full')
        self.profile=profile
        self.vocal_extractor=vocal_extractor
        self.extra=None
        if profile=='full':
            from ablation_metrics import Extras
            self.extra=Extras(self.engine,pins)

    def score(self, clean, degraded, candidate, *, item, sample_rate=RATE):
        import numpy as np
        import soundfile as sf
        from .sonicmaster_types import evaluate,paired_stereo
        from .msr import multi_mel_snr
        from .lsd import log_spectral_distance
        assert item['split']=='DEV_FIT' and item['inner_split']=='train'
        arrays=[np.asarray(w) for w in (clean,degraded,candidate)]
        assert all(len(w) in {FRAMES,1323000} for w in arrays)
        assert all(w.dtype in (np.float32,np.float64) and np.isfinite(w).all() for w in arrays)
        waves=paired_stereo(*(w[:FRAMES] for w in arrays),sample_rate=sample_rate)
        clean,degraded,candidate=[np.asarray(w,dtype=np.float32) for w in waves]
        scalar=self.engine.ns['scalar'](candidate.astype(np.float64),clean.astype(np.float64),[])
        attrs=evaluate(clean,degraded,candidate,item['types'])
        hidden=item.get('hidden_clipping',[False,0])
        secondary_clip=None
        if hidden[0] and 'clip' not in item['types']:
            secondary_clip=evaluate(clean,degraded,candidate,['clip'])['metrics']['clip']
        result=dict(api_version=API_VERSION,profile=self.profile,source_id=item['source_id'],
            row_id=item['row_id'],split=item['split'],types=item['types'],groups=item['groups'],
            vocal_label=item['vocal_label'],sample_rate=RATE,score_support=[0,FRAMES],
            alignment='raw',gain_fit=False,mel_ssim=scalar['ssim'],kl=scalar['kl_x1000']/1000,
            kl_x1000=scalar['kl_x1000'],mmsnr=multi_mel_snr(clean.T,candidate.T,RATE),
            lsd=log_spectral_distance(clean,candidate),attributes=attrs,
            hidden_clipping=hidden,secondary_clip=secondary_clip,
            scorer_binding=self.engine.binding,audiobox=None,visqol=None,clap_embedding=None,
            clap_recipe='C1_music_audioset_epoch15; separate from MSR_FAD_CLAP',
            vocal=dict(status='NOT_REQUESTED_FAST' if self.profile=='fast' else 'MISSING_PINNED_SEPARATOR',
                       reference_kind='separator_pseudo_reference'),gate_eligible=False)
        if self.profile=='full':
            with tempfile.TemporaryDirectory(prefix='c3-v33-score-') as tmp:
                reference=Path(tmp)/'C.wav';target=Path(tmp)/'candidate.wav'
                sf.write(reference,clean,RATE,subtype='FLOAT');sf.write(target,candidate,RATE,subtype='FLOAT')
                values=self.engine.pq.forward([dict(path=str(target))])[0]
                result['audiobox']={key:float(values[key]) for key in ('PQ','CE','CU','PC')}
                result['visqol']=self.extra.visqol(target,reference)
                result['clap_embedding']=self.engine.clap(candidate.astype(np.float64))
            if self.vocal_extractor:
                clean_stems,_=self.vocal_extractor(clean.T)
                candidate_stems,_=self.vocal_extractor(candidate.T)
                result['vocal']=dict(status='VALID',reference_kind='separator_pseudo_reference',
                    extractor=self.vocal_extractor.settings,separation_support=[0,FRAMES],
                    mmsnr=multi_mel_snr(clean_stems[0,:,:FRAMES],candidate_stems[0,:,:FRAMES],RATE),
                    warning='Shared separator bias; not true vocal stems')
        result['coverage_status']='FAST' if self.profile=='fast' else (
            'FULL_COMPONENTS_PRESENT' if result['vocal']['status']=='VALID' else 'FULL_INCOMPLETE')
        # JSON cannot silently turn undefined values into nonstandard NaN tokens.
        json.dumps(result,allow_nan=False)
        return result
