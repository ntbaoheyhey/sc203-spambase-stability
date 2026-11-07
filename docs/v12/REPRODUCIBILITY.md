# Reproduce v12 — local CPU fallback

PREREG addendum commit `d81e0a065e8738fbe034620393ed03a8ed1811f9`, SHA256 `fc2502d78cfba18952fc8c4a9fee93f12da9a2d5d57e93d3ed30973d9f680359`. V11/split unchanged. Each launch receipt records PID, actual script SHA and parent commit; code hashes, not a claim that every script was committed before execution, attest the executable bytes. Registry append-only; selection is pilot OOF only. No held-out83 or test128 scoring.

Environment: existing project interpreter `../../.venv/bin/python` from worktree, package versions in `pilot-inputs.json`; Kaggle read used existing `../sonicmaster-kaggle/.qa/kaggle-control/bin/python`. No install. Commands actually used (paths relative):

```bash
export PYTHONPATH=src:outputs/v5_panel_20261106T025157Z/verify-deps:outputs/v5_panel_20261106T025157Z/b2/analysis-deps
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
../../.venv/bin/python -m pytest tests/v12/test_pareto.py -q --tb=short -p no:cacheprovider
../../.venv/bin/python scripts/v12/pilot.py
../../.venv/bin/python scripts/v12/ablation.py
../../.venv/bin/python scripts/v12/importance.py
```

Do not rerun those commands into the existing output: exclusive-create receipts refuse overwrite; existing intents are never replayed. Reproduction needs a newly preregistered output/branch arrangement. `remote-H9.json` permanently closes this session's Kaggle branch. Remote log contains two successful token introspections performed by SDK import/reauthentication, one quota read, one metadata read returning403. All were read RPCs; no token or response body saved. There were zero upload/submission calls and no calls after403.

Scientific algorithm: train-fold mean reference rank selects scalar ARM-G; prediction is projected to the nearest candidate with cached PQ≥modelPQ−.10. Ties select the smaller alpha. Every GBM/MLP trial has defaults, fold IDs, training loss, versions and prediction hash in registry. Inactive family/features of G are retained in trial records but must not be interpreted as used features. The selected G model has no train loss trajectory; 10 seeds of a deterministic model do not add independent sources. Compute cost of evaluating PQ on candidates is excluded by reuse of old cache and is required in deployment.

Implementation errors caught before experiment launch: literal newline syntax in remote draft, pilot and schema-correction helper were repaired once each; no trials replayed. First schema audit exposed three v12 rows without `kind`: explicit append-only kind=stat corrections refer to original row SHA; scientific fields are never corrected by that mechanism. The old v11 compile executor hash remains unknown; the new attested compile does not recreate history.


## Continuation P13

Các lệnh đã chạy tuần tự dưới cùng biến PYTHONPATH/thread như phần đầu:

 - `../../.venv/bin/python scripts/v12/independent_predictor.py`
 - `python3 scripts/v12/fetch_audit_models.py` (public checkpoint GET duy nhất; không Kaggle; file partial giữ nguyên tên sau verify)
 - `../../.venv/bin/python scripts/v12/independent_waveform.py`
 - `../../.venv/bin/python scripts/v12/independent_learned.py pq` (lỗiCPU namespace trước metric)
 - `../../.venv/bin/python scripts/v12/independent_learned.py pq --attempt 2` (sửaCPU1lần,28mẫuPASS)
 - `../../.venv/bin/python scripts/v12/independent_learned.py clap` (FAIL mẫu2,dừng khôngretry)
 - `../../.venv/bin/python scripts/v12/audit_audio_identity.py` (schema cũ thiếuformats; sửaCPU1lần vào output mới,948hashPASS)
 - `python scripts/v12/paper_audit_addendum.py` dùng Pythonbundled Codex,reportlab4.4.9,pypdf6.21.4; ghépPDF gốc với phụlục,không compile lạiLaTeX/sửa số cũ.

Các launch receipt ghi PID/SHA; phiên bản script lỗi và sau sửa được giữ trong source-snapshots, hash khớplaunch; snapshot tạo sau, không giảvờ ghi trước. Failedrun đều appendregistry,CPUunknown=null. Không replay các lệnh trên vàooutput cũ: exclusive-create bảo vệreceipt. Learned audit bật HF_HUB_OFFLINE=1,TRANSFORMERS_OFFLINE=1; không tokenizer/network. Kế thừa tolerance1e-7/1e-4 từ CPU replay v8 và ghi plan trước scoring. Không sửa tolerance theo sai lệch.
