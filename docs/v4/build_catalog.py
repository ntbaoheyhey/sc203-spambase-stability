"""Build v4 research tables from opened sources plus reviewed transcriptions.
No audio/model access. Fetch receipts preserve URL, UTC, byte count and digest.
"""
import csv
import json
from pathlib import Path
import re
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
S = ROOT/'sources'
access = {r['key']: r for r in map(json.loads, (S/'access.jsonl').read_text().splitlines())}
for file in ['github_access.json', 'github_access2.json']:
    access.update({r['key']: r for r in json.loads((S/file).read_text())})


def write_csv(name, fields, rows):
    with (ROOT/name).open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields.split(','))
        writer.writeheader()
        writer.writerows(rows)


def soup(key):
    return BeautifulSoup((S/(key+'.html')).read_text(), 'html.parser')


PAPERS = {
    'beats': ('A2', 4, 'ICML2023 audio SSL anchor candidate; strong recognition baseline, khác restoration.'),
    'restore26': ('A3', 5, 'Steerable restoration bằng semantic stems; prior art chống claim broad preservation/steerability.'),
    'flowsnic': ('A3', 4, 'Music editing với inversion/attention reuse và higher-order solver để giữ structure.'),
    'audio_domain': ('A4', 4, 'FRITO frequency-regularized Transformer cho audio domain generalization; author reports ICME2023 acceptance.'),
    'msr': ('A1', 5, 'Định nghĩa MSR và RawStems; split theo stem, không đồng nghĩa global song split.'),
    'msrbench': ('A1', 5, 'Benchmark raw/processed với 12 degradation; phase làm waveform metric khó diễn giải.'),
    'challenge': ('A1', 5, 'Tổng kết challenge, ba metric objective và bảng kết quả đội tham gia.'),
    'xlance': ('A1', 5, 'System description đội thắng; sequential RoFormers và dữ liệu đã lọc.'),
    'cpjku': ('A1', 5, 'BS-RoFormer với LoRA curriculum rồi HiFi++ restoration; prior art trực tiếp H1.'),
    'cup': ('A1', 5, 'Ensemble separation và BSRNN reconstruction; prior art pipeline hai stage.'),
    'dtt': ('A1', 4, 'GAN DTTNet với RoPE cho MSR, alternative nhỏ hơn.'),
    'rsr': ('A1', 5, 'Restoration trước và sau separation, expert theo stem; chống tuyên bố novelty pre/post.'),
    'bsroformer': ('A2', 5, 'Band-split RoPE Transformer; tách rõ MUSDB-only và extra-data model.'),
    'melroformer': ('A2', 5, 'Mel-band overlap; gain phụ thuộc stem và không ưu thế toàn bộ bass.'),
    'htdemucs': ('A2', 5, 'Cross-domain Transformer Demucs; ablation context/depth và public baseline.'),
    'hybrid': ('A2', 4, 'Kết hợp waveform và spectrogram cho MSS.'),
    'scnet': ('A2', 5, 'Sparse compression, hiệu quả tham số; có đánh giá MoisesDB.'),
    'bsrnn': ('A2', 5, 'Band/sequence RNN; uSDR khác cSDR và semi-supervised extra data.'),
    'mdxv3': ('A2', 5, 'TFC-TDF U-Net v3, loss masking cho label noise và bleeding.'),
    'mimo': ('A2', 5, 'Iterative mixture consistency; public checkpoints và README museval khác metric paper.'),
    'moises': ('A2', 5, 'Dataset 240 tracks, nhiều stem, benchmark IRM/IBM/MWF và HTDemucs.'),
    'voicefixer': ('A3', 4, 'Speech restoration nhiều distortion; không là baseline MSS trực tiếp.'),
    'apollo': ('A3', 5, 'Band-sequence GAN restoration với codec degradation; model phục hồi không tách nguồn.'),
    'sonicmaster': ('A3', 5, 'Flow matching restoration/mastering với text control; prior art đa degradation.'),
    'loud': ('A3', 5, 'Domain mismatch do loudness/mastering và augmentation cho robust MSS đã được nghiên cứu.'),
    'mismatch': ('A3', 5, 'Phân tích sampling-frequency mismatch trong separation; failure mode thực tế.'),
    'sgmse': ('A3', 4, 'Diffusion speech enhancement/dereverb; sampler trade-off và cross-dataset evaluation.'),
    'mpascnet': ('A3', 4, 'Phase-aware compressed-music restoration; preprint tháng 10/2026, chưa coi là accepted.'),
    'diffusion_survey': ('A3', 4, 'Tổng quan diffusion cho speech/music restoration; phân biệt blind và conditional inverse problems.'),
    'lora': ('A4', 4, 'Low-rank adaptation; cơ sở phương pháp, không phải đóng góp mới của SC203.'),
    'film': ('A4', 4, 'Feature-wise affine conditioning; nguồn nền tảng ngoài audio.'),
    'elp': ('A4', 4, 'Adapters cho nhiều downstream speech task; không chứng minh hiệu quả MSR.'),
    'ast_adapters': ('A4', 4, 'Soft mixture of adapters cho audio/speech; ví dụ ablation theo expert.'),
    'lightadapt': ('A4', 5, 'Low-rank self-supervised post-deployment speech enhancement; prior art adaptation nhẹ.'),
    'msst': ('A4', 5, 'Framework MSS có LoRA, TTA, ensemble và ablation; giảm novelty H1/H3.'),
    'vanrijn': ('A5', 5, 'Importance thay đổi theo dataset; cần kiểm tra stability, không suy diễn một ranking phổ quát.'),
    'pedanova': ('A5', 5, 'Importance trong good-performance subspace bằng Pearson divergence.'),
    'optuna': ('A5', 5, 'HPO framework và storage trial; dùng evaluator API hiện hành riêng.'),
    'tunability': ('A5', 4, 'Tunability và chọn default/search space trên nhiều dataset.'),
    'tuningrisk': ('A5', 4, 'Non-inferiority và tuning risk; importance không đồng nhất lợi ích tuning.'),
    'repro': ('A6', 5, 'Code, checklist và reproducibility challenge; yêu cầu log đủ để recall.'),
    'modelcards': ('A6', 5, 'Ghi intended use, training/evaluation scope và hạn chế của model.'),
    'datasheets': ('A6', 5, 'Documentation dataset, collection, license và split.'),
    'seedvariance_correct': ('A6', 5, 'Ảnh hưởng seed và thực hành thống kê; ví dụ ML ngoài audio.'),
    'reforms': ('A6', 5, 'Reporting standards cho ML-based science; tránh leakage và claims quá mức.'),
}
VENUE_OVERRIDES = {
    'beats': ('ICML', 'conf', 2023),
    'apollo': ('ICASSP', 'conf', 2025), 'ast_adapters': ('INTERSPEECH', 'conf', 2024),
    'datasheets': ('Communications of the ACM', 'journal', 2021),
    'diffusion_survey': ('IEEE Signal Processing Magazine', 'journal', 2025),
    'dtt': ('ICASSP', 'conf', 2026), 'film': ('AAAI', 'conf', 2018),
    'hybrid': ('ISMIR MDX Workshop', 'workshop', 2021),
    'lightadapt': ('ICASSP', 'conf', 2026), 'loud': ('ISMIR', 'conf', 2022),
    'mismatch': ('ICASSP', 'conf', 2026), 'modelcards': ('FAT*', 'conf', 2019),
    'optuna': ('KDD Applied Data Science', 'conf', 2019), 'pedanova': ('IJCAI', 'conf', 2023),
    'scnet': ('ICASSP', 'conf', 2024), 'seedvariance_correct': ('AAAI', 'conf', 2018),
    'sgmse': ('IEEE/ACM TASLP', 'journal', 2023), 'sonicmaster': ('ICML', 'conf', 2026),
    'vanrijn': ('KDD', 'conf', 2018), 'voicefixer': ('INTERSPEECH', 'conf', 2022),
    'moises': ('ISMIR', 'conf', 2023),
}
bibliography = []
for key, (topic, relevance, contribution) in PAPERS.items():
    source = soup(key+'_abs')
    def meta(name):
        return [tag['content'] for tag in source.select(f'meta[name="citation_{name}"]')]
    title, authors, identifier = meta('title')[0], meta('author'), meta('arxiv_id')[0]
    if key == 'beats':
        authors = [tag['content'] for tag in soup('beats_pmlr').select('meta[name="citation_author"]')]
    venue, venue_type, year = VENUE_OVERRIDES.get(key, ('arXiv; publication venue not established here', 'preprint', int(meta('date')[0][:4])))
    bibliography.append(dict(key=key, title=title, authors='; '.join(authors), year=year,
        venue=venue, venue_type=venue_type, doi_or_arxiv='arXiv:'+identifier,
        url=access['beats_pmlr' if key=='beats' else key+'_abs']['url'], accessed_utc=access['beats_pmlr' if key=='beats' else key+'_abs']['accessed_utc'],
        verified='Y', topic=topic, one_line_contribution='[VERIFIED source] '+contribution, relevance=relevance))
for key, title, authors, year, venue, identifier, contribution in [
    ('fanova','An Efficient Approach for Assessing Hyperparameter Importance','Frank Hutter; Holger Hoos; Kevin Leyton-Brown',2014,'ICML','PMLR 32(1):754-762','Random forest surrogate phân rã main/pairwise variance.'),
    ('ablation','Analysing differences between algorithm configurations through ablation','Chris Fawcett; Holger H. Hoos',2016,'Journal of Heuristics','10.1007/s10732-014-9275-9','Greedy ablation path; phụ thuộc đường đi, không đồng nhất causal importance.')]:
    bibliography.append(dict(key=key,title=title,authors=authors,year=year,venue=venue,
        venue_type='conf' if key=='fanova' else 'journal',doi_or_arxiv=identifier,
        url=access[key]['url'],accessed_utc=access[key]['accessed_utc'],verified='Y',topic='A5',
        one_line_contribution='[VERIFIED source] '+contribution,relevance=5))
write_csv('bibliography.csv','key,title,authors,year,venue,venue_type,doi_or_arxiv,url,accessed_utc,verified,topic,one_line_contribution,relevance',bibliography)
with (ROOT/'refs_v4.bib').open('w') as handle:
    for row in bibliography:
        title = row['title'].replace('&', r'\&')
        authors = row['authors'].replace('; ', ' and ')
        kind = 'inproceedings' if row['venue_type']=='conf' else ('article' if row['venue_type']=='journal' else 'misc')
        handle.write(f'@{kind}{{{row["key"]},\n  title = {{{title}}},\n  author = {{{authors}}},\n  year = {{{row["year"]}}},\n  url = {{{row["url"]}}},\n')
        if row['doi_or_arxiv'].startswith('arXiv:'):
            handle.write(f'  eprint = {{{row["doi_or_arxiv"][6:]}}},\n  archivePrefix = {{arXiv}},\n')
        elif row['doi_or_arxiv'].startswith('10.'):
            handle.write(f'  doi = {{{row["doi_or_arxiv"]}}},\n')
        if kind=='inproceedings': handle.write(f'  booktitle = {{{row["venue"]}}},\n')
        if kind=='article': handle.write(f'  journal = {{{row["venue"]}}},\n')
        handle.write(f'  note = {{Verified source access {row["accessed_utc"]}; verified=Y}}\n}}\n\n')

(ROOT/'refs_v4.bib').write_text((ROOT/'refs_v4.bib').read_text().rstrip()+'\n')

# Numbers below are source transcriptions, never outputs of local inference.
sota = []
MM = 'BSS Eval v4 SDR via museval; median 1-s frames within song then median songs; average stems only for overall'
def score(model, key, values, *, extra='N', params='', dataset='MUSDB18-HQ', split='official test (50 songs)',
          metric='cSDR_dB', definition=MM, location='', code='', checkpoint='', license='unknown', flag='PROTOCOL_COMPLETE', task='MSS'):
    for stem, value in values.items():
        sota.append(dict(task=task,dataset=dataset,split=split,metric=metric+':'+stem,
            metric_definition=definition,value=value,model=model,paper_key=key,location_in_paper=location,
            **{'extra_data(Y/N/unknown)':extra},code_url=code,checkpoint_url=checkpoint,
            checkpoint_license=license,params_M=params,
            verified_status='VERIFIED_SOURCE;REPORTED;NOT_REPRODUCED;'+flag))
score('BS-RoFormer L6 OA','bsroformer',dict(vocals=10.66,bass=11.31,drums=9.49,other=7.73,overall=9.80),params=72.2,location='Table 2, PDF p4; Section 4.6; https://arxiv.org/pdf/2309.02612',code='https://github.com/lucidrains/BS-RoFormer')
score('BS-RoFormer L12 OA','bsroformer',dict(vocals=12.72,bass=13.32,drums=12.91,other=9.01,overall=11.99),extra='Y',params=93.4,location='Table 2 p4; +500 in-house songs; per-target models and residual other; https://arxiv.org/pdf/2309.02612')
score('Mel-RoFormer L6','melroformer',dict(vocals=11.21,bass=9.64,drums=9.91,other=7.81,overall=9.64),params=84.2,location='Table 1 p2; Section 3.2; https://arxiv.org/pdf/2310.01809')
score('Mel-RoFormer L9','melroformer',dict(vocals=11.60,drums=9.34,other=7.93),params=94.8,location='Table 1 p2; bass/overall not reported; https://arxiv.org/pdf/2310.01809')
score('BSRNN','bsrnn',dict(vocals=10.01,bass=7.22,drums=9.01,other=6.70,overall=8.24),location='Table III p7 HQ/cSDR columns; NOT non-HQ 8.23; https://arxiv.org/pdf/2209.15174')
score('BSRNN semi-supervised FT','bsrnn',dict(overall=8.97),extra='Y',location='Table III p7 HQ/cSDR; extra 1750 unlabeled songs; https://arxiv.org/pdf/2209.15174')
score('TFC-TDF-UNet v3 + overlap-add','mdxv3',dict(vocals=9.59,bass=8.45,drums=8.44,other=6.86,overall=8.34),params=70,location='Table 1 p2 cSDR columns; benchmark-specific model (not challenge all-150-song models); https://arxiv.org/pdf/2306.09382',code='https://github.com/kuielab/sdx23')
score('TFC-TDF-UNet v3 + overlap-add','mdxv3',dict(overall=8.04),params=70,metric='SDR_fulltrack_mean_dB',definition='Paper mean full-track SDR over songs; NOT museval cSDR 8.34',location='Table 1 p2 SDR mean column; https://arxiv.org/pdf/2306.09382',flag='NONCOMPARABLE_TO_cSDR')
score('Hybrid Demucs MUSDB-only','htdemucs',dict(overall=7.64),location='Table 1 p2; Section 5.1 p4 aggregation; https://arxiv.org/pdf/2211.08553',code='https://github.com/facebookresearch/demucs')
score('HTDemucs fine-tuned','htdemucs',dict(vocals=9.20,bass=10.39,drums=10.08,other=6.32,overall=9.00),extra='Y',location='Table 1 p2; extra 800 songs; https://arxiv.org/pdf/2211.08553',code='https://github.com/facebookresearch/demucs',checkpoint='https://github.com/facebookresearch/demucs#pre-trained-models',license='MIT repository; per-file provenance must be pinned')
score('Sparse HTDemucs fine-tuned (not public weights)','htdemucs',dict(overall=9.20),extra='Y',location='Table 1 p2; official README says sparse checkpoint not released; https://arxiv.org/pdf/2211.08553')
score('IRM comparator (not universal upper bound)','htdemucs',dict(vocals=9.43,bass=7.12,drums=8.45,other=7.85,overall=8.22),extra='unknown',location='Table 1 p2; model exceeds IRM on several stems; https://arxiv.org/pdf/2211.08553')
for model, vals, params, extra in [('SCNet',dict(vocals=9.89,bass=8.82,drums=10.51,other=6.76,overall=9.00),10.08,'N'),('SCNet-large',dict(overall=9.69),41.2,'N'),('SCNet + MoisesDB',dict(overall=9.25),10.08,'Y'),('SCNet-large + MoisesDB',dict(overall=9.92),41.2,'Y')]:
    score(model,'scnet',vals,params=params,extra=extra,metric='SDR_museval_dB',definition='Section 3.3 names museval; song/frame aggregation not explicit in inspected text. Do not silently equate to median-of-medians.',location='Table 2 p4; 235 MoisesDB songs when extra=Y; https://arxiv.org/pdf/2401.13276',flag='AGGREGATION_UNSPECIFIED')
sony = 'https://github.com/SonyResearch/mimo-audio-separation'
for model, vals, params, filename in [
    ('Sony BS-RoFormer small',dict(vocals=9.64,accompaniment=16.80),12.1,'bsroformer_small.zip'),
    ('Sony MIMO BS-RoFormer small',dict(vocals=10.17,accompaniment=17.64),16.3,'mimo-bsroformer_3iter_small.zip'),
    ('Sony BS-RoFormer large',dict(vocals=11.40,accompaniment=18.48),72.2,'bsroformer_large.zip'),
    ('Sony MIMO BS-RoFormer large',dict(vocals=11.62,accompaniment=19.04),71.4,'mimo-bsroformer_3iter_large.zip'),
    ('Sony SCNet small',dict(vocals=9.71,bass=9.65,drums=10.61,other=7.26),10.6,'scnet_small.zip'),
    ('Sony MIMO SCNet small',dict(vocals=9.82,bass=10.46,drums=10.93,other=7.69),10.6,'mimo-scnet_small.zip'),
    ('Sony MIMO SCNet gen small',dict(vocals=9.88,bass=10.17,drums=10.81,other=7.61),10.6,'mimo-scnet-gen_small.zip')]:
    score(model,'mimo',vals,params=params,code=sony,checkpoint=sony+'/releases/download/v1.0.0/'+filename,
          license='Code MIT; no separate checkpoint license statement located (unknown)',
          location=sony+'/blob/main/README.md#-pretrained-checkpoints; accessed '+access['mimo_readme']['accessed_utc']+'; README explicitly museval, unlike paper Section 4.1.2')
for model, vals in [('HTDemucs',dict(vocals=10.05,bass=11.64,drums=10.94,other=7.00,overall=9.91)),('IRM',dict(vocals=10.72,bass=8.43,drums=8.98,other=7.74,overall=8.97))]:
    score(model,'moises',vals,extra='Y' if model=='HTDemucs' else 'unknown',dataset='MoisesDB',split='235 tracks with four stems (not a train/test split)',metric='SDR_fulltrack_mean_dB',definition='Section 4 Eq1 waveform energy-ratio SDR with epsilon; arithmetic mean across tracks; NOT museval frame-median',location='Table 3 p5, Section 4 p6; https://arxiv.org/pdf/2307.15913',flag='NONCOMPARABLE_TO_MUSDB_museval')
for model,mmsnr,zimt,fad in [('xlancelab',4.4623,0.0137,0.1988),('CUPAudioGroup',2.3405,0.0164,0.2253),('AC_DC',1.4520,0.0182,0.2907),('Hachimi',2.0016,0.0183,0.2939),('cp-jku',0.8329,0.0189,0.3814)]:
    for metric,value,definition in [('Multi-Mel-SNR_dB',mmsnr,'Multi-resolution scale-invariant Mel SNR; official overall headline score; not SI-SDR'),('Zimtohrli',zimt,'Perceptual distance; lower better; official overall aggregation'),('FAD-CLAP',fad,'Frechet distance of CLAP distributions; lower better; overall pool, NOT mean per-stem FAD')]:
        score(model,'challenge',{'overall':value},extra='N' if model=='AC_DC' else 'Y',task='MSR',dataset='MSR Challenge 2025',split='official non-blind test',metric=metric,definition=definition,
              location='https://msrchallenge.com/ Detailed Results/Objective Results; accessed '+access['leaderboard']['accessed_utc']+'; summary Table 1 rounded',
              code='https://github.com/ModistAndrew/xlance-msr' if model=='xlancelab' else '',
              checkpoint='https://huggingface.co/chenxie95/xlance-msr-ckpt/tree/c275b1fda995b98fc061ce571327f91b2ca666a2' if model=='xlancelab' else '',license='MIT model card' if model=='xlancelab' else 'unknown')
score('cp-jku per-stem FAD mean','cpjku',dict(overall=0.6223),task='MSR',dataset='MSR Challenge 2025',split='non-blind test',metric='FAD-CLAP_mean_stems',definition='Unweighted arithmetic mean of per-stem FAD; NOT official pooled FAD 0.3814',location='Table 1; https://arxiv.org/html/2603.04032v1',extra='Y',flag='NONCOMPARABLE_TO_POOLED_FAD')
for model,mm,fad in [('RSR Stage2',3.980,0.300),('RSR Stage1+2',4.047,0.293),('RSR Stage1+2+3 all stems',3.972,0.274),('RSR validation-selected hybrid',4.050,0.279)]:
    loc = 'Tables 1/2' if model!='RSR validation-selected hybrid' else 'Table 3'
    score(model,'rsr',dict(overall=mm),task='MSR',dataset='MSR Challenge test (author re-evaluation)',split='test; mapping to leaderboard release must be reconciled',metric='Multi-Mel-SNR_dB',definition='Section 3.3 multi-resolution scale-invariant mel SNR; source-specific selection on validation',location=loc+'; https://arxiv.org/html/2610.08284v1',extra='Y',flag='PROTOCOL_VARIANT_NOT_DIRECT_LEADERBOARD_COMPARISON')
    score(model,'rsr',dict(overall=fad),task='MSR',dataset='MSR Challenge test (author re-evaluation)',split='test; mapping to leaderboard release must be reconciled',metric='FAD-CLAP',definition='Distributional metric; overall reported by author; does not equal mean stem rows',location=loc+'; https://arxiv.org/html/2610.08284v1',extra='Y',flag='PROTOCOL_VARIANT_NOT_DIRECT_LEADERBOARD_COMPARISON')
for subset, base, degraded, reference in [
    ('All', [0.073,0.609,7.705], [0.106,0.777,7.026],7.886),
    ('Single degradation',[0.069,0.624,7.743],[0.061,0.838,7.321],7.886)]:
    for model, values in [('SonicMaster Large',base),('Degraded input',degraded)]:
        for metric, value in zip(['FAD-CLAP','mel_SSIM_128bins','Audiobox_PQ'],values):
            score(model,'sonicmaster',{'overall':value},extra='Y' if model=='SonicMaster Large' else 'unknown',
                  task='Text-guided music restoration',dataset='SonicMasterDataset',split='official snippet evaluation: '+subset,
                  metric=metric,definition='Published Table3 snippet protocol; FAD distributional lower-better; mel-SSIM higher-better; AudioboxPQ predictor higher-better, not human MOS. Never compare against MSR challenge protocol.',
                  location='Published ICML2026 PDF p8 Table3: https://raw.githubusercontent.com/mlresearch/v306/main/assets/melechovsky26a/melechovsky26a.pdf ; publication https://proceedings.mlr.press/v306/melechovsky26a.html',
                  code='https://github.com/AMAAI-Lab/SonicMaster',checkpoint='https://huggingface.co/amaai-lab/SonicMaster/tree/93c7fa73c4dd446c9e656af34524b5f6a416afda' if model=='SonicMaster Large' else '',
                  license='Apache-2.0 model card; VAE dependency separate' if model=='SonicMaster Large' else 'N/A',params=862.987328 if model=='SonicMaster Large' else '',flag='ANCHOR_CONTEXT_NOT_UNIVERSAL_SOTA_CLAIM')
    score('Ground truth mastered reference','sonicmaster',{'overall':reference},extra='unknown',task='Text-guided music restoration',dataset='SonicMasterDataset',split='official snippet evaluation: '+subset,metric='Audiobox_PQ',definition='Quality predictor score of reference; NOT mathematical maximum',location='Table3 p8 https://raw.githubusercontent.com/mlresearch/v306/main/assets/melechovsky26a/melechovsky26a.pdf',flag='REFERENCE_NOT_ORACLE_BOUND')
write_csv('sota_table.csv','task,dataset,split,metric,metric_definition,value,model,paper_key,location_in_paper,extra_data(Y/N/unknown),code_url,checkpoint_url,checkpoint_license,params_M,verified_status',sota)

# File-size metadata, no audio transfers. GB is decimal (10^9 bytes).
raw = json.loads((S/'rawstems_api.html').read_text())
raw_bytes = sum(row['size'] for row in raw if row['path'].startswith('RawStems_'))
test_info = json.loads((S/'msr_test_info.html').read_text())
test_bytes = sum(row['size'] for row in test_info['siblings'])
bench_info = json.loads((S/'msrbench_api.html').read_text())
bench_bytes = sum(row['size'] for row in bench_info['siblings'])
datasets = []
def dataset(name,task,size,n,official,ids,license,commercial,research,url,overlap,notes):
    datasets.append(dict(name=name,task=task,size_GB=size,n_songs=n,**{'official_split(Y/N)':official,'song_level_ids(Y/N)':ids},license=license,commercial_use=commercial,research_use=research,download_url=url,known_overlap_with_pretraining=overlap,notes=notes))
dataset('MUSDB18-HQ','MSS',22.656664047,150,'Y','Y','Educational/noncommercial; underlying per-track terms','N without permission','Y educational; retain per-track terms','https://zenodo.org/records/3338373','Sony reports train-only; HTDemucs extra 800 undisclosed; RawStems shares Cambridge source pool','[VERIFIED metadata] 100 train / 50 test; official musdb package 14-song validation list leaves 86 train. Pretrained Sony may have seen all 100 train songs including adaptation validation. No test audio downloaded. Source: musdb_api; musdb_split.')
dataset('MoisesDB','MSS','[ASSUMED] 30-60; exact archive bytes unverified',240,'N','Y','CC-BY-NC-SA-4.0','N','Y noncommercial','https://music.ai/research/','Used by many MSR/SCNet variants; Sony README says MUSDB-only, not independently proven','[VERIFIED source] UUID+artist metadata; no official universal train/test split established here. 235 four-stem songs is an evaluation subset, not full dataset. Group artists and freeze a new split before optional external evaluation. Size bracket is a download planning assumption, not measured.')
dataset('RawStems','MSR',round(raw_bytes/1e9,9),578,'Y','Y','see-original-files; Cambridge Mixing Secrets per-track restrictions','unknown; do not infer permission','conditional on original track terms','https://huggingface.co/datasets/yongyizang/RawStems','X-LANCE manual RawStems filtering and shared Cambridge sources; upstream pretrained song lists incomplete','[VERIFIED] Official split is PER STEM. Vocal 444/49, bass 484/53; vocal-train intersect bass-test=45, inverse=46. Thus multi-stem H1 cannot call their union song-disjoint. Six RawStems archives only; additional old synthetic msr_test_set.zip=26.253345139 GB. Source split_metadata_audit.json; original paper Section 4.3.')
dataset('MSRBench (challenge validation)','MSR',round(bench_bytes/1e9,9),'unknown unique songs (250 clip IDs per stem reported)','Y','N','CC-BY-NC-4.0','N','Y noncommercial','https://huggingface.co/datasets/yongyizang/MSRBench','Mapping to RawStems/pretraining songs not provided by inspected card','[VERIFIED metadata] Eight archives; card calls clip key song_id but describes song CLIPS, not canonical song/artist map. 13 versions incl original; never count degradation variants as independent songs. 28.7 GB unzipped reported in card; API archive total differs as expected.')
dataset('MSR Challenge 2025 non-blind/test release','MSR',round(test_bytes/1e9,9),'unknown unique songs; 1496 clips','Y','N','CC-BY-NC-4.0','N','Y noncommercial','https://huggingface.co/datasets/MSRChallenge/2025TestSet','Checkpoint pretraining overlap unresolved; file_id is not song_id','[VERIFIED metadata] 1496 rows, 1128 targets: 1000 non-blind +128 streaming; 368 cylinder/live/radio lack targets. No canonical song ID field. API sizes cover 2627 files. Blind and non-blind are separate protocols; missing target is not silence. Pinned sha '+test_info['sha'])
dataset('MSR Challenge validation set alias','MSR',round(bench_bytes/1e9,9),'same as MSRBench','Y','N','CC-BY-NC-4.0','N','Y noncommercial','https://huggingface.co/datasets/yongyizang/MSRBench','same as MSRBench','[VERIFIED card] This is MSRBench, not a second independent dataset. Guessed MSRChallenge/2025ValidationSet returned HTTP401; no inference that private data exists.')
sonic_info=json.loads((S/'sonic_dataset_info.html').read_text())
sonic_bytes=sum(x.get('size',0) for x in sonic_info['siblings'])
dataset('SonicMasterDataset (author release; optional only)','text-guided music restoration',round(sonic_bytes/1e9,9),'[REPORTED] 25000 source excerpts; exact unique source_id count not audited','Y','Y','CC-BY-2.0 per dataset card; retain original attribution','conditional on underlying rights','Y per card; source-level rights review pending','https://huggingface.co/datasets/amaai-lab/SonicMasterDataset','Author training dataset; must honor meta.split; VAE pretraining membership incomplete','[VERIFIED metadata] 3791 files incl1894parquet; full release505.6GB not in core download plan. meta.source_id and meta.split declared in card; top-levelHFtrain is not partition. Current proposal uses MUSDB mixtures as extension/OOD, not this paper protocol. Revision '+sonic_info['sha'])
write_csv('datasets.csv','name,task,size_GB,n_songs,official_split(Y/N),song_level_ids(Y/N),license,commercial_use,research_use,download_url,known_overlap_with_pretraining,notes',datasets)

venues = []
def core_rows(key):
    return [[td.get_text(' ',strip=True) for td in tr.find_all('td')] for tr in soup(key).find_all('tr') if tr.find('td')]
for name,acronym,key,fit in [
    ('ICASSP','ICASSP','icassp','Audio fit H1/H2; CORE2023 B, latest Multiconference, not A/A*'),
    ('INTERSPEECH','Interspeech','interspeech','A, but speech focus; music-only H2 requires clear speech/singing relevance'),
    ('ISMIR','ISMIR','ismir','Strong music fit; no matching CORE2023/ICORE2026 entry found; do not assign A'),
    ('WASPAA','WASPAA','waspaa','Audio workshop fit; no matching rank found'),
    ('EUSIPCO','EUSIPCO','eusipco','Signal processing fit; no matching rank found'),
    ('ACM Multimedia','ACMMM','multimedia','A*; H2 stretch backup, needs substantive method/generalization'),
    ('AAAI','AAAI','aaai','A*; insufficient novelty/evidence at current budget'),
    ('IJCAI','IJCAI','ijcai','A*; insufficient novelty/evidence at current budget'),
    ('NeurIPS Datasets & Benchmarks','NeurIPS','neurips','A* is conference rank, not separate track accreditation; current small benchmark insufficient'),
    ('ICLR','ICLR','iclr','A*; no credible acceptance forecast with current scope'),
    ('ICML','ICML','icml','A*; general method evidence beyond current scope'),
    ('ICME','ICME','multimedia','A; main H2 target; CFP explicitly includes speech/audio processing')]:
    ranks=[]
    for year in ['CORE2023','ICORE2026']:
        found=[row for row in core_rows('core_'+key+'_'+year) if len(row)>3 and row[1].lower()==acronym.lower()]
        ranks.append((found[0][3] if found else 'NOT_FOUND')+' ('+year+')')
    venues.append(dict(venue=name,**{'type(conf/journal)':'conf'},CORE_rank='; '.join(ranks),
        CORE_source_url=access['core_'+key+'_CORE2023']['url']+' | '+access['core_'+key+'_ICORE2026']['url'],
        SJR_quartile='N/A',next_deadline='2026-12-30 AoE (ICME 2027)' if name=='ICME' else 'UNVERIFIED; no next CFP opened',
        page_limit='UNVERIFIED; inspected CFP does not specify' if name=='ICME' else 'UNVERIFIED',
        cfp_url=access['icme_cfp']['url'] if name=='ICME' else '',
        accessed_utc=access['core_'+key+'_ICORE2026']['accessed_utc'],fit_for_direction='[VERIFIED rank lookup; ASSUMED fit] '+fit))
for name,key in [('IEEE/ACM TASLP','sjr_taslp'),('IEEE SPL','sjr_spl'),('EURASIP JASMP','sjr_jasmp_search')]:
    venues.append(dict(venue=name,**{'type(conf/journal)':'journal'},CORE_rank='N/A (CORE conference scheme)',
        CORE_source_url=access[key]['url'],SJR_quartile='UNVERIFIED: primary SCImago HTTP403; no third-party quartile substituted',
        next_deadline='UNVERIFIED',page_limit='UNVERIFIED',cfp_url='',accessed_utc=access[key]['accessed_utc'],
        fit_for_direction='[ASSUMED] Audio scope plausible; SJR Q1 would not by itself equal CORE A/A*'))
write_csv('venues.csv','venue,type(conf/journal),CORE_rank,CORE_source_url,SJR_quartile,next_deadline,page_limit,cfp_url,accessed_utc,fit_for_direction',venues)

baselines = [
    dict(direction='H1',model='X-LANCE public pipeline: denoise.pth + stem MSS heads (+ dereverb.pth for vocals), HF c275b1fda995b98fc061ce571327f91b2ca666a2',
         why_strong='[VERIFIED source] Challenge winner in objective/subjective rankings (challenge,xlance)',
         reported_score='[REPORTED] 4.4623 dB Multi-Mel-SNR overall; 0.0137 Zimtohrli; 0.1988 pooled FAD-CLAP; not single vocals checkpoint score',
         upper_bound_or_oracle='Preregister clean-input control on same held-out songs; reference-to-reference check is unbounded in uncapped SNR, not finite ceiling',
         gap_to_perfect='UNMEASURED; cannot infer room from 4.4623 dB alone',
         gap_estimate_method='After approval: paired same-song clean-input vs degraded-input pipeline; report sign and CI; clean input comparator is not guaranteed upper bound',
         code_available='Y https://github.com/ModistAndrew/xlance-msr',checkpoint_available='Y https://huggingface.co/chenxie95/xlance-msr-ckpt',license='MIT HF card; upstream model/data rights require audit',
         train_cost_estimate_gpu_h='[ASSUMED] 12-30 per adaptation setting; 8 stems/HPO likely exceed 100',inference_cost='UNMEASURED on 16GB; system card mentions 4090/H200, not T4',
         risk='Train splits per stem conflict globally; test clips lack canonical song IDs; LoRA prior art cpjku; full checkpoint bundle '+str(round(sum(x.get('size',0) for x in json.loads((S/'xlance_api.html').read_text())['siblings'])/1e9,3))+' GB; no download'),
    dict(direction='H2 (recommended)',model='Sony BS-RoFormer large: bsroformer_large.zip / backbone_model.pth; release v1.0.0; archive SHA256 d6821c99f72e341aa23b3ddd49faec6942025793e763f586abec2725fb2eab55',
         why_strong='[VERIFIED README] 72.2M public MUSDB-only BS-RoFormer; contemporaneous same-repo MIMO challenger 11.62 vocals vs 11.40; not claimed global SOTA',
         reported_score='[REPORTED] 11.40 dB vocals / 18.48 dB accompaniment, MUSDB18-HQ test, museval median-of-medians, 8-second inference; mimo README',
         upper_bound_or_oracle='Same-checkpoint clean-input control + diagnostic IRM/IBM under a frozen STFT; neither is universal architecture upper bound',
         gap_to_perfect='UNMEASURED corruption gap. IRM may be below neural separator; SDR has no finite maximum. Target recovery >=0.5 dB is ASSUMED hypothesis, not measured gap',
         gap_estimate_method='On validation only, per-song d=SDR(f(clean),target)-SDR(f(degraded),target); require average >=1 dB in each of 2 conditions and finite usable room before HPO',
         code_available='Y '+sony,checkpoint_available='Y '+sony+'/releases/tag/v1.0.0',license='Repository MIT verified; separate weight terms not explicit; budget approval must acknowledge unresolved checkpoint provenance',
         train_cost_estimate_gpu_h='[ASSUMED] 0.625 per fixed-budget trial incl validation; 64 trials; 97 GPU-h total envelope; calibrate on actual T4/P100 first',inference_cost='UNMEASURED; 8 s / overlap 0.5 reference; 16GB OOM risk; no inferred RTF',
         risk='GPU estimate unmeasured; strong full-dataset baseline vs small adaptation subset; frozen backbone may have seen validation songs; cannot guarantee A/A* novelty'),
    dict(direction='H2 challenger',model='Sony MIMO BS-RoFormer 3iter large, v1.0.0',why_strong='[VERIFIED source] Same-data iterative extension, public checkpoint; mimo',
         reported_score='[REPORTED] 11.62 vocals / 19.04 accompaniment cSDR; README, not paper global metric',upper_bound_or_oracle='Comparator architecture, not perfect upper bound',gap_to_perfect='UNMEASURED; 0.22 dB reported clean-vocal advantage over Sony single-pass is not degradation gap',gap_estimate_method='Evaluate alongside frozen baseline only at locked final batch; no hyperparameter selection on test',code_available='Y '+sony,checkpoint_available='Y; 0.266337935 GB archive',license='MIT code; separate checkpoint terms unknown',train_cost_estimate_gpu_h='0; no training in proposed budget',inference_cost='[ASSUMED] multi-iteration slower; measure, do not assert exactly 3x',risk='Must not enforce corrupted-mixture consistency as clean-stem oracle'),
    dict(direction='H2 alternative',model='HTDemucs htdemucs_ft',why_strong='Recognized community baseline; public code and weights, htdemucs',reported_score='[REPORTED] 9.00 dB overall cSDR, +800 extra songs; NOT unreleased sparse 9.20 model',upper_bound_or_oracle='IRM Table1 overall 8.22 is already below model; use clean-input degradation control instead',gap_to_perfect='UNMEASURED on degradation grid',gap_estimate_method='Same-song clean/degraded paired control; never subtract incomparable medians/datasets',code_available='Y https://github.com/facebookresearch/demucs',checkpoint_available='Y htdemucs_ft; sparse model N',license='MIT repository; source data heterogeneous',train_cost_estimate_gpu_h='[ASSUMED] adaptation 2-4 per setting; not budgeted unless direction amended',inference_cost='Paper RTF is CPU/hardware-specific, not T4 prediction',risk='800 extra song membership unresolved; switch would require amended preregistration'),
    dict(direction='H3',model='Frozen Sony BS-RoFormer large + Apollo (optional WPE)',why_strong='Recognized separator/restorer, but composition is not established SOTA; mimo,apollo,msst',reported_score='No verified score for this exact composed pipeline; do not sum component scores',upper_bound_or_oracle='Best validation configuration vs baseline, then untouched test; oracle per-item method choice only diagnostic',gap_to_perfect='UNMEASURED and likely small inference-parameter headroom',gap_estimate_method='Compare paired song deltas under frozen search and time cost; WPE can harm nonreverberant music',code_available='Y component code',checkpoint_available='Y component links; combined pipeline not an author checkpoint',license='Mixed component/data terms; check each before download',train_cost_estimate_gpu_h='[ASSUMED] 0 training; 20-50 GPU-h inference search',inference_cost='Must measure; overlap/TTA/ensembles multiply inference work',risk='MSST already analyzes inference knobs and LoRA. Importance alone weak A/A* claim; pipeline no known score'),
]
for row in baselines:
    row['direction']=row['direction'].replace('H2 (recommended)','H2 (superseded by paper-first clarification)')
baselines.insert(0,dict(direction='SM-RR (current recommendation)',model='SonicMaster Large, HF 93c7fa73c4dd446c9e656af34524b5f6a416afda',why_strong='Anchor published ICML2026 A*; strong matched restoration/PQ results, not a global SOTA claim',reported_score='[REPORTED] All snippets FAD-CLAP0.073 / mel-SSIM0.609 / PQ7.705; Table3 published PDF p8',upper_bound_or_oracle='SSIM reference-self=1 and AAE=0 are metric ideals; VAE round-trip diagnostic, not universal oracle; reference PQ7.886 not ceiling',gap_to_perfect='[DERIVED from REPORTED] SSIM theoretical gap0.391; achievable gain unknown. Aim +0.03SSIM while retaining95% attribute benefit',gap_estimate_method='Matched validation Pareto comparison vs frozen model, input-copy and best scalar blend; no test selection',code_available='Y https://github.com/AMAAI-Lab/SonicMaster',checkpoint_available='Y model.safetensors 3.452039648GB; NOT downloaded',license='SonicMaster Apache-2.0 card; Stable Audio VAE dependency rights/access unverified',train_cost_estimate_gpu_h='[ASSUMED] 92 total GPU-h incl frozen cache; 32 lightweight head trials; no backbone training',inference_cost='UNMEASURED16GB/RTF; upstream fullsong uses30s/10s overlap, Euler10/guidance1; batch1 calibration required',risk='Weights exceed2GB current phase cap; phase artifacts; scalar-blend shortcut; song split audit pending; method not proven novel or effective'))
write_csv('baselines.csv','direction,model,why_strong,reported_score,upper_bound_or_oracle,gap_to_perfect,gap_estimate_method,code_available,checkpoint_available,license,train_cost_estimate_gpu_h,inference_cost,risk',baselines)

criteria='baseline_strength,measurable_gap,novelty_vs_lit,compute_feasibility,data_license_clean,song_level_split_available,hparam_importance_fit,venue_fit_A_or_Astar,time_to_first_result'.split(',')
scores=[]
for direction,values,keys,note in [
    ('H1',[5,3,2,2,2,2,5,2,2],'msr;msrbench;challenge;xlance;cpjku;rsr;lora;film;vanrijn','Strong task baseline, but global split unresolved and large multi-stem training; LoRA/pre-post already prior art.'),
    ('H2',[5,3,3,3,3,5,5,3,3],'mimo;bsroformer;htdemucs;loud;mismatch;mdxv3;fanova;pedanova','Best provisional balance. Gap and GPU cost unmeasured; A venue plausible only with controlled OOD result, no-harm method and credible baseline.'),
    ('H3',[4,2,1,5,3,5,5,1,5],'mimo;apollo;msst;fanova;vanrijn;ablation','Fast and cheap, but diagnostic study overlaps existing system ablations; not main paper under A/A* requirement.')]:
    scores.append(dict(direction=direction,**dict(zip(criteria,values)),total=sum(values),evidence_keys=keys,rationale='[SUPERSEDED: these scores used the mistaken future-submission-venue interpretation; see PAPER_SELECTION.md. ASSUMED, not empirical] '+note))
write_csv('direction_scores.csv',','.join(['direction',*criteria,'total','evidence_keys','rationale']),scores)

search=[]
for file in ['search_receipts.json','search_receipts2.json','search_receipts3.json','search_receipts_anchor.json']:
    for receipt in json.loads((S/file).read_text()):
        text='\n'.join(x.get('text','') for x in receipt['result'].get('content',[]) if x['type']=='text')
        ids=set(re.findall(r'【(turn[^】]+)】',text))
        kept=[row['key'] for row in bibliography if row['url'] in text or (row['doi_or_arxiv'].startswith('arXiv:') and row['doi_or_arxiv'][6:] in text)]
        if 'batch' in receipt['engine']:
            for query in receipt['query'].split(' | '):
                search.append(dict(query=query,engine=receipt['engine'],date_utc=receipt['accessed_utc'][:10],n_hits='NA',n_kept='NA',notes=f'Provider merged 4 queries: union returned={len(ids)}, union kept={len(kept)}. Per-query counts unavailable; no fabricated attribution. Kept keys: '+';'.join(kept)))
        else:
            search.append(dict(query=receipt['query'],engine=receipt['engine'],date_utc=receipt['accessed_utc'][:10],n_hits=len(ids),n_kept=len(kept),notes='Returned visible entries, NOT global engine hit count; kept bibliography keys: '+';'.join(kept)))
for key,query,engine in [('scholar_attempt','music source restoration LoRA','Google Scholar direct'),('semantic_attempt','music source restoration; limit=20','Semantic Scholar Graph API'),('pwc_attempt','music-source-separation task','Papers with Code direct')]:
    a=access[key]
    search.append(dict(query=query,engine=engine,date_utc=a['accessed_utc'][:10],n_hits='NA',n_kept=0,notes='No usable scholarly results counted. '+str(a.get('error') or a.get('final_url'))+'; response not accepted as bibliographic verification.'))
for key in ['core_ismir_CORE2023','core_waspaa_CORE2023','core_eusipco_CORE2023']:
    search.append(dict(query=access[key]['url'],engine='CORE portal direct',date_utc=access[key]['accessed_utc'][:10],n_hits=0,n_kept=0,notes='No exact conference entry found; alias queries also inspected. NOT_FOUND is not a C rank.'))
write_csv('search_log.csv','query,engine,date_utc,n_hits,n_kept,notes',search)

unverified=[dict(key='enhance_then_separate',title='Enhance, Then Separate: A Two-Stage Framework for Music Source Restoration',url=access['enhance_then_separate']['url'],accessed_utc=access['enhance_then_separate']['accessed_utc'],status='UNVERIFIED',reason='DOI endpoint returned empty HTTP202; excluded from bibliography and SOTA'),dict(key='tta_cvf',title='Visually Guided Audio Source Separation With Meta Consistency Learning',url=access['tta_cvf']['url'],accessed_utc=access['tta_cvf']['accessed_utc'],status='UNVERIFIED_STRICT_ID',reason='CVF primary abstract opened, but DOI/arXiv/allowed identifier page not verified; excluded under user identifier rule')]
write_csv('unverified_sources.csv','key,title,url,accessed_utc,status,reason',unverified)
audit={'verified_bibliography':len(bibliography),'unverified_bibliography':0,'unverified_candidates_excluded':len(unverified),
       'topic_counts':{topic:sum(row['topic']==topic for row in bibliography) for topic in ['A1','A2','A3','A4','A5','A6']},
       'sota_source_verified_rows':len(sota),'sota_reported_not_reproduced_rows':len(sota),'sota_locally_reproduced_rows':0,
       'unverified_sota_rows':0,'blocked_primary_endpoints':[r for r in access.values() if not r.get('verified_access')],
       'excluded_wrong_identifier':{'requested_alias':'seedvariance_abs','opened_id':'1707.00455','reason':'Actual title is index-coding paper, unrelated; excluded and replaced with verified 1709.06560'},
       'non_evidence_pages':['openreview_lora: HTTP200 browser challenge, not paper content'],
       'interpretation':'VERIFIED is access/metadata verification; performance values remain REPORTED and have not been reproduced.'}
(ROOT/'catalog_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in audit.items() if k not in ['blocked_primary_endpoints','excluded_wrong_identifier']},ensure_ascii=False))
