from pathlib import Path
import json
import uuid

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "notebooks/kaggle"
OUT.mkdir(parents=True, exist_ok=True)


def md(text):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": text.splitlines(keepends=True),
        "id": uuid.uuid4().hex[:8],
    }


def code(text):
    return {
        "cell_type": "code",
        "metadata": {},
        "source": text.splitlines(keepends=True),
        "execution_count": None,
        "outputs": [],
        "id": uuid.uuid4().hex[:8],
    }


def save(name, cells):
    nb = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.11"},
            "kaggle": {
                "isInternetEnabled": True,
                "accelerator": "nvidiaTeslaT4",
                "isGpuEnabled": True,
            },
        },
        "cells": cells,
    }
    (OUT / name).write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n")


setup = code("""from pathlib import Path
import os, sys, zipfile, subprocess, json, hashlib
# Optional private frozen-model input avoids passing credentials to Kaggle.
asset_manifests = list(Path('/kaggle/input').rglob('SC203_ASSETS.json'))
if asset_manifests:
    assert len(asset_manifests) == 1, 'Attach exactly one frozen-assets input.'
    os.environ['SC203_ASSET_MANIFEST'] = str(asset_manifests[0])
else:
    from kaggle_secrets import UserSecretsClient
    os.environ['HF_TOKEN'] = UserSecretsClient().get_secret('HF_TOKEN')
os.environ['HF_HOME'] = '/kaggle/temp/huggingface'
archives = list(Path('/kaggle/input').rglob('SC203_SonicMaster_Kaggle.zip'))
assert len(archives) == 1, 'Attach exactly one SC203_SonicMaster_Kaggle.zip input.'
with zipfile.ZipFile(archives[0]) as z:\n    root = Path('/kaggle/working')
    assert all(n.startswith('sc203_sonicmaster/') and (root / n).resolve().is_relative_to(root) for n in z.namelist())
    z.extractall(root)
CODE = Path('/kaggle/working/sc203_sonicmaster')
manifest = json.loads((CODE/'BUNDLE_MANIFEST.json').read_text())['files']
for name, expected in manifest.items():
    assert (CODE/name).resolve().is_relative_to(CODE)
    assert hashlib.sha256((CODE/name).read_bytes()).hexdigest() == expected, name
subprocess.run([sys.executable, str(CODE/'scripts/kaggle/bootstrap.py')], check=True)
PY = '/kaggle/temp/sc203_env/bin/python'
os.environ['PYTHONPATH'] = str(CODE/'src')
RUN = Path('/kaggle/temp/sc203_run')
# Choose before the first download: starter=64/16/32, research=128/128/128.
# Research is recommended for the main study; starter validation misses some attributes.
# Keep the same profile across sessions. Do not open starter test if planning research.
PROFILE = 'starter'
RUN.mkdir(parents=True,exist_ok=True)
if (RUN/'profile.json').exists():
    PROFILE = json.loads((RUN/'profile.json').read_text())['profile']
else:
    (RUN/'profile.json').write_text(json.dumps({'profile':PROFILE}))
def run(*args):
    profile = json.loads((RUN/'profile.json').read_text())['profile']
    manifest_name = 'manifest.jsonl' if profile == 'starter' else 'manifest_research.jsonl'
    subprocess.run([PY, '-m', 'sonic_refine.cli', *map(str,args), '--root',str(RUN),'--manifest',str(CODE/'configs/kaggle'/manifest_name)], check=True, env=os.environ)
run('preflight', '--gpus', 2)
""")
restore = code("""# Attach the latest private export alongside the code ZIP.
exports = list(Path('/kaggle/input').rglob('SC203_development.zip'))
assert len(exports) == 1, 'Attach exactly one SC203_development.zip.'
subprocess.run([PY,str(CODE/'scripts/kaggle/restore_run.py'),str(exports[0]),str(RUN)],check=True)
PROFILE = json.loads((RUN/'profile.json').read_text())['profile']
manifest_path = CODE/'configs/kaggle'/('manifest.jsonl' if PROFILE == 'starter' else 'manifest_research.jsonl')
run('preflight','--gpus',2)
print('Restored:', RUN, PROFILE)
""")
export = code("""subprocess.run([PY,str(CODE/'scripts/kaggle/report.py'),str(RUN)],check=True)
subprocess.run([PY, str(CODE/'scripts/kaggle/export_run.py'),str(RUN),'/kaggle/working/SC203_development.zip'],check=True)
from IPython.display import FileLink, display
display(FileLink('/kaggle/working/SC203_development.zip'))
""")
intro = md("""# SC203 · SonicMaster trên Kaggle T4 ×2
Dùng **dataset chính thức**, checkpoint và code đã pin. Bật **Internet** và **GPU T4 ×2**. Chấp nhận điều khoản VAE trên Hugging Face bằng tài khoản của nhóm; tạo Kaggle Secret `HF_TOKEN` có quyền read. Không đưa token vào notebook/output.

Bản starter: 64 bài train, 16 validation, 32 test đã chọn bằng metadata. Chỉ EQ/Dynamics, không phải toàn bộ benchmark. Đây là kiểm tra tính khả thi; chưa chứng minh tăng điểm. CPU tests đã chạy ở máy chuẩn bị; lần CUDA đầu tiên là bước calibration bên dưới.

Upload code ZIP vào **Kaggle Dataset riêng tư**, rồi Add Input cho notebook này. Không cần truy cập GitHub private từ Kaggle.""")
optional_restore = code(
    "exports = list(Path('/kaggle/input').rglob('SC203_development.zip'))\nif exports:\n"
    + "".join("    " + line for line in restore["source"])
)
save(
    "01_Baseline_T4x2.ipynb",
    [
        intro,
        setup,
        optional_restore,
        md(
            "## Tải dữ liệu phát triển\nChỉ ghi ra audio train/validation. Test chưa được chấm. Nếu tải gián đoạn, chạy lại lệnh dùng các file có hash hợp lệ. Giữ cùng code ZIP và manifest khi resume."
        ),
        code("run('download', '--max-transfer-gb', 5)"),
        md(
            "## Checkpoint và calibration\nMột GPU chạy hai mẫu validation trước. Xem VRAM và ước tính thời gian trước khi chạy toàn bộ cache. Hai T4 dùng hai tiến trình độc lập; VRAM không cộng dồn."
        ),
        code(
            "run('assets')\nrun('calibrate', '--gpus', 2)\nprint((RUN/'calibration.json').read_text())"
        ),
        md(
            "## Chạy baseline trên hai GPU\nGhi baseline, VAE round-trip, embedding prompt và clean/no-op. Cache đúng cấu hình được bỏ qua khi chạy lại. Không đổi precision để cứu một vài mẫu."
        ),
        code("run('baseline', '--gpus', 2)"),
        md(
            "## Lưu trước khi hết phiên\nDownload ZIP này hoặc Save Version để giữ output; tạo Input riêng tư cho notebook 02. ZIP không chứa HF token hay checkpoint backbone."
        ),
        export,
    ],
)
save(
    "02_Refiner_Validation.ipynb",
    [
        intro,
        setup,
        restore,
        md(
            "## Train head và đối chứng cùng ngân sách\nMỗi tiến trình dùng một T4. Backbone không train lại. `no_preservation` ở starter nghĩa là bỏ **identity/no-op loss**; MRSTFT và attribute loss giữ nguyên. Không chọn checkpoint theo test."
        ),
        code("""jobs = []
for name, device, ablation in [('train','cuda:0','none'),('no_preservation','cuda:1','no_preservation')]:
    argv = [PY,'-m','sonic_refine.cli','train','--root',str(RUN),'--manifest',str(manifest_path),'--out',str(RUN/name),'--device',device,'--ablation',ablation]
    if (RUN/name/'lock.json').exists(): argv += ['--resume']
    log = open(RUN/f'{name}.log','a')
    jobs.append((subprocess.Popen(argv,env=os.environ,stdout=log,stderr=subprocess.STDOUT),log))
for proc, log in jobs:
    proc.wait();log.close()
assert all(proc.returncode == 0 for proc,_ in jobs), 'Read train.log / no_preservation.log; checkpoint retained.'
"""),
        md(
            "## Validation và scalar blend\nChấm input, baseline, VAE round-trip, 5 hệ số blend, refiner và ablation. Báo lỗi riêng từng loại degradation. Baseline không cải thiện một attribute ⇒ constraint chưa đạt; không tự bỏ attribute đó để mở test."
        ),
        code(
            "run('evaluate','--out',RUN/'validation','--checkpoint',RUN/'train/latest.pt','--no-preservation',RUN/'no_preservation/latest.pt')\nprint((RUN/'validation/summary.json').read_text())"
        ),
        md(
            "## Lưu kết quả phát triển\nNhóm xem validation và calibration. Chạy campaign nhiều seed/HPO trong runbook trước khi coi kết quả là nghiên cứu cuối. Notebook 03 mặc định yêu cầu campaign 3 seed; chỉ chọn starter khi chủ động làm nghiên cứu giới hạn."
        ),
        export,
    ],
)
save(
    "03_Locked_Test.ipynb",
    [
        intro,
        setup,
        restore,
        md(
            "## Khóa trước khi mở test\nChỉ chạy sau khi đã chốt thiết kế bằng validation. Mặc định khóa đầy đủ 9 checkpoint của campaign 3 seed; scope starter chỉ có một seed. Cả hai đều là tập con exploratory. Không sửa tham số rồi chạy lại cùng test để lựa chọn. Giữ `TEST_CONSUMPTION.json` qua mọi lần resume."
        ),
        code("""# Choose scope deliberately. For campaign run notebook 04 BEFORE this notebook.
FINAL_SCOPE = 'campaign'  # Change to 'starter' only for a deliberately limited final study.
if FINAL_SCOPE == 'campaign':
    assert (RUN/'campaign/confirm-status.json').exists(), 'Run notebook 04 first, or explicitly select starter scope.'
    assert json.loads((RUN/'campaign/confirm-status.json').read_text())['complete']
    checkpoint_args = ['--checkpoints-json',RUN/'campaign/checkpoints.json']
    validation_summary = RUN/'campaign/validation/summary.json'
else:
    assert FINAL_SCOPE == 'starter'
    checkpoint_args = ['--checkpoint',RUN/'train/latest.pt','--no-preservation',RUN/'no_preservation/latest.pt']
    validation_summary = RUN/'validation/summary.json'
run('lock','--validation-summary',validation_summary,*checkpoint_args,'--out',RUN/'final-lock.json')
"""),
        md(
            "## Chạy batch đã khóa\nLần này mới lấy audio test, cache baseline và chấm các phương pháp đã khóa. Nếu lỗi, giữ receipt/output và sửa lỗi thực thi có ghi amendment; không mở campaign mới để thử cấu hình khác."
        ),
        code(
            "run('assets')\nrun('final','--lock',RUN/'final-lock.json',*checkpoint_args,'--out',RUN/'final')\nprint((RUN/'final/statistics.json').read_text())"
        ),
        export,
    ],
)
save(
    "04_Search_Confirmation.ipynb",
    [
        intro,
        setup,
        restore,
        md(
            "## Chạy trước notebook 03 · HPO 32 trial và xác nhận 3 seed\nChỉ dùng train/validation. Chạy sau calibration; xem thời gian và quota Kaggle. Ngân sách là tổng giờ hai GPU, kiểm tra giữa các job: một job đang chạy có thể vượt mốc. Giữ cùng profile/code khi resume. Không mở test giữa các giai đoạn."
        ),
        code("""def campaign(stage, budget_gpu_hours):
    subprocess.run([PY,'-m','sonic_refine.campaign',stage,'--root',str(RUN),'--manifest',str(manifest_path),
        '--gpus','2','--max-gpu-hours',str(budget_gpu_hours)],check=True,env=os.environ)
campaign('search',24)
"""),
        md(
            "## Đọc chẩn đoán importance\nfANOVA/PED main effects, 200 bootstrap; báo inconclusive khi dữ liệu/surrogate không đủ. Pairwise surrogate là xấp xỉ partial dependence riêng; xem file pairwise-surrogate.json và điều kiện inconclusive. Nếu bước này báo incomplete, xuất checkpoint trước khi rời phiên."
        ),
        code(
            "print((RUN/'campaign/selection.json').read_text())\nprint((RUN/'campaign/importance.json').read_text())\nprint('Pairwise:', RUN/'campaign/pairwise-surrogate.json')\nprint('Group stability:', RUN/'campaign/importance-by-group.json')"
        ),
        code(
            "campaign('confirm',18)\nprint((RUN/'campaign/validation/summary.json').read_text())"
        ),
        md(
            "## Lưu bản phát triển cuối\nXuất ZIP, gắn bản này vào notebook 03 rồi chọn FINAL_SCOPE=campaign. Không trộn với ZIP của phiên trước."
        ),
        export,
    ],
)
print("Created", len(list(OUT.glob("*.ipynb"))), "notebooks")
