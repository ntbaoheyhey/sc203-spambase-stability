"""Render committed v32 audit prose; no scientific computation or job calls."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).absolute().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/v25'))
from account_pool import c1_guard

REPO = 'https://github.com/ntbaoheyhey/sc203-spambase-stability'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-commit', required=True)
    args = parser.parse_args()
    c1_guard()
    assert shutil.disk_usage(ROOT).free >= 50_000_000_000
    commit = subprocess.check_output(['git', 'rev-parse', '--verify', args.source_commit + '^{commit}'], cwd=ROOT, text=True).strip()
    proof = ROOT / 'outputs/v29/provenance/localisation_report_rendered.json'
    assert proof.is_file(), 'Full verified localisation report required'
    qa = ROOT / '.qa/v32/reading_copy'
    qa.mkdir(parents=True, exist_ok=True)
    output = ROOT / 'docs/v32/PAPER_READING_COPY.md'
    pdf = output.with_suffix('.pdf')
    receipt_path = ROOT / 'outputs/v32/provenance/reading_copy_rendered.json'
    assert not receipt_path.exists(), 'Completed rendering is not repeated'
    pins = {}
    excerpts = []

    def source(name):
        data = subprocess.check_output(['git', 'show', commit + ':' + name], cwd=ROOT)
        assert (ROOT / name).read_bytes() == data, name
        pins[name] = sha(data)
        return data.decode()

    def links(text, name):
        def replace(match):
            target = match.group(1)
            if urlsplit(target).scheme or target.startswith('#'):
                return match.group(0)
            path, _, anchor = target.partition('#')
            resolved = (ROOT / name).parent.joinpath(path).resolve()
            relative = resolved.relative_to(ROOT)
            assert resolved.is_file(), str(relative)
            url = REPO + '/blob/' + commit + '/' + quote(relative.as_posix())
            return '](' + url + ('#' + anchor if anchor else '') + ')'
        return re.sub(r'\]\(([^\s)]+)\)', replace, text)

    def chapter(title, name, start=None, stop=None):
        body = source(name)
        if start:
            assert body.count(start) == 1
            body = body.split(start, 1)[1]
        else:
            body = body.split('\n', 1)[1]
        if stop:
            assert body.count(stop) == 1
            body = body.split(stop, 1)[0]
        excerpts.append(dict(source=name, start=start, stop=stop, sha256=sha(body.encode())))
        return '\n\n# ' + title + '\n\n' + links(body.strip(), name) + '\n'

    header = r'''---
title: "SonicMaster: audit có đối chứng và định vị vocal"
subtitle: "Bản đọc nội bộ v32 - chưa phải bản nộp venue"
author: "SC203 / C1"
date: "20/11/2026"
documentclass: article
papersize: a4
fontsize: 10pt
geometry: margin=18mm
mainfont: Times New Roman
sansfont: Arial
monofont: Menlo
colorlinks: true
toc-title: "Mục lục"
header-includes:
  - \emergencystretch=4em
  - \AtBeginDocument{\raggedright}
  - \setlength{\parskip}{0.35em}
---

\clearpage

Bài B do C2 sở hữu là paper chính theo quyết định v32. Tài liệu này tập hợp
phần audit A và localisation của C1; chưa mô tả hoặc chọn phương pháp B.
Hồ sơ vẫn **NOT_READY_FOR_TARGET_SUBMISSION**. F8 trống; test60 chỉ được dùng
định vị lỗi, không tune, chọn phương pháp hoặc đánh giá official.

Đây là bản đọc từ prose đã commit và kết quả Kaggle đã verified. Không có metric,
bootstrap hoặc waveform mới trên Mac. Các liên kết ghim snapshot nguồn; báo cáo
gốc giữ đầy đủ tables, missingness, prereg và mọi giới hạn khoa học.
'''
    text = header + f'\nSnapshot nguồn: [{commit[:12]}]({REPO}/commit/{commit}).\n'
    text += chapter('Tóm tắt', 'docs/v29/PAPER_ABSTRACT_DRAFT.md', '## Tóm tắt\n', '## Ghi chú biên tập\n')
    text += chapter('Vấn đề và prior art', 'docs/v29/PAPER_INTRO_DRAFT.md', '## Vấn đề và câu hỏi nghiên cứu\n')
    text += chapter('Phương pháp và phạm vi bất định', 'docs/v30/PAPER_METHODS_v30.md')
    text += chapter('Kết quả có đối chứng upstream', 'docs/v30/PAPER_RESULTS_v30.md')
    text += chapter('Localisation test60', 'docs/v29/LOCALISATION_REPORT.md', stop='## Bảng đầy đủ và controls\n')
    text += chapter('Provenance và giới hạn localisation', 'docs/v29/LOCALISATION_REPORT.md', '## Calibration, provenance và giới hạn\n')
    text += chapter('Thảo luận', 'docs/v29/PAPER_DISCUSSION_DRAFT.md')
    text += chapter('H6: phạm vi chuẩn bị', 'docs/v32/H6_METADATA_AUDIT.md')
    references = 'docs/v29/PAPER_REFERENCES.md'
    entries = []
    for line in source(references).splitlines():
        if line.startswith('| ') and not line.startswith('| Khóa |'):
            cells = [part.strip() for part in line.strip('|').split('|')]
            assert len(cells) == 3
            entries.append(cells)
    text += '\n\n# Trích dẫn cốt lõi\n\nDanh mục giữ phạm vi đọc đã kiểm; các nguồn bổ sung của H1-H7 được dẫn trực tiếp trong báo cáo tương ứng. Chưa là bibliography đầy đủ.\n'
    for key, item, scope in entries:
        text += '\n## ' + key + '\n\n' + links(item + '\n\n' + scope, references) + '\n'
    text = text.rstrip() + '\n'
    output.write_text(text)
    # Long identifiers may wrap in PDF; scientific prose and numbers are unchanged.
    def wrap_identifier(match):
        if len(match[1]) < 15:
            return match[0]
        escaped = {'\\': r'\textbackslash{}', '_': r'\_', '%': r'\%',
            '&': r'\&', '#': r'\#', '$': r'\$', '{': r'\{', '}': r'\}',
            '~': r'\textasciitilde{}', '^': r'\textasciicircum{}'}
        body = r'\allowbreak{}'.join(escaped.get(c, c) for c in match[1])
        return r'\texttt{' + body + '}'
    # Consume every complete code span. A length-constrained regex can start
    # at a closing backtick and accidentally treat intervening prose as code.
    rendered = re.sub(r'`([^`\n]+)`', wrap_identifier, text)
    rendered = '\n'.join(re.sub(r'(?<=\d);(?=[+\-−\d])',
        lambda _: r';\allowbreak{}', line) if line.startswith('|') else line
        for line in rendered.split('\n'))
    rendered = rendered.replace('## 6. Bản đồ uncertainty của từng nghiên cứu',
        '\\clearpage\n\n## 6. Bản đồ uncertainty của từng nghiên cứu')
    (qa / 'render.md').write_text(rendered)
    command = ['pandoc', str(qa/'render.md'), '--from=markdown', '--pdf-engine=xelatex', '--table-of-contents', '--toc-depth=1', '--verbose', '-o', str(pdf)]
    proc = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    (qa/'render.log').write_text(proc.stdout + proc.stderr)
    assert proc.returncode == 0, 'Inspect .qa/v32/reading_copy/render.log'
    assert all(sha((ROOT/name).read_bytes()) == digest for name, digest in pins.items())
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), status='RENDERED_VISUAL_REVIEW_REQUIRED', source_commit=commit,
        source_hashes=pins, excerpts=excerpts, reference_entries=len(entries), renderer='scripts/v32/assemble_reading_copy.py',
        renderer_sha256=sha(Path(__file__).read_bytes()), outputs=[dict(path=str(p.relative_to(ROOT)), sha256=sha(p.read_bytes()), bytes=p.stat().st_size) for p in [output,pdf]],
        metric_calls_local=0, bootstrap_calls_local=0, waveform_files_opened=0, historical_reading_copy_preserved=True)
    receipt_path.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(dict(receipt=str(receipt_path.relative_to(ROOT)),pdf_bytes=pdf.stat().st_size)))


if __name__ == '__main__':
    main()
