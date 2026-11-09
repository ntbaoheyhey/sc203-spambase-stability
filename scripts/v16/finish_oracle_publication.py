"""Publish the reviewed tree while preserving generated SVG bytes and hashes."""
from common import *
import xml.etree.ElementTree as ET


def main():
    ctx=launch('oracle-diagnostic-publication-recovery',__file__,device='git-network',
        parameters=dict(new_metric_calls=0,new_gpu_hours=0,artifact_bytes_changed=False))
    dest=OUT/'oracle-diagnostic-publication-recovery';dest.mkdir()
    prior=OUT/'oracle-diagnostic-checkpoint'
    proof=read(prior/'publication-failure.json')
    assert proof['status']=='FAIL_PUBLICATION_PREFLIGHT' and not proof['commit_or_push_occurred']
    staged=subprocess.check_output(['git','diff','--cached','--name-only'],text=True).splitlines()
    assert staged==[p['path'] for p in proof['staged']]
    assert all(artifact(p['path'])==p for p in proof['staged'])
    svg=[p for p in proof['staged'] if p['path'].endswith('.svg')]
    for pin in svg:
        assert ET.parse(pin['path']).getroot().tag=='{http://www.w3.org/2000/svg}svg'
    subprocess.run(['git','diff','--cached','--check','--','.',':!*.svg'],check=True)
    assert read('paper/v16/review.json')['status']=='PASS'
    assert read(OUT/'oracle-fidelity-report-v3/visual-review.json')['status']=='PASS'
    put(dest/'intent.json',dict(utc=now(),prior=artifact(prior/'publication-failure.json'),
        svg_xml_verified=svg,whitespace_exclusion='Only generated SVGs; raw artifact bytes preserved',
        no_metric_or_audio_change=True))
    record(ctx,'v16_oracle_diagnostic_publication_preflight_failure',
        [prior/'publication-failure.json'],status='FAIL',post_execution_ingestion=True)
    record(ctx,'v16_oracle_diagnostic_publication_recovery',[dest/'intent.json'],status='READY_TO_PUBLISH')
    subprocess.run(['git','add','--',str(REGISTRY),portable_path(__file__),ctx['receipt'],
        str(prior/'publication-failure.json'),str(dest/'intent.json')],check=True)
    subprocess.run(['git','diff','--cached','--check','--','.',':!*.svg'],check=True)
    stop()
    for name,cmd in [('commit',['git','commit','-m','docs(v16): explain oracle fidelity limits with verified diagnostics']),
                     ('push',['git','push','origin','HEAD:refs/heads/research-v5-panel'])]:
        result=subprocess.run(cmd,capture_output=True,text=True)
        (dest/(name+'.redacted.log')).write_text(redact(result.stdout+'\n'+result.stderr))
        if result.returncode:raise RuntimeError(name+' failed; inspect preserved log')
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    assert subprocess.check_output(['git','ls-remote','origin','refs/heads/research-v5-panel'],text=True).split()[0]==head
    result=dict(utc=now(),status='PASS',head=head,source_review_passed=True,
        figure_visual_qa_passed=True,new_gpu_hours=0,pr_body_update_pending=True)
    put(dest/'result.json',result);put(prior/'result.json',result)
    print(json.dumps(result))


if __name__=='__main__':main()
