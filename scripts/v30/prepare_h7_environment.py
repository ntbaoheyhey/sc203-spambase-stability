"""Prepare the pinned CPU build; never execute the metric locally."""
import argparse
import json
from pathlib import Path
import sys
sys.path[:0]=['scripts/v30','scripts/v25']
from package_h7 import package
from prepare_t0 import unpack
from account_pool import ready_accounts, ensure_inputs


def main():
    p=argparse.ArgumentParser();p.add_argument('--attempt',type=int,choices=[1,2],default=1);args=p.parse_args()
    assert 'hoangan269' in ready_accounts()
    template_path=Path('outputs/v25/jobs/v30-h5-holm-r1/run.py'); template=unpack(template_path)
    names=['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']
    files={n:template['files'][n] for n in names}
    worker=Path('scripts/v30/h7_environment_worker.py'); files[worker.name]=worker.read_text()
    pin=Path('outputs/v30/provenance/zimtohrli_source_pin.json')
    spec=dict(source_ids=[],offline_bootstrap=template['spec']['offline_bootstrap'],
        source_pin=json.loads(pin.read_text()),packages={'numpy':'2.1.3','scipy':'1.16.3','soundfile':'0.14.0'})
    access=ensure_inputs('hoangan269',datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])
    inputs=[worker,pin,template_path,Path('scripts/v30/prepare_h7_environment.py')]
    if args.attempt==2:
        failed=json.loads(Path('outputs/v25/jobs/v30-h7-environment-r1/manifest.json').read_text())
        assert failed['status']=='ERROR' and failed['end_utc']
        inputs += [Path('docs/v30/H7_ENVIRONMENT_REMEDY.md'),Path('outputs/v30/provenance/h7_environment_r1_failure.json')]
    package(f'v30-h7-environment-r{args.attempt}','environment',files,spec,
        inputs,
        [],'h7-environment','h7_environment_worker',access)


if __name__=='__main__':main()
