"""Render already-computed C1 evidence for branch N; no scientific calculation."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
PREREG_COMMIT = '3e9226296718fe2bfca42ed3be90e636d5daee23'
PREREG_SHA = '23d4db8d42014c50d66e373fd49cbe7b7793b5f67c8fcc5eeae512ce34acb89b'
C1_COMMIT = 'cbbefac0557d5e6cbe0c8cee2d7ba988bade083e'
REPORT = 'docs/v29/LOCALISATION_REPORT.md'
RESULT = 'outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/result.json'
PROOF = 'outputs/v29/provenance/v29-test-aggregate-r1_verified.json'
PINS = {
    REPORT: 'ef01c0aa28d899199066988d60b45ec7d9045f62475facbad21d43abe2570b32',
    RESULT: 'c9dbfd6bdccf774ddad86a7b87c58cd4fc85174c8edd2e0f69f2f9be240378c8',
    PROOF: 'f689d8f0cb2a599969d85328877f9f6d7913365c0960156d6da15d730825b2c7',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_bytes(commit, path):
    return subprocess.check_output(['git', 'show', commit + ':' + path], cwd=ROOT)


def read_json(relative):
    return json.loads((ROOT / relative).read_text())


def main():
    assert Path.cwd().resolve() == ROOT
    from account_pool_c2 import c2_guard
    c2_guard()
    push = read_json('outputs/lanes/c2/prereg_push_receipt.json')
    delivery = read_json('outputs/lanes/c2/verdict_delivery_receipt.json')
    prereg = ROOT / 'docs/lanes/c2/PREREG_METHOD_B.md'
    assert sha(prereg.read_bytes()) == PREREG_SHA
    assert git_bytes(PREREG_COMMIT, str(prereg.relative_to(ROOT))) == prereg.read_bytes()
    assert push['prereg_commit'] == push['remote_head'] == delivery['prereg_commit'] == PREREG_COMMIT
    assert push['prereg_sha256'] == delivery['prereg_sha256'] == PREREG_SHA
    assert delivery['body_opened_after_prereg_push']
    message = delivery['message']
    assert sha(message.encode()) == delivery['message_sha256']
    header = message.splitlines()[0]
    assert 'FROM C1 TO C2 ID C1-012 TYPE VERDICT' in header
    received = header.split()[1]
    assert datetime.fromisoformat(push['observed_utc']) < datetime.fromisoformat(received)
    assert datetime.fromisoformat(received) <= datetime.fromisoformat(delivery['first_opened_utc'])
    assert 'VERDICT: SEPARATOR_FLOOR_TOO_HIGH; subreason: NO_DOMINANT_STAGE.' in message
    sources = {}
    for path, digest in PINS.items():
        raw = git_bytes(C1_COMMIT, path)
        assert sha(raw) == digest
        sources[path] = raw
    result, proof = json.loads(sources[RESULT]), json.loads(sources[PROOF])
    assert result['status'] == 'COMPLETE_V29_LOCALISATION_AGGREGATE'
    assert result['verdict'] == 'SEPARATOR_FLOOR_TOO_HIGH'
    assert result['subreason'] == 'NO_DOMINANT_STAGE'
    assert result['n_sources'] == 60 and result['primary_vocal_n'] == 48
    assert proof['status'] == 'VERIFIED_V29B_JOB_METADATA'
    assert proof['result_sha256'] == PINS[RESULT]
    assert all(result['gates'][stage]['pass_all'] is False for stage in ['VAE', 'TRANSFORMER'])
    jobs = []
    for path in sorted((ROOT / 'outputs/lanes/c2/jobs').glob('*/manifest.json')):
        job = json.loads(path.read_text())
        metadata = json.loads(path.with_name('kernel-metadata.json').read_text())
        assert job['data_scope'] == 'NONE' and metadata['enable_gpu'] is False
        assert job['purpose'] in ['bootstrap', 'design-power'] and job['status'] == 'COMPLETE'
        assert job['gpu_hours'] == 0
        jobs.append(dict(path=str(path.relative_to(ROOT)), sha256=sha(path.read_bytes()),
                         purpose=job['purpose'], status=job['status'], kernel_ref=job['kernel_ref']))
    assert len(jobs) == 3
    rows = []
    for model in result['selected_models']:
        for mode in ['raw', 'aligned']:
            summary = result['primary'][model][mode]
            assert summary['complete']
            cells = []
            for contrast in ['A_minus_F', 'B_minus_F', 'A_minus_B']:
                item = summary['contrasts'][contrast]
                assert item['status'] == 'COMPLETE' and item['n'] == item['expected_n'] == 48
                assert item['missing_ids'] == [] and item['finite_draws'] == result['bootstrap_draws']
                cells.append(f"{item['mean']:.6f} [{item['ci95'][0]:.6f}, {item['ci95'][1]:.6f}]")
            rows.append('| ' + ' | '.join([model, mode, *cells]) + ' |')
    # Only formatting existing summaries; no metric, bootstrap or gate is recalculated.
    table = '\n'.join(rows)
    report = f'''# Method B — branch N: no dominant stage

**Disposition: N; do not launch V, T or Method B confirm under this registration.** C1's exact verdict is `SEPARATOR_FLOOR_TOO_HIGH`, subreason `NO_DOMINANT_STAGE`. This follows the blind mapping in PREREG_METHOD_B.md at {PREREG_COMMIT}; it is not a new method selection made from the numerical results.

## Timing and authority

- Final prereg push and remote readback: {push['observed_utc']}.
- C1 VERDICT message C1-012: {received}.
- First C2 opening of the body: {delivery['first_opened_utc']}.
- Prereg SHA256: {PREREG_SHA}.
- C1 verdict/report commit: {C1_COMMIT}.

The body was opened only after the committed prereg was pushed and C1 checked its hash. Timing evidence is outputs/lanes/c2/prereg_push_receipt.json and verdict_delivery_receipt.json. C2-DEV001 discloses earlier historical official-test table exposure; this timing statement does not claim universal historical blindness. C2-DEV003 records a pre-verdict code correction to an aliased guidance grid; both draft and final commits remain available.

## What the completed localisation supports

The C1 aggregate covers60 locked sources, including48 vocal sources used for the primary decision and12 no-vocal controls. It retains all three frozen residual-mode extractors. A is the distance between Sep(Cv) and Sep(C); B is the distance between Sep(S) and Sep(Cv); F is the empirical separator envelope. These are the preregistered localisation quantities, not PQ deltas, true-stem error bounds or additive causal shares.

The following numbers are formatted directly from the pinned completed Kaggle aggregate. C2 did not recompute a metric, confidence interval or verdict. Each cell is a source mean with its original pointwise95% CI; all displayed contrasts contain48/48 sources and10000 finite source-bootstrap draws, seed20261118. Raw is primary and aligned is a sensitivity check.

| Extractor | Mode | A−F | B−F | A−B |
|---|---|---|---|---|
{table}

Both stage discrepancies exceed the reported empirical envelope in these summaries, while all displayed A−B intervals include zero. C1's recorded `pass_all` is false for both VAE and TRANSFORMER; both raw_geometry lists are empty. The registered evidence does not identify one dominant stage. A zero-crossing interval is not equivalence, and the umbrella verdict is not proof that the separator floor overwhelmed every signal. This subreason is therefore materially different from a blanket claim that the separators are inadequate.

Some auxiliary loss contrasts in the C1 report favor one ordering, but the original joint rule did not pass. They do not override the categorical mapping, establish transformer-only causality or authorize tuning on a favorable subgroup. The full C1 report preserves those contrasts, controls and missingness details. Residual accompaniment reconstruction is an identity, not separation accuracy. No human listening or true isolated-stem validation was performed.

## Recommendation and completed action

Stop the current mechanism-selected Method B experiment at branch N. The proposed V and T studies require their respective positive localisation labels; neither was delivered. Trying either now, switching endpoints or mining groups would break the pre-verdict decision rule. Preserve the locked metadata, code and receipts, and use this negative result honestly in the project record.

This recommendation closes the present mechanism-selection route, not the broader claim that vocal restoration can ever improve. No fitted Method B exists, no confirm comparison was run and no empirical method-versus-baseline improvement can be reported. The ISMIR Method B paper objective is consequently unresolved as a positive-method paper; this document is a negative disposition, not a submission-ready paper claim.

A future direction would need a separately justified question, fresh prospective authority and a plan that treats these localisation results as already observed. Establishing checkpoint-bound training provenance or external true-stem validation could address current limitations, but this report authorizes neither data collection nor new experiments. C1/team decides that next scope; the N result itself is not authorization to try both branches.

## Preserved artifacts and resource boundary

Cohort commit29abee26123fb19bb0c621e3db27d7ba922b8639 fixes dev144 and confirm240 sources. Their exact hashes remain in COHORTS.md. Confirm waveform staging, scoring, method FREEZE and baseline confirm reads never occurred. The pending B4 binding plan is archival under N; absent waveform/harness/CUDA receipts are not mislabeled as completed validation.

C2's three admitted jobs are two CPU mount/hash bootstraps and one offline synthetic-power calculation, all COMPLETE with data_scope NONE. C2 scientific GPU use, method-fit runs and confirm runs are zero according to the retained job inventory. Synthetic power numbers are design sensitivity only. C4 owns its independent harness/baselines; C2 has sent the N disposition without modifying any C4 process or automation. F8 remains closed and no final positive configuration is proposed.

## Exact evidence

- C1 report: {REPORT}; SHA256 {PINS[REPORT]}.
- C1 aggregate: {RESULT}; SHA256 {PINS[RESULT]}.
- C1 verification: {PROOF}; SHA256 {PINS[PROOF]}; original submission commit {proof['submission_commit']}.
- C2 source/timing/job verification: outputs/lanes/c2/negative_report_receipt.json.

Read C1 artifacts at the stated commit, not an unpinned current worktree. The receipt preserves C1's raw/aligned primary summaries and gate decisions verbatim as JSON; no local scientific calculation was performed. C3 has been asked for independent verification of timing, the N mapping and this interpretation.
'''
    out = ROOT / 'docs/lanes/c2/NEGATIVE_REPORT.md'
    out.write_text(report)
    receipt = dict(status='VERIFIED_N_REPORT_METADATA', created_utc=datetime.now(timezone.utc).isoformat(),
        prereg_commit=PREREG_COMMIT, prereg_sha256=PREREG_SHA, c1_commit=C1_COMMIT,
        source_pins=PINS, c1_submission_commit=proof['submission_commit'],
        prereg_push_utc=push['observed_utc'], verdict_received_utc=received,
        verdict_first_opened_utc=delivery['first_opened_utc'],
        verdict='SEPARATOR_FLOOR_TOO_HIGH', subreason='NO_DOMINANT_STAGE', mapped_branch='N',
        primary_summaries_copied=result['primary'], gates_copied=result['gates'],
        job_inventory=jobs, scientific_gpu_hours=0, method_fits=0, confirm_runs=0,
        local_metric_calls=0, local_bootstrap_calls=0, c1_verdict_recomputed=False,
        report_path=str(out.relative_to(ROOT)), report_sha256=sha(out.read_bytes()),
        renderer_sha256=sha(Path(__file__).read_bytes()))
    target = ROOT / 'outputs/lanes/c2/negative_report_receipt.json'
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    disposition = dict(status='CLOSED_N_NO_DOMINANT_STAGE', prereg_commit=PREREG_COMMIT,
        prereg_sha256=PREREG_SHA, verdict='SEPARATOR_FLOOR_TOO_HIGH', subreason='NO_DOMINANT_STAGE',
        branch='N', method_science_admitted=False, confirm_admitted=False,
        further_v_or_t_requires_new_prospective_authority=True,
        source_receipt=str(target.relative_to(ROOT)), source_receipt_sha256=sha(target.read_bytes()),
        report_path=str(out.relative_to(ROOT)), report_sha256=sha(out.read_bytes()))
    (ROOT / 'outputs/lanes/c2/method_disposition.json').write_text(json.dumps(disposition, indent=2) + '\n')
    print(json.dumps({k: disposition[k] for k in ['status', 'branch', 'report_path', 'report_sha256']}))


if __name__ == '__main__':
    main()
