"""Keep raw failed output/log bytes local and export whitespace-clean derivatives."""
from common import *


def main():
    ctx=launch('checkpoint-analysis-export-repair',__file__,device='local-audit',
               parameters=dict(original_receipts_retained=True,content_change=False))
    dest=OUT/'checkpoint-analysis-export-repair';dest.mkdir()
    paths=[OUT/'b1-aggregate-controls/synthetic_fad_contrasts.json',
           OUT/'selection-runtime-prepare/install.redacted.log']
    put(dest/'intent.json',dict(utc=now(),inputs=[artifact(p) for p in paths],
        reason='Staging whitespace check found a trailing space in an incomplete failed-run JSON and an extra terminal log blank line.'))
    put(dest/'original-stage-check.json',dict(utc=now(),status='FAIL',
        original_checkpoint='checkpoint-analysis-pipeline',exit_code=2,
        findings=['Incomplete failed-run JSON has trailing space at line12.',
                  'Installation log has an extra terminal blank line.'],
        checkpoint_result_scope='Its earlier PASS covers content/privacy checks; staging whitespace check subsequently failed.'))
    record(ctx,'v16_checkpoint_analysis_stage_check',[dest/'intent.json',dest/'original-stage-check.json'],status='FAIL')
    exports=[]
    for p in paths:
        target=p.with_name(p.name+'.portable.txt')
        text='\n'.join(line.rstrip() for line in p.read_text().splitlines()).rstrip()+'\n'
        with target.open('x') as f:f.write(text)
        exports.append(dict(original_local=artifact(p),portable_derivative=artifact(target),
            transformation='Trailing whitespace only; partial JSON remains a partial failure artifact, not valid JSON.'))
        subprocess.run(['git','restore','--staged','--',str(p)],check=True)
        subprocess.run(['git','add','--',str(target)],check=True)
    put(dest/'exports.json',dict(utc=now(),exports=exports))
    subprocess.run(['git','add','--',__file__,str(dest),str(REGISTRY),ctx['receipt']],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    names=subprocess.check_output(['git','diff','--cached','--name-only','-z']).split(b'\0')
    for name in names:
        if not name:continue
        raw=subprocess.check_output(['git','show',':'+name.decode()])
        assert ('/'+'Users'+'/').encode() not in raw,name
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',raw),name
    put(dest/'result.json',dict(utc=now(),status='PASS',exports=exports,
        staging_whitespace_check='PASS',staging_privacy_check='PASS',original_bytes_retained=True))
    record(ctx,'v16_checkpoint_analysis_export_repair',[dest/'intent.json',dest/'result.json',dest/'exports.json'],status='PASS')
    subprocess.run(['git','add','--',str(dest),str(REGISTRY)],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    print(json.dumps(dict(status='PASS',staged_files=len([n for n in names if n]),portable_derivatives=len(exports))))


if __name__=='__main__':main()
