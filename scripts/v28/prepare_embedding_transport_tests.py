"""Package precision/lifecycle checks, without local numerical execution."""
from pathlib import Path
import json
import sys
sys.path[:0]=['scripts/v25','scripts/v26']
from prepare_scale_analysis import package,unpack


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files={n:old['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    sources={n:'scripts/v26/'+n for n in ['embedding_transport.py','embedding_transport_worker.py',
        'scale_fad_worker.py','heldout_fad_worker.py']}
    sources.update({'test_embedding_transport.py':'tests/v28/test_embedding_transport.py',
        'embedding_transport_test_worker.py':'scripts/v28/embedding_transport_test_worker.py'})
    files.update({n:Path(p).read_text() for n,p in sources.items()})
    p=package('v26-k1plus-embedding-tests-r1','sirvesta128',files,{},
        [Path('docs/v26/prereg/EMBEDDING_TRANSPORT.md'),*map(Path,sources.values())],'embedding-transport-tests')
    folder=Path('outputs/v25/jobs')/p['job'];folder.mkdir(exist_ok=False);(folder/'run.py').write_text(p['code'])
    for n,key in [('manifest.json','manifest'),('kernel-metadata.json','metadata')]:
        (folder/n).write_text(json.dumps(p[key],indent=2)+'\n')
    print(json.dumps(dict(job=p['job'],tests=6,submitted=False,local_numerical_execution=False)))


if __name__=='__main__':main()
