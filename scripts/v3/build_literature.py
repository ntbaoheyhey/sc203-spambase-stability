"""Build bibliography from explicitly reviewed source records, not guessed arXiv IDs."""
import argparse
import json
from pathlib import Path
import re
import sys

from msr_lab.provenance import run_directory, sha256, write_json

OLD = Path('results/v3/literature-20261102')
CORRECTED = Path('results/v3/literature-corrections-20261102T0621')
NOTES = {
    'msr': ('Defines recovery of unprocessed stems and describes RawStems and U-Former.', 'Distinguish raw-target MSR from separation against processed stems.'),
    'xlance': ('Describes sequential BS-RoFormer separation, denoise and dereverb modules.', 'Motivates the inherited modular pipeline; system ranking is not evidence for every ablation.'),
    'restoreseparate': ('Describes mixture restoration, multi-stem separation and stem-specific restoration experts.', 'Directly overlaps restoration ordering; do not claim that pre/post modular restoration itself is novel.'),
    'msrbench': ('Describes professionally mixed raw/processed pairs and real-world degradation augmentations.', 'Provides appropriate raw targets, but its abstract does not establish independent song identities for our pilot.'),
    'challenge': ('Summarizes objective and subjective evaluations of MSR systems.', 'Challenge metrics and listener results cannot be attributed to this pilot.'),
    'sisdr': ('Argues that BSS_eval SDR can be misleading and proposes SI-SDR.', 'Motivates a fixed projection metric and caution about perceptual interpretation.'),
    'bsroformer': ('Uses band-split complex spectrogram representations and rotary-position transformers.', 'Backbone context; extra training data is a contamination and comparison concern.'),
    'htdemucs': ('Combines temporal/spectral U-Nets with cross-domain attention.', 'Alternative separator family; its abstract distinguishes training with extra songs.'),
    'moisesdb': ('Introduces hierarchically organized sources beyond four stems.', 'Candidate song metadata and target taxonomy; processed stems do not establish dry references.'),
    'demucs': ('Proposes waveform extraction and weakly supervised remixing of unlabeled data.', 'Early Demucs context; overlaps the later waveform paper, not independent evidence for our claim.'),
    'hybrid': ('Combines waveform and spectrogram separation domains.', 'Separating architecture from training data is necessary in comparisons.'),
    'bsrnn': ('Splits spectrograms into bands and models band/time sequences.', 'Explains frequency-specific separator processing without predicting a restoration benefit.'),
    'demucs_waveform': ('Compares Conv-TasNet and Demucs and reports artifacts and source bleeding.', 'Naturalness and interference can disagree with a single objective score.'),
    'dfnet': ('Combines ERB gains and complex deep filtering for low-complexity speech enhancement.', 'Speech priors are an explicit domain-transfer risk for music restoration.'),
    'speechdemucs': ('Presents causal waveform speech enhancement with time/frequency objectives.', 'Enhancement architectures are relevant, but speech benchmark performance is not music evidence.'),
    'nisqa': ('Predicts multidimensional speech quality, including noisiness and coloration.', 'Speech-only quality predictions must not be presented as validated music listener scores.'),
    'cdpam': ('Learns perceptual similarity through contrastive representations and human triplets.', 'Potential diagnostic metric; requires domain and checkpoint qualification before use.'),
    'visqol': ('Describes an open source speech/audio quality tool and its limitations.', 'Preferred candidate objective perceptual metric in audio mode; no ViSQOL result has been run here.'),
    'dnsmos': ('Introduces a non-intrusive perceptual metric for speech noise suppressors.', 'Not a substitute for music listening tests.'),
    'scnet': ('Uses frequency-dependent sparse compression for efficient separation.', 'Shows that band treatment and compute cost vary across separator architectures.'),
    'bss_eval': ('Verified title, authors, DOI and publication year only.', 'Background evaluation reference; no claim of having read the method from Crossref metadata.'),
    'efron': ('Abstract introduces resampling to estimate sampling distributions.', 'Resample independent songs, not augmented clips; cluster design is our protocol choice.'),
    'wilcoxon': ('Verified title, author, DOI and publication year only.', 'Historical rank-test reference; distributional assumptions must be stated separately.'),
    'musdb': ('Read the release description, folder/signal specification and component license terms.', 'Candidate named-song roster; research permission is source-specific and targets are processed.'),
    'mushra': ('Read the ITU recommendation landing page and version/status information.', 'Listening protocol context; no listener data or MUSHRA compliance claim.'),
    'openunmix': ('Read the JOSS landing page, bibliographic metadata and links to the reference implementation.', 'Reproducible separator software reference; not a full-method reading.'),
    'dfnettwo': ('Abstract describes more efficient full-band speech enhancement for embedded devices.', 'Corrected reference for speech enhancement; does not establish music suitability.'),
    'nara': ('Selected paper sections describe delayed multichannel prediction of late reverberation and iterative estimation of variance and filters.', 'MIT implementation offers an independent restoration toolkit; early-speech targets and assumptions do not automatically transfer to music.'),
}


def records():
    result = []
    for key, (finding, relevance) in NOTES.items():
        if key == 'nara':
            path = Path('results/v3/literature-methods-20261102T0626/nara_paper.pdf')
            record = {'title': 'NARA-WPE: A Python package for weighted prediction error dereverberation in Numpy and Tensorflow for online and offline processing',
                      'authors': ['Drude, Lukas', 'Heymann, Jahn', 'Boeddeker, Christoph', 'Haeb-Umbach, Reinhold'],
                      'year': '2018', 'url': 'https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf',
                      'read_scope': 'paper abstract, introduction, scenario and offline WPE equations (sections 1-4.1); documentation and citation metadata; not a full experimental-method audit',
                      'status': 200}
        elif key == 'openunmix':
            path = CORRECTED / 'openunmix_metadata.json'
            raw = json.loads(path.read_text()); m = raw['metadata']
            record = {'title': m['title'][0], 'authors': [a['family'] + ', ' + a['given'] for a in m['author']],
                      'year': str(m['issued']['date-parts'][0][0]), 'doi': m['DOI'],
                      'url': 'https://joss.theoj.org/papers/10.21105/joss.01667',
                      'read_scope': 'JOSS landing page and Crossref metadata only', 'status': raw['status']}
        elif key == 'dfnettwo':
            path = CORRECTED / 'dfnettwo.json'; raw = json.loads(path.read_text())
            record = {'title': raw['citation_title'][0], 'authors': raw['authors'],
                      'year': raw['citation_date'][0][:4], 'url': raw['url'],
                      'read_scope': 'abstract and bibliographic metadata', 'status': raw['status']}
        else:
            path = OLD / (('spleeter' if key == 'demucs_waveform' else key) + '.json')
            record = json.loads(path.read_text())
        if record.get('status') != 200 or not record.get('title'):
            raise ValueError(f'Unverified record: {key}')
        if key == 'mushra':
            record.update(year='2015', authors=['{International Telecommunication Union}'])
        record.update(key=key, source=str(path), source_sha256=sha256(path),
                      finding=finding, relevance=relevance, reviewed_utc_date='2026-11-02')
        result.append(record)
    return result


def tex(text):
    return str(text).replace('&', r'\&').replace('%', r'\%').replace('_', r'\_')


def build():
    sources = records(); bib = []; log = ['# Literature reading log', '',
        'Reviewed 2026-11-02. This is a scoped reading log, not a claim of full-text review. ',
        'ArXiv entries use the submission year in the archived metadata. Numbers reported by other authors are not our experiment results.', '',
        '## Corrections and exclusions', '',
        '- Exclude arXiv 1909.08496 (ReRAM), 2206.00312 (waveguides), and 1805.04755 (variable importance): wrong mappings in the inherited fetch script.',
        '- Rename the former `spleeter` key to `demucs_waveform`: arXiv 1911.13254 is a Demucs paper. No Spleeter citation is claimed.',
        '- Open-Unmix is JOSS DOI 10.21105/joss.01667; DeepFilterNet2 is arXiv 2205.05474.',
        '- NARA institutional page timed out, but the university PDF and official documentation subsequently opened successfully. Holm PDF returned HTTP 403 and both JSTOR fetches returned 420; Holm is not counted below.',
        '- Retain original JSON records unchanged. Successful HTTP access alone does not validate subject relevance.', '']
    for r in sources:
        fields = {'title': '{' + tex(r['title']) + '}', 'author': ' and '.join(tex(a) for a in r['authors']),
                  'year': r['year'], 'url': r['url']}
        if r.get('doi'): fields['doi'] = r['doi']
        arxiv = re.search(r'arxiv.org/abs/([0-9.]+)', r['url'])
        if arxiv: fields.update(eprint=arxiv[1], archivePrefix='arXiv')
        bib.append('@misc{' + r['key'] + ',\n' + ',\n'.join(f'  {k} = {{{v}}}' for k, v in fields.items()) + '\n}\n')
        log += [f"## `{r['key']}` — {r['title']}", '', f"Source: {r['url']}",
                f"Read: **{r['read_scope']}**. Archive: `{r['source']}` (SHA256 `{r['source_sha256']}`).",
                f"Finding: {r['finding']}", f"Relevance: {r['relevance']}", '']
    Path('refs.bib').write_text('\n'.join(bib))
    Path('docs/LIT_LOG.md').write_text('\n'.join(log))
    return sources


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--out', required=True); a = p.parse_args()
    with run_directory(a.out, ' '.join(sys.argv), kind='literature_review'):
        sources = build()
        write_json(Path(a.out) / 'reviewed_sources.json', sources)
        print(f'{len(sources)} reviewed sources; refs.bib and docs/LIT_LOG.md generated')
