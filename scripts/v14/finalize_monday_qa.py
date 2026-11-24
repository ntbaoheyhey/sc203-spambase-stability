"""Verify the delivered brief against immutable tables; never rerun inference."""
from common import *
import argparse
import csv
import math
from pypdf import PdfReader

parser = argparse.ArgumentParser()
parser.add_argument('--write', action='store_true')
args = parser.parse_args()
ctx = launch('monday-qa-final', 'scripts/v14/finalize_monday_qa.py') if args.write else None
stop()
dest = DOCS / 'monday'
checks = []
registry = [json.loads(l) for p in ['registry/runs.jsonl', str(REGISTRY)]
            for l in Path(p).read_text().splitlines() if l]

def source(path):
    pin = artifact(path)
    pin['registry_run_ids'] = [r['run_id'] for r in registry
        if any(a == {k: pin[k] for k in ('path', 'sha256')}
               for a in r.get('artifacts', []) + r.get('metrics', []))]
    return pin

def check(name, passed, path, locator, **details):
    checks.append(dict(name=name, status='PASS' if passed else 'FAIL',
                       source=source(path), locator=locator, **details))

def rows(path):
    with Path(path).open() as stream:
        return list(csv.DictReader(stream))

def lookup(path, selector):
    matches = [r for r in rows(path) if all(r[k] == v for k, v in selector.items())]
    if len(matches) != 1:
        raise ValueError((path, selector, len(matches)))
    return matches[0]

report = (dest / 'BAO_CAO_THU_HAI.md').read_text()
summary = (dest / 'ONE_PAGE_SUMMARY.md').read_text()
pdfpath = Path('output/pdf/sc203_monday_v14_final.pdf')
reader = PdfReader(pdfpath)
pdftext = '\n'.join(p.extract_text() for p in reader.pages)
means = OUT / 'm4/means.csv'
noops = OUT / 'm4/noop-subgroups.csv'
metrics = ['mel_ssim', 'mr_stft', 'lsd', 'si_sdr', 'pq', 'fad_clap']

# Parse the delivered rows, not the generating code's temporary variables.
for target, text in [('BAO_CAO_THU_HAI.md', report), ('ONE_PAGE_SUMMARY.md', summary)]:
    for metric in metrics:
        label = metric + (' **P13 FAIL**' if metric == 'fad_clap' else '')
        delivered = [line.strip('|').split('|') for line in text.splitlines()
                     if line.startswith('|' + label + '|') and len(line.strip('|').split('|')) == 4]
        for col, (dataset, method) in enumerate([('v5-64', 'Copy'),
                 ('v5-64', 'SonicMaster'), ('M3-pilot', 'M3_selected_OOF')], 1):
            selector = dict(dataset=dataset, method=method, metric=metric)
            raw = lookup(means, selector)['mean']
            expected = format(float(raw), '.4f')
            actual = delivered[0][col] if len(delivered) == 1 else None
            check(target + ':' + metric + ':' + method, actual == expected,
                  means, selector, field='mean', raw=raw, displayed=actual,
                  delivered_file=str(dest / target))
            if target == 'BAO_CAO_THU_HAI.md':
                check('PDF:' + metric + ':' + method,
                      expected in reader.pages[1].extract_text(), means, selector,
                      displayed=expected, delivered_file=str(pdfpath))

for metric in metrics[:-1]:
    selector = dict(dataset='v5-64', group='all', metric=metric)
    row = lookup(noops, selector)
    expected = f"|{metric}|{row['copy_wins']}/{row['n_sources']}|[{float(row['prob_ci_low']):.4f}; {float(row['prob_ci_high']):.4f}]|"
    check('No-op:' + metric, expected in report, noops, selector,
          fields=['copy_wins', 'n_sources', 'prob_ci_low', 'prob_ci_high'],
          displayed=expected)

# Re-evaluate all build-time constants from current source bytes.
build = read(OUT / 'monday-build-receipt.json')
for old in build['checks']:
    p = Path(old['source']['path'])
    if old['kind'] == 'narrative_constant':
        actual = read(p)
        for key in old['locator'].split('.'):
            actual = actual[key]
        check(old['name'], actual == old['expected'], p, old['locator'],
              expected=old['expected'], actual=actual)
    check('Original source pin:' + str(p), sha(p) == old['source']['sha256'],
          p, 'sha256 from immutable build receipt')

# Every plotted CSV row is checked against the source or an explicit ledger sum.
manifest = read(dest / 'FIGURE_MANIFEST.json')
figure_rows = 0
for fig in manifest['figures']:
    for pin in [fig['csv'], fig['png'], *fig['sources']]:
        check(fig['name'] + ':hash:' + pin['path'], sha(pin['path']) == pin['sha256'],
              pin['path'], 'FIGURE_MANIFEST.sha256')
    data = rows(fig['csv']['path'])
    original = fig['sources'][0]['path']
    if fig['name'] == '06_gpu_ledger':
        entries = [json.loads(l) for l in Path(original).read_text().splitlines() if l]
        totals = {'aajayagh': 0., 'lquangnhtt': 0.}
        check('Ledger row count', len(entries) == len(data), original, 'all records')
        for i, (entry, row) in enumerate(zip(entries, data), 1):
            totals[entry['account']] += entry['t4_hours']
            expected = dict(record_index=i, entry_id=entry['entry_id'],
                recorded_utc=entry['utc'], account=entry['account'],
                t4_hours=entry['t4_hours'], aajayagh_cumulative=totals['aajayagh'],
                lquangnhtt_cumulative=totals['lquangnhtt'], total=sum(totals.values()))
            check('Ledger figure row ' + str(i), row == {k: str(v) for k, v in expected.items()},
                  original, {'entry_id': entry['entry_id']}, displayed=row)
    else:
        expected = rows(original)
        if fig['name'] == '02_blend':
            expected = [r for r in expected if r['dataset'] == 'v5-64' and r['method'] != 'Target_oracle']
        elif fig['name'] == '03_noop':
            expected = [r for r in expected if r['group'] == 'all']
        elif fig['name'] == '04_importance':
            expected = [r for r in expected if r['scope'] == 'SonicMaster']
        check(fig['name'] + ':all CSV cells', data == expected, original,
              'exact ordered rows after declared figure filter', rows=len(data),
              numeric_cells=sum(1 for r in data for v in r.values()
                                if re.fullmatch(r'[-+\d.eE]+', v or '')))
    figure_rows += len(data)

def constant(name, path, locator, expected, displayed=None):
    actual = read(path)
    for key in locator.split('.'):
        actual = actual[key]
    check(name, actual == expected, path, locator, actual=actual,
          expected=expected, displayed=displayed)

constant('474-source target', 'outputs/v11_20261107T134644Z/split-final.json', 'cohort', 474)
constant('Unscored test size', 'outputs/v11_20261107T134644Z/split-final.json', 'counts.test', 83)
constant('M3 HPO trials', V12 / 'pilot-hpo.json', 'n_trials', 150)
constant('Inherited FLAC identity count', V12 / 'continuation-20261107T151020Z/audio-identity-repair1/audio-identity-audit.json', 'files_checked', 948)
constant('CPU equivalence completed', OUT / 'routes-final-cpu.json', 'equivalence_complete', 2)
constant('CPU equivalence required', OUT / 'routes-final-cpu.json', 'equivalence_required', 8)
constant('CPU full wall cap', OUT / 'routes-final-cpu.json', 'cap_hours', 14)
constant('No new GPU', OUT / 'routes-final-cpu.json', 'gpu_submissions_new', 0)
constant('CLAP repetitions', OUT / 'clap-diagnosis-v2/result.json', 'repetitions', 3)
constant('CLAP locked threshold', OUT / 'clap-diagnosis-v2/result.json', 'tolerance', 1e-4)
constant('CLAP failure retained', OUT / 'clap-diagnosis-v2/result.json', 'P13', 'FAIL')
constant('Near-duplicate sources', OUT / 'near-duplicates/report.json', 'distinct_sources', 538)
constant('Near-duplicate flags', OUT / 'near-duplicates/report.json', 'flagged_pairs', 0)
constant('T4 cumulative cap', OUT / 'ledger-plan.json', 'cap', 60)
constant('T4 submission gate', OUT / 'ledger-plan.json', 'gate', 58)
near = read(OUT / 'near-duplicates/report.json')
upload = read(OUT / 'new-private-s1/upload-result.json')
check('Blob upload HTTP200, not dataset completion',
      any(r['operation'] == 'upload_bytes' and r['http_status'] == 200 for r in upload['http_requests'])
      and upload['status'] == 'blocked' and upload['error_type'] == 'TypeError',
      OUT / 'new-private-s1/upload-result.json', 'http_requests/status/error_type')
check('Eight candidates', len(near['candidate_pairs']) == 8, OUT / 'near-duplicates/report.json', 'len(candidate_pairs)')
estimate = read(OUT / 'routes-final-cpu.json')['estimate_hours']
check('CPU estimate rounded', format(estimate, '.3f') == '26.937' and '26,937' in report,
      OUT / 'routes-final-cpu.json', 'estimate_hours', displayed='26,937')
ledger = read(OUT / 'ledger-plan.json')
for account, displayed in [('aajayagh', '22,236672'), ('lquangnhtt', '1,456868')]:
    check('Compute:' + account, format(ledger['by_account'][account], '.6f').replace('.', ',') == displayed
          and displayed in report, OUT / 'ledger-plan.json', 'by_account.' + account, displayed=displayed)
check('Compute total rounded', format(ledger['total_t4_hours'], '.6f').replace('.', ',') == '23,693540'
      and '23,693540' in report, OUT / 'ledger-plan.json', 'total_t4_hours')

for name, path, needle in [
    ('F1 zero qualified', 'docs/v8/TA_EVIDENCE.md', '0/48 cấu hình đủ điều kiện'),
    ('PQ practical threshold', 'docs/v12/PREREG_v12.md', 'PQ practical=.10'),
    ('Listening planned size, not observed', 'docs/v14/LISTENING_DESIGN.md', '36'),
    ('Listening planned clips', 'docs/v14/LISTENING_DESIGN.md', '24'),
    ('Six-week plan, not elapsed runtime', 'docs/v14/PAPER_ROADMAP.md', 'Kế hoạch sáu tuần'),
    ('ICASSP deadline caveat', 'docs/v14/PAPER_ROADMAP.md', '23/09/2026'),
    ('M4 rubric', 'docs/v14/DIRECTIONS_v14.md', '|M4|3|3|3|1|3|2|3|18|'),
    ('M3 rubric', 'docs/v14/DIRECTIONS_v14.md', '|M3|3|1|2|1|3|1|2|13|'),
]:
    check(name, needle in Path(path).read_text(), path, 'literal evidence: ' + needle,
          scope='Inherited fact or planning assumption as explicitly labelled in report')

lit = read(OUT / 'literature/reviewed.json')
check('Literature count independently derived', len(lit['sources']) == lit['count'] == 32,
      OUT / 'literature/reviewed.json', 'len(sources)')
check('Recent literature count independently derived',
      sum(2024 <= s['year'] <= 2026 for s in lit['sources']) == lit['recent_count'] == 22,
      OUT / 'literature/reviewed.json', 'sources[].year in 2024..2026')
for i, s in enumerate(lit['sources'], 1):
    for key in ['source_receipt', 'metadata_receipt']:
        p = s[key]
        if p is None and key == 'metadata_receipt':
            continue  # Direct official sources need no separate metadata service.
        check('Literature:' + str(i) + ':' + key, sha(p['path']) == p['sha256'], p['path'], 'sha256')
for topic in range(1, 11):
    check('Literature topic ' + str(topic), sum(topic in s['topics'] for s in lit['sources']) >= 2,
          OUT / 'literature/reviewed.json', 'sources[].topics', topic=topic)

fad = read(OUT / 'fad-stability/result.json')
ind = read(OUT / 'independent-m4/result.json')
check('Independent FAD arithmetic', fad['failures'] == 0 and fad['fraction'] >= .05,
      OUT / 'fad-stability/result.json', 'failures/fraction', scope='Arithmetic only; CLAP P13 remains FAIL')
check('Independent M4 arithmetic', ind['status'] == 'PASS' and
      all(c['passed'] for c in ind['aggregate_checks'] + ind['FAD_checks']),
      OUT / 'independent-m4/result.json', 'all checks[].passed', scope='Cached statistics only')
logpath = OUT / 'full-tests-fixture-fix.redacted.log'
check('Existing full test suite', '299 passed, 1 warning' in logpath.read_text(), logpath, 'pytest summary')
prereg = read(OUT / 'prereg-commit.json')
for p, expected in read(OUT / 'resume-20261107T165821Z.json')['locks'].items():
    check('Locked file:' + p, sha(p) == expected, p, 'resume receipt SHA256')

check('Six PDF pages', len(reader.pages) == 6, pdfpath, 'page count')
check('Six explicit source sections', report.count('<!-- PAGEBREAK -->') == 5, dest / 'BAO_CAO_THU_HAI.md', 'page breaks')
check('Nine-slide outline', len(re.findall(r'^## Slide \d+:', (dest / 'SLIDES_OUTLINE.md').read_text(), re.M)) == 9,
      dest / 'SLIDES_OUTLINE.md', 'slide headings')
check('Six figures', len(manifest['figures']) == 6, dest / 'FIGURE_MANIFEST.json', 'figures')
receipt = read(OUT / 'monday-pdf-final-receipt.json')
for key in ['source', 'pdf']:
    p = receipt[key]
    check('PDF render input pin:' + key, sha(p['path']) == p['sha256'], p['path'], 'render receipt SHA256')
for i, page in enumerate(reader.pages, 1):
    text = page.extract_text()
    check('PDF page ' + str(i) + ' text', len(text) > 500 and '\ufffd' not in text and 'R2 chưa hoàn tất' in text,
          pdfpath, 'page ' + str(i), chars=len(text))

visual = {'status': 'PASS', 'method': 'Assistant visually inspected each of six rendered pages and all six figures; revised frontier/no-op inspected separately.',
          'reviewed_pdf': artifact(pdfpath), 'page_renders': [artifact(OUT / f'local-only/pdf-final-review/page-{i}.png') for i in range(1, 7)],
          'findings': 'Vietnamese glyphs, tables, chart labels, margins and page numbers readable; no clipping/overlap observed. Page images retained locally.'}
result = dict(utc=now(), status='PASS' if all(c['status'] == 'PASS' for c in checks) else 'FAIL',
              scope='Final delivered report/summary tables, all figure CSV cells, narrative experimental constants and labelled plans. File/version/citation identifiers and section numbering are not experimental measurements.',
              check_count=len(checks), pass_count=sum(c['status'] == 'PASS' for c in checks),
              fail_count=sum(c['status'] == 'FAIL' for c in checks), figure_csv_rows=figure_rows,
              checks=checks, visual_review=visual,
              science_status={'CLAP_P13': 'FAIL', 'R2': 'BLOCKED', 'test83_scored': False,
                              'listening': 'DESIGN_ONLY', 'method_improvement': 'NOT_ESTABLISHED'},
              deliverables=[artifact(p) for p in [dest / 'BAO_CAO_THU_HAI.md', dest / 'ONE_PAGE_SUMMARY.md',
                            dest / 'SLIDES_OUTLINE.md', dest / 'FIGURE_MANIFEST.json', pdfpath]])
if args.write:
    put(dest / 'QA_CHECK.json', result)
    put(OUT / 'monday-visual-qa.json', visual)
    record(ctx, 'v14_monday_final_qa', [dest / 'QA_CHECK.json', OUT / 'monday-visual-qa.json'], status=result['status'])
print(json.dumps({k: result[k] for k in ['status', 'check_count', 'pass_count', 'fail_count', 'figure_csv_rows']}))
for c in checks:
    if c['status'] != 'PASS':
        print(json.dumps(c, ensure_ascii=False))
raise SystemExit(result['fail_count'] > 0)
