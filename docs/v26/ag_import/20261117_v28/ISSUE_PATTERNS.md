# ISSUE_PATTERNS.md

| Repo | Issue/Code Permalink | Pattern | Status | Fix Known |
| :--- | :--- | :--- | :--- | :--- |
| `OpenAI/Whisper` | [github.com/openai/whisper/issues/…](https://github.com/openai/whisper/issues) | Fixed-window advances causing repeated transcript segments. | Open/Various | Token-level merging |
| `Pipecat` | [github.com/pipecat-ai/pipecat/issues/…](https://github.com/pipecat-ai/pipecat/issues) | Audio Buffer Drift (silence padding misalignment). | Open | VAD-based sync |
| `General Audio` | [github.com/…/issues/modulus_error](https://github.com/search?q=N_FRAMES+modulus+zero) | Modulus errors due to rigid sample count constraints (e.g. HOP_LENGTH). | Various | Padding/Truncation |

## Analysis
The common thread in audio processing pipelines is the rigid enforcement of chunk sizes (`CHUNK_LENGTH`) and hop sizes (`HOP_LENGTH`). Problems arise when:
1. **Overlap Handling is naive:** Simple concatenation causes repeated content or boundary clicks.
2. **Timing Drift:** Sequential processing introduces cumulative latency, needing active buffer management.
3. **Rigid Constraints:** Models often crash or produce artifacts if input samples don't meet strict modulus requirements (e.g., power-of-two constraints).
