"""Run actual kit playback with visibly synthetic sessions and receipt recovery."""
from common import *
import argparse
import traceback
from listening_schema import normalize


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--attempt',required=True)
    args=parser.parse_args()
    if not re.fullmatch('[a-z0-9-]+',args.attempt):raise ValueError('Named QA attempt required')
    manifest=artifact(OUT/'listening-server-queue-repair/manifest.json')
    if read(OUT/'listening-server-queue-repair/result.json')['status']!='REPAIRED_PENDING_BROWSER_QA':
        raise RuntimeError('Completed package required before browser dispatch')
    name='listening-real-browser-qa-'+args.attempt
    ctx=launch(name,__file__,parameters=dict(real_B1_audio=True,synthetic_ratings=True,human_sessions=0))
    dest=OUT/name;dest.mkdir()
    put(dest/'intent.json',dict(utc=now(),manifest=manifest,script=artifact('scripts/v16/qa_listening_browser.js')))
    result=None
    try:
        run=subprocess.run(['node','scripts/v16/qa_listening_browser.js'],
            env=dict(os.environ,SC203_LISTENING_BROWSER_QA=str(dest)),capture_output=True,text=True,timeout=600)
        (dest/'run.log').write_text(redact(run.stdout+run.stderr))
        print(redact(run.stdout+run.stderr),flush=True)
        if run.returncode:raise RuntimeError('Browser QA failed; inspect retained browser-result.json')
        root=Path(read(manifest['path'])['root']);contract=read(root/'admin/mapping.json')
        sessions=[read(p) for p in sorted(dest.glob('*-synthetic-session.json'))]
        rows=normalize(sessions,contract,synthetic=True)
        assert len(sessions)==8 and len(rows)==1302
        assert all(r['score'] is None for r in rows if r['status']!='rated')
        result=dict(utc=now(),status='PASS',frontend_backend=dict(sessions=8,rows=len(rows),
            sources=len({r['source_id'] for r in rows}),NA_preserved=True),visual_review_pending=True,human_sessions=0)
    except BaseException as exc:
        result=dict(utc=now(),status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),human_sessions=0)
        raise
    finally:
        put(dest/'result.json',result);record(ctx,'v16_'+name.replace('-','_'),
            [dest/'intent.json',dest/'result.json'],status=result['status'])
    print(json.dumps(result))


if __name__=='__main__':main()
