"""Reuse the original score binder with the diagnosed temporary-parent remedy.

This edits launch setup only. The scientific payload and all existing owners
remain under the original binder's pin, uniqueness, and checkpoint checks.
"""
import hashlib
from pathlib import Path
import subprocess

import prepare_final_score_v23 as binding

original = Path(binding.__file__)
archived = Path(
    'outputs/v16_20261108T162135Z/v23/'
    'dft-f0-score-01-v23-binding-v2/prepare_final_score_v23.py'
)
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(archived)]) == archived.read_bytes()
assert hashlib.sha256(original.read_bytes()).digest() == hashlib.sha256(archived.read_bytes()).digest()
original_pack = binding.pack


def pack_with_temporary_parent(name, account, files, entry, spec, **kwargs):
    marker = 'from f0_final_score_worker_v23 import main\n'
    assert entry.count(marker) == 1
    remedy = "Path('/kaggle/temp').mkdir(parents=True, exist_ok=True)\n"
    assert remedy not in entry
    return original_pack(name, account, files, entry.replace(marker, remedy + marker), spec, **kwargs)


binding.pack = pack_with_temporary_parent
# The original binder archives this wrapper alongside each new binding.
binding.__file__ = __file__

if __name__ == '__main__':
    binding.main()
