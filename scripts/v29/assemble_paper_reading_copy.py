"""Assemble committed prose and existing figures; no scientific computation."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import quote, urlsplit


ROOT = Path(__file__).absolute().parents[2]
OUT = ROOT / 'docs/v29/PAPER_READING_COPY.md'
PDF = OUT.with_suffix('.pdf')
QA = ROOT / '.qa/v29/paper_reading_copy'
REPO = 'https://github.com/ntbaoheyhey/sc203-spambase-stability'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-commit', required=True)
    args = parser.parse_args()
    commit = subprocess.check_output(
        ['git', 'rev-parse', '--verify', args.source_commit + '^{commit}'],
        cwd=ROOT, text=True).strip()
    assert not (ROOT / 'STOP').exists() and not (ROOT.parents[1] / 'STOP').exists()
    assert shutil.disk_usage(ROOT).free >= 50_000_000_000
    QA.mkdir(parents=True, exist_ok=True)
    pins = {}
    selections = []

    def source(name):
        raw = subprocess.check_output(['git', 'show', commit + ':' + name], cwd=ROOT)
        assert (ROOT / name).read_bytes() == raw, 'Source changed: ' + name
        pins[name] = digest(raw)
        return raw.decode('utf-8')

    def links(text, name):
        def replace(match):
            target = match.group(1)
            if urlsplit(target).scheme or target.startswith('#'):
                return match.group(0)
            path, separator, fragment = target.partition('#')
            resolved = (ROOT / name).parent.joinpath(path).resolve()
            relative = resolved.relative_to(ROOT)
            assert resolved.is_file(), str(relative)
            url = REPO + '/blob/' + commit + '/' + quote(relative.as_posix())
            if separator:
                url += '#' + fragment
            return '](' + url + ')'
        return re.sub(r'\]\(([^\s)]+)\)', replace, text)

    def section(title, name, anchor, stop=None):
        original = source(name)
        assert original.count(anchor) == 1, name
        selected = original.split(anchor, 1)[1] if title == 'Tóm tắt' else anchor + original.split(anchor, 1)[1]
        if stop:
            assert selected.count(stop) == 1
            selected = selected.split(stop, 1)[0]
        selections.append({'source': name, 'start_anchor': anchor,
                           'stop_anchor': stop, 'selected_sha256': digest(selected.encode())})
        selected = links(selected.strip(), name)
        return '\n\n# ' + title + '\n\n' + selected + '\n'

    header = '''---
title: "Chính sách suy luận trong SonicMaster"
subtitle: "Audit ghép cặp và giới hạn định vị lỗi vocal"
author: "SC203 — bản đọc nội bộ"
date: "19/11/2026"
documentclass: article
papersize: a4
fontsize: 11pt
geometry: margin=19mm
mainfont: Times New Roman
sansfont: Arial
monofont: Menlo
colorlinks: true
linkcolor: blue
urlcolor: blue
toc-title: "Mục lục"
header-includes:
  - \\usepackage{pdfpages}
  - \\emergencystretch=3em
  - \\AtBeginDocument{\\raggedright}
  - \\setlength{\\parskip}{0.35em}
---

**Bản đọc nội bộ, chưa phải bản nộp venue.** Đây là bản ghép các phần đã viết,
giữ kết quả và giới hạn của vòng nghiên cứu hiện hành. Đánh giá vẫn là
**NOT_READY_FOR_TARGET_SUBMISSION**. Localisation chưa đủ separator qua TRAIN;
test 60 chưa chạy và F8 trống. Bibliography ở cuối là bộ cốt lõi đã kiểm,
chưa phải danh mục đầy đủ.

Các liên kết bằng chứng được ghim vào snapshot nguồn bên dưới. PDF dùng lại hai
hình vector đã kiểm, không dựng lại hình hoặc tính metric/CI. R2/PDF mentor là
tài liệu riêng và không bị thay thế bởi bản đọc này.
'''
    text = header + '\nSnapshot nguồn: [`' + commit + '`](' + REPO + '/commit/' + commit + ').\n'
    text += section('Tóm tắt', 'docs/v29/PAPER_ABSTRACT_DRAFT.md',
                    '## Tóm tắt\n', '## Ghi chú biên tập\n')
    text += section('Mở đầu', 'docs/v29/PAPER_INTRO_DRAFT.md', '## Vấn đề và câu hỏi nghiên cứu\n')
    text += section('Phương pháp', 'docs/v29/PAPER_METHODS_DRAFT.md', '## Câu hỏi, đối chứng và đơn vị phân tích\n')
    text += section('Kết quả', 'docs/v28/PAPER_RESULTS_DRAFT.md', '## Đơn vị bằng chứng và miền áp dụng\n')
    text += section('Thảo luận', 'docs/v29/PAPER_DISCUSSION_DRAFT.md', '## Chính sách dừng là đối tượng can thiệp\n')
    text += '\n\n# Hình và phạm vi diễn giải\n'
    figure_specs = [('chunk_coverage', 'Sơ đồ coverage và support', 'docs/v29/CHUNK_COVERAGE_FIGURE.md'),
                    ('k_scale_effects', 'Sáu primary scale', 'docs/v29/K_SCALE_FIGURE.md')]
    for stem, title, name in figure_specs:
        original = source(name)
        body = '\n'.join(original.splitlines()[4:]).strip()
        text += '\n\n## ' + title + '\n\n' + links(body, name) + '\n\n'
        for suffix in ('.pdf', '.png'):
            path = 'docs/v29/figures/' + stem + suffix
            data = subprocess.check_output(['git', 'show', commit + ':' + path], cwd=ROOT)
            assert (ROOT / path).read_bytes() == data
            pins[path] = digest(data)
        text += '![' + title + '](figures/' + stem + '.png)\n'

    references = 'docs/v29/PAPER_REFERENCES.md'
    original = source(references)
    entries = []
    for line in original.splitlines():
        if not line.startswith('| ') or line.startswith('| Khóa |'):
            continue
        cells = [cell.strip() for cell in line.strip('|').split('|')]
        assert len(cells) == 3
        entries.append(cells)
    assert len(entries) == 17
    text += '\n\n# Trích dẫn cốt lõi và phạm vi đọc\n\n'
    text += 'Danh mục dưới giữ metadata và giới hạn đọc của từng entry đã kiểm; chưa là bibliography đầy đủ. '
    text += '[Nguồn và ghi chú biên tập](' + REPO + '/blob/' + commit + '/' + references + ').\n'
    for key, item, scope in entries:
        text += '\n## ' + key + '\n\n' + links(item + '\n\n' + scope, references) + '\n'
    text = text.rstrip() + '\n'
    OUT.write_text(text)

    # PDF embeds existing vector pages; Markdown retains image previews.
    render_text = text
    for stem, title, _ in figure_specs:
        image = '![' + title + '](figures/' + stem + '.png)'
        vector = '\\includepdf[pages=1,landscape=true,scale=0.94,pagecommand={}]{' + (ROOT / 'docs/v29/figures' / (stem + '.pdf')).as_posix() + '}'
        assert render_text.count(image) == 1
        render_text = render_text.replace(image, '\n```{=latex}\n' + vector + '\n```\n')
    render_input = QA / 'render.md'
    render_input.write_text(render_text)
    command = ['pandoc', str(render_input), '--from=markdown', '--pdf-engine=xelatex',
               '--table-of-contents', '--toc-depth=1', '--resource-path=' + str(ROOT / 'docs/v29'),
               '--verbose', '-o', str(PDF)]
    rendered = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    if (QA / 'render.log').exists():
        old = (QA / 'render.log').read_bytes()
        (QA / ('render-' + digest(old)[:12] + '.log')).write_bytes(old)
    (QA / 'render.log').write_text(rendered.stdout + rendered.stderr)
    if rendered.returncode:
        raise RuntimeError('PDF rendering failed; inspect ' + str(QA / 'render.log'))
    for name, expected in pins.items():
        assert digest((ROOT / name).read_bytes()) == expected
    receipt = {'utc': datetime.now(timezone.utc).isoformat(),
               'status': 'RENDERED_INTERNAL_READING_COPY_REVIEW_REQUIRED',
               'source_commit': commit, 'source_files': pins, 'section_selections': selections,
               'reference_entries': len(entries), 'renderer': str(Path(__file__).relative_to(ROOT)),
               'renderer_sha256': digest(Path(__file__).read_bytes()),
               'outputs': [{'path': str(p.relative_to(ROOT)), 'sha256': digest(p.read_bytes()),
                            'bytes': p.stat().st_size} for p in [OUT, PDF]],
               'scientific_compute_local': False, 'new_statistics': False,
               'figures_recomputed': False, 'source_prose_rewritten': False,
               'presentation_changes': ['assembled selected sections', 'rewrote local links to pinned GitHub URLs',
                                        'converted bibliography rows to paragraphs', 'embedded existing vector figure pages',
                                        'left-aligned prose to wrap dense numeric passages without changing their text']}
    path = ROOT / 'outputs/v29/provenance/paper_reading_copy_rendered.json'
    path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'receipt': str(path.relative_to(ROOT)), 'sources': len(pins),
                      'references': len(entries), 'pdf_bytes': PDF.stat().st_size}))


if __name__ == '__main__':
    main()
