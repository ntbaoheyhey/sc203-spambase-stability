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
Related-work prose is integrated into both report templates. The longer
`paper/related_work.md` remains a separate literature note. Both reports cite
the same verified keys from `refs.bib` and `docs/LIT_LOG.md`.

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

J remains pending an authoritative page cap; the completed internal hostile reviews and
finding dispositions are in [SELF_REVIEW.md](SELF_REVIEW.md). G/H PASS does not imply
research completion, listening, or eligible data. Run the fast checker in an
isolated checkout: the legacy wrapper still rewrites its current rubric CSV,
and the original rubric file must stay unchanged.

## LaTeX build and citation audit

`make paper` now builds `main.pdf` inside the new run directory using
`pdflatex`, `bibtex`, then two more `pdflatex` passes (shell escape disabled).
Install a TeX distribution with the standard article, geometry, booktabs,
lmodern and hyperref packages, plus Poppler (`pdfinfo`, `pdftoppm`). The
repository's Python requirements remain in `environment.lock`. The build
records the actual TeX/BibTeX versions in `build.json`, not a guessed runtime.
No network download occurs during generation.

Every compiler pass is retained as `build-*.log`; the final compiler log,
BibTeX log, PDF metadata, file hashes and actual page count are recorded.
Compiler failure or unresolved references abort generation without updating
the current pointer. Existing output directories are refused. `main.tex`,
`style.tex`, `refs.bib` and derived `references.bib` are bundled together, so
the fresh directory can be compiled independently of the repository layout.
The derived bibliography only adds URL notes from the existing source; it
does not invent metadata or references.

`references.vi.md` supplies the Word reference section. Citation keys in the
LaTeX and Vietnamese source must match exactly and resolve to the bibliography
and reading log. The Markdown dialect uses `[cite:key]`; Word renders it as
`[key]`, matching the labels in its reference list. Dates, reference titles
and URL digits are bibliographic metadata, verified independently against
`refs.bib`; they are not experimental measurements. All scientific numeric
tokens retain the unchanged CSV provenance and tolerance checks.

`check_paper.py` reports J subchecks under `publication`: actual PDF build,
citations, page count and hash-bound all-page visual QA. It does not infer
visual quality from a successful build. `paper/visual_qa.json` can point to a
review receipt in a fresh result directory; rebuilding makes an old review
stale unless it binds both current artifact hashes.

**Page-limit blocker:** the checked-in `docs/RUBRIC.md` has no numeric page
limit, and no megaprompt file is available in this repository. A measured
page count is therefore reported with `page_limit=null`; page compliance and
aggregate J stay unpassed. The rubric is not edited or relaxed. A human must
supply the authoritative limit and whether references/appendices count.
See `docs/BLOCKERS.md`; its existing exact human action is unchanged. T014 completed
the internal hostile reviews in `docs/SELF_REVIEW.md`. The current publication
checker still conservatively hard-codes `self_review_pass=false`; it does not
validate review contents. Manual review acceptance is recorded separately, and
neither this document nor the review upgrades aggregate J to PASS.

Compiler logs are exported with host/runtime prefixes replaced by placeholders
and trailing whitespace normalized. `build.json` records raw and exported
SHA256 for each log; untouched raw logs remain in ignored `.qa/paper-build-raw/`.
This is a portable log export, not a change to any measured result. Disposable
LaTeX `.aux`/`.out` files remain local. Previous build candidates are preserved
locally when their raw logs cannot pass the tracked-path audit.
