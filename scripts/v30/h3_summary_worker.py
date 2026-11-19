"""Apply the preregistered H3 study rule to three complete model receipts on Kaggle."""
import hashlib
import json
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main(spec):
    assert Path('/kaggle/input').is_dir()
    assert spec['account'] == 'hoangan269'
    for name, digest in spec['source_hashes'].items():
        assert sha(Path(name).read_bytes()) == digest
    ids = spec['source_ids']; assert len(ids) == len(set(ids)) == 16
    models = {}; indices = set(); bindings = set()
    for model in ['audiosr', 'resemble', 'apollo']:
        pin = spec['models'][model]
        raw = pin['result_json'].encode(); assert sha(raw) == pin['sha256']
        result = json.loads(raw)
        assert result['status'] == 'COMPLETE_H3_MODEL_AGGREGATE'
        assert result['model'] == model and result['source_ids'] == ids
        assert result['n_sources'] == 16 and result['official_split'] == 'train'
        assert result['fresh_test_accessed'] is False
        for key in ['cohort_sha256', 'prereg_sha256', 'source_pin_sha256']:
            assert result[key] == spec[key]
        assert result['seed'] == 20261119 and result['bootstrap_draws'] == 10000
        indices.add(result['indices_sha256']); bindings.add(result['evaluator_binding'])
        models[model] = result
    assert len(indices) == len(bindings) == 1
    positives = [models[m]['verdict'] for m in ['audiosr', 'resemble']]
    control = models['apollo']
    control_pass = (control['verdict'] == 'NULL_STRUCTURAL_IDENTICAL_PLAN'
                    and control['control_alias_verified_source_ids'] == ids)
    if not control_pass or any(v not in ['WIN', 'NULL'] for v in positives):
        verdict = 'INCOMPLETE_GENERALITY'
    elif positives == ['WIN', 'WIN']:
        verdict = 'REPLICATED_PAIRED_BENEFIT'
    else:
        verdict = 'POLICY_CLASS_OBSERVED_QUALITY_MIXED'
    out = Path('h3-summary'); out.mkdir(exist_ok=False)
    result = dict(status='COMPLETE_H3_SUMMARY', study='H3', source_ids=ids,
        n_sources=16, cohort_sha256=spec['cohort_sha256'], prereg_sha256=spec['prereg_sha256'],
        source_pin_sha256=spec['source_pin_sha256'], source_hashes=spec['source_hashes'],
        model_refs={m:p['kernel_ref'] for m,p in spec['models'].items()},
        model_result_hashes={m:p['sha256'] for m,p in spec['models'].items()},
        verdict=verdict, models=models, control_pass=control_pass,
        indices_sha256=next(iter(indices)), evaluator_binding=next(iter(bindings)),
        official_split='train', test_accessed=False, audio_accessed=False,
        model_calls=0, metric_calls=0, bootstrap_calls=0, embedding_transport=False,
        limitations=['Two configured positive implementations; no ecosystem prevalence estimate',
            'Reused TRAIN16, not independent confirmation',
            'Native preprocessing differs by model; no absolute-quality model ranking',
            'Pointwise CIs and FAD16 bias remain; no listening',
            'Resemble speech-to-music shift and nondefault low-level context',
            'AudioSR historical reserved-memory result is unchanged'])
    (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(json.dumps(dict(status=result['status'], verdict=verdict)), flush=True)


if __name__ == '__main__':
    raise RuntimeError('Use the committed Kaggle package')
