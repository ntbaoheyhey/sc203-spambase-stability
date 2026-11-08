"""Archive primary full texts for reading; downloading is not a read claim."""
from common import *
import concurrent.futures
import urllib.request

SOURCES = [
    ('2407.14358', 'Stable Audio Open', True),
    ('2402.04825', 'Fast Timing-Conditioned Latent Audio Diffusion', True),
    ('2409.11145', 'High-Resolution Speech Restoration with Latent Diffusion Model', True),
    ('2306.04632', 'Designing a Better Asymmetric VQGAN for StableDiffusion', True),
    ('2509.14912', 'Back to Ear: Perceptually Driven High Fidelity Music Reconstruction', True),
    ('2507.07867', 'Re-Bottleneck: Latent Re-Structuring for Neural Audio Autoencoders', True),
    ('2409.05116', 'Diffusion-based Speech Enhancement with Schrodinger Bridge and Symmetric Noise Schedule', True),
    ('2601.21940', 'DisContSE: Single-Step Diffusion Speech Enhancement Based on Joint Discrete and Continuous Embeddings', True),
    ('2506.16231', 'EDNet: A Distortion-Agnostic Speech Enhancement Framework with Gating Mamba Mechanism and Phase Shift-Invariant Training', True),
    ('2408.04773', 'Exploiting Consistency-Preserving Loss and Perceptual Contrast Stretching to Boost SSL-based Speech Enhancement', True),
    ('2603.02641', 'Rethinking Training Targets, Architectures and Data Quality for Universal Speech Enhancement', True),
    ('2511.11686', 'Regularized Schrodinger Bridge via Distortion-Perception Perturbation for High-Fidelity Speech Enhancement', True),
    ('2310.11781', 'Blind Estimation of Audio Effects Using an Auto-Encoder Approach and Differentiable Digital Signal Processing', True),
    ('2504.04751', 'Unsupervised Estimation of Nonlinear Audio Effects: Comparing Diffusion-Based and Adversarial Approaches', True),
    ('2305.07015', 'Exploiting Diffusion Prior for Real-World Image Super-Resolution', True),
    ('1911.07023', 'Effectively Unbiased FID and Inception Score and Where to Find Them', True),
    ('2311.01616', 'Adapting Frechet Audio Distance for Generative Music Evaluation', False),
    ('2309.07314', 'AudioSR: Versatile Audio Super-resolution at Scale', False),
    ('1711.06077', 'The Perception-Distortion Tradeoff', False),
]


def main():
    ctx = launch('literature-fetch', 'scripts/v16/fetch_literature.py', device='network',
                 parameters={'workers': 2, 'read_claim': False, 'sources': SOURCES})
    guard = mutex('literature-fetch')
    dest = OUT/'literature'; dest.mkdir()
    local = OUT/'local-only/literature'; local.mkdir()
    put(dest/'intent.json', {'utc': now(), 'sources': SOURCES, 'gpu_hours': 0,
                            'read_status': 'UNVERIFIED until manually read'})
    def fetch(source):
        ident, title, candidate_new = source
        stop()
        result = {'id': ident, 'expected_title': title, 'candidate_new': candidate_new,
                  'url': 'https://arxiv.org/pdf/'+ident, 'read_status': 'UNVERIFIED'}
        try:
            with urllib.request.urlopen(result['url'], timeout=60) as response:
                body = response.read(); result['resolved_url'] = response.url
                assert body.startswith(b'%PDF'), 'Expected a PDF'
            p = local/(ident+'.pdf'); p.write_bytes(body)
            t = local/(ident+'.txt')
            subprocess.run(['pdftotext', '-layout', str(p), str(t)], check=True)
            result.update(status='downloaded_not_yet_read', pdf=artifact(p), text=artifact(t),
                          lines=len(t.read_text().splitlines()), words=len(t.read_text().split()))
        except Exception as error:
            result.update(status='UNVERIFIED_FETCH_FAILED', error_type=type(error).__name__, message=redact(str(error)))
        put(dest/(ident+'-fetch.json'), result)
        print(json.dumps({k:v for k,v in result.items() if k not in ('pdf','text')},ensure_ascii=False), flush=True)
        return result
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(fetch, SOURCES))
    put(dest/'fetch-result.json', {'utc':now(), 'sources':rows, 'read_claim':False})
    record(ctx, 'v16_literature_fetch', [dest/'fetch-result.json'], status='downloaded_reading_pending')


if __name__ == '__main__': main()
