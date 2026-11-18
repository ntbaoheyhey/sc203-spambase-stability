"""Render already verified Kaggle estimates; never compute metrics or intervals."""
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    out = Path('docs/v29/figures')
    out.mkdir(exist_ok=True)
    specs = [
        ('K1+', 'outputs/v28/provenance/k1plus_scale_verdict_verified.json', 'tail', 'S_on-S_off'),
        ('K2', 'outputs/v29/provenance/k2_scale_verdict_verified.json', 'whole', 'peak-hard'),
        ('K3', 'outputs/v29/provenance/k3_scale_verdict_verified.json', 'last3', 'Z646-B645'),
        ('K5', 'outputs/v28/provenance/k5_scale_verdict_verified.json', 'whole', 'R10-U10'),
    ]
    for item, path, contrast in [
        ('K7a', 'outputs/v29/provenance/k7_scale_verdict_verified.json', 'N10-L10'),
        ('K7b', 'outputs/v29/provenance/k7b_scale_verdict_verified.json', 'L_grid-W_grid'),
    ]:
        if Path(path).exists():
            specs.append((item, path, 'blend_mean', contrast))
    rows, pins = [], []
    for item, path, target, contrast in specs:
        proof = read(path)
        job = (proof.get('job') or proof['ref']).split('/')[-1].removeprefix('sc203-')
        folder = Path('outputs/v25/jobs') / job
        manifest = read(folder / 'manifest.json')
        result_path = folder / 'collected' / manifest['result_path']
        assert manifest['status'] == 'COMPLETE' and manifest['end_utc']
        assert sha(result_path) == proof['result_sha256']
        result = read(result_path)
        assert result['decision'] == proof['decision']
        if item == 'K5':
            # This historical receipt retains n/mean/CI, without per-row metadata.
            for alignment, metrics in proof['primary_scalars'].items():
                for metric, summary in metrics.items():
                    original = result['primary_scalars'][alignment]['whole'][metric]
                    assert summary == {key: original[key] for key in summary}
        else:
            assert result['primary_scalars'] == proof['primary_scalars']
        assert result['fad'] == proof['fad'] and result['runtime'] == proof['runtime']
        raw = proof['primary_scalars']['raw']
        primary = raw if item == 'K5' else raw[target]
        runtime = proof['runtime']['contrasts'][contrast] if item == 'K1+' else proof['runtime']['contrast']
        for metric, entry in [('pq', primary['pq']), ('visqol', primary['visqol']),
                              ('runtime', runtime['seconds']), ('fad', proof['fad']['raw'])]:
            assert entry['n'] == (64 if item == 'K1+' else 56)
            assert entry['mean'] is not None and len(entry['ci95']) == 2
            rows.append(dict(item=item, target=target, contrast=contrast,
                verdict=proof['decision']['verdict'], metric=metric, n=entry['n'],
                mean=entry['mean'], lower=entry['ci95'][0], upper=entry['ci95'][1],
                receipt=path, result_sha256=sha(result_path)))
        pins.append(dict(receipt=path, receipt_sha256=sha(path),
            result=str(result_path), result_sha256=sha(result_path)))
    table = out / 'k_scale_effects.csv'
    with table.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    renderer = Path('scripts/v29/render_k_scale_evidence.R')
    subprocess.run(['Rscript', str(renderer), str(table), str(out / 'k_scale_effects')], check=True)
    metadata = dict(utc=datetime.now(timezone.utc).isoformat(),
        status='RENDERED_EXISTING_VERIFIED_ESTIMATES', inputs=pins,
        items=[s[0] for s in specs], pending_items=[s for s in ['K7a', 'K7b'] if s not in [v[0] for v in specs]],
        renderer=[dict(path=str(p), sha256=sha(p)) for p in [Path(__file__), renderer]],
        outputs=[dict(path=str(p), sha256=sha(p), bytes=p.stat().st_size)
            for p in [table, *(out / ('k_scale_effects.' + ext) for ext in ['pdf', 'svg', 'png'])]],
        scientific_compute_local=False, new_statistics=False, bootstrap_recomputed=False,
        presentation_only=True, ci_scope='Pointwise paired source bootstrap; not multiplicity or continuation adjusted',
        comparability='Different locked cohorts and primary supports; no pooled estimate or cross-experiment test')
    receipt = Path('outputs/v29/provenance/k_scale_figure_rendered.json')
    receipt.write_text(json.dumps(metadata, indent=2) + '\n')
    print(json.dumps(dict(receipt=str(receipt), items=metadata['items'], pending=metadata['pending_items'])))


if __name__ == '__main__':
    main()
