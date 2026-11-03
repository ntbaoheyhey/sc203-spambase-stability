"""Read-only scan of directional claims; exit 1 when CI/Holm evidence is missing."""
import argparse
import json
from pathlib import Path

from msr_lab.report_checks import claim_scan


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', nargs='*', default=[Path('paper/main.tex')], type=Path)
    args = parser.parse_args(argv)
    findings = []
    for path in args.files:
        try:
            findings.extend(dict(file=path.as_posix(), **item) for item in claim_scan(path.read_text()))
        except (OSError, UnicodeError) as exc:
            findings.append(dict(file=path.as_posix(), reason=f'{type(exc).__name__}: unreadable input'))
    print(json.dumps(dict(pass_scan=not findings, findings=findings,
                         scope='Sentence-local numeric CI and Holm p; not proof of confirmation'),
                     indent=2, ensure_ascii=False))
    return 1 if findings else 0


if __name__ == '__main__':
    raise SystemExit(main())
