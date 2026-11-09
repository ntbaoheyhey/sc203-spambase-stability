"""Publish honest cutoff documents when fixed B1 and final selection are unfinished.

This is a document-only path. It refuses a changed scientific state so complete
results must be reviewed separately, rather than hidden by an interim template.
It does not stop, restart, score, select, commit or push any campaign.
"""
from common import *
import argparse
from decimal import Decimal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--observation', required=True)
    parser.add_argument('--github-state', required=True)
    args = parser.parse_args()
    stamp = dt.datetime.now(dt.timezone.utc)
    cutoff = dt.datetime(2026, 11, 9, 13, tzinfo=dt.timezone.utc)
    if stamp < cutoff:
        raise RuntimeError('Final Z cannot be declared before the requested cutoff')
    observation = read(args.observation)
    github = read(args.github_state)
    if not 0 <= (stamp-dt.datetime.fromisoformat(observation['utc'])).total_seconds() <= 180:
        raise RuntimeError('A fresh durable campaign observation is required')
    if not 0 <= (stamp-dt.datetime.fromisoformat(github['utc'])).total_seconds() <= 900:
        raise RuntimeError('Fresh private/open/draft repository evidence is required')
    if not (github['private'] and github['draft'] and github['state']=='open'
            and github['branch']=='research-v5-panel'):
        raise RuntimeError('Repository publication restrictions are not verified')
    if (observation['fixed_completed'] >= 1400 or observation['selection_exists']
            or observation['freeze_exists']):
        raise RuntimeError('Changed scientific state requires an updated final review')
    if (observation['validation_allocated'] != 150
            or observation['validation_states'] != {'FAIL':2, 'COMPLETE':148}
            or observation['validation_activity']['outer_result_folds'] != list(range(5))):
        raise RuntimeError('Validation state differs from the completed-trial report')
    if (OUT/'b1-official-validation/selection.json').exists() or Path('FROZEN_SELECTION_v16.json').exists():
        raise RuntimeError('A new selection needs review before final publication')
    analysis = read(OUT/'completed-validation-analysis/result.json')
    review = read(OUT/'completed-validation-report/review.json')
    for pin in analysis['outputs'] + review['reviewed_outputs']:
        if artifact(pin['path']) != pin:
            raise RuntimeError('Completed validation evidence changed')
    if analysis['status'] != 'PASS' or review['status'] != 'PASS':
        raise RuntimeError('Completed-trial evidence is not reviewed')
    paper_review = read('paper/v16/review.json')
    paper_sections = paper_review['sections']
    if paper_review['status'] != 'PASS' or any(
            section['status'] != 'PASS' or artifact(section['path']) != {
                key: section[key] for key in ('path', 'sha256')}
            for section in paper_sections):
        raise RuntimeError('Current paper sections require unchanged reviewed evidence')
    validation_paper = read(OUT/'validation-paper-section/review.json')
    if (validation_paper['status'] != 'PASS' or
            any(artifact(pin['path']) != pin for pin in
                [validation_paper['document'], *validation_paper['inputs']])):
        raise RuntimeError('Validation paper section or its reviewed sources changed')
    source_map = DOCS/'REQUIREMENT_EVIDENCE_MAP.md'
    entries = re.findall(r'^\| (A\d+) \| ([^|]+) \| (.*?) \|$', source_map.read_text(), re.M)
    if [row[0] for row in entries] != ['A'+str(i) for i in range(1,21)]:
        raise RuntimeError('All twenty acceptance items are required')
    ledgers = [V8/'budget-ledger-accounts.jsonl', Path('registry/v15-gpu-ledger.jsonl'),
               Path('registry/v16-gpu-ledger.jsonl')]
    hours = sum(Decimal(str(json.loads(line)['t4_hours'])) for p in ledgers
                for line in p.read_text().splitlines() if line.strip())
    ctx = launch('final-z-incomplete', __file__, device='metadata-report',
        parameters=dict(cutoff=cutoff.isoformat(), new_metric_calls=0, new_gpu_hours=0,
                        processes_changed=False, final_z=True))
    dest = OUT/'final-z'; dest.mkdir()
    put(dest/'intent.json', dict(utc=now(), observation=artifact(args.observation),
        github_state=artifact(args.github_state), source_map=artifact(source_map),
        paper_review=artifact('paper/v16/review.json'),
        validation_paper_review=artifact(OUT/'validation-paper-section/review.json'),
        ledgers=[artifact(p) for p in ledgers], parameters=ctx['parameters']))
    fixed = observation['fixed_completed']
    finals = observation['validation_activity']['final_candidate_result_files']
    criteria = []
    for key, previous, detail in entries:
        status = 'FAIL' if key in {'A5','A6','A7','A17','A18'} else 'PASS'
        paths = sorted(set(re.findall(r'`((?:docs|outputs|scripts|paper)/[^`]+)`', detail)))
        if any(not Path(p).is_file() for p in paths):
            raise RuntimeError('Acceptance reference missing: '+key)
        detail = re.sub(r'\d+/1400', str(fixed)+'/1400', detail)
        if key == 'A6':
            detail = f'FAIL: only {fixed}/1400 fixed samples at cutoff; complete metrics, groups, source CIs, Holm and visual review remain unfinished. Software checks are not efficacy evidence.'
        elif key == 'A12':
            detail = 'PASS for test hygiene through cutoff: all selection remains official-val; no final winner, freeze or selected-test exists. This does not mean WS5 is complete.'
        elif key == 'A19':
            detail = 'PASS for current report scope: verified findings and hypotheses are separated; P1-full329 remains official-test exploratory. No B1 test win is claimed.'
        elif key == 'A20':
            detail = 'PASS: continued through the requested 2026-11-09 13:00 UTC cutoff; Final Z reviews every workstream below. Active experiments are preserved and remain unfinished.'
        criteria.append(dict(id=key, status=status, scope=detail,
            evidence=[artifact(p) for p in paths], observation=artifact(args.observation)
                if key in {'A4','A6','A12','A13','A19','A20'} else None))
    acceptance = dict(utc=now(), cutoff_utc=cutoff.isoformat(), final_z=True,
        project_complete=False, scientific_B1_verdict=None,
        criteria=criteria, github=artifact(args.github_state),
        new_metric_calls=0, new_gpu_hours=0, processes_changed=False)
    put(DOCS/'ACCEPTANCE_v16.json', acceptance)
    report = f'''# v16 Final Z — cutoff report, experiments still running

Verified at {stamp.isoformat()}, after the requested 20:00 Vietnam cutoff.
The cutoff work package is delivered; the research objective is **not complete**.
Fixed B1 has {fixed}/1,400 durable sample receipts. The final validation comparison
has {finals}/150 candidate result indexes. These counts describe progress, not a
scientific result. No final configuration, freeze, selected test or B1 win exists.
All seven original win criteria and the approved KL/PQ/lag amendment remain.

## Findings that can be reported

Run1400 reproduces the released SonicMaster checkpoint on 200 official-test
sources, seven variants each. It does not reproduce training from scratch,
the complete 7,000-example evaluation, other baselines or full-song experiments.

| All metric | Run1400 | Source-bootstrap 95% interval | Paper |
|---|---:|---|---:|
| KL ×1000 | 0.8868 | [0.8247, 0.9504] | 0.888 |
| mel-SSIM | 0.6114 | [0.6028, 0.6202] | 0.609 |
| Audiobox PQ | 7.6938 | [7.6210, 7.7620] | 7.705 |
| FAD-CLAP | 0.109114 | No calibrated population CI claimed | 0.073 |

Intervals use 1,000 resamples by source. Similar point values do not establish
equivalence. FAD finite-pool extrapolation does not explain the paper gap.
PQ is a model prediction, not a human listening result. R2-alt474 is the
pipeline/device control; its difference from run1400 does not isolate hardware.

The original baseline fidelity decomposition gives V−X mel-SSIM −0.2318
[−0.2407, −0.2235] and S−V +0.0638 [+0.0598, +0.0681]. These telescoping
differences motivate the codec hypothesis but are not independent causal effects.
The B1-recovered component awaits the complete canonical-runtime comparison.

All 150 original validation slots resolved: 148 complete, two retained failures,
30 per fold. All five outer evaluations and both fANOVA/PED-ANOVA estimators
are complete. The outer selection procedure on 72 examples/64 sources gives
pooled Δmel-SSIM +0.207969 and ΔPQ +0.016005; KL ×1000 is 0.578269 versus
S 0.608125. However, compression target worsening is 0.084533, above 0.05;
only three of five folds are feasible. This is a validation procedure estimate
using five fold-specific choices, not a fixed B1 test win. No confidence interval
is asserted for these pooled deltas; the reported fold SD is not a CI.
Alpha has mean fANOVA importance 0.530664 and PED-ANOVA importance 0.626947
for the recorded SSIM objective, not for guard feasibility. The supplemental
importance report cannot substitute for the official final controller output.

The post-result outer breakdown covers all 19 labels, including seven absent
labels. Its groups overlap: 72 samples have 77 label memberships because five
samples carry two labels. Compression fold 3 contributes +0.133432 to the
pooled signed change, offset by negative contributions in the other four folds.
No fold or sample is excluded. Clarity and punch have mean PQ drops larger
than 0.10 on only three and nine sources; these small groups are not a separate
method verdict. See `WS5_OUTER_BREAKDOWNS.md` and its source-review receipt.
An incorrect disjoint-group assumption in the first review was corrected and
its failure preserved; every numerical output remained unchanged.

The exploratory true-parameter EQ oracle covers all 21 predeclared official-val
sources: Δmel-SSIM versus S +0.358147 [0.336202, 0.380134], ΔPQ +0.078632
[0.022898, 0.135314]. Missing level normalization, nonzero waveform errors and
out-of-range samples remain disclosed. This is an oracle ceiling diagnostic,
not a blind method or B1 result.

## Backlog reviewed at cutoff

| Workstream | Delivered | Remaining or scope limit |
|---|---|---|
| WS0 | Startup/process inventory and resumable handoffs | Historical cadence deviations retained |
| WS1 download | All 5,600 WAV hashes; registered run1400 | No missing main-test WAV |
| WS1 overlap/device | 98 exact overlaps and measured differences | Pipeline confounds prevent a pure device claim |
| WS1 clipping | Same-WAV evaluator equivalence and canonical rescoring | Original discrepant values retained |
| WS1 FAD | Cached-embedding parity, sample-size and reference-coupling analysis | Population correction and paper gap unresolved |
| WS1 baseline/v15 | Source-bootstrap tables and completed R2/P1 receipts | P1-full329 remains exploratory official-test |
| WS2 | 15 new full texts, 11 recent; direction comparison | Rubric 14/21 FAIL; no A/A* contribution established |
| WS3 fixed B1 | {fixed}/1,400 receipts; fixed formulas and all controls | Complete statistics, Holm, guard, Pareto, lag-strata review pending |
| WS4 validation | 64 T4 sources plus eight MPS variants, 72 samples | Mixed devices; only 12 EQ/Dynamics labels, seven absent |
| WS5 selection | 150 slots, five outer evaluations, importance | Final candidate comparison ({finals}/150 indexes), retention, freeze and one test pending |
| WS6 C | Complete partial EQ oracle and level diagnostic | Full inverse effects and deployable blind C not established |
| WS6 B1-learned | Conditional design/cost plan | Not trained: research recommendation remains below its gate; spare quota alone does not clear it |
| WS6 B2 | Decoder-skip design | Not trained; no B1-learned validation win |
| WS7 listening | 24 main + 2 training + 7 exploratory items, 217 WAVs, 228 UI checks | No human sessions; user recruits |
| WS8 D1 | Separate Markdown and four-page visually checked PDF delivered before deadline | Delivered D1/v14/v15 bytes unchanged |
| WS9 paper | Method, baseline fidelity, Related Work and completed validation procedure with source review; roadmap | No B1 test efficacy claim; venue deadlines only as verified in existing audit |
| Operations | Private repo, open draft PR4, append-only ledger/registry | Historical path and cadence violations prevent A17/A18 PASS |

## Assessment and limits

Self-grade: **6/10** for the requested v16 package. Reproduction, traceable
protocol, validation analysis and delivery progressed substantially, but the
central complete B1 comparison and selected-test chain are unfinished.

The three largest weaknesses are: (1) no complete B1 test result by cutoff;
(2) narrow, previously used validation coverage, mixed devices and failed
compression guard; (3) insufficient novelty/readiness (14/21), no human listening
evidence and no trained follow-up. A clean negative or unavailable selection
must be reported without changing thresholds or filling gaps with test data.

Original 139 KL differences, four PQ differences and 387 lag flags remain
visible. The user-approved amendment permits one canonical comparison; it does
not make those original checks pass. All audio and samples are retained.
Two lost validation metric calls remain ambiguous and cannot be repeated.

Acceptance is in `ACCEPTANCE_v16.json`: five unmet items A5/A6/A7/A17/A18.
A3 passes only its explicit-reasoned-failure alternative, while the scientific
rubric remains FAIL. A12 passes hygiene through cutoff, not completed selection.
A15 covers technical kit delivery, not human ratings. Historical exact-hash
research failures remain alongside documented revision lineage.

## Resources and exact continuation

The conservative project ledger remains {hours} T4-hours, including reservations
and provisional run1400 accounting. No new GPU allocation was made in this
continuation. The last direct account check at 10:19Z reported aajayagh
22.599658 and lquangnhtt 29.621491 weekly hours available; that snapshot is
not a current reservation or attribution of later account use.

Active process evidence and free disk are in `{args.observation}`. Final Z
does not terminate either campaign. Monitor the existing controller receipts;
do not launch duplicates or repeat ambiguous requests. If final comparison
stops with the exact diagnosed lost-call refusal, inspect the failure receipt,
then use the committed `resume_validation_final_availability.py` in the
controller environment, following `WS5_FINAL_AVAILABILITY.md`. Other errors
require their own diagnosis. Both failed slots and every candidate remain.

After all 1,400 fixed completions and the controller completion receipt,
run `PYTHONPATH=scripts/v16:src .qa/v14-device/bin/python scripts/v16/b1_official_analysis.py`.
Review the full report/figures and descriptive lag strata before updating
`B1_TEST_REPORT.md`, `FIDELITY_BUDGET.md` and relevant paper review hashes.
Never use a partial test result for selection.

For a final positive feasible validation choice, compare official importance
with the completed-trial snapshot, retain exact validation artifacts and commit
all selection/recovery provenance. Create and commit `FROZEN_SELECTION_v16.json`
before one selected-test pass, after fixed completion and fresh storage preflight
(36 GiB retained-output allowance plus 15 GiB headroom initially). If final
selection is `NO_NONTRIVIAL_SELECTION`, report it without a freeze. Do not change
candidates to fit capacity. The 4,600 fixed and 2,300 selected Holm families
remain separate.

The user need not provide another protocol approval. Their pending task is to
recruit listeners and run the delivered kit when convenient; no person was
contacted from this work. Scientific claims await the complete experiment.

## Evidence

`HANDOFF_v16.md`, `REQUIREMENT_EVIDENCE_MAP.md`, `WS5_COMPLETED_TRIAL_ANALYSIS.md`,
`CLIP_EVALUATOR_UNIFIED.md`, `FAD_SAMPLE_SIZE.md`, `RESEARCH_RECEIPT_LINEAGE.md`,
`OPERATIONAL_DEVIATIONS.md`, `FINAL_Z_RUNBOOK.md`, and the per-item hashed paths
in `ACCEPTANCE_v16.json`. Final snapshot: `{args.observation}`. Repository
privacy/draft verification: `{args.github_state}`. This is author review, not
independent peer review.
'''
    path = DOCS/'REPORT_v16.md'
    with path.open('x') as stream:
        stream.write(report)
    put(dest/'result.json', dict(utc=now(), status='CUTOFF_REPORT_COMPLETE_PROJECT_INCOMPLETE',
        outputs=[artifact(DOCS/'ACCEPTANCE_v16.json'),artifact(path)],
        fixed_completed=fixed, final_candidate_indexes=finals,
        new_metric_calls=0,new_gpu_hours=0,processes_changed=False,publication_pending=True))
    record(ctx, 'v16_final_z_cutoff', [dest/'intent.json',dest/'result.json',
        DOCS/'ACCEPTANCE_v16.json',path], status='CUTOFF_REPORT_COMPLETE_PROJECT_INCOMPLETE')
    print(json.dumps(read(dest/'result.json')))


if __name__ == '__main__':
    main()
