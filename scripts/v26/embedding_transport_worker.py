"""Write a sealed metadata shard on Kaggle; no audio/model/statistical compute."""
import base64
import hashlib
import json
from pathlib import Path
import zlib


def main(spec):
    assert Path('/kaggle/input').exists()
    chunk = spec['chunk']
    raw = zlib.decompress(base64.b64decode(chunk['payload']))
    assert hashlib.sha256(raw).hexdigest() == chunk['sha256'] and len(raw) == chunk['bytes']
    path = Path(chunk['path'])
    assert path.parent == Path('embedding-transport') and path.suffix == '.f64'
    path.parent.mkdir(exist_ok=False); path.write_bytes(raw)
    result = dict(status='COMPLETE_EXACT_EMBEDDING_TRANSPORT',
        chunk={k:v for k,v in chunk.items() if k != 'payload'},
        embeddings_sha256=spec['embeddings_sha256'],
        project_audio_accessed=False, model_weights_loaded=False, metrics_computed=False)
    (path.parent/'result.json').write_text(json.dumps(result, indent=2)+'\n')
