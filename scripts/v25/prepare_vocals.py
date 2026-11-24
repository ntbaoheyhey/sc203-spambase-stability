"""Promote five existing v24 prepared jobs; do not repeat dataset discovery."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def main():
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    rule = hashlib.sha256(Path('docs/v24/VOCAL_LABELS.md').read_bytes()).hexdigest()
    for old in sorted(Path('outputs/v24/jobs').glob('vocals-*/manifest.json')):
        prior = json.loads(old.read_text()); assert prior['status'] == 'PREPARED'
        metadata = json.loads((old.parent/'kernel-metadata.json').read_text())
        job = 't6-'+old.parent.name+'-r1'; ref = prior['account']+'/sc203-v25-'+old.parent.name+'-r1'
        folder = Path('outputs/v25/jobs')/job; folder.mkdir(parents=True, exist_ok=False)
        spec = dict(job=job, account=prior['account'], kernel_ref=ref, code_commit=commit,
            split='test', sources=prior['audio_inputs'], rule_sha256=rule)
        files = {'stems.py': Path('src/v25/toolkit/stems.py').read_text(),
            'runlog.py': Path('src/v25/engine/runlog.py').read_text(),
            'vocal_worker.py': Path('scripts/v25/vocal_worker.py').read_text(),
            'test_stems.py': Path('tests/v25/test_stems.py').read_text()}
        for name, source in files.items():
            ast.parse(source, filename=name)
        blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
        code = '''import base64,json,zlib,sys
from pathlib import Path
BLOB="__BLOB__"
if __name__ == '__main__':
    bundle=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for name,source in bundle['files'].items():
        Path(name).write_text(source)
    sys.path.insert(0,str(Path.cwd()))
    from vocal_worker import main
    main(bundle['spec'])
'''.replace('__BLOB__',blob)
        (folder/'run.py').write_text(code)
        metadata.update(id=ref, title='SC203 v25 '+old.parent.name+' r1')
        (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
        manifest = dict(account=prior['account'], kernel_ref=ref, code_commit=commit,
            inputs=prior['audio_inputs'], inherited_manifest=str(old), rule_sha256=rule,
            source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
            script_sha256=hashlib.sha256(code.encode()).hexdigest(), outputs=[],
            start_utc=None, end_utc=None, gpu_hours=0, cpu_hours=0, status='PREPARED',
            failure_cause=None, timeout_s=7200, attempt=1,
            created_utc=datetime.now(timezone.utc).isoformat(), result_path='v25-vocals/result.json',
            collect_roots=['v25-vocals'])
        (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        print(json.dumps(dict(job=job,account=prior['account'],n_sources=len(spec['sources']))))


if __name__ == '__main__':
    main()
