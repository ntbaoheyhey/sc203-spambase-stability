"""Review and publish the completed diagnostic; no audio or model calls."""
from common import *
from collections import Counter


def main():
    ctx=launch('oracle-diagnostic-checkpoint',__file__,device='document-review-git',
        parameters=dict(new_metric_calls=0,new_gpu_hours=0,test_selection=False))
    dest=OUT/'oracle-diagnostic-checkpoint';dest.mkdir()
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='research-v5-panel'
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],text=True).strip()
    diagnostic=OUT/'oracle-fidelity-diagnostic'
    report=OUT/'oracle-fidelity-report-v3'
    assert read(diagnostic/'result.json')['status']=='COMPLETE_DIAGNOSTIC'
    plotted=read(report/'result.json')
    assert plotted['passed']==83 and plotted['new_metric_calls']==0
    assert all(c['passed'] for c in plotted['checks'])
    assert all(artifact(p['path'])==p for p in plotted['artifacts'])
    assert (report/'plotted_samples.csv').read_bytes()==(OUT/'oracle-fidelity-report-v2/plotted_samples.csv').read_bytes()
    for suffix in ('png','svg'):
        assert sha(DOCS/'figures'/('oracle_fidelity_v3.'+suffix))==sha(report/('oracle_fidelity.'+suffix))
    summary=read(diagnostic/'summary.json')
    assert len(summary['samples'])==21 and len(summary['groups'])==9
    assert not summary['audio_corrected'] and summary['no_gain_fit']
    for pin in read(diagnostic/'intent.json')['sources']:
        assert artifact(pin['path'])==pin
    old_review=read('paper/v16/review.json');assert old_review['status']=='PASS'
    put(dest/'previous-paper-review.json',old_review)
    sections=[Path('paper/v16')/n for n in ('METHOD_B1.md','FIDELITY_BUDGET.md','RELATED_WORK.md')]
    for section in sections:
        old=next(p for p in old_review['sections'] if p['path']==str(section))
        if section.stem!='FIDELITY_BUDGET':assert sha(section)==old['sha256']
    old_text=subprocess.check_output(['git','show','HEAD:paper/v16/FIDELITY_BUDGET.md'],text=True)
    assert sections[1].read_text().startswith(old_text[:old_text.index('Evidence:')])
    g=summary['groups'];text=sections[1].read_text()
    for key,value,precision in [('snr_db',g['normalization_True']['means']['snr_db'],3),
            ('rms_level_difference_db',g['normalization_True']['means']['rms_level_difference_db'],3),
            ('convergence_component',g['All']['means']['convergence_component'],6),
            ('log_component',g['All']['means']['log_component'],6),
            ('recovered_mr_stft',g['All']['means']['recovered_mr_stft'],6)]:
        assert format(value,f'.{precision}f') in text,key
    reviewed=dict(utc=now(),status='PASS',reviewer='authoring agent; visual inspection',
        image=artifact(report/'oracle_fidelity.png'),
        checks=['Title, subtitle, axes, tick labels, legend and explanatory footer readable without overlap.',
            'Both zoomed axes explicitly disclosed; all21 validation sources and four generated controls retained.',
            'Footer separates known-parameter diagnostic from B1 efficacy and selection.'],
        previous_visual_failure=artifact(OUT/'oracle-fidelity-report-v2/visual-review.json'),
        new_metric_calls=0)
    put(report/'visual-review.json',reviewed)
    review=dict(utc=now(),status='PASS',reviewer='authoring agent; not independent external review',
        previous_review=artifact(dest/'previous-paper-review.json'),
        evidence=[artifact(diagnostic/'summary.json'),artifact(diagnostic/'report-final-review.json'),
            artifact(report/'result.json'),artifact(report/'visual-review.json'),
            artifact('vendor/sonicmaster/evaluation/extract_kl_ssim_mass.py'),
            artifact('scripts/v16/upstream_runtime.py')],
        manual_review=['All preexisting baseline, Method and Related Work text unchanged.',
            'New paragraph checked against all21 diagnostic receipts and exact upstream scaling formulas.',
            'Conditional scale invariance, per-source means, post-result status, missing normalization and no gain fitting explicit.',
            'Spectral components reproduce existing scores; no new test result, changed metric or efficacy claim.'],
        sections=[dict(**artifact(p),status='PASS') for p in sections],new_metric_calls=0)
    Path('paper/v16/review.json').write_text(json.dumps(review,indent=2)+'\n')
    put(dest/'review.json',review)
    events=[json.loads(x) for x in (OUT/'local-only/b1-official-validation/study/journal/events.jsonl').read_text().splitlines()]
    slots={e['details']['slot_id']:e['details'] for e in events if 'slot_id' in e['details']}
    states=dict(Counter(x['status'] for x in slots.values()))
    fixed=len(list((OUT/'local-only/b1-official-fixed/campaign/samples').glob('*.json')))
    stamp=now()
    handoff=DOCS/'HANDOFF_v16.md';text=handoff.read_text()
    text=re.sub(r'Semantic checkpoint [^\n]+?\. Continue','Semantic checkpoint '+stamp+'. Continue',text,count=1)
    text=re.sub(r'with \d+/1400 durable sample receipts',f'with {fixed}/1400 durable sample receipts',text,count=1)
    text=re.sub(r'Original validation now has \d+ allocated slots: [^\n]+\.',
        f'Original validation now has {len(slots)} allocated slots: {states}.',text,count=1)
    text=text.replace('## Assumed / pending',
        'The completed21-source oracle fidelity diagnostic is now reviewed and published.\n'
        'The12 missing-normalization cases have mean direct SNR13.300dB and level\n'
        'error−3.677dB despite near-one mel-SSIM. Upstream per-signal mel scaling\n'
        'explains the scale invariance; no level/delay correction or new selection.\n'
        'All21 stored MR-STFT decompositions agree;83 document checks and visual\n'
        'QA passed after fixing footer overlap. Paper review refreshed.\n\n## Assumed / pending')
    handoff.write_text(text)
    body=(OUT/'selected-parallel-checkpoint-v2/pr-body.md').read_text()
    body=re.sub(r'Current checkpoint \([^\n]+?Both scoring controllers',
        f'Current checkpoint ({stamp}): {fixed}/1400 fixed B1 sample receipts are durable. '
        f'The original validation study has {len(slots)} allocated slots: {states}. Both scoring controllers',body,count=1)
    body+='\nThe completed EQ diagnostic now explains why mel-SSIM near one is insufficient evidence of waveform recovery: missing-normalization cases retain mean level error -3.677 dB and direct SNR 13.300 dB. All 21 original spectral-loss decompositions match, 83 document controls pass and the figure passed visual QA. This is post-result validation analysis, with no new B1 test or metric change.\n'
    (dest/'pr-body.md').write_text(body)
    put(dest/'intent.json',dict(utc=stamp,fixed_completed=fixed,validation_states=states,
        diagnostic=artifact(diagnostic/'result.json'),visual_review=artifact(report/'visual-review.json'),
        paper_review=artifact('paper/v16/review.json'),new_gpu_hours=0))
    selected=[Path(__file__),REGISTRY,Path(ctx['receipt']),DOCS/'HANDOFF_v16.md',
        DOCS/'C_ORACLE_PILOT.md',DOCS/'C_ORACLE_FIDELITY_DIAGNOSTIC.md',
        Path('paper/v16/FIDELITY_BUDGET.md'),Path('paper/v16/review.json'),
        Path('scripts/v16/diagnose_oracle_fidelity.py'),Path('scripts/v16/report_oracle_fidelity_diagnostic.py')]
    selected+=list((DOCS/'figures').glob('oracle_fidelity_v3.*'))
    for folder in (diagnostic,OUT/'oracle-fidelity-report',OUT/'oracle-fidelity-report-v2',report,dest):
        selected += [p for p in folder.rglob('*') if p.is_file()]
        launch_path=OUT/(folder.name+'-launch.json')
        if launch_path.exists():selected.append(launch_path)
    record(ctx,'v16_oracle_diagnostic_checkpoint',[dest/'intent.json',dest/'review.json'],status='PASS',split='official_val')
    old_registry=subprocess.check_output(['git','show','HEAD:'+str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(old_registry)
    selected=sorted(set(portable_path(p) for p in selected))
    for name in selected:
        p=Path(name);raw=p.read_bytes()
        assert not p.is_symlink() and len(raw)<8_000_000,name
        assert ('/'+'Users'+'/').encode() not in raw,name
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',raw),name
    subprocess.run(['git','add','--',*selected],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    stop()
    for name,cmd in [('commit',['git','commit','-m','docs(v16): explain oracle fidelity limits with verified diagnostics']),
                     ('push',['git','push','origin','HEAD:refs/heads/research-v5-panel'])]:
        result=subprocess.run(cmd,capture_output=True,text=True)
        (dest/(name+'.redacted.log')).write_text(redact(result.stdout+'\n'+result.stderr))
        if result.returncode:raise RuntimeError(name+' failed; inspect preserved log')
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    assert subprocess.check_output(['git','ls-remote','origin','refs/heads/research-v5-panel'],text=True).split()[0]==head
    put(dest/'result.json',dict(utc=now(),status='PASS',head=head,new_gpu_hours=0,pr_body_update_pending=True))
    print(json.dumps(dict(status='PASS',head=head,fixed_completed=fixed,validation_states=states)))


if __name__=='__main__':main()
