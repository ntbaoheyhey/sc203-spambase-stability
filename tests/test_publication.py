"""A successful compiler receipt cannot hide broken citations or altered output."""
import json
from pathlib import Path
import shutil
import subprocess

import pytest

from msr_lab import paper, publication


@pytest.fixture
def source(tmp_path):
    (tmp_path / 'docs').mkdir()
    shutil.copyfile(paper.ROOT / 'refs.bib', tmp_path / 'refs.bib')
    shutil.copyfile(paper.ROOT / 'docs/LIT_LOG.md', tmp_path / 'docs/LIT_LOG.md')
    return tmp_path


def test_shared_citations_have_real_metadata(source):
    result = publication.references(source, r'\cite{msr,sisdr}', '[cite:sisdr,msr]')
    assert result['keys'] == ['msr', 'sisdr']
    assert 'Music Source Restoration' in result['word_markdown']
    assert r'\url{https://arxiv.org/abs/2505.21827}' in result['build_bib']
    assert result['source_sha256'] == paper.digest(source / 'refs.bib')


@pytest.mark.parametrize('case', ['mismatch', 'empty', 'unknown', 'unread', 'duplicate', 'no_url'])
def test_citation_defects_fail_before_authoring(source, case):
    tex, word = r'\cite{msr}', '[cite:msr]'
    bib = source / 'refs.bib'
    if case == 'mismatch':
        word = '[cite:sisdr]'
    if case == 'empty':
        tex, word = '', ''
    if case == 'unknown':
        tex, word = r'\cite{invented}', '[cite:invented]'
    if case == 'unread':
        (source / 'docs/LIT_LOG.md').write_text('No reading record')
    if case == 'duplicate':
        bib.write_text(bib.read_text() + bib.read_text())
    if case == 'no_url':
        bib.write_text(bib.read_text().replace('  url = {https://arxiv.org/abs/2505.21827},', ''))
    with pytest.raises(ValueError):
        publication.references(source, tex, word)


@pytest.fixture
def fake_compiler(tmp_path, monkeypatch):
    """Tool fixture, explicitly not evidence of a real publication build."""
    root = tmp_path
    monkeypatch.chdir(root)
    out = root / 'results/v3/build-fixture'
    out.mkdir(parents=True)
    (root / 'templates/paper').mkdir(parents=True)
    (root / 'templates/paper/style.tex').write_text('style')
    (root / 'refs.bib').write_text('source')
    for name, text in [('main.tex', 'source tex'), ('style.tex', 'style'), ('refs.bib', 'source'),
                       ('references.bib', 'derived'), ('references.vi.md', 'refs')]:
        (out / name).write_text(text)
    state = dict(fail=False, undefined=False)

    def run(command, cwd, **kwargs):
        assert Path(cwd) == out
        if command[0] == 'pdfinfo':
            return subprocess.CompletedProcess(command, 0, 'Pages: 4\n')
        (out / 'main.pdf').write_bytes(b'%PDF-fixture')
        (out / 'main.log').write_text('Output written on main.pdf (4 pages, 1234 bytes).\n' +
                                    ('Citation undefined\n' if state['undefined'] else ''))
        (out / 'main.bbl').write_text(r'\bibitem{msr}')
        (out / 'main.blg').write_text('fixture')
        return subprocess.CompletedProcess(command, int(state['fail']),
            'fixture log\n(' + '/' + 'usr/local/texlive/20\n26basic/font.pfb)   \n')

    monkeypatch.setattr(publication.subprocess, 'run', run)
    monkeypatch.setattr(publication.subprocess, 'check_output', lambda *a, **k: 'tool fixture\n')
    refs = dict(keys=['msr'], build_bib='derived', word_markdown='refs')
    return root, out, state, refs


def test_build_keeps_pass_logs_and_does_not_invent_page_limit(fake_compiler):
    root, out, _, refs = fake_compiler
    result = publication.build_pdf(out)
    assert result['pages'] == 4 and len(result['steps']) == 4
    assert result['page_limit'] is None
    exported = (out / 'build-1.log').read_text()
    assert not publication.ABSOLUTE.search(exported)
    assert '$HOST_ROOT/' in exported
    assert result['log_exports'][0]['raw_sha256'] != result['log_exports'][0]['export_sha256']
    audit = publication.audit_publication(root, out, refs)
    assert audit['pdf_build_pass'] and audit['citations_pass']
    assert not audit['page_limit_pass'] and not audit['self_review_pass']
    assert not audit['visual_qa_pass']


@pytest.mark.parametrize('mode', ['fail', 'undefined'])
def test_failed_build_has_log_but_no_success_receipt(fake_compiler, mode):
    _, out, state, _ = fake_compiler
    state[mode] = True
    with pytest.raises((RuntimeError, ValueError)):
        publication.build_pdf(out)
    assert (out / 'build-1.log').exists()
    assert not (out / 'build.json').exists()


@pytest.mark.parametrize('mode', ['pdf', 'manifest', 'style', 'bib', 'derived', 'keys', 'bad_qa'])
def test_audit_rejects_changed_or_incomplete_publication(fake_compiler, mode):
    root, out, _, refs = fake_compiler
    publication.build_pdf(out)
    receipt = out / 'build.json'
    if mode == 'pdf':
        (out / 'main.pdf').write_bytes(b'corrupt')
    if mode == 'manifest':
        data = json.loads(receipt.read_text())
        del data['hashes']['main.pdf']
        receipt.write_text(json.dumps(data))
    if mode == 'style':
        (root / 'templates/paper/style.tex').write_text('changed')
    if mode == 'bib':
        (root / 'refs.bib').write_text('changed')
    if mode == 'derived':
        refs['build_bib'] = 'changed'
    if mode == 'keys':
        refs['keys'] = ['unknown']
    if mode == 'bad_qa':
        (root / 'paper').mkdir()
        (root / 'paper/visual_qa.json').write_text(json.dumps(dict(evidence='../escape')))
    result = publication.audit_publication(root, out, refs)
    assert result['errors'] or not result['citations_pass']


def test_visual_qa_must_match_both_artifacts_and_every_page(fake_compiler):
    root, out, _, refs = fake_compiler
    publication.build_pdf(out)
    (out / 'Bao_cao_MSR.docx').write_bytes(b'word fixture')
    (root / 'paper').mkdir()
    qa = out / 'visual_qa.json'
    review = dict(pdf_sha256=publication.digest(out / 'main.pdf'),
                  word_sha256=publication.digest(out / 'Bao_cao_MSR.docx'),
                  pdf_pages_reviewed=[1, 2, 3, 4], word_pages=2,
                  word_pages_reviewed=[1, 2], all_pages_clean=True)
    def save():
        qa.write_text(json.dumps(review))
        (root / 'paper/visual_qa.json').write_text(json.dumps(dict(
            evidence=str(qa.relative_to(root)), sha256=publication.digest(qa))))
    save()
    assert publication.audit_publication(root, out, refs)['visual_qa_pass']
    review['pdf_pages_reviewed'] = [1, 2, 3]
    save()
    assert not publication.audit_publication(root, out, refs)['visual_qa_pass']
    qa.write_text('tampered')
    assert publication.audit_publication(root, out, refs)['errors']
