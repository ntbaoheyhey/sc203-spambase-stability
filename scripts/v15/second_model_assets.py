"""Inspect and pin official model card/checkpoint before any new model inference."""
from common import *
import requests


def main():
    ctx = launch('second-model-assets', 'scripts/v15/second_model_assets.py', device='network-read')
    guard = mutex('second-model-download')
    dest = OUT/'second-model'
    dest.mkdir()
    root = OUT/'local-only/apollo'
    transport = []
    def fetch(url, name):
        stop()
        response = requests.get(url, timeout=60)
        put(dest/(name+'-http.json'), {'utc': now(), 'url': url, 'http_status': response.status_code,
                                     'automatic_retries': 0, 'sha256': hashlib.sha256(response.content).hexdigest(), 'bytes': len(response.content)})
        response.raise_for_status()
        return response.content
    meta = json.loads(fetch('https://huggingface.co/api/models/JusperLee/Apollo?blobs=true', 'metadata'))
    revision = meta['sha']
    assert meta['cardData']['license'] == 'cc-by-sa-4.0'
    put(dest/'hf-metadata.json', meta)
    card = fetch(f'https://huggingface.co/JusperLee/Apollo/raw/{revision}/README.md', 'model-card')
    with (root/'MODEL_CARD.md').open('xb') as stream: stream.write(card)
    checkpoint = next(x for x in meta['siblings'] if x['rfilename'] == 'pytorch_model.bin')
    expected = checkpoint['lfs']['sha256']
    data = fetch(f'https://huggingface.co/JusperLee/Apollo/resolve/{revision}/pytorch_model.bin', 'checkpoint')
    assert hashlib.sha256(data).hexdigest() == expected, 'checkpoint hash mismatch; stop branch'
    path = root/'pytorch_model.bin'
    with path.open('xb') as stream: stream.write(data)
    sources = [artifact(p) for p in sorted(root.rglob('*')) if p.is_file()]
    put(dest/'assets.json', {'utc': now(), 'revision': revision, 'checkpoint': artifact(path), 'sources': sources,
                            'code_source': 'GitHub connector JusperLee/Apollo main; exact per-file SHA256 pins',
                            'license': 'CC-BY-SA-4.0 code and official model card; local research use',
                            'inference_started': False})
    record(ctx, 'v15_second_model_assets', [dest/'assets.json', dest/'hf-metadata.json'])


if __name__ == '__main__': main()
