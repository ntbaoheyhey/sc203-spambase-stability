"""Build held-out clean Cv using the same frozen w=0 clean round-trip as C1-161."""
import json
from pathlib import Path
import time


class CleanReferences:
    def __init__(self, spec, out, mounted, staged, root):
        from ext_shared_v35 import digest
        self.spec, self.out, self.mounted = spec, out, mounted
        self.rows = {}
        for row in staged.values():
            if row['status'] != 'READY':
                continue
            loc = row['c']
            path = f'val_eval_stage/items/{row["row_id"]}/C.flac'
            if (loc['ref'],loc['version'],loc['path']) != (spec['stage'],1,path):
                raise ValueError('Invalid held-out C locator')
            entry = self.rows.setdefault(loc['sha256'], dict(c=loc, source_ids=[], cv=None, status='PENDING', reason='NOT_RENDERED'))
            if row['source_id'] not in entry['source_ids']:
                entry['source_ids'].append(row['source_id'])
        self.reused = 0
        for previous in spec['previous']:
            if not previous.get('codec_sha256'):
                continue
            slug = previous['ref'].split('/')[1]
            path, = [p for p in root.rglob('val_eval_pr5/codec.json') if slug in p.parts]
            if digest(path) != previous['codec_sha256']:
                raise ValueError('Clean codec checkpoint differs')
            old = json.loads(path.read_text())
            if old['recipe'] != spec['recipe'] or old['ref'] != previous['ref'] or old['role'] != 'held_out_for_design':
                raise ValueError('Clean codec checkpoint did not use this frozen pipeline')
            for row in old['rows']:
                key = row['c']['sha256']
                if row['status'] == 'READY' and key in self.rows:
                    entry = self.rows[key]
                    if entry['cv'] and entry['cv'] != row['cv']:
                        raise ValueError('Conflicting clean codec reference')
                    if not entry['cv']:
                        entry.update(cv=row['cv'], status='READY', reason='')
                        self.reused += 1
        self.save()

    def save(self):
        from ext_shared_v35 import json_file
        ready=sum(row['status']=='READY' for row in self.rows.values())
        json_file(self.out/'codec.json',dict(ref=self.spec['ref'], version=1, role='held_out_for_design',
                  design_commit=self.spec['design_commit'], pipeline_sha256=self.spec['pipeline_sha256'],
                  recipe=self.spec['recipe'], stage_ref=self.spec['stage'], roster_sha256=self.spec['roster_sha256'],
                  n_requested=len(self.rows), n_ready=ready, n_reused=self.reused,
                  status='FINAL' if ready==len(self.rows) else 'PARTIAL', native_frames=1323000,
                  scoring_support=[0,1320960], rows=list(self.rows.values())))

    def render(self, vae, geometry, deadline):
        import numpy as np
        import soundfile as sf
        import torch
        from ext_oracle.model import IADDecoder
        from ext_oracle.render import render_waveform
        from ext_shared_v35 import digest, reload_export
        model = IADDecoder(vae).to('cuda:0').eval().requires_grad_(False)
        for key, row in self.rows.items():
            if time.perf_counter_ns() >= deadline:
                break
            if row['status'] == 'READY':
                continue
            try:
                audio_path = self.mounted.parent.parent / row['c']['path']
                if digest(audio_path) != key:
                    raise ValueError('Stored C checksum differs')
                audio, rate = sf.read(audio_path,dtype='float32',always_2d=True)
                if rate != 44100 or audio.shape != (1323000,2) or not np.isfinite(audio).all():
                    raise ValueError('Invalid native C')
                clean = torch.from_numpy(np.ascontiguousarray(audio.T)).to('cuda:0')
                with torch.inference_mode(), torch.autocast('cuda',enabled=False):
                    wave, info = render_waveform(model,clean,None,geometry,[0.0])[0.0]
                if (info['starts'] != [0,880640] or info['valid_samples'] != [1320960,442360]
                        or wave.shape != audio.shape or wave.dtype != np.float32 or info['fitted_gain'] or info['fitted_lag']):
                    raise ValueError('Clean round-trip changed native support or gain')
                target = self.out/'clean'/key/'Cv_FLOAT.wav'
                target.parent.mkdir(parents=True, exist_ok=True)
                reload_export(target, wave, 'FLOAT', 'WAV')
                row.update(cv=dict(ref=self.spec['ref'],version=1,path=target.as_posix(),sha256=digest(target)),status='READY',reason='')
            except (OSError,RuntimeError,ValueError) as exc:
                row.update(status='ERROR',reason=f'{type(exc).__name__} {str(exc)[:160]}')
            self.save()
