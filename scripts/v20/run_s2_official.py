"""One authorized stored-score S2-lite pass; no audio scoring or rendering."""
import fcntl
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import traceback

sys.path.insert(0, 'scripts/v16')
from common import OUT, artifact, now, put, read, stop
from b1_collected_evidence import EvidenceReader, verify_collection, digest
from b1_selected_evidence import verify_sample

DEST = OUT/'v20c/s2-lite'
FIXED = OUT/'local-only/b1-official-fixed'
SELECTED = OUT/'local-only/b1-selected-test'


def committed(path):
    path = str(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:'+path]) == Path(path).read_bytes(), path
    return artifact(path)


def checks():
    stop()
    baseline = read(OUT/'v20c/baseline-reproduction.json')
    assert baseline['status'] == 'PASS' and baseline['fad_tolerance'] == 1e-6
    assert baseline['new_metric_calls'] == 0 and not baseline['B1_values_read']
    assert baseline['implementation'] == artifact('scripts/v20/s2_lite.py')
    fixture = read(OUT/'v20b/synthetic.json')
    assert fixture['status'] == 'PASS' and fixture['sources'][0] == baseline['implementation']
    for pin in baseline['inputs'] + [baseline['implementation'], baseline['validation']]:
        assert artifact(pin['path']) == pin
    frozen = read('FROZEN_SELECTION_v18.json')
    assert Path('FROZEN_SELECTION_v18.json').read_bytes() == subprocess.check_output(
        ['git', 'show', '29e881eb:FROZEN_SELECTION_v18.json'])
    assert frozen['scientific_label'] == 'EXPLORATORY'
    assert digest(frozen['config']) == 'd796ac1c9d9e8fffd5047c2659dbe971bffee06eb2ba26aecc62c1dedb8e22fe'
    for pin in frozen['implementations']:
        assert artifact(pin['path']) == {k:pin[k] for k in ('path','sha256')}
    completed = read(OUT/'v20a/result.json')
    assert completed['completed_samples'] == 1400 and completed['sealed_metric_requests'] == 4200
    audit = completed['metadata_audit']
    assert artifact(audit['path']) == audit and read(audit['path'])['status'] == 'PASS'
    paths = ['docs/v20/AUTHORIZATION.md', 'docs/v20/S2_LITE_AMENDMENT.md',
        'scripts/v20/s2_lite.py', 'scripts/v20/run_s2_official.py',
        str(OUT/'v20b/synthetic.json'), str(OUT/'v20c/baseline-reproduction.json')]
    return frozen, [committed(p) for p in paths]


def selected_tables(tables, reader, frozen):
    collection = reader.document(artifact(OUT/'b1-selected-test/collection.json'))
    freeze = artifact('FROZEN_SELECTION_v18.json')
    rows = tables['manifest']
    assert collection['freeze'] == freeze and collection['manifest_sha256'] == digest(rows)
    assert collection['samples'] == 1400 and len(collection['results']) == 1400
    scorer = reader.document(artifact(FIXED/'scores/binding.json'))
    assert reader.document(artifact(SELECTED/'scores/binding.json')) == scorer
    renderer = reader.document(artifact(FIXED/'renders/binding.json'))
    exporter = renderer['sources']['scripts/v16/b1_execution.py']
    for row, pin in zip(rows, collection['results']):
        sid = row['sample_id']
        assert pin['path'] == str(SELECTED/'samples'/(sid+'.json'))
        assert reader.document(artifact(SELECTED/'samples'/(sid+'-complete.json'))) == {'result':pin}
        saved = reader.document(pin)
        desc = row['audio']['clean']
        if desc['original_frames'] == 1320960:
            clean = dict(path=desc['path'],sha256=desc['sha256'])
        else:
            spec = dict(source_sha256=desc['sha256'],support_frames=1320960,
                sample_rate=44100,channels=2,subtype='PCM_16',exporter=exporter)
            clean = reader.document(artifact(FIXED/'renders/references'/digest(spec)/'result.json'))['audio']
        verify_sample(saved,row,freeze,scorer,SELECTED/'renders/selected'/sid/'result.json',
            [SELECTED/'scores',FIXED/'scores'],clean,reader=reader)
        tables['scores'].extend(dict(sample_id=sid,branch='B1-selected',metric=k,value=v)
            for k,v in saved['scores'].items())
        tables['embeddings'].append(dict(sample_id=sid,branch='B1-selected',embedding=saved['embedding']))
    return tables


def analyze(tables, methods, branches, folder, pins, denominators=None):
    import s2_lite as s
    folder.mkdir()
    put(folder/'intent.json',dict(utc=now(),methods=methods,sources=pins,metric_calls=0))
    rows = tables['manifest']
    arrays,vectors = s.validate(rows,tables['scores'],tables['embeddings'],branches)
    oracle = s.add_oracle(arrays,vectors)
    branches = branches+('oracle_upper_bound',)
    groups=[]
    def checkpoint():
        stop()
        assert all(artifact(p['path']) == p for p in pins)
    for name in s.GROUPS:
        checkpoint()
        mask=s.select(rows,name)
        result=s.analyze_group([r for r,m in zip(rows,mask) if m],
            {k:v[mask] for k,v in arrays.items()}, {k:v[mask] for k,v in vectors.items()},
            methods,branches,group=name,denominators=denominators,checkpoint=checkpoint)
        target=folder/(name.replace(':','-')+'.json')
        put(target,result); put(target.with_suffix('.complete.json'),dict(result=artifact(target)))
        groups.append(result)
        print(json.dumps(dict(utc=now(),analysis=folder.name,group=name,completed=len(groups),expected=23)),flush=True)
    result=s.assemble(groups,methods)
    result.update(oracle=oracle,samples=len(rows),sources=len({r['source_id'] for r in rows}),
        frozen_denominators=denominators,complete_sample_coverage=True,new_metric_requests=0)
    if denominators is not None:
        absent=[a for a in s.ATTRS if a not in denominators]
        result['validation_absent_stratum'] = dict(attributes=absent,
            samples=sum(bool(set(r['attributes'])&set(absent)) for r in rows),
            normalization='UNRESOLVED; raw errors in each attribute group; no imputation',
            groups=[g for g in groups if g['group'] in ['attribute:'+a for a in absent]])
    put(folder/'result.json',result)
    put(folder/'complete.json',dict(result=artifact(folder/'result.json'),groups=23))
    return result


def main():
    frozen,pins=checks()
    locks=[]
    for path in (OUT/'b1-official-fixed/.controller.lock',OUT/'b1-selected-test/.controller.lock',OUT/'v20c/.s2-controller.lock'):
        f=path.open('a'); fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); locks.append(f)
    DEST.mkdir(exist_ok=False)
    start=time.monotonic(); cpu=time.process_time()
    put(DEST/'intent.json',dict(utc=now(),pid=os.getpid(),sources=pins,single_official_run=True,
        fixed_then_selected=True,metric_calls=0,seed=20261108,source_resamples=1000))
    result=None
    try:
        from threadpoolctl import threadpool_limits
        import s2_lite as s
        put(DEST/'runtime.json',dict(python=platform.python_version(),machine=platform.machine(),
            packages={n:importlib.metadata.version(n) for n in ('numpy','pandas','scipy')},
            threads=2,device='Mac CPU statistics on stored canonical Mac scores'))
        reader=EvidenceReader()
        tables,evidence=verify_collection(FIXED/'campaign',FIXED/'scores',FIXED/'renders',
            scope='official_test',reader=reader)
        assert len(tables['manifest']) == 1400
        put(DEST/'fixed-evidence.json',evidence)
        with threadpool_limits(limits=2):
            fixed=analyze(tables,s.FIXED,s.BRANCHES,DEST/'fixed',pins)
            tables=selected_tables(tables,reader,frozen)
            put(DEST/'selected-evidence.json',dict(artifacts=list(reader.pins.values()),
                collection=artifact(OUT/'b1-selected-test/collection.json'),new_metric_calls=0))
            selected=analyze(tables,('B1-selected',),s.BRANCHES+('B1-selected',),
                DEST/'selected',pins,denominators=frozen['denominators'])
        result=dict(status='COMPLETE',fixed=artifact(DEST/'fixed/result.json'),
            selected=artifact(DEST/'selected/result.json'),fixed_groups=23,selected_groups=23,
            metric_calls=0,model_calls=0,new_gpu_hours=0,selection=False)
    except BaseException as exc:
        result=dict(status='STOPPED',error_type=type(exc).__name__,error=str(exc),
            traceback=traceback.format_exc().replace(str(Path.cwd())+'/', ''),
            groups_computed=len(list(DEST.glob('*/*.complete.json'))),metric_calls=0,model_calls=0)
        raise
    finally:
        result.update(utc=now(),wall_s=time.monotonic()-start,cpu_s=time.process_time()-cpu)
        put(DEST/'result.json',result)
        with Path('registry/v20-runs.jsonl').open('a') as f:\n+            fcntl.flock(f,fcntl.LOCK_EX)
            f.write(json.dumps(dict(run_id='v20c-s2-lite',utc=now(),kind='Mac_CPU_statistics',
                status=result['status'],evidence=artifact(DEST/'result.json'),t4_hours=0))+'\n')
        for f in locks: f.close()


if __name__=='__main__': main()
