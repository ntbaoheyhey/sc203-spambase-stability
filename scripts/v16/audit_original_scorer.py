"""Trace the exact run1400 scorer without rerunning or altering any metric."""
from common import *
import ast
import base64
import zlib


def main():
    ctx = launch('audit-original-scorer', 'scripts/v16/audit_original_scorer.py',
                 parameters={'read_only': True, 'new_methods_scored': False})
    dest = OUT/'original-scorer-audit'; dest.mkdir()
    source = OUT/'local-only/run1400-code/kernel-source.txt'
    bundle = None
    for node in ast.parse(source.read_text()).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and
                t.id == 'SCORER_BUNDLE' for t in node.targets):
            bundle = json.loads(zlib.decompress(base64.b64decode(ast.literal_eval(node.value))))
    assert bundle is not None
    results = []
    for name in ['extract_kl_ssim_mass.py', 'evaluate_control_multiple_degs_mass.py']:
        local = Path('vendor/sonicmaster/evaluation')/name
        def function_asts(text):
            return {n.name: ast.dump(n, include_attributes=False)
                    for n in ast.parse(text).body if isinstance(n, ast.FunctionDef)}
        a, b = function_asts(bundle[name]), function_asts(local.read_text())
        results.append(dict(name=name, embedded_sha256=hashlib.sha256(bundle[name].encode()).hexdigest(),
            local=artifact(local), function_names=sorted(a), all_function_asts_equal=a == b))
    wrapper = bundle['run_audit.py']
    assert "mel['get_log_mel'](str(p))" in wrapper
    assert "mel['compute_kl'](mels[branch],mels['clean'])*1000" in wrapper
    assert "no gain/lag alignment" in wrapper
    provenance = [read(OUT/f'local-only/run1400_handoff_light/raw_metrics/shard{k}/provenance.json')
                  for k in range(1, 5)]
    parity = read(OUT/'local-only/kaggle-cpu-parity-collected-v2/parity50/result.json')
    result = dict(utc=now(), status='SOURCE_TRACE_COMPLETE_PARITY_STILL_FAIL',
        kernel_source=artifact(source), metrics=results,
        wrapper_sha256=hashlib.sha256(wrapper.encode()).hexdigest(),
        original_python=[p['python'] for p in provenance], parity_python=parity['python'],
        package_versions_equal=all(p['packages'] == parity['packages'] for p in provenance),
        input_path='Original hash-verified PCM16 WAVs; librosa.load default float32 mono; original lengths',
        kl_direction='output_to_clean', kl_scale=1000, alignment='none', gain='none',
        failed_checks=parity['failed_checks'], gate_changed=False, new_methods_scored=False,
        verified_cause=None,
        limitation='Matching function ASTs and package versions does not prove identical compiled libraries, CPU dispatch, or arithmetic. Python patch releases differ. No causal attribution is established.')
    put(dest/'result.json', result)
    record(ctx, 'v16_original_scorer_audit', [dest/'result.json'], status=result['status'])
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
