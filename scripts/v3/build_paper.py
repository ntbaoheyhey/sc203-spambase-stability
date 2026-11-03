"""Generate the current paper and a fresh Word report from preserved result CSVs."""
import argparse
import csv
import shutil
from datetime import datetime, timezone
from pathlib import Path

from msr_lab.paper import ROOT, STATUS, digest, documents, fact_rows, write_word
from msr_lab.publication import references, build_pdf
from msr_lab.provenance import run_directory, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', help='New results/v3 run directory; never overwrite an existing run')
    args = parser.parse_args()
    out = Path(args.out or 'results/v3/paper-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    if out.is_absolute() or '..' in out.parts or out.parts[:2] != ('results', 'v3'):
        parser.error('--out must be a fresh project-relative results/v3 directory')
    if Path.cwd().resolve() != ROOT.resolve():
        parser.error('Run from the repository root')
    outputs, provenance = documents()
    bibliography = references(ROOT, outputs['main.tex'], outputs['report.vi.md'])
    command = f'python scripts/v3/build_paper.py --out {out.as_posix()}'
    with run_directory(out, command, seed=203, kind='retrospective_paper_generation',
                       packages=['python-docx']) as record:
        for name, content in outputs.items():
            (out / name).write_text(content)
        write_word(outputs['report.vi.md'], out / 'Bao_cao_MSR.docx', bibliography['word_markdown'])
        shutil.copyfile(ROOT / 'refs.bib', out / 'refs.bib')
        shutil.copyfile(ROOT / 'templates/paper/style.tex', out / 'style.tex')
        (out / 'references.bib').write_text(bibliography['build_bib'])
        (out / 'references.vi.md').write_text(bibliography['word_markdown'])
        write_json(out / 'citations.json', bibliography)
        build = build_pdf(out)
        record.update(pdf_pages=build['pages'], build_tools=build['tool_versions'],
                      bibliography_sha256=bibliography['source_sha256'],
                      reading_log_sha256=bibliography['reading_log_sha256'])
        write_json(out / 'provenance.json', provenance)
        rows = fact_rows(provenance)
        with (out / 'paper_values.csv').open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        record.update(inference_executed=False, test_consumed=False, status_of_numbers=STATUS,
                      input_sha256=provenance['inputs'], source_seed_note='Inherited published analysis row, no new bootstrap')
    # This is a generated current-source view. Historical reports and run artifacts stay immutable.
    (ROOT / 'paper/main.tex').write_text(outputs['main.tex'])
    names = [*outputs, 'Bao_cao_MSR.docx', 'provenance.json', 'paper_values.csv', 'run.json']
    write_json(ROOT / 'paper/generated.json', dict(output_dir=out.as_posix(), status=STATUS,
                                                  artifacts={name: digest(out / name) for name in names}))
    print(f'Generated paper/main.tex and {out}/Bao_cao_MSR.docx; {STATUS}')


if __name__ == '__main__':
    main()
