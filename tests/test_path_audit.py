"""The disclosure gate must reject new paths and changed legacy artifacts."""
import hashlib
import json
import zipfile

from msr_lab import path_audit


def test_scan_text_office_windows_and_relative_paths(tmp_path):
    personal = '/' + 'Users' + '/example/project'
    (tmp_path / 'log.txt').write_text(personal + '\nhttps://example.org/home/page\n')
    (tmp_path / 'portable.txt').write_text('results/run.json\n' + 'https://host/usr/local\n')
    (tmp_path / 'drive.json').write_text(json.dumps({'path': 'C:' + '\\' + 'work\\file',
                                                   'count': 3, 'nested': ['as f:' + chr(10) + 'pass']}))
    (tmp_path / 'binary.wav').write_bytes(b'\xff\x00')
    (tmp_path / 'link').symlink_to(tmp_path / 'log.txt')
    with zipfile.ZipFile(tmp_path / 'report.docx', 'w') as archive:
        archive.writestr('word/document.xml', '<p>' + personal + '</p>')
    hits = path_audit.scan(tmp_path, ['log.txt', 'portable.txt', 'drive.json',
                                     'binary.wav', 'link', 'missing', 'report.docx'])
    assert [item['path'] for item in hits] == ['drive.json', 'log.txt', 'report.docx']
    assert hits[-1]['locations'] == [{'member': 'word/document.xml', 'line': 1}]
    assert personal not in json.dumps(hits)


def test_disclosures_reject_unlisted_changed_and_stale_files(tmp_path, monkeypatch):
    (tmp_path / 'docs').mkdir()
    (tmp_path / 'docs/DEVIATIONS.md').write_text('Preserved `legacy.log`\n')
    path = tmp_path / 'legacy.log'
    path.write_text('/' + 'home' + '/example/run\n')
    monkeypatch.setattr(path_audit.subprocess, 'check_output', lambda *a, **kw: 'legacy.log\0')
    assert path_audit.audit(tmp_path)['undisclosed'] == ['legacy.log']
    exceptions = [{'path': 'legacy.log', 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                   'reason': 'Immutable legacy evidence'}]
    (tmp_path / 'docs/PATH_EXCEPTIONS.json').write_text(json.dumps(exceptions))
    assert path_audit.audit(tmp_path)['pass']
    path.write_text(path.read_text() + 'Changed evidence\n')
    assert path_audit.audit(tmp_path)['undisclosed'] == ['legacy.log']
    assert path_audit.audit(tmp_path)['stale_disclosures'] == ['legacy.log']
    path.write_text('portable/path\n')
    assert path_audit.audit(tmp_path)['stale_disclosures'] == ['legacy.log']
    path.write_text('/' + 'home' + '/example/run\n')
    (tmp_path / 'docs/DEVIATIONS.md').write_text('Missing disclosure\n')
    assert not path_audit.audit(tmp_path)['pass']
