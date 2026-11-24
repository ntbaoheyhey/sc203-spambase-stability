# Tái lập Paper A: bắt đầu bằng bảng H5 đã khóa

Hướng dẫn hiện hành cho audit SonicMaster K/H, cập nhật20/11/2026 theo C3-016. Điểm vào nhỏ nhất là **bảng H5 sáu target-superiority claims từ scalar TRAIN đã lưu**. Nó không chạy model, đo metric từ waveform hoặc official test. Các lệnh tính số chỉ chạy trên Kaggle CPU; Mac chỉ đọc metadata/hash và điều phối.

C3 đã hoàn tất replay H5 nguyên mã trong clean clone của một source snapshot được chuyển từ package. Đây không là phép tính thống kê độc lập mới, không phải clone private GitHub và chưa chứng nhận đường đi README này. [Receipt intake](C3_REPRODUCTION_INTAKE.md). Hướng dẫn này không tạo yêu cầu submit lại job COMPLETE. C1 không chạy lại K/H; C3 giữ quyền thực hiện các kiểm chứng độc lập còn được giao.

## Các pin bắt buộc

| Thành phần | Pin và bằng chứng |
|---|---|
| Source H5 đã submit | `0312f24e0a1d0192b0995553d70daed64072c0e3`; `outputs/v25/jobs/v30-h5-holm-r1/run.py` |
| SHA256 run.py | `0db5c07e58d67a7b88bf546a7b3d16a9abb2fabf6f764485df38c515a62647bc` |
| Commit chứa reference outputs | `66fc8fcf0feb4bcc47838d92ba783983f3346785` |
| Exact kernel gốc | `hoangan269/sc203-v30-h5-holm-r1`, private version1, COMPLETE |
| Private mount duy nhất | `lquangnhtt/sc203-v21-pinned-metric-wheels-20261110`, version1 |
| Archive | `offline-wheels.bin`,25876480bytes, SHA256 `9d2fd976c0eb7c40f5117d591c295579a80a03c248237f1f917d6afd137ce352` |
| Manifest12wheel | SHA256 `cf519eca1e371554912899b05159d628033f716e73dfdcbf5c3f54c67f4d1441` |
| Payload scalar | SHA256 `a6b0232ae43a82777f92d073fc7f82feebb494c971e540b0ff8a334865becc88` |
| Prereg H5 | SHA256 `d053de1a06eeae1a505ab88d49abfdf8f0ee65a6db465ddd224082c4d6189eea` |

[Contract máy đọc được](../../outputs/v32/reproduction/h5_contract.json) liệt kê toàn bộ source hashes, wheel filenames/hashes, runtime và reference output hashes. [H5 prereg](../v30/prereg/H5.md), [report](../v30/H5_REPORT.md), [source package](../../outputs/v25/jobs/v30-h5-holm-r1/run.py) và [manifest kết thúc](../../outputs/v25/jobs/v30-h5-holm-r1/manifest.json) là nguồn gốc, không cần tạo lại package bằng prepare_h5.py.

## Quyền đọc và môi trường

Repository và mount đều private. Reader phải đã được owner cấp quyền đọc GitHub và Kaggle input; không dùng URL công khai thay dữ liệu, không đưa credential vào notebook/source/log. C1 không cấp quyền mới bằng tài liệu này. Trên account SC203, mọi admission vẫn phải theo lease, exact-ref/full live capacity kể cả QUEUED và sole dispatcher của lane. Route này không có bước kernel push; kernel/version gốc bất biến.

Runtime gốc quan sát được là **CPython3.13.16 Linux x86_64**, NumPy2.1.3, SciPy1.16.3, Torch2.11.0+cu130, hai CPU threads. Toàn bộ package versions trong [runtime-lock](../../outputs/v25/jobs/v30-h5-holm-r1/collected/runtime-lock.json). H5 thực sự assert Python3.13.16 và từng package version. Không suy ABI từ tên image hoặc từ Python3.11 của Mac. Archive bổ sung12wheel đãpin; nó không chứa toàn bộ base image. Nếu môi trường hiện tại thiếu package hoặc khác ABI, giữ lỗi setup, không tự nới pin hoặc thay dependency để tạo PASS.

GPU và Internet tắt trong lúc chạy frozen H5; cần mount đúng một offline-wheels.bin. Source/payload nằm sẵn trong run.py, được giải nén và kiểm hash; không tải model, waveform hoặc embedding. Bước đọc private GitHub dưới đây cần mạng và credential helper đã cấu hình; đó là transport trước execution, chưa được chứng nhận end-to-end. Nếu không có quyền đọc thì giữ gap về access, không gọi source snapshot là full repository clone.

## Checkout tham chiếu trên Kaggle

Đây là lệnh cho một reader đã được phép, trên Kaggle; không chạy trên Mac và không thay checkout đang làm việc. Chỉ checkout các path H5 để hạn chế dung lượng. Commit nguồn và commit reference tách riêng. Mọi block dưới đây bắt đầu từ thư mục working mặc định của Kaggle; thư mục input nằm cạnh nó. Các đường dẫn đều tương đối, và bước chạy dùng subshell để giữ nguyên thư mục gọi.

```sh
set -eu
test -d ../input
git clone --filter=blob:none --no-checkout --single-branch --branch research-v5-panel https://github.com/ntbaoheyhey/sc203-spambase-stability.git sc203-h5-reader
git -C sc203-h5-reader sparse-checkout set --no-cone /outputs/v25/jobs/v30-h5-holm-r1/ /docs/v30/prereg/H5.md /docs/v30/H5_REPORT.md
git -C sc203-h5-reader checkout --detach 66fc8fcf0feb4bcc47838d92ba783983f3346785
mkdir h5-reader-run
git -C sc203-h5-reader show 0312f24e0a1d0192b0995553d70daed64072c0e3:outputs/v25/jobs/v30-h5-holm-r1/run.py > h5-reader-run/run.py
```

`mkdir` phải thất bại nếu folder đã có; không xóa output hoặc chạy đè. Sau transport, dùng session CPU với mount đãpin và Internet OFF. Kiểm hash trước execution:

```python
from pathlib import Path
import hashlib
source = Path('h5-reader-run/run.py')
assert hashlib.sha256(source.read_bytes()).hexdigest() == '0db5c07e58d67a7b88bf546a7b3d16a9abb2fabf6f764485df38c515a62647bc'
archives = list(Path('../input').rglob('offline-wheels.bin'))
assert len(archives) == 1
assert archives[0].stat().st_size == 25876480
assert hashlib.sha256(archives[0].read_bytes()).hexdigest() == '9d2fd976c0eb7c40f5117d591c295579a80a03c248237f1f917d6afd137ce352'
```

Lệnh theo receipt, chỉ dùng khi execution đó đã được giao và chưa COMPLETE:

```sh
(
    set -eu
    cd h5-reader-run
    python -B run.py
)
```

`h5_holm_worker.main` tự chặn ngoài Kaggle; package giữ10000source draws/seed20261117, đúng family6, hai endpoints/claim, raw và source order gốc. S_on−S_off dùng64nguồn; năm contrast còn lại56. Không đổi số draw, seed, arm, support hoặc gate do kết quả replay.

## Kiểm artifact và trường khoa học

| Artifact | SHA256 mong đợi |
|---|---|
| `h5-holm/table.json` | `844711fc2d85b2170d397dc1dab3f3b4949e3ca17b0327f7bad6e706075f0c55` |
| `h5-holm/source-deltas.json` | `64bf3e02fe680a0836c0df94d9c9d48cf29d854da9fa762e87d4af157bbf033a` |
| `runtime-lock.json` gốc | `2830c4b6032def7fcb7c9efb4711d5162998db92512934a6ece27c6d2b1f34f8` |
| `h5-holm/result.json` gốc | `e1b54821b76b9a179136130f86aa000c3bb2867655e9cd48de32ab28c11bcf27` |

Hai artifact khoa học đầu phải khớp bytes. Toàn bộ result.json mới không bắt buộc hash giống vì có wall_s. So20trường khoa học dưới đây với reference; runtime/transport ghi riêng, không dùng elapsed time, quota delta hoặc Git snapshot commit làm kết quả thống kê:

```python
from pathlib import Path
import hashlib, json
reference = Path('sc203-h5-reader/outputs/v25/jobs/v30-h5-holm-r1/collected')
replay = Path('h5-reader-run')
expected = json.loads((reference/'h5-holm/result.json').read_text())
actual = json.loads((replay/'h5-holm/result.json').read_text())
fields = ['status', 'study', 'family_size', 'endpoints_per_claim', 'alpha', 'bootstrap_draws', 'seed', 'all_endpoints_complete', 'rows', 'prereg_sha256', 'payload_sha256', 'source_hashes', 'numpy_version', 'retrospective', 'original_verdicts_changed', 'composite_win_fwer', 'official_split', 'test_accessed', 'model_calls', 'metric_calls']
assert all(actual[key] == expected[key] for key in fields)
for artifact in expected['files']:
    raw = (replay/'h5-holm'/artifact['path']).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == artifact['sha256']
assert json.loads((replay/'runtime-lock.json').read_text()) == json.loads((reference/'runtime-lock.json').read_text())
print('H5 saved-table scientific fields and artifact hashes match; full-paper reproduction is not certified')
```

H5 giữ bốn target claims qua Holm6 và hai NOT_REJECTED, nhưng `COMPOSITE_WIN_FWER_NOT_ESTABLISHED`. Đây là bootstrap xấp xỉ hồi cứu, không kiểm soát toàn bộ lịch sử selection hay mọi NI gate. Không đổi verdict K gốc hoặc nhận NULL là equivalence.

## Thu evidence đã COMPLETE, không submit lại

C3 replay hiện hữu là `vanthinhh/sc203-c3-reproduce-h5-r1`, version1; receipt tại commit `bb7cd2b05afcd0cec66efd87995ebdc68a5c957c`. Trước tải, reader xác nhận exact-ref COMPLETE và source/version khớp [C1 intake](C3_REPRODUCTION_INTAKE.md). Với credential đọc đã có, CLI đã kiểm schema cung cấp lệnh sau; thực hiện trong thư mục output mới của Kaggle để không chạm evidence cũ:

```sh
kaggle kernels status vanthinhh/sc203-c3-reproduce-h5-r1
mkdir h5-c3-readback
kaggle kernels output vanthinhh/sc203-c3-reproduce-h5-r1 -p h5-c3-readback
```

Kiểm `c3-reproduction/result.json` SHA256 `325b96368f872f2cd5e12bacc1eaa545781d4914a35767be469bfef59d96cc31`, cùng hai table/source-delta hashes ở trên. Lưu manifest, submitted source SHA, version, terminal status và readback time; không chạy lại collector/dispatcher của lane khác. Không cần đọc audio để kiểm H5.

## Phạm vi các bảng khác

H5 replay không tái tạo waveforms, scorer outputs, H1/H2/H3/H4/H7 hoặc test60. Các bảng đó có input/kernel/version/hash chain riêng qua [evidence index](../v29/PAPER_EVIDENCE_INDEX.md), [C3 primary](C3_PRIMARY_INTAKE.md), [secondary](C3_SECONDARY_INTAKE.md) và [test60](C3_TEST60_INTAKE.md). Một table PASS không chứng nhận toàn bộ paper hay PDF snapshot.

Riêng FAD, C1 giữ cutoff PSD `10*eps64*d*max(lambda_max,1)` trong pinned implementation. Ba independent point discrepancies vẫn tồn tại, bốn CI MATCH_WITHIN_MC; cutoff diagnostics giải thích số học, không thay independent evidence. [FAD intake](C3_FAD_INTAKE.md), [deviation](DEVIATIONS.md). H5 không chạy FAD hoặc suy p-value từ CI của FAD.

Waveform route C3 còn dependency/ABI proof riêng. Armadillo mirror trong V3 chỉ đổi transport URL, giữ archive SHA256; H5 không cần build ViSQOL nên không áp remedy đó vào H5. Source-snapshot clone đã thành công; authenticated private-repository checkout và execution từ hướng dẫn mới này **chưa được kiểm end-to-end**. Không đóng gap đó chỉ vì tài liệu đã được viết. N/no V/T/confirm, F8 trống và test60 chỉ localisation giữ nguyên.
