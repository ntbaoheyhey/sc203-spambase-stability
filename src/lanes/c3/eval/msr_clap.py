"""Pinned MSRKit CLAP representation, with paired deterministic crop control."""
import ast
import hashlib
import importlib.metadata
import inspect
import json
from pathlib import Path
from .msr import kaggle_only, at_48khz, frechet_from_embeddings, SOURCE_SHA256

EMBEDDING_ID = 'msrkit_transformers_clap_htsat_unfused_stereo_channels'
PREPROCESSING_ID = 'c4_paired_seed_rand_trunc_padding_true_v1'


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for part in iter(lambda: stream.read(1048576), b''):
            digest.update(part)
    return digest.hexdigest()


def source_seed(source_id):
    # Deliberately excludes arm and waveform digest: all arms receive the same crop.
    return int.from_bytes(hashlib.sha256(('C4-MSR-CLAP-v1|'+str(source_id)).encode()).digest()[:4], 'big')


class MsrClap:
    def __init__(self, model_root, device='cpu'):
        kaggle_only()
        import torch
        from transformers import ClapModel, ClapProcessor
        from transformers.models.clap import feature_extraction_clap, modeling_clap, processing_clap
        pin = json.loads((Path(__file__).parent/'msr_clap_pin.json').read_text())
        assert importlib.metadata.version('transformers') == pin['transformers_version']
        modules = {Path(inspect.getfile(m)).name: m for m in
                   [feature_extraction_clap, modeling_clap, processing_clap]}
        for row in pin['transformers_sources']:
            assert sha(inspect.getfile(modules[row['filename']])) == row['sha256']
        model_root = Path(model_root)
        for row in pin['files']:
            path = model_root/row['filename']
            assert path.stat().st_size == row['bytes'] and sha(path) == row['sha256']
        self.model = ClapModel.from_pretrained(model_root, local_files_only=True,
                                               use_safetensors=False).to(device).eval()
        self.processor = ClapProcessor.from_pretrained(model_root, local_files_only=True)
        self.device, self.pin = device, pin
        feature = self.processor.feature_extractor
        assert feature.sampling_rate == 48000 and feature.nb_max_samples == 480000
        assert feature.truncation == 'rand_trunc' and not self.model.config.audio_config.enable_fusion
        assert all(p.dtype == torch.float32 for p in self.model.parameters())

    def embed(self, audio, sample_rate, source_id):
        kaggle_only()
        import numpy as np
        import torch
        x = at_48khz(audio, sample_rate).numpy()
        seed = source_seed(source_id)
        saved = np.random.get_state()
        try:
            np.random.seed(seed)
            # padding=True matches the MSRKit call, including zero-padding for short
            # audio in transformers4.57.1 (it overrides the saved repeatpad string).
            inputs = self.processor(audios=[c for c in x], sampling_rate=48000,
                                    return_tensors='pt', padding=True)
        finally:
            np.random.set_state(saved)
        with torch.inference_mode():
            features = self.model.get_audio_features(**{k:v.to(self.device) for k,v in inputs.items()})
        values = features.cpu().numpy()
        if values.shape != (len(x),512) or not np.isfinite(values).all():
            raise ValueError('Missing or nonfinite CLAP channel embedding')
        rng = np.random.RandomState(seed)
        starts = [int(rng.randint(0, x.shape[-1]-480000+1)) if x.shape[-1]>480000 else 0 for _ in x]
        return [dict(source_id=str(source_id), channel=i, channels=len(x), embedding=values[i].tolist(),
                     embedding_id=EMBEDDING_ID, preprocessing_id=PREPROCESSING_ID,
                     model_revision=self.pin['revision'], seed=seed, crop_start_48k=starts[i],
                     input_frames_48k=x.shape[-1], embedding_frames_48k=480000,
                     sample_rate=48000, synthetic_padding_frames=max(0,480000-x.shape[-1]))
                for i in range(len(x))]

    def official_embedding(self, path, source_id):
        """Run the original function body for remote parity, retaining its failures."""
        kaggle_only()
        import numpy as np
        import torch
        import soundfile as sf
        from tqdm import tqdm
        source = Path(__file__).parent/'vendor/msrkit/calculate_metrics.py'
        assert sha(source) == SOURCE_SHA256
        nodes = [n for n in ast.parse(source.read_text()).body
                 if isinstance(n,ast.FunctionDef) and n.name=='get_clap_embeddings']
        assert len(nodes)==1
        env = dict(np=np,torch=torch,sf=sf,tqdm=tqdm)
        exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'),env)
        state = np.random.get_state()
        try:
            np.random.seed(source_seed(source_id))
            return env['get_clap_embeddings']([str(path)],self.model,self.processor,self.device)
        finally:
            np.random.set_state(state)


def cohort_fad(reference_rows, candidate_rows):
    kaggle_only()
    def index(rows):
        indexed = {}
        for row in rows:
            if row['embedding_id']!=EMBEDDING_ID or row['preprocessing_id']!=PREPROCESSING_ID:
                raise ValueError('Mixed CLAP embedding or preprocessing identity')
            key=(row['source_id'],row['channel'])
            if key in indexed:
                raise ValueError('Duplicate source/channel embedding')
            indexed[key]=row
        return indexed
    ref,pred = index(reference_rows),index(candidate_rows)
    if not ref or set(ref)!=set(pred):
        raise ValueError('Complete paired CLAP source/channel membership required')
    sources = sorted({s for s,c in ref})
    channel_counts = {row['channels'] for row in [*ref.values(),*pred.values()]}
    if len(channel_counts)!=1 or next(iter(channel_counts)) not in (1,2):
        raise ValueError('Use a consistent channel count across the FAD cohort')
    channels = next(iter(channel_counts))
    if set(ref)!={(s,c) for s in sources for c in range(channels)}:
        raise ValueError('Incomplete source/channel cohort')
    revisions = {r['model_revision'] for r in [*ref.values(),*pred.values()]}
    if len(revisions)!=1:
        raise ValueError('Mixed CLAP model revisions')
    for key in ref:
        for name in ['seed','crop_start_48k','input_frames_48k','embedding_frames_48k','sample_rate']:
            if ref[key][name]!=pred[key][name]:
                raise ValueError('Unpaired CLAP crop/support')
    keys=sorted(ref)
    value=frechet_from_embeddings([ref[k]['embedding'] for k in keys],
                                 [pred[k]['embedding'] for k in keys],
                                 source_count=len(sources),embedding_id=EMBEDDING_ID)
    return dict(value,source_ids=sources,preprocessing_id=PREPROCESSING_ID,
                model_revision=next(iter(revisions)),channel_count=channels,
                published_challenge_parity='NOT_VALIDATED')
