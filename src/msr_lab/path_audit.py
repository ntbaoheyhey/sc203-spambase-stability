"""Read-only tracked-path audit with explicit, hash-pinned legacy disclosures."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zipfile


# Include host/runtime roots, drive paths, and standard OS paths; exclude URLs
# and project-relative paths. Keep the pattern itself free of path literals.
ROOTS = ('Users', 'home', 'tmp', 'private', 'opt', 'var', 'usr', 'root',
         'mnt', 'content', 'kaggle', 'workspace', 'workspaces', 'Volumes',
         'etc', 'bin', 'sbin', 'Applications', 'Library', 'dev')
ABSOLUTE = re.compile(
    r'(?<![\w/.:])(?:/(?:' + '|'.join(ROOTS) + r')(?:/|(?=[\s\"\'`]|$))'
    r'|[A-Za-z]:[\\/])')


def json_strings(value, member='json'):
    """Decode JSON escapes so a source-code newline is not a Windows path."""
    if isinstance(value, str):
        yield member, value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield member + '/key', key
            yield from json_strings(item, member + '/' + key)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from json_strings(item, member + '/' + str(index))


def scan(root, names):
    """Return file/line evidence without copying private path strings."""
    hits = []
    for name in sorted(set(names)):
        path = root / name
        if not path.is_file() or path.is_symlink():
            continue
        if path.suffix in {'.docx', '.xlsx', '.pptx'}:
            with zipfile.ZipFile(path) as archive:
                texts = [(item, archive.read(item).decode('utf-8'))
                         for item in archive.namelist() if item.endswith('.xml')]
        else:
            try:
                texts = [('', path.read_text(encoding='utf-8'))]
            except UnicodeDecodeError:
                continue
            if path.suffix in {'.json', '.ipynb'}:
                texts = list(json_strings(json.loads(texts[0][1])))
        locations = []
        for member, text in texts:
            for line, value in enumerate(text.splitlines(), 1):
                if ABSOLUTE.search(value):
                    locations.append({'member': member, 'line': line})
        if locations:
            hits.append({'path': name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                         'locations': locations})
    return hits


def audit(root=Path('.')):
    """Every hit requires both an unchanged-file hash and a DEVIATIONS entry."""
    root = Path(root)
    names = subprocess.check_output(['git', 'ls-files', '-z'], cwd=root,
                                    text=True).split('\0')
    names = [name for name in names if name]
    hits = scan(root, names)
    manifest = root / 'docs/PATH_EXCEPTIONS.json'
    exceptions = json.loads(manifest.read_text()) if manifest.exists() else []
    disclosures = (root / 'docs/DEVIATIONS.md').read_text()
    valid = {item['path']: item for item in exceptions
             if item.get('reason') and f"`{item['path']}`" in disclosures}
    undisclosed = [item['path'] for item in hits
                   if item['sha256'] != valid.get(item['path'], {}).get('sha256')]
    current = {item['path']: item['sha256'] for item in hits}
    stale = [item['path'] for item in exceptions
             if item.get('sha256') != current.get(item['path'])
             or item['path'] not in valid]
    return {'scope': 'Git-tracked UTF-8 text and Office XML; host/runtime roots and Windows drives',
            'files_checked': len(set(names)), 'matches': hits,
            'undisclosed': undisclosed, 'stale_disclosures': stale,
            'pass': not undisclosed and not stale}
