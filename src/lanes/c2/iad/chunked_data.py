"""C3 NCT loader: source-balanced sampling over original chunk/window pairs."""
from collections import OrderedDict, defaultdict
import json
from pathlib import Path
import random
import numpy as np
import torch
from .data import AudioManifest, file_hash
from .nct_contract import HOP, SHAPE, validate_record, crop_counts


class ChunkedAudioManifest(AudioManifest):
    def __init__(self,path,expected_hash,split,root,*,split_lock_sha256,
                 contract_sha256,cache_items=8,x_source="x"):
        if x_source not in ("x", "s_reencode"):
            raise ValueError("Native training crops support X or the released S_FLOAT waveform")
        self.x_source = x_source
        self.path=Path(path);self.root=Path(root).resolve();self.digest=expected_hash
        if file_hash(path)!=expected_hash:
            raise ValueError('C3 latent release SHA256 mismatch')
        spec=json.loads(self.path.read_text());self.spec=spec
        if (split not in ('POOL_TRAIN','DEV_FIT') or spec['status']!='COMPLETE'
                or spec['campaign']!='v33' or spec['engine']!='SM5_PR5_FP32'
                or spec['failures'] or spec['remaining_ids']
                or spec['contract_sha256']!=contract_sha256
                or spec['split_lock_sha256']!=split_lock_sha256):
            raise ValueError('Incomplete or mismatched C3 latent release')
        items=spec['items']
        if not items or spec['n_requested']!=spec['n_complete'] or spec['n_complete']!=len(items):
            raise ValueError('Latent release membership incomplete')
        self.rows=[];self.by_source=defaultdict(list);seen=set()
        for item in items:
            row_id=item['row_id']
            if Path(row_id).name!=row_id or row_id in ('','.','..') or row_id in seen:
                raise ValueError('Duplicate or unsafe latent row ID')
            seen.add(row_id);relative=Path('items')/row_id
            record_path=self._path(dict(path=(relative/'record.json').as_posix()))
            if file_hash(record_path)!=item['record_sha256']:
                raise ValueError('Latent record SHA256 mismatch')
            record=json.loads(record_path.read_text())
            files=validate_record(record,item,split=split,split_lock_sha256=split_lock_sha256,
                                   contract_sha256=contract_sha256)
            def wave(role):
                entry=files[role+'.flac']
                return dict(path=(relative/entry['name']).as_posix(),sha256=entry['sha256'],
                    bytes=entry['bytes'],frames=record['input_frames'],
                    pcm_float32_sha256=record[role+'_pcm_float32_sha256'])
            reconstruction = files['S_FLOAT.wav']
            s_float = dict(path=(relative/'S_FLOAT.wav').as_posix(), sha256=reconstruction['sha256'],
                           bytes=reconstruction['bytes'], frames=record['input_frames'])
            entry=files['latents.npz']
            row=dict(source_id=str(record['source_id']),variant_id=row_id,row_id=row_id,
                group='+'.join(record['groups']),groups=record['groups'],degradations=record['types'],
                support_samples=record['score_support'][1],clean=wave('C'),degraded=wave('X'),s_float=s_float,
                latent=dict(path=(relative/'latents.npz').as_posix(),sha256=entry['sha256'],
                            bytes=entry['bytes'],layout='NCT',shape=SHAPE,hop=HOP),
                c3_record=record,record_sha256=item['record_sha256'])
            if not row['group'] or not row['degradations']:
                raise ValueError('C3 degradation metadata missing')
            self.rows.append(row);self.by_source[row['source_id']].append(row)
        self.sources=sorted(self.by_source);self.cache=OrderedDict();self.cache_items=cache_items

    def latent_chunks(self,row):
        pin=row['latent'];path=self._path(pin);key=(str(path),pin['sha256'],'NCT:z_hat')
        if key in self.cache:
            self.cache.move_to_end(key);return self.cache[key]
        if path.stat().st_size!=pin['bytes'] or file_hash(path)!=pin['sha256']:
            raise ValueError('Mounted NCT tensor archive differs from release')
        with np.load(path,allow_pickle=False) as arrays:
            if set(arrays.files)!={'z_hat','z_x'}:
                raise ValueError('Unexpected NCT tensor archive keys')
            # DFT0 consumes only the common z_hat; z_x is never loaded or passed.
            value=arrays['z_hat']
            if value.dtype!=np.float32 or list(value.shape)!=SHAPE or not np.isfinite(value).all():
                raise ValueError('Expected finite float32 [2,64,645] z_hat')
            tensor=torch.from_numpy(np.array(value,copy=True))
        self.cache[key]=tensor
        while len(self.cache)>self.cache_items:self.cache.popitem(last=False)
        return tensor

    def crop(self,row,*,start,frames,latent_source,no_x,chunk_index=None):
        if latent_source!='sonic' or type(chunk_index) is not int or not 0<=chunk_index<SHAPE[0]:
            raise ValueError('Sonic NCT crop requires an explicit original chunk index')
        record=row['c3_record'];counts=crop_counts(record,frames)
        offset=start-record['starts'][chunk_index]
        if offset<0 or offset%HOP or offset//HOP>=counts[chunk_index]:
            raise ValueError('Crop crosses original chunk/native scoring support')
        c=self._read(row['clean'])
        condition_key = 's_float' if self.x_source == 's_reencode' else 'degraded'
        x = None if no_x else self._read(row[condition_key])
        z=self.latent_chunks(row);end=start+frames*HOP
        if end>c.shape[-1] or (x is not None and end>x.shape[-1]):
            raise ValueError('C/X waveform lacks native crop support')
        local=offset//HOP
        return c[:,start:end].clone(),None if x is None else x[:,start:end].clone(),z[chunk_index,:,local:local+frames].clone()

    @staticmethod
    def _coordinate(row,rng,frames):
        counts=crop_counts(row['c3_record'],frames)
        choice=rng.randrange(sum(counts));chunk=0
        while choice>=counts[chunk]:choice-=counts[chunk];chunk+=1
        return dict(source_id=row['source_id'],variant_id=row['variant_id'],chunk_index=chunk,
                    start_sample=row['c3_record']['starts'][chunk]+choice*HOP,frames=frames)

    def sample(self,seed,index,*,frames,latent_source,no_x):
        rng=random.Random(f'{seed}:{index}');source=self.sources[rng.randrange(len(self.sources))]
        variants=self.by_source[source];row=variants[rng.randrange(len(variants))]
        coord=self._coordinate(row,rng,frames)
        values=self.crop(row,start=coord['start_sample'],frames=frames,latent_source=latent_source,
                         no_x=no_x,chunk_index=coord['chunk_index'])
        return values,dict(**coord,group=row['group'])

    def fixed_probes(self,seed,frames,maximum_sources=8):
        probes=[]
        for source in self.sources[:maximum_sources]:
            rng=random.Random(f'probe:{seed}:{source}');rows=self.by_source[source]
            row=rows[rng.randrange(len(rows))]
            probes.append(self._coordinate(row,rng,frames))
        return probes

    def bind_waveform_row(self, waveform_row):
        """Bind evaluation latents to the separately staged C3 scoring references."""
        matches = [row for row in self.by_source.get(waveform_row['source_id'], [])
                   if row['row_id'] == waveform_row['row_id']]
        if len(matches) != 1:
            raise ValueError('Requested waveform has no unique released latent row')
        row = matches[0]
        for key in ('source_id', 'row_id', 'groups', 'degradations', 'support_samples'):
            if row[key] != waveform_row[key]:
                raise ValueError('Latent/waveform metadata mismatch: '+key)
        for role in ('clean', 'degraded'):
            for key in ('sha256', 'pcm_float32_sha256', 'frames', 'bytes'):
                if row[role][key] != waveform_row[role][key]:
                    raise ValueError('Latent belongs to different C/X bytes: '+role+'/'+key)
        return row
