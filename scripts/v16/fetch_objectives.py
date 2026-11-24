"""Archive one additional primary source; fetching is not a reading claim."""
from common import *
import urllib.request


def main():
    ctx = launch('fetch-objectives', __file__, device='network', parameters={
        'url': 'https://arxiv.org/pdf/2409.10753', 'read_claim': False})
    dest = OUT/'literature/objectives'; dest.mkdir()
    put(dest/'intent.json', dict(utc=now(), **ctx['parameters']))
    local = OUT/'local-only/literature'
    p = local/'2409.10753.pdf'; t = local/'2409.10753.txt'
    assert not p.exists() and not t.exists()
    with urllib.request.urlopen(ctx['parameters']['url'], timeout=45) as response:
        body = response.read(); resolved = response.url
    assert body.startswith(b'%PDF')
    p.write_bytes(body)
    subprocess.run(['pdftotext', '-layout', str(p), str(t)], check=True)
    result = dict(utc=now(), status='DOWNLOADED_NOT_YET_READ', url=resolved,
                  pdf=artifact(p), text=artifact(t), lines=len(t.read_text().splitlines()))
    put(dest/'result.json', result)
    record(ctx, 'v16_fetch_objectives', [dest/'intent.json', dest/'result.json'])
    print(json.dumps(result))


if __name__ == '__main__':
    main()
