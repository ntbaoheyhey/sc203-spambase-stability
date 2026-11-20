"""Extend the already-pushed C3 covariance formula to remaining prereg scopes.

gaussian_distance and fad_run are bundled from C3 independent_fad.py unchanged.
The C1 cutoff implementation was inspected only after that initial formula push.
This extension changes scope and n, never the estimator or locked tolerance.
"""


def run_fad_extended(payload):
    assert Path.cwd().parts[:3] == ('/', 'kaggle', 'working'), 'Kaggle only'
    assert np.__version__ == '2.1.3'
    n = len(payload['source_ids'])
    assert n in [16, 64] and len(set(payload['source_ids'])) == n
    data = {}
    for arm, item in payload['arrays'].items():
        raw = gzip.decompress(base64.b85decode(item['gzip_b85']))
        assert hashlib.sha256(raw).hexdigest() == item['sha256']
        assert item['dtype'] == '<f8' and item['shape'] == [n, 512]
        data[arm] = np.frombuffer(raw, dtype='<f8').reshape(item['shape']).copy()
    start = time.monotonic()
    alias = payload['structural_alias']
    with threadpool_limits(limits=2):
        points = {a:gaussian_distance(data['C'], x) for a,x in data.items() if a != 'C'}
        if alias:
            assert all(np.array_equal(data[a], data[b]) for a,b in payload['contrasts'].values())
            intervals = {name:[0.0,0.0] for name in payload['contrasts']}
            repetitions = []
            digest = None
        else:
            intervals, digest = fad_run(data, payload['contrasts'], payload['seed'])
            assert digest == payload['indices_sha256']
            repetitions = []
            for seed in range(20263200,20263220):
                ci, _ = fad_run(data, payload['contrasts'], seed)
                repetitions.append(ci)
                print(json.dumps(dict(mc_run_complete=seed, study=payload['study'], mode=payload['mode'])), flush=True)
    checks = []
    for name,(a,b) in payload['contrasts'].items():
        expected = payload['expected'][name]
        delta = points[a]-points[b]
        point_match = abs(delta-expected['mean']) <= 1e-9*max(abs(delta),abs(expected['mean']))
        sd = np.zeros(2) if alias else np.std([r[name] for r in repetitions],axis=0,ddof=1)
        bound = 3*math.sqrt(2)*sd
        difference = np.abs(np.array(intervals[name])-expected['ci95'])
        ci_status = ('MATCH_INDEPENDENT' if intervals[name] == expected['ci95'] else
                     'MATCH_WITHIN_MC' if not alias and np.all(difference <= bound) else 'MISMATCH')
        checks.append(dict(contrast=name, mean=delta, expected_mean=expected['mean'],
                           point_status='MATCH_INDEPENDENT' if point_match else 'MISMATCH',
                           point_abs_difference=abs(delta-expected['mean']),
                           ci95=intervals[name], expected_ci95=expected['ci95'], ci_status=ci_status,
                           endpoint_mc_sd=sd.tolist(), three_mc_se_tolerance=bound.tolist(),
                           ci_abs_difference=difference.tolist(), ni_upper_pass=intervals[name][1] <= .02))
    result = dict(status='COMPLETE_C3_EXTENDED_FAD', compute_location='Kaggle',
                  study=payload['study'], label=payload['label'], mode=payload['mode'],
                  method='Unchanged C3 double-precision centered factors and nuclear norm',
                  n=n, dimensions=512, source_ids=payload['source_ids'], points=points,
                  comparisons=checks, structural_array_identity=alias, bootstrap_executed=not alias,
                  bootstrap_draws=0 if alias else 10000, seed=payload['seed'], indices_i64_sha256=digest,
                  mc_seeds=[] if alias else list(range(20263200,20263220)),
                  source_payload_sha256=payload['source_payload_sha256'],
                  python=platform.python_version(), numpy=np.__version__, wall_s=time.monotonic()-start,
                  c1_analysis_imported=False, c1_verdict_changed=False, finite_sample_bias_removed=False,
                  limitations=['Saved embedding computation, not waveform embedding verification',
                               'Outside-tolerance numerical results require a third minimal Kaggle calculation',
                               'Identity controls use algebraic zero, not fabricated bootstrap replicates'])
    dest = Path('c3-fad')
    dest.mkdir(exist_ok=True)
    (dest/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(status=result['status'], study=result['study'], label=result['label'], mode=result['mode'])), flush=True)
