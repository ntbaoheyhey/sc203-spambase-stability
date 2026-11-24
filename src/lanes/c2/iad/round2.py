"""Known degradation labels and frozen vocal stems for the second design round."""
from pathlib import Path
import tempfile
import time

import numpy as np
import torch

from .data import file_hash

TYPES = ('xband','mic','bright','dark','airy','boom','clarity','mud','warm','vocal',
         'comp','punch','small','big','mix','real','clip','volume','stereo')
HTDEMUCS_FILE = '955717e8-8726e21a.th'
HTDEMUCS_SHA = '8726e21a993978c7ba086d3872e7608d7d5bfca646ca4aca459ffda844faa8b4'


def type_vector(names, device):
    selected = set(names)
    if not selected or selected.difference(TYPES):
        raise ValueError('Expected one or more known SonicMaster degradation labels')
    return torch.tensor([[name in selected for name in TYPES]], dtype=torch.float32, device=device)


class VocalCache:
    """Extract once per hash of native X on Kaggle. Take the crop after separation."""
    def __init__(self, device):
        from demucs.pretrained import get_model
        weight = Path(torch.hub.get_dir())/'checkpoints'/HTDEMUCS_FILE
        if not (Path('/')/'kaggle/input').is_dir() or file_hash(weight) != HTDEMUCS_SHA:
            raise ValueError('Expected the private, pinned HTDemucs weight')
        self.model = get_model('htdemucs').requires_grad_(False).eval()
        self.device = torch.device(device)
        if self.device.type == 'cuda' and torch.cuda.device_count() > 1:
            self.device = torch.device('cuda:1')
        self.model.to(self.device)
        if self.model.samplerate != 44100 or self.model.audio_channels != 2:
            raise ValueError('Separator does not use native 44.1 kHz stereo')
        self.vocal_index = self.model.sources.index('vocals')
        self.storage = tempfile.TemporaryDirectory(prefix='iad-vocal-')
        self.seconds = 0.0
        self.calls = 0

    @torch.inference_mode()
    def extract(self, wave):
        from demucs.apply import apply_model
        wave = wave.to(self.device)
        ref = wave.mean(0)
        mean, scale = ref.mean(), ref.std()
        if scale <= 1e-8:
            scale = wave.std()
        if scale <= 1e-8:
            return torch.zeros_like(wave, device='cpu')
        with torch.autocast(self.device.type, enabled=False):
            parts = apply_model(self.model, ((wave-mean)/scale)[None], device=self.device,
                                shifts=0, split=True, overlap=0.25, progress=False, num_workers=0)
        vocal = (parts[0,self.vocal_index]*scale + mean).cpu()
        if vocal.shape != wave.shape or not torch.isfinite(vocal).all():
            raise ValueError('Separator changed native support or returned nonfinite samples')
        return vocal

    def window(self, data, row, start, length):
        pin = row['degraded']
        path = Path(self.storage.name)/(pin['sha256']+'.npy')
        if not path.exists():
            before = time.monotonic()
            vocal = self.extract(data._read(pin))
            with path.with_suffix('.tmp').open('wb') as stream:
                np.save(stream, vocal.numpy(), allow_pickle=False)
            path.with_suffix('.tmp').replace(path)
            self.calls += 1
            self.seconds += time.monotonic()-before
        source = np.load(path, mmap_mode='r', allow_pickle=False)
        end = start+length
        if start < 0 or end > source.shape[1] or length < 1:
            raise ValueError('Vocal crop exceeds native support')
        return torch.from_numpy(np.array(source[:,start:end],copy=True))


class Round2Inputs:
    def __init__(self, model, data, device, cache=None):
        self.model, self.data, self.device = model, data, device
        self.cache = cache if cache is not None else (VocalCache(device) if model.vocal_mode == 'stem' else None)
        self.by_id = {row['row_id']:row for row in data.rows} if model.extended else {}

    def for_row(self, row, start, length, *, waveform_row=None):
        args = {}
        if self.model.prompt_mode == 'labels':
            args['labels'] = type_vector(row['degradations'], self.device)
        if self.model.vocal_mode == 'stem':
            stem_row = row if waveform_row is None else waveform_row
            args['vocal'] = self.cache.window(self.data, stem_row, start, length)[None].to(self.device)
        return args

    def for_coordinate(self, coord):
        if not self.model.extended:
            return {}
        return self.for_row(self.by_id[coord['variant_id']], coord['start_sample'], coord['frames']*self.model.hop)
