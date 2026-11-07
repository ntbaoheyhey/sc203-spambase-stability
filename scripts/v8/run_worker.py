"""Compatibility entrypoint; the original R1-locked worker remains immutable."""
import argparse
from pathlib import Path
from sonic_v8 import worker
from sonic_v8.audio_io import load_audio

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--inputs', type=Path, required=True)
    p.add_argument('--metric-assets', type=Path, required=True)
    p.add_argument('--max-seconds', type=int, required=True)
    worker.load_audio = load_audio
    worker.run(p.parse_args())
