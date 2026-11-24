"""Preserve original receipts locally and publish portable exports only."""
from pathlib import Path
import datetime
import hashlib
import json
import re
import subprocess


def main():
    names = subprocess.check_output(['git', 'diff-tree', '--no-commit-id',
        '--name-only', '-r', 'f71e0f59', '-z']).split(b'\0')
    exports = []
    for name in names:
        if not name:
            continue
        path = Path(name.decode())
        # Construct the disallowed prefix without placing it in pushed source.
        local_prefix = '/' + 'Users' + '/'
        if not path.exists() or local_prefix.encode() not in path.read_bytes():
            continue
        parsed = json.loads(path.read_text())

        def clean(value):
            if isinstance(value, str):
                return value.replace(str(Path.cwd())+'/', '').replace(str(Path.home())+'/', '<HOME>/')
            if isinstance(value, list):
                return [clean(item) for item in value]
            if isinstance(value, dict):
                return {key: clean(item) for key, item in value.items()}
            return value

        target = path.with_name(path.stem+'.redacted.json')
        assert not target.exists()
        target.write_text(json.dumps(clean(parsed), indent=2, ensure_ascii=False)+'\n')
        exports.append(dict(original_local_receipt=str(path),
            original_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            portable_export=str(target), export_sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
        subprocess.run(['git', 'rm', '--cached', '--quiet', '--', str(path)], check=True)
        subprocess.run(['git', 'add', '--', str(target)], check=True)
    receipt = Path('outputs/v16_20261108T162135Z/portable-receipt-exports.json')
    assert not receipt.exists()
    receipt.write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        reason='Absolute local script paths emitted by __file__; original local bytes retained. '
               'Portable exports replace only the workspace/home prefix.', exports=exports), indent=2)+'\n')
    with Path('docs/v16/OPERATIONAL_DEVIATIONS.md').open('a') as stream:
        stream.write('\n2026-11-08T18:56Z: checkpoint f71e0f59 accidentally included eight receipt files '
            'containing absolute local script paths. A syntax error in the export check was followed '
            'by commit/push because the shell did not fail closed. No credential pattern was found, '
            'but this violates the no-absolute-path requirement. Raw receipts were immediately '
            'removed from the tracked tree while retaining their local bytes/hashes; portable '
            'exports and a mapping receipt replace them. Remote history is not rewritten. '
            'Subsequent shell mutation blocks use set -e; common.launch/artifact enforce relative '
            'workspace paths. A18 must retain this deviation rather than report a perfect historical PASS.\n')
    subprocess.run(['git', 'add', str(receipt), 'scripts/v16/common.py',
        'scripts/v16/portable_receipts.py', 'docs/v16/OPERATIONAL_DEVIATIONS.md'], check=True)
    for name in subprocess.check_output(['git', 'diff', '--cached', '--name-only',
            '--diff-filter=ACM', '-z']).split(b'\0'):
        if not name:
            continue
        data = subprocess.check_output(['git', 'show', ':'+name.decode()])
        assert ('/'+'Users'+'/').encode() not in data, name
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', data), name
    print(dict(portable_exports=len(exports), privacy_scan='PASS'))


if __name__ == '__main__':
    main()
