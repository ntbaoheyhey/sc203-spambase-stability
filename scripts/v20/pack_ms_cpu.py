"""Freeze the device-matched representation control before any M/S scoring."""
import json
from pack_job import BASE, pack


if __name__ == '__main__':
    manifest = json.loads((BASE.parent/'v20c/ablation-manifest.json').read_text())
    for shard, account in enumerate(('aajayagh','lquangnhtt'),1):
        old = json.loads((BASE/('codec-generate-'+str(shard))/'inputs.json').read_text())
        rows = [r for r in manifest['rows'] if r['role']=='dev-'+str(shard)]
        assert len({r['source_id'] for r in rows}) == 20
        files = {p:'scripts/v20/'+p for p in ('codec_ms_cpu.py','generation_worker.py','kaggle_runtime.py')}
        print(pack('codec-ms-cpu-'+str(shard),account,files,
            'from kaggle_runtime import configure\nconfigure()\nfrom codec_ms_cpu import main\nmain(bundle["spec"])',
            dict(rows=rows,assets=old['assets']),timeout=14400,
            datasets=[account+('/sonicmaster-private-vae-f21265c1' if shard==1 else '/sc203-frozen-assets-20261106')],
            kernels=[account+'/sc203-v20-inputs-'+str(shard)+'-headerfix-20261110']))
