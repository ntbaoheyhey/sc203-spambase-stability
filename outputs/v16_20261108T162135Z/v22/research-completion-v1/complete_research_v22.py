"""Seal reading provenance and checkpoint the new prospective documents."""
import json
from pathlib import Path
import shutil
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, sha, utc

reenter()
dest = Path('outputs/v16_20261108T162135Z/v22/research-completion-v1')
assert not (dest/'receipt.json').exists(), 'Preserve completed reading evidence'
sources = [
    ('AudioGAR', '.qa/v21/v22-literature/AudioGAR', 'https://arxiv.org/html/2610.05691v1'),
    ('PGSR', '.qa/v21/v22-literature/PGSR', 'https://arxiv.org/html/2608.09133v2'),
    ('Transfer VAE Training', '.qa/v21/v22-literature/Transfer_VAE_Training', 'https://arxiv.org/html/2507.20291v1'),
    ('DisCoder', '.qa/v21/v22-literature/DisCoder', 'https://arxiv.org/html/2502.12759v1'),
    ('Latent upsample/upmix', '.qa/v21/v22-literature/Upsample_Upmix', 'https://arxiv.org/html/2506.00681v2'),
    ('SonicMaster', '.qa/v21/research/sonicmaster', 'https://arxiv.org/html/2508.03448'),
]
records = []
for name, stem, url in sources:
    paths = [Path(stem+suffix) for suffix in ('.html', '.txt')]
    assert all(p.is_file() for p in paths)
    records.append(dict(name=name, url=url, accessed_date='2026-11-11',
        scope='Primary methods/results/limitations read; prior full-text continuity retained',
        files=[dict(path=str(p), sha256=sha(p), bytes=p.stat().st_size) for p in paths]))
documents = [Path('docs/v22')/name for name in
             ('RESEARCH_v22.md', 'PARETO_PROTOCOL.md', 'DIRECTION_PROPOSAL.md')]
record = dict(utc=utc(), status='RESEARCH_AND_PROSPECTIVE_PROTOCOLS_COMPLETE',
    sources=records, documents=[dict(path=str(p), sha256=sha(p)) for p in documents],
    search=dict(path=str(dest/'search-result.json'), sha256=sha(dest/'search-result.json'),
        queries=['"SonicMaster" "codec" "bottleneck"',
                 'audio restoration decoder fine tuning 2025 2026 ICASSP Interspeech ISMIR WASPAA AudioGAR DisCoder',
                 '"SonicMaster" "autoencoder" reconstruction loss fraction share']),
    additional_live_searches=['"audio" "decoder" "fine-tuning" "WASPAA" "2025"',
        '"audio" "decoder" "restoration" "ISMIR" "2025"',
        '"SonicMaster" "bottleneck share"', '"SonicMaster" "VAE" "ablation"'],
    primary_web_pages_opened=['https://github.com/ETH-DISCO/discoder',
        'https://www.itu.int/rec/R-REC-BS.1534'],
    novelty='Scoped search found prior bottleneck hypothesis, not exact SC203 share decomposition; no proof of priority',
    main_method='FGD', self_switch=False, rubric_total=4, rubric_denominator=18,
    training_jobs=0, scientific_metrics=0, new_audio_bytes=0, gpu_hours=0,
    pending=['complete registered Phase R extension', 'paired DFT runtime and F0 integration',
        'real Pareto blends/scoring', 'training and empirical switch evidence', 'listening recruitment authorization'])
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest/'complete_research_v22.py')
with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
    stream.write('\n## '+record['utc']+' — research and prospective comparison closed\n\n'
        '| Item | State | Evidence |\n|---|---|---|\n'
        '| V.5 full-text research, red team, scoped novelty, costed listening proposal | DONE | `docs/v22/RESEARCH_v22.md`; source hashes in `'+str(dest/'receipt.json')+'` |\n'
        '| V.6 main-direction review | DONE / no switch | `docs/v22/DIRECTION_PROPOSAL.md`; 4/18, empirical criteria missing |\n'
        '| X/S blend reporting specification | DONE, execution NOT STARTED | `docs/v22/PARETO_PROTOCOL.md` |\n'
        '| Matched DFT code/contracts | DONE locally, remote validation pending | `docs/v22/DFT_DESIGN.md` |\n'
        '| Combined Phase R / F0 / F1 / F2 | IN PROGRESS / NOT STARTED / NOT STARTED / NOT STARTED | Original extension scorers remain owned; gates unchanged |\n'
        '\nNo new authorization, job, scientific score or main-method switch. SonicMaster already states a latent-bottleneck hypothesis; proposed novelty is narrowed accordingly.\n')
progress('RESULT v22/research and prospective Pareto: full-text findings, scoped novelty, costed listening plan and 4/18 no-switch rubric recorded; original hypothesis credited. No scientific metric, audio, job or GPU. Evidence='+str(dest/'receipt.json'))
checkpoint('v22 complete decoder research and comparison protocol',
    'Monitor original extension scorers and collect terminal seals once; prepare unchanged combined analysis, then paired DFT/F0 integration while gates remain closed.',
    [*documents, dest, 'docs/v22/RECONCILE_v22.md'])
print(json.dumps(dict(status=record['status'], receipt=str(dest/'receipt.json'))), flush=True)
