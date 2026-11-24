"""Exercise the selected analysis entry on invented tables and frozen denominators."""
from contextlib import ExitStack
import json
from pathlib import Path
import tempfile
import time
from unittest.mock import patch
from common import OUT, artifact, now, read
from metadata import fresh


def main():
    import numpy as np
    import b1_selected_analysis as entry
    import b1_selected_statistics as stats
    import b1_selected_rules as rules
    import b1_selected_group_cache as groups
    from b1_selected_contract import BRANCHES, required_keys
    from b1_official_controller import atomic_document
    from b1_collected_evidence import EvidenceReader
    dest=OUT/'v19/selected-analysis-fixture';dest.mkdir()
    fresh(dest/'intent.json',dict(utc=now(),scope='synthetic',source=artifact(__file__),official_audio_read=False))
    temp=Path(tempfile.mkdtemp(prefix='selected-analysis-fixture-',dir='.qa'))
    rows=[dict(sample_id=f'synthetic-{i}-{v}',source_id=f'synthetic-{i}',scope='synthetic',
        group='Single' if v==0 else 'Double',attributes=['bright'] if v==0 else ['bright','comp'])
        for i in range(6) for v in range(2)]
    rng=np.random.default_rng(20261108);clean=rng.normal(size=(12,4))
    embeddings=[dict(sample_id=r['sample_id'],source_id=r['source_id'],branch=b,
        embedding=(clean[i]+np.array([0 if b in ('clean','B1-selected') else .1,0,0,0])).tolist())
        for i,r in enumerate(rows) for b in (*BRANCHES,'clean')]
    scores=[dict(sample_id=sid,branch=b,metric=m,value=(.6 if b=='B1-selected' else .5) if m=='ssim' else 7.5 if m=='pq' else 1.)
        for sid,b,m in sorted(required_keys(rows))]
    tables=dict(scope='synthetic',manifest=rows,scores=scores,embeddings=embeddings,samples=12,sources=6)
    (temp/'b1-official-fixed').mkdir();(temp/'selected').mkdir()
    freeze_path=temp/'freeze.json';atomic_document(freeze_path,dict(fixture=True))
    sources=[artifact('scripts/v16/'+name+'.py') for name in entry.MODULES]
    class Frozen:
        def __init__(self):
            self.rows=rows;self.pin=artifact(freeze_path)
            self.value=dict(denominators={'bright':2.,'comp':.5},implementations=sources)
        def verify(self):assert artifact(freeze_path)==self.pin
    actual_stats=stats.complete_analysis;actual_rules=rules.evaluate_rules;actual_cache=groups.GroupCache
    def analyze(*args,**kwargs):
        kwargs['scope']='synthetic';return actual_stats(*args,**kwargs)
    def decisions(report,**kwargs):return actual_rules(report,scope='synthetic')
    def cache(directory,*,binding):return actual_cache(directory,binding=dict(binding,scope='synthetic'))
    with ExitStack() as stack:
        for name,value in dict(OUT=temp,ROOT=temp/'selected',LOCAL=temp/'local',DEST=temp/'analysis',
            OfficialFreeze=Frozen,prepare_analysis=lambda:({},[],EvidenceReader(),[]),
            collect=lambda *a:(tables,dict(scope='synthetic',fixture_only=True)),
            launch=lambda *a,**kw:dict(start=time.monotonic(),parameters=kw['parameters']),
            record=lambda *a,**kw:None).items():stack.enter_context(patch.object(entry,name,value))
        stack.enter_context(patch.object(stats,'complete_analysis',analyze))
        stack.enter_context(patch.object(rules,'evaluate_rules',decisions))
        stack.enter_context(patch.object(groups,'GroupCache',cache))
        result=entry.run()
    assert result['status']=='COMPLETE_PENDING_VISUAL_QA'
    analysis=read(temp/'analysis/attempts/0000/analysis.json')
    decision=read(temp/'analysis/attempts/0000/decisions.json')
    assert analysis['family_size']==len(analysis['contrasts'])==2300
    assert len(analysis['fad_groups'])==len(analysis['guard_groups'])==len(decision['groups'])==23
    assert decision['scientific_verdict'] is None
    fresh(dest/'result.json',dict(utc=now(),status='PASS',groups=23,holm_slots=2300,criterion_cells=161,
        fixture_directory=str(temp),actual_entrypoint=artifact('scripts/v16/b1_selected_analysis.py'),
        fixture_adaptations=['invented collection/freeze/gates','synthetic scope','fixture launch/registry'],
        unchanged_statistics=True,official_audio_read=False,official_attempts_added=0,new_gpu_hours=0))
    print('Selected synthetic analysis PASS: 23 groups / 2300 slots / 161 criterion cells')


if __name__=='__main__':main()
