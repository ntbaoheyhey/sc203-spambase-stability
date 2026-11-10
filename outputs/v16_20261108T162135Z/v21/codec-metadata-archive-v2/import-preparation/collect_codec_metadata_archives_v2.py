"""Import the diagnosed recovery with unchanged original byte-verification."""
import json
from pathlib import Path
import subprocess
import collect_codec_metadata_archives as original

original.ROOT = original.BASE.parent/'v21/codec-metadata-archive-v2'
original.EXPORT = original.BASE/'codec-metadata-export-v2'

if __name__ == '__main__':
    commands = subprocess.check_output(['ps','-axo','command'],text=True).splitlines()
    for job in json.loads((original.EXPORT/'inputs.json').read_text())['jobs']:
        folder = original.BASE/job['name']
        assert not any('collect-json' in line and str(folder) in line and ' -lc ' not in line
                       for line in commands), 'Preserve existing original collector'
    original.collect()
