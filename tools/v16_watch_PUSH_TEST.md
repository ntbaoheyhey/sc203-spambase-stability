# v16b optional push-wake test

Official guidance: [Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode).
The installed CLI help exposes non-interactive `codex exec`. A real isolated,
read-only, ephemeral invocation was attempted, with no tools or repository work.

Result: `PASS_ISOLATED_PROBE`. Receipt: `outputs/v16_20261108T162135Z/watch-push-test/result.json`.
Raw CLI logs remain local-only and are not published. Push wake remains OFF;
repository resume and exclusive ownership transfer have not been verified.
The verified mechanism is durable WAKE_CODEX flags and `docs/v16/RESUME_v16b.txt`.
The current chat continues polling; no background Codex session is started.
