"""Copy verified Kaggle estimates and decisions into Markdown, without statistics."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


JOBS = {
    'h1': ('v30-h1-aggregate-r1', 'COMPLETE_H1_AGGREGATE', 64),
    'h2': ('v30-h2-length-aggregate-r1', 'COMPLETE_H2_LENGTH_AGGREGATE', 16),
    'h3-audiosr': ('v30-h3-audiosr-aggregate-r1', 'COMPLETE_H3_MODEL_AGGREGATE', 16),
    'h3-resemble': ('v30-h3-resemble-aggregate-r1', 'COMPLETE_H3_MODEL_AGGREGATE', 16),
    'h3-apollo': ('v30-h3-apollo-aggregate-r1', 'COMPLETE_H3_MODEL_AGGREGATE', 16),
    'h3': ('v30-h3-summary-r1', 'COMPLETE_H3_SUMMARY', 16),
    'h4': ('v30-h4-aggregate-r1', 'COMPLETE_H4_AGGREGATE', 16),
    'h7': ('v30-h7-aggregate-r1', 'COMPLETE_H7_AGGREGATE', 64),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    def reject_constant(value):
        raise ValueError('Nonfinite JSON constant: ' + value)
    return json.loads(Path(path).read_text(), parse_constant=reject_constant)


def cell(value):
    if value is None:
        return 'NA'
    if isinstance(value, (list, dict, bool)):
        value = json.dumps(value, ensure_ascii=False, allow_nan=False)
    return str(value).replace('|', '\\|').replace('\n', ' ')


def estimates(value, prefix=()):
    if isinstance(value, dict):
        if 'mean' in value and 'ci95' in value:
            yield prefix, value
        else:
            for key, child in value.items():
                yield from estimates(child, (*prefix, str(key)))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from estimates(child, (*prefix, str(index)))


def table(lines, label, value):
    rows = list(estimates(value))
    if not rows:
        return
    lines += [f'## {label}', '',
        '| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |',
        '|---|---:|---:|---|---|---|---|']
    for path, row in rows:
        values = ['/'.join(path), row.get('n'), row.get('mean'), row.get('ci95'),
            row.get('ci_adjusted'), row.get('missing_ids', []), row.get('status')]
        lines.append('| ' + ' | '.join(cell(v) for v in values) + ' |')
    lines.append('')


def copied_json(lines, title, value):
    lines += [f'## {title}', '', '```json',
        json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), '```', '']


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('track', choices=JOBS)
    args = parser.parse_args(); job, status, n_sources = JOBS[args.track]
    folder = Path('outputs/v25/jobs') / job
    manifest = read(folder / 'manifest.json')
    proof_path = Path('outputs/v30/provenance') / (job + '_verified.json')
    proof = read(proof_path)
    result_path = folder / 'collected' / manifest['result_path']
    result = read(result_path)
    receipt_path = Path('outputs/v30/provenance') / (args.track + '_report_rendered.json')
    assert not receipt_path.exists(), 'Report already rendered; do not rerun without new authority'
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc'] and manifest['private_verified']
    assert proof['job'] == job and proof['kernel_ref'] == manifest['kernel_ref']
    assert proof['result_sha256'] == sha(result_path)
    assert sha(folder / 'run.py') == manifest['script_sha256']
    assert result['status'] == status and result['n_sources'] == n_sources
    assert result['source_ids'] == manifest['source_ids']
    assert len(result['source_ids']) == len(set(result['source_ids'])) == n_sources
    assert result['official_split'] == 'train'
    assert result.get('test_accessed', result.get('fresh_test_accessed')) is False
    cohort = Path('outputs/v30/cohorts') / ('h4_train16.json' if args.track == 'h4' else 'h3_train16.json')
    if args.track in ['h1', 'h2', 'h7']:
        cohort = Path('outputs/v26/cohorts/k1plus_train64.json')
    assert result['cohort_sha256'] == sha(cohort)
    assert result['source_ids'] == read(cohort)['source_ids'][:n_sources]
    prereg = Path('docs/v30/prereg') / (args.track.split('-')[0].upper() + '.md')
    assert result['prereg_sha256'] == sha(prereg)
    aggregate_rows = result['models'].values() if args.track == 'h3' else [result]
    for item in aggregate_rows:
        assert item['seed'] == 20261119 and item['bootstrap_draws'] == 10000
        assert item['source_ids'] == result['source_ids']
    pins = {pin['path']: pin['sha256'] for pin in manifest['outputs']}
    assert pins[str(result_path)] == sha(result_path)
    now = datetime.now(timezone.utc).isoformat()
    target = Path('docs/v30/results') / (args.track.upper() + '_AGGREGATE.md')
    assert not target.exists()
    decision_keys = ['verdict', 'incremental', 'upstream_fix', 'decisions', 'control_pass',
        'new_redundant_length_wins', 'primary_family_size', 'adjusted_quantiles',
        'coverage_complete', 'improvement_sign', 'primary_verdicts_changed']
    decisions = {key: result[key] for key in decision_keys if key in result}
    if args.track == 'h3':
        decisions['models'] = {name: {key: row[key] for key in ['verdict', 'decisions']}
            for name, row in result['models'].items()}
    lines = [f'# {args.track.upper()} — bảng aggregate Kaggle đã verified', '',
        f'Render {now}. Các số và quyết định dưới đây được sao chép từ result đã verified; '
        'không tính lại CI, metric, bootstrap hoặc verdict trên Mac.', '',
        f'[Result gốc](../../../{result_path}) · [Proof](../../../{proof_path}) · '
        f'[Prereg](../prereg/{prereg.name}).', '',
        f'Result SHA256 `{sha(result_path)}`; ref `{manifest["kernel_ref"]}`; '
        f'cohort `{result["cohort_sha256"]}`; n={n_sources} TRAIN tái dùng. '
        '10000 draws/seed20261119 giữ theo worker. Không official test hoặc listening.', '']
    copied_json(lines, 'Quyết định từ worker, không diễn giải lại gate', decisions)
    blocks = result['models'] if args.track == 'h3' else {args.track: result}
    for name, block in blocks.items():
        for key in ['contrasts', 'fad', 'whole_tradeoffs', 'runtime', 'per_arm']:
            if key in block:
                table(lines, name + ' / ' + key, block[key])
        for key in ['runtime_hardware', 'model_load_s', 'runtime_records', 'limitations']:
            if key in block:
                copied_json(lines, name + ' / ' + key, block[key])
        if 'runtime' in block:
            copied_json(lines, name + ' / runtime đầy đủ và phạm vi', block['runtime'])
    for filename in ['missing.json', 'concordance.json']:
        path = result_path.parent / filename
        if path.exists():
            assert pins[str(path)] == sha(path)
            copied_json(lines, filename + ' từ worker', read(path))
    if args.track == 'h4':
        lines += ['H4 chỉ sensitivity có điều kiện pad×carry. Không WIN, cell selection, '
            'baseline speedup hoặc phân rã toàn bộ hiệu ứng K1+.', '']
    if args.track == 'h7':
        lines += ['H7 chỉ secondary, có energy matching/DTW nội bộ. Concordance không sửa '
            'verdict primary và không xác nhận perceptual quality.', '']
    if args.track == 'h1':
        lines += ['PR5 giữ credit clock fix upstream, final unused carry và thiếu hardware pin '
            'của baseline. Structural alias không là equivalence test hoặc incremental gain.', '']
    target.parent.mkdir(exist_ok=True)
    target.write_text('\n'.join(lines))
    receipt = dict(utc=now, status='RENDERED_VERIFIED_KAGGLE_AGGREGATE', job=job,
        result_path=str(result_path), result_sha256=sha(result_path), proof_sha256=sha(proof_path),
        report_path=str(target), report_sha256=sha(target), source_script_sha256=sha(__file__),
        model_calls_local=0, metric_calls_local=0, bootstrap_calls_local=0,
        decisions_recomputed_local=False)
    receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
