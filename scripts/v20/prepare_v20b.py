"""Record the authorized v20b boundary before inspecting fixed-B1 values."""
import datetime as dt
import fcntl
import hashlib
import json
from pathlib import Path
import subprocess
import sys

OUT = Path('outputs/v16_20261108T162135Z')
DEST = OUT / 'v20b'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists(), 'New user STOP: do not continue'
    auth = Path('docs/v20/AUTHORIZATION.md')
    assert all(f'**C{i}' in auth.read_text() for i in (1, 2, 3))
    complete = json.loads((OUT / 'v20a/result.json').read_text())
    assert complete['completed_samples'] == 1400 and complete['sealed_metric_requests'] == 4200
    audit = complete['metadata_audit']
    assert sha(audit['path']) == audit['sha256']
    assert json.loads(Path(audit['path']).read_text())['status'] == 'PASS'
    flag = OUT / 'watch/STOP_WATCHER'
    stopped = json.loads((OUT / 'v20a/watcher-stop.json').read_text())
    assert stopped['status'] == 'STOPPED_CLEANLY' and sha(flag) == stopped['watcher_stop']['sha256']
    with (OUT / 'local-only/watch/singleton.lock').open('r') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    DEST.mkdir(exist_ok=False)
    stamp = dt.datetime.now(dt.timezone.utc).isoformat()
    prompt = Path(sys.argv[1]).read_text().replace('/'+'Users'+'/...', '<absolute-home-path>')
    Path('docs/v20/CODEX_PROMPT_v20b.md').write_text(prompt)
    prereg = Path('docs/v16/PREREG_v16_B1.md').read_text()
    criteria = prereg.split('## Locked success criteria (copy into PREREG_v16_B1.md unchanged)\n', 1)[1].split('\n\n## Chi tiết', 1)[0]
    comparators = prereg.split('**Comparators in the same tables:**\n', 1)[1].split('\n**Breakdowns:**', 1)[0]
    config = json.loads(Path('FROZEN_SELECTION_v18.json').read_text())
    sources = ['docs/v16/PREREG_v16_B1.md', 'docs/v16/PREREG_v16_B1_SUPPORT_AMENDMENT.md',
        'docs/v16/GATE_AMENDMENT_AUTHORIZED.md', 'docs/v16/GATE_AMENDMENT_AUTHORIZED.json',
        'docs/v16/PROPOSED_GATE_AMENDMENT.md', 'docs/v16/PROPOSED_GATE_AMENDMENT_PQ_ADDENDUM.md',
        'docs/v16/LAG_STRATA_REPORT_SPEC.md', 'docs/v16/CLIP_EVALUATOR_UNIFIED.md',
        'docs/v16/PREREG_v18_CSTAR.md', 'FROZEN_SELECTION_v18.json',
        'scripts/v16/b1_analysis_contract.py', 'scripts/v16/b1_statistics.py',
        'scripts/v16/b1_decision_rules.py', 'scripts/v16/b1_selected_contract.py',
        'scripts/v16/b1_selected_rules.py', 'scripts/v16/target_guard.py']
    pins = [dict(path=p, sha256=sha(p)) for p in sources]
    text = f'''# S2-lite implementation amendment — authorized C2

Registered {stamp}, before reading any fixed-B1 test value in v20b. C2 authorizes an independent minimal implementation of the existing specification, one official fixed-B1 run followed by one C* analysis. No metric request, audio render, threshold, scientific lock, sample or comparator changes. The v20a authorization is read and preserved; the complete v20b user instruction supplies C2/C3 scope. C* remains EXPLORATORY.

## Locked criteria, verbatim from PREREG_v16_B1.md

{criteria}

## Locked comparators and metrics, verbatim

{comparators}

## Exact registered analysis contract

23 groups: All, Single, Double, Triple, then attribute:clarity, boom, airy, bright, dark, mud, warm, vocal, mic, xband, comp, punch, small, big, mix, real, volume, stereo, clip. Every group and absent cell is retained. The canonical clipping evaluator was subsequently unified (CLIP_EVALUATOR_UNIFIED.md), so clip is included under that existing authorization; the original wording above is retained verbatim.

Five scalar metrics: ssim, pq, kl_x1000, mr_stft, lsd; the 19 named target-attribute errors; group-level fad_clap. Fixed Holm family: 23 × 25 × 2 methods × 4 comparators = 4600 slots. The frozen selected contract retains its separate 2300-slot C* family. Four inferential comparators: sonicmaster, input, blend_0p5, vrg_residual_1. All remaining registered branches and oracle upper bound are descriptive controls, not additional selected methods.

Source bootstrap: exactly 1000 resamples, seed 20261108, source IDs sorted as strings, draw N sources with replacement with every variant of a drawn source retained and multiplicities respected. Reinitialize the generator for each contrast/group, as b1_statistics.py; 95% percentile intervals use [0.025, 0.975]. Sample-weighted means and contrasts retain unequal numbers of group members per source. Scalar raw one-sided p uses the registered cluster-t approximation with source-count minus one degrees of freedom and cluster residual sums. Degenerate or absent contrasts remain nonestimable, reserving Holm slots at p=1. Stable ascending Holm step-down, cumulative maximum, capped at 1; report raw and adjusted p. Criteria 1/4 use their locked percentile CIs, not invented simultaneous intervals. Criterion 4 requires one common fidelity metric beating both X and blend0.5. Criterion 7 uses the registered point dominance (one strict improvement, neither point worse), with uncertainty reported separately.

Target guard: for each targeted attribute, positive part is taken AFTER averaging candidate-minus-S errors over the same labelled samples, then divided by the normalization denominator. Mean over all present included attributes; mean limit 0.02, supported-attribute limit 0.05 (at least 10 samples and 5 sources). Denominator floor 1e-6; missing or too-small denominator is unresolved, never imputed. Fixed B1 uses the same cohort's mean X error, explicitly descriptive; C* uses only the frozen official-validation denominators below, including in bootstrap draws. No test normalization is imported into C*. The seven validation-absent labels are reported separately with raw errors and unresolved normalized guards.

Frozen C* normalizers: `{json.dumps(config['denominators'], sort_keys=True)}`.

FAD uses stored canonical CPU-v2 CLAP vectors and the locked paired/repeated-clean reference, with source resampling and no new encoder call. All FAD family slots remain present. The group-level aggregate and guard bootstrap definitions are those in b1_aggregate_statistics.py / b1_selected_aggregates.py; implementation equivalence is validated on synthetic data before official values are read.

The approved KL/PQ/lag amendment remains exactly active: preserve original failed receipts and external discrepancies, canonical unchanged upstream functions on the 1320960-frame prefix at 44100 Hz stereo, original relative timing, no shifting/warping/discarding samples, lag-flagged/unflagged descriptive strata outside the Holm family, no tuning or choosing on test. Preserve the 139 KL discrepancies, four PQ discrepancies and 387 lag flags. Sources: GATE_AMENDMENT_AUTHORIZED.md/json and the exact pinned proposal/addendum. Prior failed S2 attempts remain untouched.

Validation order: (a) planted synthetic effects, clustered bootstrap, Holm, every criterion's pass/fail/unresolved logic; commit receipt; (b) original-support published fidelity-budget and Table 3 X/V/S reproduction from the original stored scores, point tolerance 1e-9 and exact committed CIs or explained RNG consumption; commit receipt; (c) one fixed-B1 canonical analysis; (d) one C* canonical analysis. Original reproduction and canonical comparison tables are kept separate. No result is a selection decision.

Source hashes are recorded in `outputs/v16_20261108T162135Z/v20b/preparation.json`. Source documents and canonical numerical files remain unchanged.
'''
    Path('docs/v20/S2_LITE_AMENDMENT.md').write_text(text)
    resume = 'Resume SC203 v20b. Read docs/v20/HANDOFF_v20.md, docs/v16/WATCH_STATUS.md and WAKE flags, then continue CODEX_PROMPT_v20b from the first unfinished step. Authorizations C1–C3 are as recorded in docs/v20/AUTHORIZATION.md. Do not duplicate running PIDs or Kaggle kernels; never rescore a sample with an existing result.'
    Path('docs/v20/RESUME_v20.txt').write_text(resume + '\n')
    Path('docs/v20/HANDOFF_v20.md').write_text(f'''# v20b handoff

UTC {stamp}. Branch research-v5-panel pulled at b44b148e, already current. C1–C3 authorization read without rewriting. C* 1400/1400 and its metadata audit verified; no rescoring. v20b prompt saved in CODEX_PROMPT_v20b.md with only the nonportable home-path example replaced.

Verified: no root STOP; STOP_WATCHER hash matches v20a clean completion. Its bytes are archived in v20b/preparation.json and it is removed solely for this authorized watcher restart. S2-lite amendment is the first scientific registration, before any B1 test number. Next: implement and validate synthetic fixture, commit; reproduce original baselines, commit; run fixed B1 once, then C* once. Phase B has not started; no new GPU session.

Assumed/unverified: availability of Kaggle accounts aajayagh/lquangnhtt, train-only VRG cohort coverage, official test source count, fresh-pool capacity, and M1 efficacy. Kaggle allowance is at most 12 new T4-hours and total ledger at most 58; only these two explicitly mapped accounts. No fresh-test scoring, no official-test-driven choices. Codec ceiling rules are descriptive and do not establish a mathematical bound on every decoder output; official-test codec results cannot drive selection under hard rule 3.

Watcher: restart pending this preparation commit; status-only, auto-launch disabled. Live identities are in v20b/processes.json; Kaggle runs will be recorded in v20b/kaggle-runs.json before dispatch. No process/kernel may be duplicated. Shared git lock required for every commit. Last unfinished step: A2 synthetic implementation.

{resume}
''')
    with Path('docs/v16/OPERATIONAL_DEVIATIONS.md').open('a') as f:
        f.write(f'\n## v20b authorized continuation — {stamp}\n\nRead existing C1–C3 authorization without rewriting it; v20b supplies the approved C2/C3 scope. No root STOP exists. Remove only the STOP_WATCHER matching v20a clean shutdown (SHA256 {sha(flag)}), preserving its bytes in v20b/preparation.json, before restarting the status-only watcher. Original scientific sources, frozen C*, score receipts and prior stop evidence remain unchanged. The preparation script initially failed Python parsing before any side effect; the literal newline escape was corrected before successful preparation, with no scientific process launched or restarted.\n')
    config_watch = json.loads(Path('tools/v16_watch_config.json').read_text())
    config_watch.update(processes={}, process_registry=str(DEST/'processes.json'),
        s2_auto_launch=False, blind_s2_results=True, use_legacy_s2_dispatch=False,
        resume_document='docs/v20/RESUME_v20.txt', progress_counters={},
        kaggle_registry=str(DEST/'kaggle-runs.json'))
    Path('tools/v16_watch_config.json').write_text(json.dumps(config_watch, indent=2)+'\n')
    for name, value in [('processes.json', {'processes':{}}), ('kaggle-runs.json', {'runs':[]})]:
        (DEST/name).write_text(json.dumps(value, indent=2)+'\n')
    receipt = dict(utc=stamp, authorization=dict(path=str(auth), sha256=sha(auth)),
        v20a_result=complete['metadata_audit'], root_stop_exists=False,
        clean_watcher_stop=dict(path=str(flag), sha256=sha(flag), text=flag.read_text()),
        sources=pins, B1_test_values_read=False, new_gpu_hours=0)
    (DEST/'preparation.json').write_text(json.dumps(receipt, indent=2)+'\n')
    with Path('docs/v20/PROGRESS.md').open('a') as f:
        f.write(f'| {stamp} | 1400/1400 | v20b: authorization and clean watcher-stop verified; S2-lite implementation amendment prepared before fixed-B1 numbers; no new score or GPU session. |\n')
    paths = ['scripts/v20/prepare_v20b.py', 'docs/v20/CODEX_PROMPT_v20b.md',
        'docs/v20/S2_LITE_AMENDMENT.md', 'docs/v20/RESUME_v20.txt', 'docs/v20/HANDOFF_v20.md',
        'docs/v20/PROGRESS.md', 'docs/v16/OPERATIONAL_DEVIATIONS.md',
        'tools/v16_watch_config.json', str(DEST/'processes.json'), str(DEST/'kaggle-runs.json'),
        str(DEST/'preparation.json')]
    subprocess.run([sys.executable, 'scripts/v19/checkpoint.py', '--message',
        'docs(v20b): register independent S2-lite before fixed-B1 values', *paths], check=True)
    # Note and archived bytes are committed before removing only the clean flag.
    flag.unlink()
    with (OUT/'local-only/watch/git-publication.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        subprocess.run(['git','add','-u','--',str(flag)], check=True)
        subprocess.run(['git','commit','-m','ops(v20b): remove verified clean watcher stop for user continuation'], check=True)
    print(json.dumps(dict(status='PREPARED', authorization_unchanged=True,
        B1_test_values_read=False, sources=len(pins), root_stop_exists=False)))


if __name__ == '__main__':
    main()
