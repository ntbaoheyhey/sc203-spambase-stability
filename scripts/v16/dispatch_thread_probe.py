"""Run the bounded baseline CPU-thread diagnostic in the existing local image."""
from common import *


def main():
    ctx=launch('dispatch-thread-probe',__file__,parameters=dict(
        image='sc203-v16-parity:x86',worker='scripts/v16/parity_thread_probe.py',
        cpu_only=True,new_methods_scored=False))
    guard=mutex('dispatch-thread-probe');dest=OUT/'dispatch-thread-probe';dest.mkdir()
    git_common=subprocess.check_output(['git','rev-parse','--path-format=absolute','--git-common-dir'],text=True).strip()
    git_work=Path(subprocess.check_output(['git','rev-parse','--path-format=absolute','--git-dir'],text=True).strip())
    image_id=subprocess.check_output(['docker','inspect',ctx['parameters']['image'],'--format','{{.Id}}'],text=True).strip()
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],image_id=image_id,
        worker=artifact(ctx['parameters']['worker']),local_only=True,gpu_hours=0))
    args=['docker','run','--rm','--platform','linux/amd64',
        '-e','OPENBLAS_CORETYPE=Haswell','-e','OPENBLAS_NUM_THREADS=1',
        '-e','GIT_DIR=/repo-git/'+git_work.relative_to(git_common).as_posix(),
        '-e','GIT_WORK_TREE=/work','-e','GIT_CONFIG_COUNT=1',
        '-e','GIT_CONFIG_KEY_0=safe.directory','-e','GIT_CONFIG_VALUE_0=/work',
        '-v',str(Path.cwd())+':/work','-v',git_common+':/repo-git:ro','-w','/work',
        ctx['parameters']['image'],'python',ctx['parameters']['worker']]
    raw=OUT/'local-only/dispatch-thread-probe.log'
    with raw.open('x') as stream:
        done=subprocess.run(args,stdout=stream,stderr=subprocess.STDOUT)
    log=dest/'run.redacted.log';log.write_text(redact(raw.read_text()))
    result=dict(utc=now(),status='COMPLETE' if done.returncode==0 else 'FAILED',
        returncode=done.returncode,gpu_hours=0,log=artifact(log))
    put(dest/'result.json',result)
    record(ctx,'v16_dispatch_thread_probe',[dest/'intent.json',dest/'result.json',log],status=result['status'])
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
