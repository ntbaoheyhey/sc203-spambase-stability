"""Bind official identities before importing models or creating run directories.

This metadata-only bridge never renders, scores, selects, or accepts a gate
override. It retains the original failed gates. Generated fixture aliases are
not a permissible way to feed official audio to the synthetic worker.
"""
import copy
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

from common import OUT, artifact, read, stop

ROOT=OUT/'official-execution-preflight-v2'
SUPPORT=1320960
EXPECTED_FRAMES={'input':1323000,'vae':SUPPORT,'sonicmaster':SUPPORT,'clean':1323000}
ROLE={'input':'X','vae':'V','sonicmaster':'S','clean':'C'}
ATTRIBUTES=set('clarity boom airy bright dark mud warm vocal mic xband comp punch small big mix real volume stereo clip'.split())


def committed_json(path):
    """Require current and index bytes to agree with the committed evidence."""
    path=Path(path)
    if path.is_absolute() or '..' in path.parts or path.is_symlink():
        raise ValueError('Portable committed metadata required')
    raw=path.read_bytes()
    committed=subprocess.check_output(['git','show','HEAD:'+str(path)])
    staged=subprocess.check_output(['git','show',':'+str(path)])
    if raw!=committed or raw!=staged:
        raise RuntimeError('Uncommitted official metadata: '+str(path))
    return json.loads(raw),artifact(path)


def validate_identities(test_rows,val_rows):
    """Pure validation; no metadata identity is renamed or inferred from order."""
    for rows,split,n,sources,variants in [(test_rows,'test',1400,200,7),(val_rows,'val',64,64,1)]:
        if not isinstance(rows,list) or len(rows)!=n:
            raise ValueError('Exact official cohort size required')
        ids=[];counts=Counter();paths={};clean_hashes={}
        for row in rows:
            sid=row.get('sample_id');source=row.get('source_id')
            if (not isinstance(sid,str) or not sid or not isinstance(source,str) or not source
                or not re.fullmatch(r'[0-9]+',source)
                or not re.fullmatch(re.escape(source)+r'_deg[1-7]',sid)):
                raise ValueError('Original official sample/source identity required')
            if row.get('official_split')!=split or row.get('scope')!='official_'+split:
                raise ValueError('Original official split required')
            if any(k in row for k in ('alias','aliases','synthetic_source','synthetic_sample')):
                raise ValueError('Aliases forbidden for official sources')
            attrs=row.get('attributes')
            if (not isinstance(attrs,list) or not attrs or len(attrs)!=len(set(attrs))
                or not set(attrs)<=ATTRIBUTES or len(attrs)>3):
                raise ValueError('Unique registered target labels required')
            if row.get('group')!={1:'Single',2:'Double',3:'Triple'}[len(attrs)]:
                raise ValueError('Degradation group disagrees with labels')
            if not isinstance(row.get('prompt'),str) or not row['prompt'].strip():
                raise ValueError('Original nonempty prompt required')
            if split=='val' and (len(attrs)!=1 or type(row.get('outer_fold')) is not int
                                 or row['outer_fold'] not in range(5)):
                raise ValueError('Committed val fold and single-variant coverage required')
            audio=row.get('audio',{})
            if set(audio)!=set(ROLE):raise ValueError('Exactly X/V/S/C required')
            for branch,desc in audio.items():
                p=Path(desc.get('path',''))
                if (not desc.get('path') or p.is_absolute() or '..' in p.parts
                    or p.suffix.lower()!='.wav' or p.is_symlink()
                    or not p.resolve().is_relative_to(Path.cwd().resolve())):
                    raise ValueError('Portable pinned WAV path required')
                if p.name!=sid+'_'+branch+'.wav':
                    raise ValueError('Original filename must agree with sample and branch')
                if not isinstance(desc.get('sha256'),str) or not re.fullmatch('[a-f0-9]{64}',desc['sha256']):
                    raise ValueError('SHA256 required')
                if (type(desc.get('original_frames')) is not int or desc['original_frames']!=EXPECTED_FRAMES[branch]
                    or desc.get('common_prefix_frames')!=SUPPORT or desc.get('sample_rate')!=44100
                    or desc.get('channels')!=2 or desc.get('subtype')!='PCM_16'):
                    raise ValueError('Pinned common-prefix format required')
                if desc['path'] in paths:
                    raise ValueError('Official inputs may not be replaced by aliased paths')
                paths[desc['path']]=(sid,branch)
            if source in clean_hashes and clean_hashes[source]!=audio['clean']['sha256']:
                raise ValueError('Variants disagree about the same clean source')
            clean_hashes[source]=audio['clean']['sha256']
            ids.append(sid);counts[source]+=1
            if split=='test' and sid!=source+'_'+str(row.get('variant')):
                raise ValueError('Original variant must agree with sample identity')
        if len(set(ids))!=n or len(counts)!=sources or set(counts.values())!={variants}:
            raise ValueError('Exact unique sample/source/variant coverage required')
        if split=='test':
            if Counter(r['group'] for r in rows)!={'Single':800,'Double':400,'Triple':200}:
                raise ValueError('Registered test mixture changed')
            for source in counts:
                vs=[r.get('variant') for r in rows if r['source_id']==source]
                if set(vs)!={'deg'+str(i) for i in range(1,8)}:
                    raise ValueError('Each test source needs seven distinct original variants')
    if {r['source_id'] for r in test_rows}&{r['source_id'] for r in val_rows}:
        raise ValueError('Official val/test source overlap')
    if {r['sample_id'] for r in test_rows}&{r['sample_id'] for r in val_rows}:
        raise ValueError('Official val/test sample overlap')


def original_gate_report():
    """Read current committed receipts; enumerate all failures without hiding PQ."""
    stop()
    summary,pin=committed_json(OUT/'step0-summary/result.json')
    pq,pqpin=committed_json(OUT/'pq-baseline-audit-v2/result.json')
    evidence=[pin,pqpin]
    for p in (summary['vae_stochasticity'],summary['parity']['source_receipt']):
        if artifact(p['path'])!=p:raise RuntimeError('Underlying scientific evidence hash changed')
        evidence.append(p)
    mode=read(summary['vae_stochasticity']['path'])
    parity=summary['parity'];reasons=[]
    if (summary['status']!='PASS' or summary.get('ready_for_B1') is not True
        or summary['samples']!=1400 or summary['lag_flags']>14):
        reasons.append(dict(gate='Step0',status='FAIL',flags=summary['lag_flags'],limit=14))
    if mode['status']!='PASS':reasons.append(dict(gate='VAE_mode',status='FAIL'))
    if parity['status']!='PASS' or parity['samples']<50 or sum(parity['failed_by_metric'].values()):
        reasons.append(dict(gate='external_scalar_parity',status='FAIL',failures=parity['failed_by_metric']))
    if pq['status']!='PASS' or pq['samples']<50 or pq['failed_pq_checks']:
        reasons.append(dict(gate='external_PQ_parity',status='FAIL',failures=pq['failed_pq_checks']))
    return dict(status='PASS' if not reasons else 'BLOCKED',failures=reasons,evidence=evidence,
        amendment_accepted=False,caller_override_allowed=False)


def verify_preregistration():
    """Verify committed formulas/support and original ancestry without scores."""
    lock,pin=committed_json(OUT/'prereg-commit.json')
    path=Path('docs/v16/PREREG_v16_B1.md')
    current=artifact(path)
    if current['sha256']!=lock['prereg_sha256']:
        raise RuntimeError('Original preregistration bytes changed')
    subprocess.run(['git','merge-base','--is-ancestor',lock['sha'],'HEAD'],check=True)
    if subprocess.check_output(['git','show',lock['sha']+':'+str(path)])!=path.read_bytes():
        raise RuntimeError('Preregistration does not match original ancestor')
    evidence=[pin,current]
    for path in (path,Path('docs/v16/PREREG_v16_B1_SUPPORT_AMENDMENT.md')):
        raw=path.read_bytes()
        if (subprocess.check_output(['git','show','HEAD:'+str(path)])!=raw or
            subprocess.check_output(['git','show',':'+str(path)])!=raw):
            raise RuntimeError('Uncommitted scientific protocol')
        evidence.append(artifact(path))
    return dict(original_commit=lock['sha'],evidence=evidence)


def load_plan(kind):
    """Prepare an exact input specification. This is not execution permission."""
    stop()
    if kind not in ('fixed_test','validation'):raise ValueError('Explicit official execution kind required')
    test,testpin=committed_json(ROOT/'test_manifest.json')
    val,valpin=committed_json(ROOT/'val_manifest.json')
    validate_identities(test['rows'],val['rows'])
    folds,foldpin=committed_json(OUT/'selection-folds-prospective/folds.json')
    by_id={r['sample_id']:r for r in folds['rows']}
    if len(by_id)!=64 or set(by_id)!={r['sample_id'] for r in val['rows']}:
        raise RuntimeError('Committed validation fold membership changed')
    for row in val['rows']:
        fold=by_id[row['sample_id']]
        if (row['source_id']!=fold['source_id'] or row['outer_fold']!=fold['outer_fold']
            or row['prompt']!=fold['prompt'] or row['attributes']!=fold['specifics']
            or row['official_split']!=fold['official_split']):
            raise RuntimeError('Validation identity/fold differs from committed selection protocol')
    prereg=verify_preregistration()
    from b1_authorized_protocol import execution_gate_report
    gates=execution_gate_report()
    rows=copy.deepcopy(test['rows'] if kind=='fixed_test' else val['rows'])
    rowpaths={r['sample_id']:{ROLE[b]:d['path'] for b,d in r['audio'].items()} for r in rows}
    rowpins={r['sample_id']:{ROLE[b]:d['sha256'] for b,d in r['audio'].items()} for r in rows}
    selection_rows=[dict(sample_id=r['sample_id'],source_id=r['source_id'],
        official_split=r['official_split'],attributes=r['attributes']) for r in rows]
    result=dict(kind=kind,scope='official_test' if kind=='fixed_test' else 'official_val',
        support_frames=SUPPORT,rows=rows,selection_rows=selection_rows,paths=rowpaths,input_pins=rowpins,
        manifests=[testpin,valpin,foldpin],preregistration=prereg,gates=gates,execution_authorized=False,
        aliases_allowed=False,metadata_only=True,waveform_payload_reads=0,
        original_frames=EXPECTED_FRAMES,
        common_support_rule='Read original pinned file; take identical first1320960frames of every branch without shifting or normalizing.',
        limitation='Existing validation executor requires a real official adapter; this metadata bridge never calls the synthetic worker.')
    result['identity_sha256']=hashlib.sha256(json.dumps(result,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
    return result


def require_original_gates():
    """Prelaunch refusal must run before model imports, IO or run-directory creation."""
    report=original_gate_report()
    if report['status']!='PASS':
        raise RuntimeError('B1_OFFICIAL_GATE_CLOSED: '+json.dumps(report['failures'],sort_keys=True))
    return report


def require_execution_plan(kind):
    """Read all real evidence before any numerical import or output creation.

    A returned plan is the metadata input to a later controller, never a way to
    enter the generated-fixture executor. No caller can inject a gate report.
    """
    from b1_authorized_protocol import require_execution_gates
    report=require_execution_gates()
    plan=load_plan(kind)
    if plan['gates']!=report:
        raise RuntimeError('Scientific evidence changed during plan preparation')
    # Binding a plan and running the full study are distinct operations.
    # A real adapter must still enforce model provenance and one-time scoring.
    return plan
