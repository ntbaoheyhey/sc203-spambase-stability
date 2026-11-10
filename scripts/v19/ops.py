"""Bounded operational actions; each action has an exclusive durable receipt."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import subprocess
from common import OUT, artifact, now, read, stop
from close_validation import committed, fresh

V19=OUT/'v19'


def start():
    stop()
    committed('docs/v16/V19_S2_BINDING_DIAGNOSIS.md')
    committed('docs/v16/OPERATIONAL_DEVIATIONS.md')
    assert read(V19/'watcher-controls.json')['status']=='PASS'
    assert not (V19/'watcher-launch.json').exists()
    with (OUT/'local-only/watch/singleton.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        flag=OUT/'watch/STOP_WATCHER'
        assert flag.is_file()
        fresh(V19/'previous-watcher-stop.txt',flag.read_text())
        fresh(V19/'previous-watcher-daemon.json',read(OUT/'watch/daemon.json'))
        flag.unlink()
    command=['nohup','caffeinate','-dimsu','.qa/v16-metrics311/bin/python','tools/v16_watch.py']
    with (V19/'watcher-dispatch.log').open('xb') as log:
        process=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    fresh(V19/'watcher-launch.json',dict(utc=now(),pid=process.pid,command=command))
    print(json.dumps(dict(watcher_pid=process.pid)))


def amend():
    stop()
    committed('docs/v16/S2_BINDING_AMENDMENT_v19.md')
    diff=read(V19/'s2-binding-diff.json')
    assert len(diff['changes'])==1
    path=Path(diff['original_binding']['path'])
    assert artifact(path)==diff['original_binding']
    with (OUT/'b1-official-fixed/.controller.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        raw=path.read_bytes()
        fresh(V19/'s2-old-binding.raw.json',raw.decode())
        change=diff['changes'][0]
        before,after=(change[k]['sha256'].encode() for k in ('before','after'))
        assert raw.count(before)==1
        updated=raw.replace(before,after)
        assert json.loads(updated)==read(V19/'s2-amended-binding.json')
        temp=path.with_name('.v19-amended-binding')
        with temp.open('xb') as stream:
            stream.write(updated);stream.flush();os.fsync(stream.fileno())
        temp.replace(path)
        fresh(V19/'binding-amendment-applied.json',dict(utc=now(),
            before=artifact(V19/'s2-old-binding.raw.json'),after=artifact(path),
            amended_fields=['sources[b1_collected_evidence.py].sha256'],
            scientific_items_changed=False))
    print('Exact checker-hash amendment applied; commit before preflight.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['watcher','amend'])
    action=parser.parse_args().action
    start() if action=='watcher' else amend()
