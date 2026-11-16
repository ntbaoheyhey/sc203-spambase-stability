"""Bind W5's eligible TRAIN metadata to sealed C/X/V/Cv/S files, without audio."""
from collections import Counter
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    inventory=Path('outputs/v25/cohorts/w5_inventory.json')
    generation=Path('outputs/v25/provenance/w5_generation_inventory.json')
    cohorts=json.loads(inventory.read_text())['cohorts']
    generated=json.loads(generation.read_text())
    assert generated['inventory_sha256']==sha(inventory)
    allowed={k:{r['id']:r for r in c['metadata']} for k,c in cohorts.items()}
    root=Path('outputs/v16_20261108T162135Z/v20b')
    inputs=[];bindings={k:{} for k in cohorts}
    def verified(path):
        folder=path.parents[2]
        for name in ['summary-collection.json','metadata-collection.json']:
            receipt=folder/name
            if not receipt.exists():continue
            data=json.loads(receipt.read_text())
            if data.get('status')!='COMPLETE':continue
            if any(r['path']==str(path) and r['sha256']==sha(path) for r in data.get('files',[])):
                ref=json.loads((folder/'submission.json').read_text())['ref'].removeprefix('/code/')
                assert ref.split('/')[0] in {'aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710'}
                assert ref.split('/')[1].startswith('sc203-')
                inputs.append(dict(ref=str(path),sha256=sha(path),collection=str(receipt),
                    collection_sha256=sha(receipt),kernel_ref=ref))
                return ref
        raise AssertionError('Missing COMPLETE collection hash: '+str(path))
    for kind,subdir in [('phase_r','prepared-audio'),('fgd_dev','fgd-audio')]:
        for path in sorted(root.glob('*/collected/'+subdir+'/result.json')):
            data=json.loads(path.read_text())
            if not data['status'].startswith('COMPLETE'):continue
            selected=[r for r in data['rows'] if r['id'] in allowed[kind]]
            if not selected:continue
            ref=verified(path)
            for row in selected:
                item=row['id'];meta=allowed[kind][item];sid=meta['source_id']
                assert row['source_id']==sid and meta['official_split']=='train'
                assert row.get('official_split','train')=='train' and row['role'].startswith(('dev-','fgd-dev'))
                assert row['revision']=='04cc0dd51ff748b41373308d9ee152796c840233'
                key='wav_sha256' if kind=='phase_r' else 'pcm16_wav_sha256'
                suffix='.wav' if kind=='phase_r' else '-pcm16.wav'
                arms={a:dict(kernel_ref=ref,path=f'{subdir}/{item}/{a}{suffix}',
                    sha256=row['hashes'][a][key],frames=1323000) for a in ['C','X']}
                gen=generated['generation'][kind][item];codec=generated['codec'][kind][sid]
                assert codec['clean_sha256']==arms['C']['sha256']
                genroot='generated' if kind=='phase_r' else 'fgd-baseline-generated'
                for arm in ['V','S']:
                    arms[arm]=dict(kernel_ref=gen['kernel_ref'],path=f'{genroot}/{item}/{arm}.wav',
                        sha256=gen['waveform_hashes'][arm],frames=1320960)
                cvroot='codec-generated' if kind=='phase_r' else 'fgd-baseline-generated'
                arms['Cv']=dict(kernel_ref=codec['kernel_ref'],path=f'{cvroot}/{sid}/Cv.wav',
                    sha256=codec['sha256'],frames=1320960)
                if kind=='fgd_dev':
                    geninput=next(p for p in generated['inputs'] if p['kernel_ref']==gen['kernel_ref'])
                    gr=next(r for r in json.loads(Path(geninput['ref']).read_text())['rows'] if r['id']==item)
                    assert gr['X_pcm16_sha256']==arms['X']['sha256'] and gr['C_pcm16_sha256']==arms['C']['sha256']
                    assert gr['input_result_sha256']==sha(path)
                else:
                    geninput=next(p for p in generated['inputs'] if p['kernel_ref']==gen['kernel_ref'])
                    intent=Path(geninput['ref']).parent/item/'intent.json'
                    if intent.exists():
                        gr=json.loads(intent.read_text());assert gr['input_sha256']==arms['X']['sha256']
                record=dict(item_id=item,source_id=sid,official_split='train',input_group=meta['group'],
                    specifics=meta['specifics'],arms=arms,input_result_sha256=sha(path),
                    common_frames=1320960,sample_rate=44100,channels=2,
                    domain=None,domain_status='REQUIRES_PINNED_T6_CLASSIFICATION')
                assert item not in bindings[kind], 'Duplicate eligible input metadata'
                bindings[kind][item]=record
        assert set(bindings[kind])==set(allowed[kind])
        clean={}
        for item,row in bindings[kind].items():
            digest=row['arms']['C']['sha256'];sid=row['source_id']
            assert clean.setdefault(sid,digest)==digest
    record=dict(schema='sc203-v25-W5-sealed-bindings-v1',utc=datetime.now(timezone.utc).isoformat(),
        status='SEALED_BINDINGS_COMPLETE_NOT_LIVE_AUDIO_VERIFIED',
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [inventory,generation]]+inputs,
        cohorts=bindings,summary={k:dict(sources=len(c['eligible_sources']),variants=len(bindings[k]),
            arm_bindings=5*len(bindings[k])) for k,c in cohorts.items()},
        scientific_compute=False,audio_accessed=False,reserve_outcomes_accessed=False,
        threshold_fitting=False,method_selection=False,
        limitations=['Live listing and waveform hash verification remain required',
            'Inherited PCM16 V/S/Cv use 1320960 frames; C/X trimmed to common support',
            'Domain labels require the pinned T6 rule; no metadata proxy',
            'No W5 scoring before eligible independent TRAIN ear pairs'])
    record['path_correction']='fgd_prefetch_worker writes C-pcm16.wav/X-pcm16.wav; original candidate paths failed live listing'
    record['supersedes']=dict(ref='outputs/v25/provenance/w5_asset_bindings.json',
        sha256=sha('outputs/v25/provenance/w5_asset_bindings.json'))
    output=Path('outputs/v25/provenance/w5_asset_bindings_v2.json');assert not output.exists()
    output.write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record['summary']))


if __name__=='__main__':main()
