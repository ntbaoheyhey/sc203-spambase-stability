"""Checkpoint orchestration for the already-tested full-cohort analysis."""
import json
from pathlib import Path
import py_compile
import shutil
import sys

sys.path.insert(0,'scripts/v21')
from phase_r_step import reenter,progress,checkpoint,sha,utc

reenter()
dest=Path('outputs/v16_20261108T162135Z/v21/baseline-closeout-preparation-v1')
assert not dest.exists()
progress('PRE-STEP 5e/baseline closeout orchestration preparation: authority=AUTHORIZATION.md fix-3 report queue; duplicate check=already-tested analysis/render sources retained and no final analysis intent/result; account=none/GPU=0. Add complete-support, committed-source and single-intent entry guards; no real scores are read.')
source=Path('.qa/v21/scripts/finalize_train_dev_baselines.py')
py_compile.compile(str(source),doraise=True)
dest.mkdir()
shutil.copyfile(source,dest/source.name)
shutil.copyfile(__file__,dest/Path(__file__).name)
record=dict(utc=utc(),status='PREPARED_COMPLETE_SUPPORT_SINGLE_INTENT_BASELINE_CLOSEOUT',
    source=dict(path=str(source),sha256=sha(source)),
    reused_analysis_tests='outputs/v16_20261108T162135Z/v21/baseline-analysis-preparation-v1/receipt.json',
    requires='Ten original committed owners covering 64 source-disjoint official-train sources/448 variants, matching seals and unchanged prepared analysis/report implementation',
    verification='py_compile; existing twelve scientific analysis tests retained unchanged',
    real_scores_read=False,metric_calls=0,gpu_hours=0,new_jobs=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
progress('RESULT 5e/baseline closeout wrapper prepared with complete-support/source-hash/intent guards; no analysis or scoring performed. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare single-intent baseline report closeout',
    'Monitor original Phase R and baseline owners, collect original metadata only, and run registered complete-support stages only after every required collection passes.',[dest])
print(json.dumps(record),flush=True)
