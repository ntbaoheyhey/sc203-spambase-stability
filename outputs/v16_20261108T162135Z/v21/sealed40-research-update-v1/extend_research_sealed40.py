"""Extend research interpretation and plot original sealed train results only."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0]=['scripts/v21','.qa/v21/scripts']
from phase_r_step import checkpoint,progress,reenter,read,sha,utc
from plot_sealed_phase_r import validate

reenter()
root=Path('outputs/v16_20261108T162135Z/v21')
analysis_path=root/'phase-r-final-v1/analysis.json'
audit_path=root/'phase-r-final-v1/audit.json'
result=validate(audit_path,analysis_path)
assert result['extension_required'] and result['decision_branch']=='REGISTERED_EXTENSION_REQUIRED'
dest=root/'sealed40-research-update-v1'
assert not dest.exists()
progress('PRE-STEP 5d/sealed forty-source research update: authority=AUTHORIZATION.md fix-3 research/report queue; duplicate check=original complete audited analysis, existing research/figure receipts and absent new destination; account=none/GPU=0. Append interpretation to finished docs, render existing point estimates and intervals only; no metrics or statistical replay.')
dest.mkdir()
shutil.copyfile(__file__,dest/Path(__file__).name)
plot=Path('.qa/v21/scripts/plot_sealed_phase_r.py')
subprocess.run(['python3','-m','py_compile',str(plot)],check=True)
shutil.copyfile(plot,dest/plot.name)
with (dest/'plot.log').open('x') as stream:
    run=subprocess.run(['.qa/v14-device/bin/python',str(plot),'--audit',str(audit_path),'--result',str(analysis_path),'--output',str(dest/'figures')],stdout=stream,stderr=subprocess.STDOUT)
assert run.returncode==0,'Preserve plot log; repair locally without touching scientific results'
rows=result['row_table']; delta=rows['R2']['visqol']['mean']-rows['R0']['visqol']['mean']
ssim=', '.join(name+'='+format(rows[row]['ssim']['mean'],'.6f') for name,row in [('X','R5'),('V','R6'),('S','R7'),('Cv','R2')])
evidence='`'+str(analysis_path)+'` (SHA256 `'+sha(analysis_path)+'`), accessed '+utc()[:10]+'; original '+str(len(result['sources']))+'-source audit PASS.'
heading='\n## '+utc()+' — sealed forty-source evidence update\n\n'
common=('Verified local evidence: '+evidence+' The completed initial cohort supersedes the earlier pending-result wording; the registered 100-source extension remains unfinished. No test result, new metric request, or repeated statistical analysis was used.\n\n')
redteam=(heading+common+'Full-train Mel-SSIM: '+ssim+'. The earlier dev-2 ordering is confirmed. R0 ViSQOL='+format(rows['R0']['visqol']['mean'],'.6f')+' and R2='+format(rows['R2']['visqol']['mean'],'.6f')+' (difference '+format(delta,'.6f')+'). Therefore the codec deficit is also present in this perceptual proxy; a claim that the loss is only an image-metric artifact is unsupported. This still does not establish human audibility or a universal decoder bound.\n\n'
    'The controls also expose a specific validity limitation: a 20 ms shift changes Mel-SSIM by '+format(result['sensitivity_deltas']['sensitivity:shift-20ms']['ssim']['mean'],'.6f')+', while its ViSQOL change is '+format(result['sensitivity_deltas']['sensitivity:shift-20ms']['visqol']['mean'],'.8f')+' and aligned Mel-SSIM change is zero. This sensitivity cannot explain the observed codec result by itself: the registered timing share is '+format(result['component_shares']['timing']['mean'],'.8f')+' and the codec aligned score differs negligibly. Distinguish a measured metric weakness from an explanation of this particular deficit.\n\n'
    'The codec share point estimate is '+format(100*result['component_shares']['codec']['mean'],'.3f')+'%, but the registered branch is still **REGISTERED_EXTENSION_REQUIRED**, because H1/H4 trigger the predeclared boundary extension. A large share does not bypass that rule. H1 meets both its effect threshold and Holm condition; H2 and H4 reject zero but miss their registered effect thresholds, and H3 is unsupported. This distinction belongs in the paper and prevents overclaiming generator/prompt effects. FGD training remains parked until complete extended support is audited.\n')
alternatives=(heading+common+'The forty-source results strengthen the priority of evaluation-validity analysis and the conditional decoder experiment, without proving that FGD will improve restoration. '+ssim+'. The stored clean-codec minus S gap is '+format(rows['R2']['ssim']['mean']-rows['R7']['ssim']['mean'],'.6f')+'; it is a descriptive reference gap, not a bound or a forecast.\n\n'
    'Original clean-codec comparison means (Mel-SSIM / ViSQOL) are '+ '; '.join(key.split(':',1)[1]+' '+format(rows[key]['ssim']['mean'],'.6f')+' / '+format(rows[key]['visqol']['mean'],'.6f') for key in sorted(rows) if key.startswith('codec:'))+'. These support better reconstruction as an alternative worth studying, but not replacement compatibility with SonicMaster. Keep the existing prospective ranking and no-X/M1 controls; do not switch the main direction from descriptive codec results. No cheap alternative pilot is launched while the registered extension needs resources.\n')
paper=(heading+common+'The abstract may now report the completed initial train cohort descriptively: '+ssim+'; clean-codec ViSQOL change '+format(delta,'.6f')+'. Mark these as the initial 40-source study and the registered extension as ongoing. Report the H1 supported / H2-H4 effect-threshold distinctions and retain the original 40-source record in a separate table after the extension. Do not describe the pending 100-source decision or any F0/F1 outcome as complete.\n\n'
    'Figures from the sealed original analysis are in `'+str(dest/'figures')+'`. They reuse the existing 95% source-bootstrap intervals and preserve the distinction between descriptive reconstruction comparisons and downstream latent compatibility. They require visual QA before inclusion in a final manuscript.\n')
paths=[]
for name,content in [('RESEARCH_REDTEAM_FGD.md',redteam),('RESEARCH_ALTERNATIVES.md',alternatives),('PAPER_OUTLINE.md',paper)]:
    path=Path('docs/v21')/name
    with path.open('a') as stream: stream.write(content)
    paths.append(path)
attr=Path('.gitattributes')
rule=str(dest/'figures/*.svg')+' -whitespace'
assert rule not in attr.read_text()
with attr.open('a') as stream: stream.write('\n# Preserve sealed-result figure XML path whitespace.\n'+rule+'\n')
receipt=dict(utc=utc(),status='INTERPRETATION_EXTENDED_FIGURES_AWAIT_VISUAL_QA',analysis=dict(path=str(analysis_path),sha256=sha(analysis_path)),audit=dict(path=str(audit_path),sha256=sha(audit_path)),documents={str(p):sha(p) for p in paths},metric_calls=0,statistical_replays=0,gpu_hours=0,test_results_read=False,scientific_gate_opened=False)
(dest/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
progress('RESULT 5d/sealed forty-source research update: appended train-only critique and conditional alternatives, original score/statistical bytes unchanged; figures await visual QA. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 extend research with sealed forty-source evidence','Visually inspect new train figures while original extension owners run; collect only original terminal jobs and keep FGD closed pending the registered extension.',[dest,attr,*paths])
print(json.dumps(dict(status=receipt['status'],figures=str(dest/'figures'))),flush=True)
