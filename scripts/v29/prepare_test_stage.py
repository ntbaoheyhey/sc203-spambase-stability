"""Package the fixed test60 W1 mount; public assets keep their TRAIN hashes."""
import json
from pathlib import Path
import sys
sys.path[:0]=['scripts/v29','scripts/v25']
from package_localisation import package
from prepare_t0 import unpack
from prepare_ear_pair import verified


def main():
    cp=Path('outputs/v29/cohorts/test60.json');cohort=json.loads(cp.read_text())
    sp,sm,stage=verified('v29-train-stage-r1','v29-train-stage/result.json')
    assets=list(stage['assets'])
    t5p=Path('outputs/v25/jobs/t5-assets-r2/run.py');t5=unpack(t5p)
    for pin in t5['spec']['demucs_checkpoints']:
        assets.append(dict(pin,kind='checkpoint',model='htdemucs',filename=pin['file'],
            path='assets/'+pin['file'],url='https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/'+pin['file']))
    worker=Path('scripts/v29/test_stage_worker.py')
    package('v29-test-stage-r1','test_staging',{worker.name:worker.read_text()},
        dict(entrypoint=worker.stem,cohort=cohort,assets=assets),
        [worker,Path('scripts/v29/prepare_test_stage.py'),sp,t5p],
        sorted({r['audio_ref'] for r in cohort['rows']}),internet=True,
        result_root='v29-test-stage',timeout=3600)


if __name__=='__main__':main()
