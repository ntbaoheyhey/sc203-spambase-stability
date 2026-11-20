"""Package a fresh, hash-pinned CPU bootstrap without opening archives locally."""
import json
from guard_c3 import ROOT,guard
from prepare_initial import make,WHEELS


def main():
    guard('cementtttt')
    name = 'c3-bootstrap-cementtttt-r3'
    assert not (ROOT/'outputs/lanes/c3/jobs'/name).exists()
    spec_ref = 'outputs/v25/provenance/pinned_scorer/spec.json'
    wheels_ref = 'outputs/v25/provenance/pinned_scorer/wheels-expected.json'
    original = json.loads((ROOT/spec_ref).read_text())['offline_bootstrap']
    wheels = json.loads((ROOT/wheels_ref).read_text())['files']
    spec = dict(account='cementtttt',archive_sha256=original['archive_sha256'],
        archive_size=original['archive_size'],wheels=wheels)
    source = 'src/lanes/c3/verify_bootstrap_archive.py'
    code = (ROOT/source).read_text()+'\nrun_bootstrap('+repr(spec)+')\n'
    make(name,'cementtttt',code,'c3-bootstrap',bootstrap=True,priority=0,datasets=[WHEELS],
        inputs=[spec_ref,wheels_ref,'outputs/lanes/c3/accounts/cementtttt.json',
                'docs/lanes/c3/BOOTSTRAP_ARCHIVE_REPAIR.md'],
        source_files=[source,'scripts/lanes/c3/prepare_bootstrap.py'])


if __name__ == '__main__':
    main()
