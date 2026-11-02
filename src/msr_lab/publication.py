"""Publication metadata and an offline LaTeX build; no research computation."""
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess
import time

from msr_lab.path_audit import ABSOLUTE


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def references(root, tex, markdown):
    """Resolve both documents against the existing bibliography and reading log."""
    root = Path(root)
    source = (root / 'refs.bib').read_text()
    log = (root / 'docs/LIT_LOG.md').read_text()
    entries = {}
    for entry in re.split(r'(?=@\w+\{)', source):
        if not entry.strip():
            continue
        key = re.match(r'@\w+\{([^,]+),', entry).group(1)
        fields = dict(re.findall(r'^\s+(\w+)\s*=\s*\{(.*)\},?\s*$', entry, re.M))
        if key in entries:
            raise ValueError('Duplicate bibliography key: ' + key)
        entries[key] = fields
    keys = sorted({k.strip() for group in re.findall(r'\\cite\w*\{([^}]+)\}', tex)
                   for k in group.split(',')})
    word_keys = sorted({k.strip() for group in re.findall(r'\[cite:([^]]+)\]', markdown)
                        for k in group.split(',')})
    if not keys or keys != word_keys:
        raise ValueError('LaTeX and Word citation keys differ or are empty')
    lines, bib = ['## Tài liệu tham khảo'], []
    for key in keys:
        if key not in entries or f'## `{key}`' not in log:
            raise ValueError('Missing bibliography or reading log: ' + key)
        fields = entries[key]
        for required in ['title', 'author', 'year', 'url']:
            if not fields.get(required):
                raise ValueError(f'Missing {required}: {key}')
        def plain(field):
            return html.unescape(fields[field].replace('{', '').replace('}', '').replace(r'\&', '&'))
        lines.append(f"[cite:{key}] {plain('author')}. {plain('title')}. {plain('year')}. {plain('url')}")
        # BibTeX plain ignores url; a derived note makes the verified locator visible.
        values = dict(fields, note=r'\url{' + fields['url'] + '}')
        bib.append('@misc{' + key + ',\n' + ',\n'.join('  ' + k + ' = {' + v + '}'
                   for k, v in values.items()) + '\n}\n')
    return dict(keys=keys, word_markdown='\n\n'.join(lines) + '\n',
                build_bib='\n'.join(bib), source_sha256=digest(root / 'refs.bib'),
                reading_log_sha256=digest(root / 'docs/LIT_LOG.md'))


def build_pdf(out):
    """Keep every compiler pass and fail on errors or unresolved final citations."""
    out = Path(out)
    raw_folder = Path('.qa/paper-build-raw') / out.name
    raw_folder.mkdir(parents=True, exist_ok=False)
    tex_root = subprocess.check_output(['kpsewhich', '-var-value=TEXMFROOT'], text=True).strip()
    exports = []

    def export_text(name, text):
        raw = text.encode('utf-8')
        (raw_folder / name).write_bytes(raw)
        for prefix, replacement in [(str(Path.cwd()), '$REPO'), (str(Path.home()), '$HOME'),
                                    (tex_root, '$TEX_RUNTIME')]:
            text = text.replace(prefix, replacement)
        # TeX wraps long installation paths across log lines. Redact residual
        # host roots too; full-prefix replacement alone cannot catch those.
        text = ABSOLUTE.sub('$HOST_ROOT/', text)
        portable = '\n'.join(line.rstrip() for line in text.splitlines()).rstrip() + '\n'
        (out / name).write_text(portable)
        exports.append(dict(path=name, raw_sha256=hashlib.sha256(raw).hexdigest(),
                            export_sha256=hashlib.sha256(portable.encode()).hexdigest()))

    commands = [['pdflatex', '-interaction=nonstopmode', '-halt-on-error',
                 '-file-line-error', '-no-shell-escape', 'main.tex'],
                ['bibtex', 'main']]
    commands += [commands[0], commands[0]]
    steps = []
    for index, command in enumerate(commands, 1):
        start = time.perf_counter()
        run = subprocess.run(command, cwd=out, text=True, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, check=False)
        logfile = f'build-{index}.log'
        export_text(logfile, run.stdout)
        steps.append(dict(command=command, exit_code=run.returncode, log=logfile,
                          elapsed_seconds=time.perf_counter() - start))
        if run.returncode:
            raise RuntimeError(f'LaTeX build failed: {out}/{logfile}')
    final = (out / 'main.log').read_text()
    if re.search(r'undefined|multiply defined|Rerun to get', final, re.I):
        raise ValueError('Unresolved LaTeX references; inspect main.log')
    info = subprocess.run(['pdfinfo', 'main.pdf'], cwd=out, capture_output=True, text=True, check=True)
    export_text('pdfinfo.txt', info.stdout)
    for name in ['main.log', 'main.blg', 'main.bbl']:
        export_text(name, (out / name).read_text())
    pages = int(re.search(r'^Pages:\s+(\d+)', info.stdout, re.M).group(1))
    versions = {tool: subprocess.check_output([tool, '--version'], stderr=subprocess.STDOUT,
                                             text=True).splitlines()[0]
                for tool in ['pdflatex', 'bibtex']}
    names = ['main.tex', 'style.tex', 'refs.bib', 'references.bib', 'references.vi.md',
             'main.pdf', 'main.bbl', 'main.blg', 'main.log', 'pdfinfo.txt']
    names += [s['log'] for s in steps]
    receipt = dict(passed=True, pages=pages, steps=steps, tool_versions=versions,
                   log_exports=exports, raw_logs=str(raw_folder),
                   hashes={name: digest(out / name) for name in names},
                   page_limit=None, page_limit_status='BLOCKED: docs/RUBRIC.md specifies no page limit',
                   warnings=[line for line in final.splitlines()
                             if re.search(r'Warning|Overfull|Underfull', line)])
    (out / 'build.json').write_text(json.dumps(receipt, indent=2) + '\n')
    return receipt


def audit_publication(root, folder, bibliography):
    """Report J sub-evidence without guessing an absent page cap or reviewer verdict."""
    root, folder = Path(root), Path(folder)
    result = dict(pdf_build_pass=False, citations_pass=False, pages=None,
                  page_limit=None, page_limit_pass=False, visual_qa_pass=False,
                  self_review_pass=False, errors=[],
                  pending=['Authoritative page limit absent from docs/RUBRIC.md',
                           'Addressed hostile self-review is a separate task'])
    try:
        receipt = json.loads((folder / 'build.json').read_text())
        required = {'main.tex', 'style.tex', 'refs.bib', 'references.bib', 'references.vi.md',
                    'main.pdf', 'main.bbl', 'main.blg', 'main.log', 'pdfinfo.txt',
                    'build-1.log', 'build-2.log', 'build-3.log', 'build-4.log'}
        if set(receipt['hashes']) != required:
            raise ValueError('Incomplete build manifest')
        for name, checksum in receipt['hashes'].items():
            if digest(folder / name) != checksum:
                raise ValueError('Build artifact changed: ' + name)
        if (folder / 'style.tex').read_bytes() != (root / 'templates/paper/style.tex').read_bytes():
            raise ValueError('Build style is stale')
        if (folder / 'refs.bib').read_bytes() != (root / 'refs.bib').read_bytes():
            raise ValueError('Bibliography snapshot is stale')
        for name, value in [('references.bib', bibliography['build_bib']),
                            ('references.vi.md', bibliography['word_markdown'])]:
            if (folder / name).read_text() != value:
                raise ValueError('Generated reference metadata differs: ' + name)
        keys = sorted(re.findall(r'\\bibitem\{([^}]+)\}', (folder / 'main.bbl').read_text()))
        result['citations_pass'] = keys == bibliography['keys']
        log = (folder / 'main.log').read_text()
        pages = int(re.search(r'Output written on main.pdf \((\d+) pages?', log).group(1))
        result['pages'] = pages
        result['pdf_build_pass'] = (receipt['passed'] and pages == receipt['pages']
                                    and len(receipt['steps']) == 4
                                    and all(s['exit_code'] == 0 for s in receipt['steps'])
                                    and not re.search(r'undefined|multiply defined|^!', log, re.I | re.M)
                                    and (folder / 'main.pdf').read_bytes().startswith(b'%PDF-'))
        result['warnings'] = receipt['warnings']
        result['citation_keys'] = keys
        # Human visual review is separate, never inferred from a successful compiler exit.
        pointer = root / 'paper/visual_qa.json'
        if pointer.exists():
            qa = json.loads(pointer.read_text())
            relative = Path(qa['evidence'])
            if relative.is_absolute() or '..' in relative.parts or relative.parts[:2] != ('results', 'v3'):
                raise ValueError('Invalid visual QA path')
            evidence = root / relative
            if digest(evidence) != qa['sha256']:
                raise ValueError('Visual QA receipt changed')
            review = json.loads(evidence.read_text())
            result['visual_qa_pass'] = (
                review['pdf_sha256'] == digest(folder / 'main.pdf')
                and review['word_sha256'] == digest(folder / 'Bao_cao_MSR.docx')
                and review['pdf_pages_reviewed'] == list(range(1, pages + 1))
                and review['word_pages_reviewed'] == list(range(1, review['word_pages'] + 1))
                and review['word_pages'] > 0 and review['all_pages_clean'] is True)
        if not result['visual_qa_pass']:
            result['pending'].append('Current PDF and Word require all-page visual QA')
    except (OSError, ValueError, KeyError, AttributeError) as exc:
        result['errors'].append(f'{type(exc).__name__}: {exc}')
    return result
