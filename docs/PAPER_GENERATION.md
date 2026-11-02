# CSV-backed paper and Word generation

Run from the repository root in the locked Python environment:

```sh
make paper PYTHON=python PAPER_OUT=results/v3/<fresh-paper-id>
python scripts/v3/check_paper.py
```

`PAPER_OUT` is optional; the default creates an exclusive timestamped directory.
Existing output directories are rejected. The command does no inference, training,
parameter selection, bootstrap rerun, or test receipt consumption. It reads
historical CSVs only. The inherited seed 203 selects the already-published
retrospective summary, not a new or tuned analysis.

The current source is `paper/main.tex`. `paper/generated.json` points to the
fresh run containing the identical source, `report.vi.md`, `Bao_cao_MSR.docx`,
`paper_values.csv`, `provenance.json`, and `run.json`. Old `report/` documents
and all pre-existing result CSV/WAV files are historical artifacts, preserved
byte-for-byte. They are not silently relabelled as the current generated report.
The standalone literature note `paper/related_work.md` is not included in this
numerical report; publication integration and citation/build review remain open.

Edit prose in `templates/paper/main.tex.in` and `report.vi.md.in`; all numeric
content, including digits in dataset labels, must use registered placeholders.
Formatting dimensions live separately in `templates/paper/style.tex`.
These are typesetting parameters, not measured or claimed research numbers.
The main source contains no manually entered numeric literal, date, section
number, or embedded numeric formatting option. Tables are expanded inline,
so the ledger covers every numerical token in `paper/main.tex`.

`src/msr_lab/paper.py` declares each source CSV, exact row selector, column,
display precision, historical producer/reproduction command, and exploratory
status. The ledger records actual source row numbers, SHA256, original decimal
values and output character spans. Decimal rounding is checked against the
fixed absolute tolerance 1e-6. The audit reconstructs the ledger and reports
from the current CSVs, rather than trusting saved hashes or a self-reported PASS.
It checks LaTeX, Markdown, every Word paragraph/table cell, extra Word text,
the exported value CSV, completed generator receipt and artifact hashes.

The Word content is checked semantically because DOCX ZIP timestamps are not
deterministic. All science text and tables must match the generated Vietnamese
text exactly; updating only a pointer or ledger cannot hide altered values.
Generation uses the pinned `python-docx` package from `environment.lock`.

The directional-claim scanner is deliberately conservative for this exploratory
report: assertions such as “improves”, “hurts”, or “cải thiện” fail, even if a
p-value is appended. The displayed bootstrap intervals use unverified proxy
groups and the historical Holm family, so they cannot license confirmatory
song-level claims. Future supported confirmatory claims require a validator
for matched endpoints, verified songs, intervals and adjusted p-values before
the scanner can accept them. No rubric threshold is changed.

The G audit is integrated with `scripts/final_check.py` through
`scripts/v3/check_paper.py`. H and J are deliberately pending their own
limitations/publication/reviewer audits; numeric PASS does not imply research
completion, a successful PDF build, listening, or eligible data. Run the fast
checker in an isolated checkout: the legacy wrapper still rewrites its current
rubric CSV, and the original rubric file must stay unchanged.
