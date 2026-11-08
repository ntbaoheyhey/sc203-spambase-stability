"""Fetch the primary VAE-prior/Wiener-mask precedent; does not claim a read."""
from common import *
import urllib.request


def main():
    prior = OUT/'mask-prior-fetch-launch.json'
    failure = OUT/'literature/mask-prior/result.json'
    if prior.exists() and not failure.exists():
        put(failure, {'utc': now(), 'status': 'FAIL', 'error': 'TLS hostname mismatch on original university PDF host',
                      'original_intent': artifact(prior), 'receipt_timing': 'retrospective', 'verification_bypassed': False})
        with REGISTRY.open('a') as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            stream.write(json.dumps(dict(read(prior), run_id='v16_mask_prior_fetch', status='FAIL',
                                         artifacts=[artifact(failure)], wall_s=None, t4_hours=0))+'\n')
    ctx = launch('mask-prior-fetch-arxiv', 'scripts/v16/fetch_mask_prior.py', device='network',
                 parameters={'paper': 'Bando et al., ICASSP 2018', 'new_dataset': False})
    url = 'https://arxiv.org/pdf/1710.11439'
    dest = OUT / 'literature/mask-prior-arxiv'
    dest.mkdir()
    put(dest/'intent.json', {'utc': now(), 'url': url, 'read_status': 'UNVERIFIED'})
    path = OUT/'local-only/literature/bando2018.pdf'
    with urllib.request.urlopen(url, timeout=45) as response:
        body = response.read()
        assert body.startswith(b'%PDF')
    with path.open('xb') as f: f.write(body)
    textpath = path.with_suffix('.txt')
    subprocess.run(['pdftotext', '-layout', str(path), str(textpath)], check=True)
    put(dest/'result.json', {'utc': now(), 'url': url, 'pdf': artifact(path),
                            'text': artifact(textpath), 'read_status': 'UNVERIFIED'})
    record(ctx, 'v16_mask_prior_fetch_arxiv', [dest/'result.json'], status='downloaded_reading_pending')


if __name__ == '__main__':
    main()
