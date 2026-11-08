"""Retain a never-executed syntax-error source as diagnostic evidence."""
import common as c


def main():
    ctx = c.launch('runtime-plan-syntax-reconciliation',
                   'scripts/v15/archive_runtime_plan_failure.py', device='local-record')
    source = c.Path('scripts/v15/estimate_full_analysis_runtime.py')
    successor = c.Path('scripts/v15/estimate_full_analysis_runtime_syntaxfix1.py')
    digest = c.sha(source)
    completed = c.OUT / 'full-analysis-runtime-plan.json'
    assert c.read(completed)['status'] == 'ESTIMATE_ONLY'
    assert c.read(c.OUT / 'full-analysis-runtime-plan-syntaxfix2-wrapper-result.json')['returncode'] == 0
    # The failed file never entered its main function; only the wrapper launched.
    launches = [c.read(path) for path in c.OUT.glob('*-launch.json')]
    assert not any(row.get('script') == str(source) for row in launches)
    archived = c.OUT / 'diagnostics/estimate_full_analysis_runtime.syntax-error.py.txt'
    archived.parent.mkdir(exist_ok=True)
    assert not archived.exists()
    source.rename(archived)
    assert c.sha(archived) == digest
    receipt = c.OUT / 'runtime-plan-syntax-reconciliation.json'
    c.put(receipt, {'utc': c.now(), 'original_path': str(source),
                    'original_bytes_preserved': c.artifact(archived),
                    'successor': c.artifact(successor), 'result': c.artifact(completed),
                    'failures': [c.artifact(c.OUT / (name + '-result.json')) for name in [
                        'full-analysis-runtime-plan-wrapper',
                        'full-analysis-runtime-plan-syntaxfix1-wrapper']],
                    'reason': 'First wrapper encountered a literal escaped-newline syntax error. '
                              'The first correction command also had a syntax error, so the second wrapper found no file. '
                              'The corrected file compiled before the third wrapper and the synthetic timing completed.',
                    'scientific_inference_or_scoring_repeated': False,
                    'source_rename_only': True, 'original_logs_preserved': True})
    c.record(ctx, 'v15_runtime_plan_syntax_reconciliation', [receipt, archived])
    print(receipt)


if __name__ == '__main__':
    main()
