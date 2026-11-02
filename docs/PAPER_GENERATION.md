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

The directional-claim scanner runs separately with `python scripts/v3/check_claims.py`
(default: `paper/main.tex`) or with explicit Markdown/LaTeX paths. It exits 1
for improve/hurt/help claims without a numeric CI and Holm-adjusted p in the
same sentence. It also rejects zero-crossing or opposite-direction CIs,
non-significant/invalid p-values and ambiguous multiple claims. A p-value from
another sentence or an unadjusted p cannot clear a claim. Wrapped prose is
supported. This conservative syntax check is not an endpoint, provenance or
song-independence validator: a syntactic PASS never authorizes confirmation.
The pilot uses unverified proxy groups and a retrospective Holm family; all
current prose therefore reports descriptive observations and remains exploratory.

The G/H audit is integrated with `scripts/final_check.py` through
`scripts/v3/check_paper.py`. H checks each reviewed disclosure in the actual
Abstract or Limitations section of both reports, plus CSV-sourced Abstract
means/counts, exploratory/underpowered labels and BLOCKED confirmation. It
requires G, Word equivalence and the claim scan to pass. The disclosure patterns
are a conservative regression guard for reviewed prose, not an automated truth
checker. Changing a reviewed sentence requires reviewing its check too. Tests
show that a numerically valid generated report still fails H when required
limitations are omitted or reversed. Numeric facts retain six decimals to meet
G's unchanged 1e-6 tolerance: the Abstract's -1.300534 and 0.135995 dB correspond
to approximately -1.30 and +0.136 dB, with 4/12 positive validation clips.

J remains pending publication/PDF/reviewer audits; G/H PASS does not imply
research completion, listening, or eligible data. Run the fast checker in an
isolated checkout: the legacy wrapper still rewrites its current rubric CSV,
and the original rubric file must stay unchanged.
