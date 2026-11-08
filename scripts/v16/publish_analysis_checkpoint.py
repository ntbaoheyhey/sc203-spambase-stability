"""Publish only the reviewed v16 checkpoint to the existing private draft PR."""
from common import *


def output(args):
    return subprocess.check_output(args,text=True).strip()


def main():
    ctx=launch('publish-analysis-checkpoint',__file__,device='git-network',parameters=dict(
        branch='research-v5-panel',pr=4,keep_draft=True,public=False,comments=False))
    dest=OUT/'publish-analysis-checkpoint';dest.mkdir()
    repo='ntbaoheyhey/sc203-spambase-stability'
    assert output(['git','branch','--show-current'])=='research-v5-panel'
    private=json.loads(output(['gh','api','repos/'+repo,'--jq','{private:.private}']))['private']
    pr=json.loads(output(['gh','pr','view','4','--repo',repo,'--json','number,state,isDraft,headRefName,headRefOid,url']))
    assert private and pr['isDraft'] and pr['state']=='OPEN' and pr['headRefName']=='research-v5-panel'
    old=output(['git','rev-parse','HEAD'])
    remote=output(['git','ls-remote','origin','refs/heads/research-v5-panel']).split()[0]
    assert old==remote==pr['headRefOid'],'Remote changed: reconcile before publishing'
    put(dest/'intent.json',dict(utc=now(),head_before=old,remote_before=remote,pr_before=pr,
        private=True,parameters=ctx['parameters'],reviewed_checkpoint=artifact(OUT/'checkpoint-analysis-export-repair/result.json')))
    body='''B1 tests whether the restoration edit can be transferred from SonicMaster/VAE outputs back to the input to preserve detail. Run1400 (200 official-test sources ×7 variants) remains the main checkpoint reproduction, and R2-alt474 is the MPS pipeline control. B1 has not been scored and no improvement over SonicMaster is claimed.

The four-page v16 TA addendum was delivered at `7e97845e` before09Nov00:30Z. Every page was visually checked. Its MD/PDF and the delivered v14/v15 packages remain unchanged. Work continues until09Nov13:00Z or a real STOP; this is not Final Z.

Run1400 All: KL×1000 0.8868 [0.8247,0.9504], mel-SSIM0.6114 [0.6028,0.6202], PQ7.6938 [7.6210,7.7620]. These95% intervals use1000source-cluster resamples. Codec deltaSSIM−0.2318 [−0.2407,−0.2235]; restoration versus VAE+0.0638 [+0.0598,+0.0681]. Clipping implementations agree on the same WAVs; the paper's clipping level remains unreproduced. FAD All0.109114 versus paper0.073; sample-size extrapolation does not explain the gap, and bootstrap FAD has rank/bias limitations.

All5600run1400 WAVs and256official-val WAVs are verified. Validation has64distinct sources, only EQ/Dynamics, and zero overlap with run1400. Prereg`11b652c`, support amendment`1acbc21` and research documents`f71e0f59` precede any B1 score. Research includes15new full-text sources,11first-posted2024–2026; B1's14/21direction rubric honestly fails the15threshold. P1-full329 is descriptive/exploratory official test. Selected test scoring requires a committed FROZEN_SELECTION first.

Original technical gates remain closed:387/1400raw timing flags versus14allowed; the unadopted shared-stereo shift leaves142. The original50sample evaluator audit fails139KL checks (maxabsolute KL×1000difference0.0001834631); controlled CPU dispatch does not resolve it. Cached-mean precision diagnostics establish float32 sensitivity, not the original runtime cause. The proposed gate amendment remains pending explicit user approval.

This checkpoint completes synthetic aggregate FAD/guard tables (13controls), integrated analysis (21), prospective transform/PCM identity (85), and source-CV arithmetic (31). The complete4600slot family and absent groups remain visible. Training-only route fits/normalizers cannot use held-out scores. No real trial, selected configuration, method score or new GPU hour results from these controls. Optuna4.5.0 was added without changing any existing package version; persistent scheduling and importance extraction are still pending.

The fixed-baseline PQ audit separates preprocessing from external parity. Across150pairs on50locked IDs, changing direct44.1→16kHz to historical44.1→48→16kHz changes PQ by at most0.000264168; direct-minus-historical mean−0.000005441, descriptive sourceCI[−0.000013742,+0.000001089]. Direct released inference still fails4/150external PQ checks at1e-6relative (max8.583e-6). Original tables and failed audit receipts remain; no tolerance is relaxed.

Ledger encumbered35.495520382T4-h<gate58, including run1400 provisional10.460787523 and WS4reservation1.0. WS4runtime upper estimate0.742789h is not exact billing or a credit. Automatic snapshots now display this full ledger instead of the historical v8 total. Launch accounting was already correct; no controller was killed/duplicated and no new GPU was launched.

Listening preparation has26CPU VAE roundtrips/export checks,25synthetic UI checks,2frontend/backend contract checks and Vietnamese/English visual review. Real B1 audio, final kit QA and human sessions remain incomplete. B2 is a266400parameter adapter design; three paper sections have source/claim reviews. These are preparation/design outcomes, not efficacy results.

The repository remains private and PR4 remains open/draft/unmerged. No comments or outside contact. Historical deviation:8absolute-path receipts entered`f71e0f59` and were replaced with portable exports at`4e9b111b`; no history rewrite and A18 retains that deviation. Two current whitespace failures are retained locally with portable derivatives and hash mappings; staging/privacy checks now pass. Historical CI billing limits are not reported as green CI.

- [TA addendum PDF](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/TA_ADDENDUM_DIRECTION_B.pdf)
- [Handoff](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/HANDOFF_v16.md)
- [PQ audit](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/PQ_PREPROCESSING_AUDIT.md)
- [Prospective source CV](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/WS5_CV_IMPLEMENTATION.md)
- [Step0](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/B1_STEP0_CHECKS.md)
- [Pending gate amendment](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/PROPOSED_GATE_AMENDMENT.md)
- [Direction decision](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/NOVELTY_AND_DIRECTION_DECISION.md)
- [Roadmap](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/PAPER_ROADMAP_v3.md)
'''
    (dest/'pr-body.md').write_text(body)
    subprocess.run(['git','add','--',__file__,ctx['receipt'],str(dest)],check=True)
    names=output(['git','diff','--cached','--name-only']).splitlines()
    for name in names:
        assert name.startswith(('docs/v16/','scripts/v16/',str(OUT)+'/','registry/v16-','tools/overnight_snapshot_v16.py'))
        raw=subprocess.check_output(['git','show',':'+name])
        assert ('/'+'Users'+'/').encode() not in raw,name
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',raw),name
    subprocess.run(['git','diff','--cached','--check'],check=True)
    stop()
    commit=subprocess.run(['git','commit','-m','research(v16): verify aggregate and source CV contracts, audit PQ preprocessing'],text=True,capture_output=True)
    (dest/'commit.redacted.log').write_text(redact(commit.stdout+'\n'+commit.stderr))
    assert commit.returncode==0,'Commit failed; inspect retained redacted log'
    head=output(['git','rev-parse','HEAD'])
    push=subprocess.run(['git','push','origin','HEAD:refs/heads/research-v5-panel'],text=True,capture_output=True)
    (dest/'push.redacted.log').write_text(redact(push.stdout+'\n'+push.stderr))
    assert push.returncode==0,'Push failed; preserve local commit'
    assert output(['git','ls-remote','origin','refs/heads/research-v5-panel']).split()[0]==head
    subprocess.run(['gh','pr','edit','4','--repo',repo,'--body-file',str(dest/'pr-body.md')],check=True,capture_output=True,text=True)
    after=json.loads(output(['gh','pr','view','4','--repo',repo,'--json','number,state,isDraft,headRefName,headRefOid,url']))
    assert after['headRefOid']==head and after['isDraft'] and after['state']=='OPEN'
    assert json.loads(output(['gh','api','repos/'+repo,'--jq','{private:.private}']))['private']
    result=dict(utc=now(),status='PASS',head=head,private=True,pr=after,
                new_B1_scores=0,real_trials=0,gpu_hours=0,comments=False)
    put(dest/'result.json',result)
    record(ctx,'v16_publish_analysis_checkpoint',[dest/'intent.json',dest/'result.json',dest/'pr-body.md'],status='PASS')
    print(json.dumps(result))


if __name__=='__main__':main()
