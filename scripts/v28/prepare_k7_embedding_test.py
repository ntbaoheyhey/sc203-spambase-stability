"""Package only the additional K7 entrypoint fixture, no repeated science."""
from pathlib import Path
import hashlib
import json
import sys
sys.path[:0]=['scripts/v25','scripts/v26']
from prepare_scale_analysis import package,unpack,verified
from prepare_embedding_transport import verified_transport_tests


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    proof=verified_transport_tests()
    old=unpack(Path('outputs/v25/jobs/v26-k1plus-embedding-tests-r1/run.py'))
    files={n:old['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json',
        'embedding_transport.py','embedding_transport_worker.py','test_embedding_transport.py']}
    paths={n:'scripts/v28/'+n for n in ['k7_scale_fad_worker.py','k7_embedding_test_worker.py']}
    paths['test_k7_embedding_transport.py']='tests/v28/test_k7_embedding_transport.py'
    files.update({n:Path(p).read_text() for n,p in paths.items()})
    p=package('v26-k7-embedding-tests-r1','sirvesta128',files,{},
        [proof,Path('docs/v26/prereg/EMBEDDING_TRANSPORT.md'),*map(Path,paths.values())],'k7-embedding-tests')
    folder=Path('outputs/v25/jobs')/p['job'];folder.mkdir(exist_ok=False);(folder/'run.py').write_text(p['code'])
    for n,key in [('manifest.json','manifest'),('kernel-metadata.json','metadata')]:
        (folder/n).write_text(json.dumps(p[key],indent=2)+'\n')
    print(json.dumps(dict(job=p['job'],tests=1,prior_tests_rerun=False,submitted=False)))


if __name__=='__main__':main()
