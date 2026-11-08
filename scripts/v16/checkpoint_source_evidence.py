"""Publish only reviewed v16 source/evidence continuation, preserving history."""
from common import *


def git(*args):return subprocess.check_output(['git',*args],text=True).strip()


def main():
    ctx=launch('source-evidence-checkpoint',__file__,device='document-audit',
        parameters=dict(new_metric_calls=0,new_gpu_hours=0,official_scores=0,final_z=False))
    dest=OUT/'source-evidence-checkpoint';dest.mkdir()
    before=git('rev-parse','HEAD')
    assert git('branch','--show-current')=='research-v5-panel'
    assert not git('diff','--cached','--name-only')
    assert git('ls-remote','origin','refs/heads/research-v5-panel').split()[0]==before
    old=subprocess.check_output(['git','show','HEAD:'+str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(old)
    rows=[json.loads(line) for line in REGISTRY.read_bytes()[len(old):].splitlines()]
    assert [r['run_id'] for r in rows]==['v16_paper_latent_precedent_review',
        'v16_perception_distortion_review','v16_requirement_evidence_audit']
    chosen=set();preservation=[]
    for row in rows:
        source=Path(read(row['artifacts'][0]['path'])['script'])
        assert sha(source)==row['script_sha256_at_launch']
        chosen.add(source)
        for pin in row['artifacts']:
            p=Path(pin['path'])
            if sha(p)!=pin['sha256']:
                q=OUT/'perception-distortion-review'/('previous-'+p.name)
                assert sha(q)==pin['sha256']
                preservation.append(dict(original=pin,preserved_as=artifact(q),reason='Later reviewed source9 paragraph update'))
                chosen.add(q)
            chosen.add(p)
    put(dest/'intent.json',dict(utc=now(),head_before=before,parameters=ctx['parameters'],
        handoff_before=artifact(DOCS/'HANDOFF_v16.md')))
    put(dest/'historical-artifact-mapping.json',dict(utc=now(),preservation=preservation,
        original_registry_rows_unchanged=True))
    for n in ('TA_ADDENDUM_DIRECTION_B.md','TA_ADDENDUM_DIRECTION_B.pdf'):
        assert (DOCS/n).read_bytes()==subprocess.check_output(['git','show','7e97845e:docs/v16/'+n])
    for pin in read('paper/v16/review.json')['sections']:
        assert sha(pin['path'])==pin['sha256']
    (dest/'HANDOFF.previous.md').write_bytes((DOCS/'HANDOFF_v16.md').read_bytes())
    (DOCS/'HANDOFF_v16.md').write_text(f'''# v16 handoff - continuing, not Final Z

Latest semantic checkpoint: {now()}. Branch `research-v5-panel`;
previous local/remote HEAD `{before}`. D1 delivered and unchanged.
Continue until09Nov13:00Z or a real rootSTOP. The current time is before cutoff.

## Verified continuation

- Integrated source16 latent-arithmetic comparison into RelatedWork, retaining
  the original reviewed sections and explicit inference/data dependence.
- Selectively reread Blau-Michaeli's2020extended version, including theorem2/3
  and their proofs; visually inspected pages5/6. Its convexity proof mixes
  estimator distributions, not waveforms. Added PERCEPTION_DISTORTION_SCOPE.md
  and refreshed the paper source/claim review. No new full-text count or
  optimal-frontier/efficacy claim follows.
- Interim REQUIREMENT_EVIDENCE_MAP.md audits allA1-A20:10PASS,6FAIL,
  2PASS_TO_DATE,1NA,1PENDING. A3 passes only its explicit-failure alternative;
  the direction rubric itself remains14/21FAIL. A7 is incomplete because the
  B1-recovery column is absent despite the complete23group baseline table.
- Found one68min43s gap between committed semantic handoffs16:22and17:30:43Z.
  The17:12resume receipt shows active work but is not a committed semantic
  handoff. A17 is not a perfectPASS. No within-v16 gap exceeds75minutes.
  Deviation appended; historical evidence retained. No idleness inferred.
- Source PDF/text hashes,1284baseline bootstrap cells' artifacts,98overlaps,
  prereg ancestry,5600download receipt,256valWAV receipt and D1 delivery hashes
  rechecked without repeating inference, audio reads or metrics.
- Earlier bounded split-runtime validation fixture remains17/17PASS with150
  fixture allocations and600generated-audio scalar/PQ calls, two signals with
  ten dependent aliases. Those are software checks, not real trials or sources.

## Original scientific blockers, unchanged

387/1400raw lag flags versus14allowed;139KL external parity failures and
4/150PQ parity failures. The combined explicit amendment is still pending.
No officialB1score, real selection trial, frozen configuration, learned pilot
or newGPUallocation exists. Do not reinterpret a general continue instruction
as amendment approval or manufacture a PASS. Do not repeat completed numerical
probes or model fixtures without a new causal reason.

## Exact next steps and resume prompt

1. Verify this checkpoint's remoteSHA and update PR4body while keeping draft,
   open and unmerged. Current repo privacy/draft was rechecked through GitHub.
2. Continue prospective official-controller binding and metadata identity audit.
   Existing fixed renderer/scorer and split-runtime selection are tested on
   fixtures; a permitted, committed scientific protocol and one-to-one official
   identities still need connecting. Actual current gates must refuse before
   any official audio IO/model loading/output creation. Do not alias official
   sources into synthetic identities to enter the fixture path.
3. Review remaining scientific/statistical/report requirements independently.
   REQUIREMENT_EVIDENCE_MAP.md identifies exact remaining work; it is not FinalZ
   or a scientific authorization. If explicit amendment arrives, preserve its
   precise scope and commit before any dependent action. Otherwise continue
   independent work and keep the original failures and test hygiene.
4. Semantic handoff/commit/push<=60min, STOP checks<=15min and before launches.
   FinalZ only at09Nov13:00Z or realSTOP; then write acceptance/report with
   historical cadence/path exceptions, honest incompleteB1status and weaknesses.

Ledger remains35.495520382encumberedT4h (three append-only ledgers), including
provisional run1400 and full1hWS4reservation. F4<=2h remains conditional.
No model/scoring process was live at resume; inherited reminderPID56534 continues.
Never kill/duplicate completed v15controllers. Active worktree is this checkout;
the home clone is on an unrelated branch with unrelated changes.

Assumed/unproven: B1recovery/novelty, full-music throughput and learned feasibility.
Val64covers only singleEQ/Dynamics; no official-test source can fill missing
selection coverage. Baseline decomposition is not a causal identification.
D1MD/PDF remain byte-identical to7e97845e. Historical absolute-path publication
deviation remains; no perfect historical security-compliance claim.

Previous handoff: `{dest}/HANDOFF.previous.md`.
Full prompt: `{OUT}/local-only/user-request.txt`.
''')
    roadmap=DOCS/'PAPER_ROADMAP_v3.md'
    (dest/'PAPER_ROADMAP.previous.md').write_bytes(roadmap.read_bytes())
    with roadmap.open('a') as stream:
        stream.write('\n## Source and acceptance audit continuation\n\n'+now()+
            ': RelatedWork now includes the latent-arithmetic precedent and a version-specific selective review of the perception-distortion theorem. The empirical metric plane is not an identified optimum; estimator randomization is not waveform blending. See PERCEPTION_DISTORTION_SCOPE.md and the refreshed paper/review.json. REQUIREMENT_EVIDENCE_MAP.md separates completed evidence from blocked B1/selection/listening work. Cadence and historical path deviations prevent perfect historical compliance. Existing scientific gates, scope, resource caps and D1bytes are unchanged.\n')
    docs=['HANDOFF_v16.md','PERCEPTION_DISTORTION_SCOPE.md','REQUIREMENT_EVIDENCE_MAP.md',
          'OPERATIONAL_DEVIATIONS.md','PAPER_ROADMAP_v3.md']
    for n in docs:
        p=DOCS/n;q=dest/'documents'/n;q.parent.mkdir(exist_ok=True);q.write_bytes(p.read_bytes());chosen.add(p)
    chosen.update([Path('paper/v16/RELATED_WORK.md'),Path('paper/v16/review.json'),REGISTRY,
        Path(ctx['script']),Path(ctx['receipt'])])
    put(dest/'audit.json',dict(utc=now(),status='PASS',source_and_paper_hashes_verified=True,
        original_registry_retained=True,D1_unchanged=True,official_data_scored=False,
        original_gates_unchanged=True,new_metric_calls=0,new_gpu_hours=0,
        historical_artifact_mapping=artifact(dest/'historical-artifact-mapping.json')))
    record(ctx,'v16_source_evidence_checkpoint',[dest/'intent.json',dest/'audit.json',
        dest/'historical-artifact-mapping.json'],status='PASS')
    for d in ['paper-latent-precedent-review','perception-distortion-review','requirement-evidence-audit','source-evidence-checkpoint']:
        chosen.update(p for p in (OUT/d).rglob('*') if p.is_file())
    for p in chosen:
        assert p.is_file() and not p.is_symlink()
        raw=p.read_bytes()
        assert not re.search(rb'/'+rb'Users'+rb'/[A-Za-z0-9_.-]+/',raw),str(p)
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',raw),str(p)
        assert len(raw)<8_000_000,str(p)
    subprocess.run(['git','add','--',*sorted(map(str,chosen))],check=True)
    assert set(git('diff','--cached','--name-only').splitlines())<=set(map(str,chosen))
    subprocess.run(['git','diff','--cached','--check'],check=True)
    stop()
    for label,cmd in [('commit',['git','commit','-m','research(v16): audit theory claims and acceptance evidence']),
        ('push',['git','push','origin','HEAD:refs/heads/research-v5-panel'])]:
        run=subprocess.run(cmd,text=True,capture_output=True)
        (dest/(label+'.redacted.log')).write_text(redact(run.stdout+'\n'+run.stderr))
        assert run.returncode==0,label+' failed; inspect before retry'
    head=git('rev-parse','HEAD')
    assert git('ls-remote','origin','refs/heads/research-v5-panel').split()[0]==head
    result=dict(utc=now(),status='PASS',head=head,pr_body_update_pending=True,
        new_metric_calls=0,new_gpu_hours=0,final_z=False)
    put(dest/'result.json',result);print(json.dumps(result))


if __name__=='__main__':main()
