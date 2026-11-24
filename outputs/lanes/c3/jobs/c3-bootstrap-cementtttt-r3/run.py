"""Hash-only CPU mount bootstrap; the pinned outer archive is a TAR."""
import hashlib
import json
import platform
import tarfile
import time
import zipfile
from pathlib import Path


def digest(stream):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(1024*1024),b''):
        h.update(block)
    return h.hexdigest()


def verify_archive(path, spec):
    assert path.stat().st_size == spec['archive_size']
    with path.open('rb') as stream:
        assert digest(stream) == spec['archive_sha256']
    # A TAR containing uncompressed wheel ZIPs may also pass is_zipfile().
    # The original archive contract explicitly specifies TAR: do not sniff ZIP first.
    checked = []
    with tarfile.open(path) as archive:
        members = archive.getmembers()
        assert all(not Path(m.name).is_absolute() and '..' not in Path(m.name).parts and
                   (m.isfile() or m.isdir()) for m in members)
        for pin in spec['wheels']:
            matches = [m for m in members if m.isfile() and Path(m.name).name == pin['filename']]
            assert len(matches) == 1, pin['filename']
            member = matches[0]
            assert member.size == pin['size']
            with archive.extractfile(member) as stream:
                actual = digest(stream)
            assert actual == pin['sha256'], pin['filename']
            checked.append(dict(filename=pin['filename'],size=member.size,sha256=actual))
    assert checked
    return dict(archive_format='tar',bundle_sha256=spec['archive_sha256'],
        bundle_size=spec['archive_size'],wheel_count=len(checked),checked_wheels=checked,
        zip_sniffer_also_accepts=zipfile.is_zipfile(path),files_extracted=False)


def run_bootstrap(spec):
    assert Path.cwd().parts[:3] == ('/','kaggle','working'), 'Kaggle only'
    start = time.monotonic()
    candidates = sorted((Path.cwd().parent/'input').rglob('offline-wheels.bin'))
    assert len(candidates) == 1, 'Pinned archive mount missing or ambiguous'
    proof = verify_archive(candidates[0],spec)
    import numpy
    assert numpy.__version__ == '2.1.3'
    result = dict(status='COMPLETE_C3_CPU_BOOTSTRAP',bootstrap_pass=True,
        account=spec['account'],cpu_only=True,compute_location='Kaggle',
        python=platform.python_version(),numpy=numpy.__version__,
        scientific_computation=False,models_or_waveforms_loaded=False,
        wall_s=time.monotonic()-start,**proof)
    folder = Path('c3-bootstrap')
    folder.mkdir(exist_ok=True)
    (folder/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)

run_bootstrap({'account': 'cementtttt', 'archive_sha256': '9d2fd976c0eb7c40f5117d591c295579a80a03c248237f1f917d6afd137ce352', 'archive_size': 25876480, 'wheels': [{'package': 'transformers', 'version': '4.57.1', 'filename': 'transformers-4.57.1-py3-none-any.whl', 'url': 'https://files.pythonhosted.org/packages/71/d3/c16c3b3cf7655a67db1144da94b021c200ac1303f82428f2beef6c2e72bb/transformers-4.57.1-py3-none-any.whl', 'size': 11990925, 'sha256': 'b10d05da8fa67dc41644dbbf9bc45a44cb86ae33da6f9295f5fbf5b7890bd267', 'upstream_metadata_sha256': '7578836774f9bbc5cc6f048cb49782b566d36843ef7962ba258fde29dc22fe90', 'source': 'https://pypi.org/pypi/transformers/4.57.1/json'}, {'package': 'diffusers', 'version': '0.35.1', 'filename': 'diffusers-0.35.1-py3-none-any.whl', 'url': 'https://files.pythonhosted.org/packages/06/a7/c53f294f34d9e1584388721b3d7aa024ea1ac46e86d0c302fc3db40ed960/diffusers-0.35.1-py3-none-any.whl', 'size': 4121424, 'sha256': 'fe29ff10200970c7c5934c6488c213e2a77a03dad5e6fa00bbd8e1d04234cb0e', 'upstream_metadata_sha256': '081aa046d81b7c1cca567e31e7dce0b05427ae3da34711c3a9061afcda1fd0f0', 'source': 'https://pypi.org/pypi/diffusers/0.35.1/json'}, {'package': 'accelerate', 'version': '1.11.0', 'filename': 'accelerate-1.11.0-py3-none-any.whl', 'url': 'https://files.pythonhosted.org/packages/77/85/85951bc0f9843e2c10baaa1b6657227056095de08f4d1eea7d8b423a6832/accelerate-1.11.0-py3-none-any.whl', 'size': 375777, 'sha256': 'a628fa6beb069b8e549460fc449135d5bd8d73e7a11fd09f0bc9fc4ace7f06f1', 'upstream_metadata_sha256': '7c502da6eb0970a5f09a5a51ee43963eec84bc0961b1c5f74750b42b3d941001', 'source': 'https://pypi.org/pypi/accelerate/1.11.0/json'}, {'package': 'huggingface-hub', 'version': '0.36.0', 'filename': 'huggingface_hub-0.36.0-py3-none-any.whl', 'url': 'https://files.pythonhosted.org/packages/cb/bd/1a875e0d592d447cbc02805fd3fe0f497714d6a2583f59d14fa9ebad96eb/huggingface_hub-0.36.0-py3-none-any.whl', 'size': 566094, 'sha256': '7bcc9ad17d5b3f07b57c78e79d527102d08313caa278a641993acddcb894548d', 'upstream_metadata_sha256': '43e675d47840ae02ba3507750b371722a11b665861751a47f4475f0488c97f1c', 'source': 'https://pypi.org/pypi/huggingface-hub/0.36.0/json'}, {'package': 'tokenizers', 'version': '0.22.1', 'filename': 'tokenizers-0.22.1-cp39-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.whl', 'url': 'https://files.pythonhosted.org/packages/d0/c6/dc3a0db5a6766416c32c034286d7c2d406da1f498e4de04ab1b8959edd00/tokenizers-0.22.1-cp39-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.whl', 'size': 3250221, 'sha256': 'e2ef6063d7a84994129732b47e7915e8710f27f99f3a3260b8a38fc7ccd083f4', 'upstream_metadata_sha256': '5d6fd3c3adcd691247f9aaf656d27cf8e1f092c75ac038e102d48adea74b0f2e', 'source': 'https://pypi.org/pypi/tokenizers/0.22.1/json'}, {'package': 'audiobox-aesthetics', 'version': '0.0.4', 'filename': 'audiobox_aesthetics-0.0.4-py3-none-any.whl', 'url': 'https://files.pythonhosted.org/packages/63/92/1b1264ad5e70a8e61427b6807c883bcfac14315b2c394ff4129a52c2e46d/audiobox_aesthetics-0.0.4-py3-none-any.whl', 'size': 38040, 'sha256': 'e9e596c2a6180e3cf3aa92013bfc838ba46b109603c1fc00c6ed7e3b4054291a', 'upstream_metadata_sha256': 'ccea36ff95d8e303155f407c6dc993f3a26851f787847ca62e5245e4384d9fe0', 'source': 'https://pypi.org/pypi/audiobox-aesthetics/0.0.4/json'}, {'package': 'laion-clap', 'version': '1.1.7', 'filename': 'laion_clap-1.1.7-py3-none-any.whl', 'url': 'https://files.pythonhosted.org/packages/ab/ea/6fb3d90bc1d85e6039506c248009e7f195456b81efa0a7aa413b3e13eb04/laion_clap-1.1.7-py3-none-any.whl', 'size': 1501329, 'sha256': '5451024fb9563a6f781945648151d2342845c0e06efb9304c4a9e08ae5711209', 'upstream_metadata_sha256': '01b4bc3a95ecabd744eebe1ee687342b16c135ea12226a6e7043d4e32c65c5f0', 'source': 'https://pypi.org/pypi/laion-clap/1.1.7/json'}, {'package': 'torchlibrosa', 'version': '0.1.0', 'filename': 'torchlibrosa-0.1.0-py3-none-any.whl', 'url': 'https://files.pythonhosted.org/packages/3e/af/ccf007edf442c3c0cd3a98be2c82bc99edc957c04436a759b6e1e01077e0/torchlibrosa-0.1.0-py3-none-any.whl', 'size': 11741, 'sha256': '89b65fd28b833ceb6bc74a3d0d87e2924ddc5a845d0a246b194952a4e12a38cb', 'upstream_metadata_sha256': 'b2bd7aacfb85ac71b8e38b942c48d657d7977f1e4731ad4abdcce8aac290c746', 'source': 'https://pypi.org/pypi/torchlibrosa/0.1.0/json'}, {'package': 'timm', 'version': '1.0.22', 'filename': 'timm-1.0.22-py3-none-any.whl', 'url': 'https://files.pythonhosted.org/packages/d6/14/fc04d491527b774ec7479897f5861959209de1480e4c4cd32ed098ff8bea/timm-1.0.22-py3-none-any.whl', 'size': 2530238, 'sha256': '888981753e65cbaacfc07494370138b1700a27b1f0af587f4f9b47bc024161d0', 'upstream_metadata_sha256': 'a98418edb2b59f67dce8741a48df38a09e3c8793c549c779ce978cda19daedd3', 'source': 'https://pypi.org/pypi/timm/1.0.22/json'}, {'package': 'submitit', 'version': '1.5.3', 'filename': 'submitit-1.5.3-py3-none-any.whl', 'url': 'https://files.pythonhosted.org/packages/db/80/90e0a0f4008f6572de58b042b1db9daced15d348a3586dda5efc9faba65e/submitit-1.5.3-py3-none-any.whl', 'size': 75463, 'sha256': 'ccc35100da12fe916541489deccccb6b9fa93dae8c01ade53e7f643552dc1795', 'upstream_metadata_sha256': 'a68ea93cded49212a857e6cf4a017b4348e722c9b86ad5dad44e6a77be0e5ce0', 'source': 'https://pypi.org/pypi/submitit/1.5.3/json'}, {'package': 'pyloudnorm', 'version': '0.1.1', 'filename': 'pyloudnorm-0.1.1-py3-none-any.whl', 'url': 'https://files.pythonhosted.org/packages/58/f5/6724805521ab4e723a12182f92374031032aff28a8a89dc8505c52b79032/pyloudnorm-0.1.1-py3-none-any.whl', 'size': 9636, 'sha256': 'd7f12ebdd097a464d87ce2878fc4d942f15f8233e26cc03f33fefa226f869a14', 'upstream_metadata_sha256': '7b60d51cc986e2e0bac8bb3c9187de8fe0f24d603af30961e1aab6761e835f77', 'source': 'https://pypi.org/pypi/pyloudnorm/0.1.1/json'}, {'package': 'sentencepiece', 'version': '0.2.1', 'filename': 'sentencepiece-0.2.1-cp313-cp313-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl', 'url': 'https://files.pythonhosted.org/packages/96/df/0cfe748ace5485be740fed9476dee7877f109da32ed0d280312c94ec259f/sentencepiece-0.2.1-cp313-cp313-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl', 'size': 1387882, 'sha256': 'c7f0fd2f2693309e6628aeeb2e2faf6edd221134dfccac3308ca0de01f8dab47', 'upstream_metadata_sha256': 'a576ae42e84241dc75acf9e3642a1ef7f0c2eb8bcbd2ac31eaa0669e3aeed34a', 'source': 'https://pypi.org/pypi/sentencepiece/0.2.1/json'}]})
