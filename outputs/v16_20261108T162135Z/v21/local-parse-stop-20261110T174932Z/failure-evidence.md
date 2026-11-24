# Repeated local preparation failure — stop evidence

Recorded after the clock observation 2026-11-10T17:49:32Z. This is a local executor error, not a Kaggle failure, asset-verification failure or scientific verdict.

The identical user prompt is already committed at `docs/v21/CODEX_PROMPT_v21c.md`, SHA256 `124ea3c6ac004e9c90c497bdf0209484c48e91411e3a417b54c34872d8881a02`. Its section 5c says: "If the same failure happens a second time, stop with evidence." AUTHORIZATION.md persistence item 4 records the same rule. No new permission or duplicate amendment is recorded.

## Tool diagnostic extracts

These are preserved diagnostic extracts from the two command results, not independently captured process log files. Both commands were Python heredocs for refreshing the reconciliation document. Python rejected the entire input during parsing, before any statement could execute.

| Attempt | Tool output chunk | Exit | Diagnostic |
|---|---|---:|---|
| Initial preparation | `9b2210` | 1 | `File "<stdin>", line 15`; `SyntaxError: unexpected character after line continuation character` |
| Sole correction attempt | `1d731e` | 1 | `File "<stdin>", line 20`; `SyntaxError: unexpected character after line continuation character` |

Both failing lines contained a literal backslash followed by `n` after the `with` statement instead of a physical newline:

```text
with Path('docs/v21/RECONCILE_v21c.md').open('a') as f:\n f.write(...)
```

The first failure was diagnosed as quoting/newline handling, but the correction repeated the same malformed line. No third execution of that refresh script is authorized here. Stop closeout uses file patches and existing helpers only. A later explicit continuation should use a saved script and compile it before execution, or use the existing checkpoint helper directly; it must first reconcile the still-running original collector.

## Verified operational facts

- Correct existing worktree: `<HOME>/Documents/ChatGPT/sc203/.worktrees/research-v5-panel`; `git pull --ff-only origin research-v5-panel` was already current at `363d3cb00b14e154ac5856101693b89a231e792a`.
- The initial path from prompt table B was obsolete. Its old home clone was inspected, a research remote ref was fetched and a temporary managed checkout was created before the correct path was read from ONBOARDING_CHECK. That clean temporary checkout has now been recoverably archived, as confirmed by list_artifacts. Inherited dirty files were not reset, deleted or staged. This was an avoidable executor detour.
- Existing watcher PID 10812 and collector PID 13589 were observed alive. The collector still owns original `ablation-score-2-2`; 7,241 local JSON files were observed at the subsequent inventory. It was not restarted or duplicated.
- No root STOP was present. No remote job was submitted, cancelled, resubmitted or scored in this continuation. No fresh-test scoring or new audio download occurred. New GPU usage is zero.
- At the initial inventory, dev-1 statuses were saved observations from 17:37–17:38Z. The existing watcher subsequently refreshed parts 1/3/4 to RUNNING at 17:48:10/11/13Z; part 2 retains ERROR observed at 17:38:01Z and awaits diagnosis. State-checkpoint evidence copies these timestamped receipts. No continuous <=9-minute manual monitoring claim is made for this continuation.
- GPU ledger has 22 rows and run ledger 45 rows. Historical logged T4-hour estimates are aajayagh 4.537314860762779 and lquangnhtt 4.177372491846667, from the eleven accounting receipts named in `v21/stop-closeout/receipt.json`; the other four authorized accounts have zero logged GPU hours. These are runtime estimates, not current quota or exact billing.

Phase R H1–H4/decision branch, full-support R0-versus-R2 ViSQOL and complete codec ceilings remain unresolved. F0 and G-F1 have not run. The historical expected-audio-hash stop remains superseded by amendment-2; it is not the reason for this stop.

## Cooperative closeout observed

`docs/v16/WATCH_STATUS.md` reports watcher 10812 `STOPPED_CLEANLY` at 2026-11-10T17:51:26.123913+00:00. Subsequent `ps` no longer lists that PID and still lists collector 13589. No process was signalled. The original parent/collector may finish its already-authorized metadata collection and checkpoint; later continuation must reconcile any resulting receipt or HEAD advance. All eleven historical GPU-accounting hashes passed `shasum -a 256 -c`; no GPU ledger row was added.
