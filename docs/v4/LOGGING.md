# Runlog v4 — contract và cách recall

`src/msr_lab/runlog.py` dùng standard library, local files và POSIX file lock. Không tạo W&B project, không gửi network telemetry. Đã có fixture tests; **chưa nối một training/inference runner SonicMaster-refiner thật** vì hướng chưa được nhóm chọn. Các script v2/v3 không tự trở thành v4-compliant; không dùng output mới từ chúng trong report v4 nếu chưa instrument bằng API này.

## Run identity và preflight

ID: `YYYYMMDDTHHMMSSZ-short_git_sha8-config_hash8`. Path default `results/v4/<run_id>/`; purpose `smoke` dùng suffix thư mục `-smoke` đúng yêu cầu. Registry lưu base ID và path thực. Hai run cùng config/SHA/giây không ghi đè: mkdir exclusive, đợi UTC second tiếp theo. Config hash là SHA256 JSON canonical (sorted keys, UTF-8, finite numbers); thay insertion order không đổi hash. Numeric types 1 và 1.0 được giữ đúng JSON, không tự coi tương đương.

`resolve_config()` deep-resolve toàn bộ defaults, từ chối undeclared keys, NaN/Inf và overlap/chunk không hợp lệ. Fixed registry có cột `cfg.<dotted.path>` cho **mọi leaf**; list được JSON-encode trong một cột. Object keys mới phải được bổ sung schema có version và được review, không âm thầm thay header của registry có sẵn. `run.json` giữ mapping đầy đủ để recall cả keys container.

Pre-run record gồm git SHA/status porcelain, argv, cwd, config/hash, tất cả declared seeds và seeds thực sự applied, manifest copy/hash, checkpoint revision/SHA, package freeze với exit code, CPU/RAM/GPU/driver/CUDA probes, UTC start, PID/host, allow-dirty reason. GPU/nvcc không tồn tại được ghi unavailable kèm probe error, không bịa CUDA version. Không import torch trong fixture. Real runs yêu cầu checkpoint identity khác `main/latest` và SHA256; runner phải verify digest thực tế trước truyền vào logger, không chỉ điền một chuỗi.

Dirty tree mặc định bị từ chối và attempt vẫn có failed row sau khi đã tạo run record. `--allow-dirty` phải có nonempty reason. Manifest bắt buộc cả fixture. Config/schema/Git validation chưa tạo được run identity là launch failure, được session command ledger giữ; không giả tạo một git SHA. Các `runtime.external_configs` được copy content/hash vào pre-run metadata: phải đưa **resolved** vendor/Hydra configs, feature extractor, loss và sampling defaults vào đó. Logger không thể suy ra một hardcoded knob ẩn trong external third-party model.

## Trong run và terminal records

| File | Nội dung |
|---|---|
| `run.json` | Pre-run provenance, resolved config, seeds, environment |
| `data_manifest.json` | Byte copy manifest gốc (hash kiểm tra, không thay nội dung) |
| `metrics_step.csv` | step, epoch, loss, val metric, LR, grad norm, elapsed time, GPU memory; extra metrics JSON |
| `per_item.csv` | song/clip/stem/condition/method/seed, mọi metrics JSON, measured SNR/RT60/codec, duration/time/RTF, intermediates JSON |
| `intermediates.jsonl` | Event theo stage/item: parameters và values, guard/gate features/threshold/alpha... |
| `summary.json` | Primary/secondary metrics, explicit CI, aggregation, song count, status, traceback, wall/end time |
| `registry_receipt.json` | Terminal append receipt và SHA256 của các artifact đã seal |
| `results/v4/registry.csv` | Một dòng terminal mỗi run; fixed columns và đầy đủ config leaves |

CSV và JSONL flush+fsync sau mỗi row. Summary write qua temporary file rồi atomic replace; terminal summary được ghi trước registry, receipt sau registry. Append registry dùng `flock`, kiểm tra header và run ID, không rewrite các byte cũ. Summary phải được set explicit để một run thành `ok`; thiếu summary bị `failed`. Logger ghi CI được caller tính, **không tự tạo CI từ clip rows**. Runner tương lai phải dùng song-cluster analysis đã preregister.

`step()` dùng cho training, `item()` cho evaluation, `event()` cho tất cả numerical intermediates. Không có metric dùng trong report mà chỉ `print()` ra stdout. Các scalar bổ sung phải có tên/đơn vị trong metrics/intermediates JSON. Với RT60 chưa đo được, để null và ghi `rt60_seconds_design`; không chuyển design value sang actual. Codec bitrate thực tế và version lưu riêng với encode arguments trong event. RTF scope phải nêu có/không model loading, decoding và scoring.

`models.py` đã xuất chunk, overlap, numerical floors và guard threshold/epsilon vào audio config; guard có callback để ghi drop và decision. `study_audio.py` đã xuất WPE FFT/shift/window/taps/delay/iterations/PSD/statistics mode và Backend config; default v3 chunk=5 nằm trong named `STUDY_AUDIO_OVERRIDES`. RTF tính từ số samples/samplerate, không chia hardcode 10 s. Legacy behavior được regression fixture checks, không chạy weights.

## Failure, killed và recovery

Exception trong run context tạo `failed` + traceback rồi re-raise. SIGINT/SIGTERM trong main thread tạo `killed`; signal handlers được restore. Không hệ thống user-space nào có thể chạy callback sau SIGKILL/mất điện: record pre-run vẫn còn, gọi recovery khi process đã chết:

```bash
python tools/recall.py --recover-killed
```

Recovery chỉ xử lý same-host PID không còn sống, không giết process khác và không tự đoán process remote. Nếu PID được OS tái sử dụng thì skip bảo thủ để người vận hành kiểm tra. Run không có terminal summary được gắn `killed`, `ended_utc`/`wall_seconds` null vì không biết chính xác; không dùng thời điểm recovery làm thời điểm chết. Nếu summary đã ghi nhưng registry chưa append, recovery append đúng terminal status. Gọi lại không sinh duplicate row. Exact-once ở đây là local idempotent terminal registration; không phải distributed transactional database.

## Cách dùng và xuất report

```python
from msr_lab.runlog import RunLog, resolve_config

cfg = resolve_config({"audio": {"chunk_seconds": 8, "overlap": 0.5}})
with RunLog(repo, cfg, purpose="smoke", manifest=fixture_manifest) as log:
    # Chỉ fixture; real runner phải log mọi item/step/event và metadata thật.
    log.event("fixture", parameters={"alpha": 1.0}, values={"guard": False})
    log.set_summary(primary_metric="fixture_mse", primary_value=0.0,
                    ci95=[0.0, 0.0], aggregation="deterministic fixture", n_songs=1)
```

```bash
python tools/v4_smoke.py
python tools/recall.py --run-id <ID>
python tools/recall.py --query 'model==identity_fixture & seed==203'
python tools/recall.py --query 'purpose==smoke' --format markdown
python tools/recall.py --query 'purpose==smoke' --format csv
```

Full JSON recall chứa registry + run/config + summary + step/item/event records. Query chỉ cho equality literals nối bằng `&`; không dùng `eval`. Recall kiểm tra config hash, manifest hash, artifact receipt hashes và path containment trước xuất. Hashes phát hiện sửa nhầm sau run; không tuyên bố chống adversary có thể thay cả receipt và Git history. Registry/table rows phải cite `run_id` và item IDs. Tables về **local run numbers** trong report chỉ xuất từ recall; literature numbers có nguồn ở SOTA/catalog, planned thresholds/GPU-hour ở YAML luôn ASSUMED, không ngụy trang thành measured runs.

Fixture `v4_smoke.py` chỉ tạo sine list nhỏ và cộng constant offset bằng Python CPU, không NumPy/torch/model/data download. Step row là schema exercise có `fixture_only=true`, không phải train loss thật. CI degenerate của identical deterministic fixtures chỉ kiểm tra serialization, không là CI nghiên cứu. Intentional failure mode `--fail-fixture` phải trả exit 1 và có failed row; không che lỗi để biến command thành success.

## Verification scope

`tests/test_runlog.py` kiểm tra file set, byte append-only, failed/dirty/interrupt registration, every config leaf, stable hash, unknown config/NaN, summary requirement, concurrent writes, schema mismatch, query/integrity và SIGTERM/SIGKILL recovery. AST scan bao phủ local `models.py`/`study_audio.py`: named hyperparameter defaults/assignments/call keywords và numeric literals. Whitelist có lý do cho 0/1/2 (index/shape/math) và 20 (amplitude dB conversion); named knob check vẫn bắt `taps=2`, `delay=1` hoặc guard threshold literal. Không scan toàn bộ vendor libraries hay mở rộng rubric/orchestrator cũ.

Session commands/failures ở `docs/v4/session/commands.jsonl` và `command_errors.jsonl`; HTTP failures ở `sources/access.jsonl`, web-tool failures trong web receipts. Git fetch ref error, decoding error và inline Python syntax errors được giữ nguyên trong handoff. Bootstrap tests chạy trước khi logger tồn tại có command ledger; future experiment numbers phải có registry. Không instrument lại hay sửa byte results cũ.
