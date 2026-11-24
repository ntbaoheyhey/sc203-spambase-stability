"""Restore only a WAV PEAK timestamp to reproduce a locked container SHA on Kaggle."""
import hashlib
from pathlib import Path
import struct


def restore_peak_timestamp(path, expected_sha256, bounds):
    assert Path('/kaggle/input').exists(), 'Audio/container work stays on Kaggle'
    path = Path(path)
    original = path.read_bytes()
    before = hashlib.sha256(original).hexdigest()
    if before == expected_sha256:
        return dict(before_sha256=before, after_sha256=before, changed_bytes=0)
    assert original[:4] == b'RIFF' and original[8:12] == b'WAVE'
    peaks, position = [], 12
    while position + 8 <= len(original):
        tag = original[position:position+4]
        size = struct.unpack_from('<I', original, position+4)[0]
        assert position + 8 + size <= len(original)
        if tag == b'PEAK':
            assert size >= 8 and struct.unpack_from('<I', original, position+8)[0] == 1
            peaks.append(position+12)
        position += 8 + size + size % 2
    assert len(peaks) == 1, 'Only one known PEAK timestamp may be repaired'
    offset = peaks[0]
    start, stop = bounds
    assert isinstance(start, int) and isinstance(stop, int) and 0 < stop-start <= 1800
    raw = bytearray(original)
    for candidate in range(start, stop+1):
        struct.pack_into('<I', raw, offset, candidate)
        if hashlib.sha256(raw).hexdigest() == expected_sha256:
            assert raw[:offset] == original[:offset] and raw[offset+4:] == original[offset+4:]
            path.write_bytes(raw)
            return dict(before_sha256=before, after_sha256=expected_sha256,
                metadata_field='RIFF PEAK timestamp', field_offset=offset,
                previous_timestamp=struct.unpack_from('<I', original, offset)[0],
                restored_timestamp=candidate, candidates_checked=candidate-start+1,
                changed_bytes=sum(a != b for a, b in zip(original[offset:offset+4], raw[offset:offset+4])),
                every_other_byte_unchanged=True, data_and_format_unchanged=True)
    raise AssertionError('Timestamp-only remedy did not reproduce the locked whole-file SHA')
