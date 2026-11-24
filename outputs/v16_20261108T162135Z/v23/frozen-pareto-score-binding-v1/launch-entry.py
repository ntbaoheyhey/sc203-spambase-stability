import time,hashlib,shutil
session_started=time.monotonic()
stage='offline-bootstrap'
try:
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(bundle['spec']['offline_bootstrap'])
    stage='original-joint-metadata'
    spec=bundle['spec']
    for field in spec['mounted_joint_fields']:
        binding=spec[field]
        leaf=Path(binding['path']).name
        matches=[p for p in Path('/kaggle/input').rglob('joint-request-plan/'+leaf)
                 if hashlib.sha256(p.read_bytes()).hexdigest()==binding['sha256']]
        assert len(matches)==1,'Missing or ambiguous original joint metadata'
        target=Path(binding['path'])
        target.parent.mkdir(parents=True,exist_ok=True)
        assert not target.exists(),'Preserve pre-existing staged input'
        shutil.copyfile(matches[0],target)
        assert hashlib.sha256(target.read_bytes()).hexdigest()==binding['sha256']
    stage='certified-scoring'
    if spec['scorer_kind']=='blend':
        from sonic_panel.blend_parallel_score import main
    else:
        from sonic_panel.f0_pq_execution import main
    main(spec,session_started)
except BaseException as exc:
    failure=Path('pareto-launch-failure.json')
    if not failure.exists():
        failure.write_text(json.dumps(dict(status='PRESERVED_PARETO_LAUNCH_FAILURE',stage=stage,
            error_type=type(exc).__name__,guard=str(exc)[:1000]))+'\n')
    raise
