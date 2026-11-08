"""Preserve the completed reading audit and the evidence-limited decision."""
from common import *

NEW = {
    '2407.14358': (2024, 'a,b'), '2509.14912': (2025, 'a,b'),
    '2306.04632': (2023, 'b'), '2402.04825': (2024, 'a,b'),
    '2409.11145': (2024, 'a,d'), '2409.05116': (2024, 'c,d'),
    '2601.21940': (2026, 'a,c'), '2507.07867': (2025, 'a,b,e'),
    '2408.04773': (2024, 'c'), '2310.11781': (2023, 'e'),
    '1710.11439': (2017, 'c'), '1911.07023': (2019, 'f'),
    '2504.04751': (2025, 'e'), '2511.11686': (2025, 'a,d'),
    '2409.10753': (2024, 'a,d'),
}


def main():
    ctx = launch('finalize-research', __file__, parameters={
        'reading_record': 'docs/v16/LIT_READING_NOTES.md',
        'new_sources_required': 15, 'recent_required': 8,
        'recent_year_rule': 'first arXiv year; conservative for 2024 venues with 2023 preprints',
        'new_methods_scored': False, 'training_started': False})
    dest = OUT/'research-final'; dest.mkdir()
    notes = Path(ctx['parameters']['reading_record']).read_text()
    prior_paths = [Path(f'docs/{v}/LIT_REVIEW_{v}.md') for v in ['v12', 'v14', 'v15']]
    prior = '\n'.join(p.read_text() for p in prior_paths)
    rows = []
    for ident, (year, groups) in NEW.items():
        assert re.search(r'^## '+re.escape(ident)+r'v\d+ — READ_FULL$', notes, re.M)
        assert ident not in prior, f'Previously counted source: {ident}'
        local = OUT/'local-only/literature'
        if ident == '1710.11439':
            candidates = list((OUT/'local-only').rglob('bando2018.txt'))
            assert len(candidates) == 1
            text_path = candidates[0]
            candidates = list((OUT/'local-only').rglob('bando2018.pdf'))
            assert len(candidates) == 1
            pdf_path = candidates[0]
        else:
            text_path, pdf_path = local/(ident+'.txt'), local/(ident+'.pdf')
        rows.append(dict(id=ident, first_preprint_year=year, groups=groups.split(','),
                         read_status='READ_FULL', new_vs_prior_reviews=True,
                         text=artifact(text_path), pdf=artifact(pdf_path)))
    recent = sum(r['first_preprint_year'] >= 2024 for r in rows)
    assert len(rows) >= 15 and recent >= 8
    assert set('abcdef') == {g for r in rows for g in r['groups']}
    prefix = '''# Literature review v16 — completed research gate

## Verified scope

Fifteen new primary sources were read in full, including **11 first posted in 2024–2026** (12 if the 2024 ICASSP publication of Peladeau–Peeters is counted by venue year). Newness was checked against the v12, v14 and v15 review catalogues. AudioSR and Gui et al. are reused background and do not count toward fifteen. Full text, section-level notes and SHA256 receipts are preserved; downloaded but unread sources remain **UNVERIFIED**. No outside data is used in an SC203 experiment.

| Required topic | Full-text evidence |
|---|---|
| (a) Latent audio restoration and codec errors | Stable Audio Open; Fast Timing-Conditioned Latent Audio Diffusion; High-Resolution Speech Restoration; DisContSE; Re-Bottleneck |
| (b) Decoder detail preservation and fine-tuning | Asymmetric VQGAN; Back to Ear; Stable Audio Open; Fast Timing-Conditioned Latent Audio Diffusion |
| (c) Generative estimates as masks/input preservation | Bando et al. VAE/NMF Wiener mask; consistency-preserving mask training; AudioSR input-band replacement (reused) |
| (d) Perception–distortion and audio Pareto evaluation | Regularized Schrödinger Bridge; Investigating Training Objectives; Blau–Michaeli foundational result (reused prior review) |
| (e) Parametric/generative inverse effects | Peladeau–Peeters blind DDSP estimation; Moliner et al. nonlinear effects; prior v14 Diff-MST/Diff2Mix/ITO-Master |
| (f) Sample-size bias and audio/CLAP FAD∞ | Chong–Forsyth; Gui et al. audio/CLAP adaptation (reused) |

## SonicMaster's actual autoencoder

Verified from the pinned run1400 inference source, checked config and deterministic-encoding receipt: `diffusers.AutoencoderOobleck`, VAE of `stabilityai/stable-audio-open-1.0`, revision `f21265c1e2710b3bd2386596943f0007f55f802e`. Stereo 44.1 kHz, encoder strides [2,4,4,8,8], product 2048, 64 continuous channels, rate 44100/2048 = **21.533203125 latent frames/s**. A 1,323,000-frame input produced 645 latent frames and 1,320,960 decoded frames. The shortening is consistent with the architecture's stride product; common-support handling was committed before B1 metrics.

Both run1400's V and SonicMaster conditioning call `latent_dist.mode()`, i.e. the Gaussian mean, not `sample()`. The posterior remains stochastic if sampled. On one official-val file on MPS, seeds 0/0/1 give identical mode latents and decodes, whereas samples change with seed. This does not establish bitwise identity across devices. Evidence: `outputs/v16_20261108T162135Z/vae-mode-check/result.json`, its pinned config, `run1400-code` source receipt and `val64-verification/run_lock.json`.

## What the literature permits us to claim

The narrow hypothesis is **transfer the edit estimated by a restored/roundtrip pair through one frozen music codec to the original waveform**, then test whether it preserves intended edits and detail under independent quality constraints. None of the fifteen read sources establishes this exact SonicMaster quotient as effective. That absence in a finite review is not proof of first invention. Generative masks, input-phase retention, spectral replacement, conditional decoders, decoder-only fine-tuning, inverse-effect hybrids and FAD∞ already exist.

Yochai Blau and Tomer Michaeli, *The Perception-Distortion Tradeoff*, CVPR 2018, pp. 6228–6237, https://arxiv.org/abs/1711.06077, is reused through `docs/v12/LIT_REVIEW_v12.md`, Q6. Author names and publication metadata were checked against the primary arXiv record on 2026-11-08. The prior record documents selective reading, so **full-reading status is UNVERIFIED and it is not counted new**. The result concerns expected distortion and output distributions; it is not a theorem that a finite mel-SSIM/PQ plot is an optimal frontier. Recent audio evidence is read in full below.

Downloaded but not counted/read in full: EDNet (2506.16231), Rethinking Training Targets (2603.02641), StableSR (2305.07015). They remain UNVERIFIED and supply no decision claim here.

## Full citations, sections read, relevance and novelty limits

'''
    body = notes[notes.index('## 2407.14358'):]
    review = DOCS/'LIT_REVIEW_v16.md'
    assert not review.exists()
    review.write_text(prefix+body)
    result = dict(utc=now(), status='READING_REQUIREMENTS_PASS', new_count=len(rows),
        recent_first_preprint_count=recent, sources=rows, prior_reviews=[artifact(p) for p in prior_paths],
        notes=artifact(DOCS/'LIT_READING_NOTES.md'), review=artifact(review),
        decision=artifact(DOCS/'NOVELTY_AND_DIRECTION_DECISION.md'),
        caveat='G-R opens only after both final documents are committed. Step0 and evaluator parity remain independent blockers.')
    put(dest/'result.json', result)
    record(ctx, 'v16_research_reading_final', [dest/'result.json', review,
        DOCS/'NOVELTY_AND_DIRECTION_DECISION.md'], status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k not in ['sources','prior_reviews']}))


if __name__ == '__main__':
    main()
