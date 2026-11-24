"""Retain original summary receipts stored in either established owner root."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc


def main():
    documents = reenter()
    root = Path('outputs/v16_20261108T162135Z')
    failed = root / 'v21/recipient-verification/2026-11-11T174050.564999+0000/result.json'
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(failed)]) == failed.read_bytes()
    record = read(failed)
    assert record['error_type'] == 'ValueError' and len(record['inputs']) == 1
    assert 'collected/runtime-lock.json' in record['message'] and 'collected-summary' in record['message']
    progress('PRE-STEP v22/private-input legacy summary path repair: authority=fix-1 and v22 5b/5e; '
             'duplicate check=original failed readback and immutable 2026-11-10 summary receipt, no third-owner '
             'submission; account=none/GPU=0. The old summary receipt uses collected, while newer summaries '
             'use collected-summary. Resolve only these two original owner roots; retain every hash and receipt.')
    source = Path('scripts/v21/verify_shared_inputs.py')
    before = sha(source)
    old = '''    root_name = 'collected-summary' if Path(receipt).name == 'summary-collection.json' else 'collected'
    relative = Path(path).relative_to(Path(owner_folder) / root_name)
    if relative.is_absolute() or '..' in relative.parts or not relative.parts:
        raise ValueError('Collected evidence must stay inside its original owner root')
    return str(relative)
'''
    new = '''    owner, receipt = Path(owner_folder), Path(receipt)
    if receipt.parent != owner or receipt.name not in (
            'summary-collection.json', 'metadata-collection.json', 'collection.json'):
        raise ValueError('Original owner collection receipt required')
    # The original summary collector wrote into collected; the later bounded
    # collector used collected-summary. Receipt hashes and owner roots are fixed.
    roots = ('collected-summary', 'collected') if receipt.name == 'summary-collection.json' else ('collected',)
    for root_name in roots:
        try:
            relative = Path(path).relative_to(owner / root_name)
        except ValueError:
            continue
        if relative.is_absolute() or '..' in relative.parts or not relative.parts:
            raise ValueError('Collected evidence must stay inside its original owner root')
        return str(relative)
    raise ValueError('Collected evidence must stay inside its original owner root')
'''
    assert source.read_text().count(old) == 1
    source.write_text(source.read_text().replace(old, new))
    subprocess.run(['python3', '-m', 'py_compile', str(source)], check=True)
    dest = root / 'v22/legacy-summary-path-repair-v1'
    dest.mkdir(parents=True, exist_ok=False)
    # Import only the pure path function, without SDK dependencies or network.
    import ast
    tree = ast.parse(source.read_text())
    node, = [item for item in tree.body if isinstance(item, ast.FunctionDef) and item.name == 'collection_relative_path']
    namespace = {'Path': Path}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(source), 'exec'), namespace)
    resolve = namespace['collection_relative_path']
    for relative_root, receipt in [('collected', 'metadata-collection.json'), ('collected', 'collection.json'),
                                   ('collected', 'summary-collection.json'), ('collected-summary', 'summary-collection.json')]:
        assert resolve('owner/' + relative_root + '/worker/result.json', 'owner', 'owner/' + receipt) == 'worker/result.json'
    unsafe = [('foreign/collected/x', 'owner/summary-collection.json'),
              ('owner/collected/../escape', 'owner/summary-collection.json'),
              ('owner/collected-summary', 'owner/summary-collection.json'),
              ('owner/collected/x', 'foreign/summary-collection.json'),
              ('owner/collected/x', 'owner/arbitrary.json'),
              ('owner/collected-summary/x', 'owner/metadata-collection.json'),
              ('/foreign/collected/x', 'owner/summary-collection.json')]
    for path, receipt in unsafe:
        try:
            resolve(path, 'owner', receipt)
        except ValueError:
            pass
        else:
            raise AssertionError('Unsafe mapping accepted: ' + path)
    owner = root / 'v20b/visqol-setup-2-localefix'
    original = owner / 'summary-collection.json'
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(original)]) == original.read_bytes()
    actual = []
    for item in read(original)['files']:
        assert sha(item['path']) == item['sha256']
        actual.append(dict(path=resolve(item['path'], owner, original), sha256=item['sha256']))
    result = dict(utc=utc(), status='PASS_LEGACY_SUMMARY_OWNER_PATHS', documents=documents,
                  original_failure=dict(path=str(failed), sha256=sha(failed)),
                  original_collection=dict(path=str(original), sha256=sha(original)), actual=actual,
                  source_before_sha256=before, source_after_sha256=sha(source),
                  positive_contracts=4, negative_contracts=len(unsafe),
                  original_receipts_changed=False, new_jobs=0, metric_calls=0, remote_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(result, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/private-input path repair: 11 path contracts and all three original ViSQOL pins PASS; '
             'original evidence unchanged; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 resolve original legacy summary paths without copying evidence',
               'Re-run read-only third-owner private input verification, preserving the failed readback; '
               'submit its sole prepared owner only on verified access. Continue F0 runtime recovery.', [dest, source])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), status=result['status'])), flush=True)


if __name__ == '__main__':
    main()
