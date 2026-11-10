# v19 active handoff

## User-requested pause — 2026-11-10T02:35:56Z

The user requested: save the handoff and stop, waiting for an explicit continue. Agent work is paused after this checkpoint. No new scoring, analysis or RMS process was launched during this resume. Preserve the existing C* scorer PID 96105 and watcher PID 89287; both were verified alive. Do not create a root STOP or stop the scorer mid-request: existing intents cannot be repeated. At pause, 829/1400 completion seals exist, no terminal scoring receipt exists, and free disk is 172.36 GiB. Scoring ETA about 41 minutes is an estimate, not a completion claim. The watcher cannot launch analysis or scoring; analysis and selected RMS await the user's next continue. Any handoff cadence gap caused by this explicit pause must be disclosed, not reported as continuous agent coverage.

On an explicit continue, first inspect selected-run-result.json, process identities, WATCH_STATUS and current WAKE flags. A completed scorer needs no restart. An error after metric output ends Part B with a diagnosis. If scoring succeeded, proceed only with the first unfinished analysis/RMS step below. Keep the no-fourth-S2 and no-second-C*-pass rules.

The untracked local CODEX_PROMPT_v19_ALL_IN_ONE.md preserves the supplied request. It was omitted from this checkpoint because its literal example of a forbidden absolute home path triggered the publication guard. The guard refused before staging; no prompt bytes or scientific evidence were modified. The portable resume prompt is committed in RESUME_v19.txt.

Continue the saved CODEX_PROMPT_v19_ALL_IN_ONE.md. U1/U2 are already approved. No GPU, Kaggle, training, extra test pass, fourth S2 attempt, merge or outside message is authorized.

Part A STOPPED: sole v19 attempt 0002 failed at missing Step 0 ready_for_B1 after verification and imports, before any groups. See V19_S2_STOP_DIAGNOSIS.md and v19/part-a-result.json, committed/pushed in 990464e8. Never run a fourth S2 or edit the summary to rerun. Fixed descriptive RMS completed: 1400/1400 and all 23 groups, in v19/rms-fixed/result.json and RMS_LEVEL_NOTE_v19.md; seven criteria remain NA. Watcher PID 89287 remains alive. Dynamic registry includes s2 and s2_v19 aliases (same exited PID 92350), plus RMS/preflight PIDs. Read current receipts/PIDs before doing anything.

Part B: synthetic selected fixture 0000 PASS (real transform/cache/evidence with invented audio and fixture learned models). Read-only v18-freeze compatibility adapter committed; frozen files remain unchanged. Official freeze/model/runtime/storage preflight 0000 PASS. Selected synthetic analysis PASS with 23 groups, 2300 slots, 161 criterion cells. Official C* pass was launched ONCE at 01:35:59Z, PID 96105, through scripts/v19/run_selected.py, after PASS receipts were committed. v19/selected-official-intent.json exists. Never launch a second pass or duplicate this PID. Watch v19/selected-dispatch.log, v19/selected-run-result.json and selected sample completion seals. No metric request with an existing intent may be repeated. If any frozen implementation/environment pin differs, stop Part B.

After scoring success (SELECTED_SCORES_COMPLETE_ANALYSIS_PENDING), verify no existing analysis/RMS intent and run scripts/v19/run_selected_analysis.py once (committed; 2300 slots) through the v18 compatibility adapter, and scripts/v19/rms_note.py selected once. Use PYTHONPATH=scripts/v16:scripts/v19:src and .qa/v14-device/bin/python. Record their PIDs in watch/v19-processes.json; never duplicate a live or already-intended run. Then run report_parts.py selected and visually inspect both delivery figures plus the unchanged original exporter figure; review all 23 groups and 161 criterion cells. The report generator also updates RMS_LEVEL_NOTE_v19.md. Save a truthful v19/selected-review.json for finalize.py (status PASS, groups_reviewed 23, figure_reviews list, evidence pins). No post-metric retry is allowed.

Prepared delivery scripts figures.py and finalize.py are committed in 1c742aa2. This checkpoint includes reporting-only improvements: verify prerequisite commit timestamps, place all seven RMS branches in the level note, and report the unique validation-absent union separately. Syntax and whitespace checks passed; official outputs remain pending. The fixture figures were reviewed with explicit SYNTHETIC labels; that is not official visual QA. The optional C* versus fixed-B1 table is omitted because Part A had no result. Run finalize.py only after both Parts are terminal and review is complete. Commit/push REPORT_v19.md and ACCEPTANCE_v19.json, write watch/STOP_WATCHER, observe watcher exit, then run finalize.py --closed and commit/push its final status. Keep handoffs at most 60 minutes apart. This checkpoint: 02:36Z; next checkpoint due before 03:36Z (target 03:20Z). Remote was read and pulled at resume; it matched local HEAD 9689221e, with no new remote commits.

## Latest metadata snapshot

{
  "utc": "2026-11-10T02:35:56.013378+00:00",
  "part_a": "STOPPED_NO_FOURTH_ATTEMPT",
  "cstar_samples": 829,
  "expected": 1400,
  "cstar_pid": 96105,
  "cstar_alive": true,
  "rate_samples_per_hour": 829.83,
  "eta_scoring_hours": 0.688,
  "rate_is_estimate": true,
  "results": {},
  "free_gib": 172.36,
  "watcher_pid": 89287,
  "watcher_alive": true,
  "wake_flags": [
    "WAKE_CODEX_STALL_s2_20261110T012924872181Z",
    "WAKE_CODEX_EXIT_selected_preflight_20261110T013926588144Z",
    "WAKE_CODEX_EXIT_s2_v19_20261110T013926587538Z",
    "WAKE_CODEX_EXIT_fixed_rms_20261110T013926587926Z"
  ],
  "root_stop": false
}
