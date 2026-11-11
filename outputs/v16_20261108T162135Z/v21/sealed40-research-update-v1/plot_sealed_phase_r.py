"""Plot a complete sealed Phase R analysis, irrespective of its scientific branch."""
import argparse
import hashlib
import json
from pathlib import Path


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def validate(audit_path, result_path):
    audit = json.loads(Path(audit_path).read_text())
    result = json.loads(Path(result_path).read_text())
    assert audit['status'] == 'PASS' and result['status'] == 'COMPLETE'
    assert result['scientific_label'] == 'TRAIN_ONLY_EXPLORATORY_CAUSAL_ABLATION'
    assert len(set(result['sources'])) == len(result['sources']) == audit['sources'] >= 40
    assert audit['manifest_sha256'] == result['manifest_sha256']
    for name in ('duplicate_source_shards', 'duplicate_record_keys', 'missing_records',
                 'fresh_test_samples', 'r7_hash_mismatches', 'duplicate_new_metric_requests',
                 'pending_metric_intents'):
        assert audit[name] == 0, name
    pins = {(p['path'], p['sha256']) for p in audit['evidence']}
    assert pins and pins == {(p['path'], p['sha256']) for p in result['evidence']}
    for path, expected in pins:
        assert digest(path) == expected, 'Sealed result changed: '+path
    for path in (audit_path, result_path):
        import subprocess
        assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == Path(path).read_bytes()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit', required=True, type=Path)
    parser.add_argument('--result', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = validate(args.audit, args.result)
    args.output.mkdir(parents=True, exist_ok=False)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows = result['row_table']
    selected = ['R0', 'R2', 'R5', 'R6', 'R7']
    labels = ['Clean C', 'Clean codec Cv', 'Degraded X', 'Input codec V', 'Restored S']
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), layout='constrained')
    for ax, metric, label, color in zip(axes, ['ssim', 'visqol'],
            ['Mel-SSIM vs C', 'ViSQOLAudio vs C'], ['#22577A', '#A34B24']):
        for index, row in enumerate(selected):
            value = rows[row][metric]
            ax.vlines(index, value['ci_low'], value['ci_high'], color=color, linewidth=2)
            ax.scatter(index, value['mean'], s=38, color=color, zorder=3)
        ax.set_xticks(range(len(selected)), labels, rotation=25, ha='right')
        ax.set_ylabel(label)
        ax.grid(axis='y', alpha=.2)
        ax.spines[['top', 'right']].set_visible(False)
    fig.suptitle(f"Official train: {len(result['sources'])} sources; 95% source-bootstrap intervals")
    for extension in ('svg', 'png'):
        fig.savefig(args.output/('fidelity-and-visqol.'+extension), dpi=180)
    plt.close(fig)
    codecs = [r for r in rows if r.startswith('codec:')]
    assert len(codecs) == 3
    selected = ['R2'] + sorted(codecs)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), layout='constrained')
    for ax, metric, label in zip(axes, ['ssim', 'visqol'], ['Mel-SSIM vs C', 'ViSQOLAudio vs C']):
        for index, row in enumerate(selected):
            value = rows[row][metric]
            ax.vlines(index, value['ci_low'], value['ci_high'], color='#22577A', linewidth=2)
            ax.scatter(index, value['mean'], color='#22577A', s=38)
        ax.set_xticks(range(len(selected)), ['Oobleck']+[r.split(':', 1)[1] for r in sorted(codecs)])
        ax.set_ylabel(label)
        ax.grid(axis='y', alpha=.2)
        ax.spines[['top', 'right']].set_visible(False)
    fig.suptitle('Descriptive clean reconstruction; no claim of latent compatibility')
    for extension in ('svg', 'png'):
        fig.savefig(args.output/('codec-comparison.'+extension), dpi=180)
    plt.close(fig)
    receipt = dict(status='COMPLETE_SEALED_TRAIN_FIGURES',
        audit=dict(path=str(args.audit), sha256=digest(args.audit)),
        analysis=dict(path=str(args.result), sha256=digest(args.result)),
        sources=len(result['sources']), metric_calls=0, new_analysis_calls=0,
        test_results_read=False, branch=result['decision_branch'],
        files=[dict(path=str(p), sha256=digest(p)) for p in sorted(args.output.iterdir())])
    with (args.output/'receipt.json').open('x') as stream:
        json.dump(receipt, stream, indent=2)
        stream.write('\n')


if __name__ == '__main__':
    main()
