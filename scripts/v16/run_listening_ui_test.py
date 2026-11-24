"""Receipt wrapper for synthetic browser regression; retain failed attempts."""
from common import *
import argparse
from listening_schema import normalize
from test_listening_schema import fixtures


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--attempt',required=True)
    parser.add_argument('--fixture',default='listening-ui-fixture-v4')
    args=parser.parse_args()
    assert re.fullmatch('[a-z0-9-]+',args.attempt)
    assert re.fullmatch('listening-ui-fixture[-a-z0-9]*',args.fixture)
    name='listening-ui-test-'+args.attempt
    ctx=launch(name,__file__,device='local-Chrome-headless',parameters=dict(
        synthetic=True,real_B1_audio=False,human_sessions=0,new_gpu_hours=0))
    dest=OUT/name;dest.mkdir()
    put(dest/'intent.json',dict(utc=now(),script=artifact('scripts/v16/test_listening_ui.js'),
        extension=artifact('scripts/v16/listening_supplementary.js'),
        fixture=artifact(OUT/args.fixture/'result.json'),parameters=ctx['parameters']))
    env=dict(os.environ,SC203_UI_QA_OUTPUT=str(dest),SC203_UI_FIXTURE=args.fixture)
    run=subprocess.run(['node','scripts/v16/test_listening_ui.js'],env=env,capture_output=True,text=True,timeout=120)
    (dest/'run.redacted.log').write_text(redact(run.stdout+run.stderr))
    checks=[]
    if run.returncode==0:
        for language in ['vi','en']:
            contract,sessions=fixtures()
            s=sessions[0];s['testId']='sc203_v16_block1_'+language
            s['trials']=[read(dest/(language+'-synthetic-trial.json'))['trial']]
            try:
                rows=normalize([s],contract,synthetic=True)
                checks.append(dict(language=language,passed=len(rows)==21,
                    original_browser_payload=artifact(dest/(language+'-synthetic-trial.json'))))
            except ValueError as error:
                checks.append(dict(language=language,passed=False,reason=str(error)))
        put(dest/'frontend-backend-contract.json',dict(synthetic=True,checks=checks,
            passed=all(c['passed'] for c in checks),metadata='synthetic operator fields; unmodified browser trial responses'))
    success=run.returncode==0 and all(c['passed'] for c in checks)
    result=dict(utc=now(),status='PASS' if success else 'FAIL',returncode=run.returncode,
        synthetic=True,human_sessions=0,real_B1_audio=False,new_gpu_hours=0)
    put(dest/'result.json',result)
    record(ctx,'v16_'+name.replace('-','_'),list(dest.iterdir()),status=result['status'],split='synthetic')
    print(json.dumps(result));print(redact(run.stdout+run.stderr))
    raise SystemExit(0 if success else 1)


if __name__=='__main__':main()
