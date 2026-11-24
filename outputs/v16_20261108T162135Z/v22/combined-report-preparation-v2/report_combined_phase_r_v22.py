"""Render the committed 100-source result without metrics or reanalysis."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from report_ablation import interval, table, figure, METRICS

BASE = Path('outputs/v16_20261108T162135Z')
COMBINED = BASE/'v22/phase-r-combined-v1'
ORIGINAL = BASE/'v21/phase-r-final-v1'
PREPARATION = BASE/'v22/combined-report-preparation-v2'
REPORT = Path('docs/v22/PHASE_R_FINAL.md')


def committed(path):
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == Path(path).read_bytes(), str(path)


def pin(path):
    path = Path(path)
    relative = path.resolve().relative_to(Path.cwd().resolve())
    return dict(path=str(relative), sha256=sha(path))


def validate():
    paths = [COMBINED/'analysis.json', COMBINED/'audit.json', ORIGINAL/'analysis.json',
             ORIGINAL/'codec-descriptive.json', PREPARATION/'receipt.json']
    for path in paths:
        committed(path)
    value, audit, initial, codec, preparation = map(read, paths)
    assert sha(__file__) == preparation['implementation']['sha256']
    assert value['status'] == 'COMPLETE' and len(value['sources']) == len(set(value['sources'])) == 100
    assert value['scientific_label'] == 'TRAIN_ONLY_EXPLORATORY_CAUSAL_ABLATION'
    assert audit['status'] == 'PASS' and audit['sources'] == 100 and len(audit['evidence']) == 20
    assert value['manifest_sha256'] == audit['manifest_sha256']
    assert value['combined_audit_sha256'] == sha(paths[1]) and value['evidence'] == audit['evidence']
    assert value['original_analysis'] == audit['original_analysis'] == pin(paths[2])
    assert len(initial['sources']) == 40 and set(initial['sources']) < set(value['sources'])
    assert initial['decision_branch'] == 'REGISTERED_EXTENSION_REQUIRED'
    assert value['extension_required'] is False, 'No repeated optional extension'
    for evidence in audit['evidence']:
        assert sha(evidence['path']) == evidence['sha256']
        assert sha(evidence['collection_path']) == evidence['collection_sha256']
    assert codec['status'] == 'COMPLETE_DESCRIPTIVE' and codec['selection'] is False and codec['metric_calls'] == 0
    for name, sources, samples in [('dev', 48, 336), ('run1400', 200, 1400)]:
        cohort = codec['cohorts'][name]
        assert cohort['sources'] == sources and cohort['samples'] == samples and cohort['selection'] is False
        for evidence in cohort['evidence']:
            assert sha(evidence['path']) == evidence['sha256']
    return value, initial, codec, paths


def text_report(value, initial, codec, paths):
    rows = value['row_table']
    formulas = {'H1':'R2 minus R5', 'H2':'R3 minus R2',
                'H3':'Mean aligned-minus-original R0-R7', 'H4':'R4 minus R3'}
    sections = [
        '# Phase R final: the single registered extension',
        '**Recorded decision branch: '+value['decision_branch']+'**. This is the unchanged registered decision on all 100 official-train sources (40 original plus 60 added). '
        'Training remains conditional on separately verified F0 data, sigma, runtime, session feasibility and quota. Neither F0 arm has a quality result here.',
        'Original forty-source analysis: `'+str(paths[2])+'`, SHA256 `'+sha(paths[2])+'`. '
        'Combined analysis: `'+str(paths[0])+'`, SHA256 `'+sha(paths[0])+'`. '
        'Complete-support audit: `'+str(paths[1])+'`, SHA256 `'+sha(paths[1])+'`. '
        'All twenty original scorer collections and their seals are retained. Reporting calls no metric or statistical analysis.',
        '## Registered train-only results',
        str(len(value['sources']))+' sources, '+str(value['records'])+' common causal records; '+str(value['resamples'])+
        ' source-bootstrap resamples, seed '+str(value['seed'])+'. Aggregation: '+value['source_aggregation']+'. '
        'Intervals are the stored 95% source-bootstrap intervals; Holm is the unchanged four-hypothesis family. '
        'The additional sources are constrained to existing pure-train cached shards. This cohort is exploratory and does not establish population-wide or listening effects.',
        table(['Hypothesis / contrast','Effect [95% CI]','Threshold','Holm adjusted p','Effect met','CI direction','Supported'],
            [[h+' / '+formulas[h], interval(v),v['threshold'],v['holm']['adjusted_p'],
              v['effect_threshold_met'],v['ci_excludes_zero_in_expected_direction'],v['supported']]
             for h,v in value['hypotheses'].items()]),
        'A rejection of zero is distinct from meeting the registered effect threshold. The single extension is complete; proximity to a threshold does not authorize another enlargement.',
        table(['Component','Share [95% CI]'], [[k,interval(v,True)] for k,v in value['component_shares'].items()]),
        'These are shares of the registered Mel-SSIM decomposition, not fractions of all information or perceived damage.',
        table(['Row',*METRICS], [[r,*[interval(rows[r][m]) for m in METRICS]]
                              for r in ('R0','R1','R2','R3','R4','R5','R6','R7')]),
        '![100-source intervention chain](../../'+str(COMBINED/'report/chain.svg')+')',
        'R0 clean ViSQOL '+format(rows['R0']['visqol']['mean'],'.6f')+', R2 Cv '+format(rows['R2']['visqol']['mean'],'.6f')+
        '; R2 minus R0 point difference '+format(rows['R2']['visqol']['mean']-rows['R0']['visqol']['mean'],'.6f')+'. '
        'R7 S ViSQOL '+format(rows['R7']['visqol']['mean'],'.6f')+' versus R5 X '+format(rows['R5']['visqol']['mean'],'.6f')+'. '
        'These comparisons use the same complete causal support; the point differences are not separately bootstrapped contrasts or human listening conclusions.',
        'Measurement check R6 minus R5: '+interval(value['measurement_check'])+'. Absolute discrepancy from the registered descriptive reference: '+
        format(value['measurement_check']['absolute_discrepancy'],'.6f')+'. Diagnosis required: '+str(value['measurement_check']['requires_diagnosis'])+'. '
        'The reference is predeclared; no official-test outcome selected the branch.',
        '## Original forty-source supplements',
        'The sensitivity sweep and alternative-codec comparison remain on the original forty sources. Their original sealed analysis is preserved separately and is not presented as 100-source support.',
        table(['Codec/representation','Mel-SSIM [95% CI]','ViSQOL [95% CI]'],
            [[r,interval(initial['row_table'][r]['ssim']),interval(initial['row_table'][r]['visqol'])]
             for r in ('R2','codec:DAC-44k','codec:EnCodec-48k','codec:SAME-L')]),
        'Codec reconstruction is an empirical reference, not a mathematical upper bound on every D(z). Codec replacement is not licensed by this comparison. '
        'See METRIC_VALIDITY_FINDINGS.md for original shift/gain/EQ sensitivity, export caveats and the separate listening protocol.',
        '## Separate descriptive train codec cohort',
    ]
    for name, label in [('dev','48 official-train sources / 336 variants'),('run1400','200 official-test sources / 1,400 variants')]:
        if name == 'run1400':
            sections.append('## Separate historical official-test codec table')
        cohort = codec['cohorts'][name]
        sections.append(label+'. Existing sealed descriptive means only. '+
            ('No test value chooses a model, threshold, branch or hyperparameter.' if name == 'run1400' else
             'This cohort is distinct from the 100-source causal study and the 64-source fgd-dev baseline cohort.'))
        sections.append(table(['Branch','Mel-SSIM','PQ','KL x 1000','LSD','MR-STFT'],
            [[branch,*[format(cohort['means'][branch][m],'.9f') for m in ('ssim','pq','kl_x1000','lsd','mr_stft')]]
             for branch in ('clean','input','vae','sonicmaster','Cv')]))
    sections.extend(['Stored descriptive table: `'+str(paths[3])+'`, SHA256 `'+sha(paths[3])+'`.',
        '## Conditional continuation',
        ('The codec branch permits binding the F0 feasibility experiments for both FGD and no-X DFT. '
         'Each must independently pass the unchanged +0.05 Mel-SSIM / positive source CI / non-lower ViSQOL gate; FGD also needs F0.2. '
         'No actual training is implied until all launch prerequisites and matched-budget checks pass.'
         if value['decision_branch'] == 'CODEC_G2_ALLOWED' else
         'The recorded branch keeps both decoder-training arms parked. Continue the independent validity, research and baseline work under section 5e; do not bypass the branch.'),
        'The main method remains FGD unless every v22 V.6 condition is met and recorded. Fresh-test scoring, public resources, merge and publication remain forbidden.'])
    return '\n\n'.join(sections)+'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare','render'])
    args = parser.parse_args()
    reenter()
    if args.action == 'prepare':
        assert not PREPARATION.exists()
        progress('PRE-STEP v22/combined Phase R report preparation: authority=v22 R.3 and section 5e; duplicate check=no combined report or receipt, original forty-source reports retained; account=none/quota=0 GPU. Prepare a stored-result renderer only; no partial-support summary or metric.')
        PREPARATION.mkdir(parents=True)
        shutil.copyfile(__file__, PREPARATION/Path(__file__).name)
        receipt = dict(utc=utc(),status='PREPARED_COMPLETE_SUPPORT_REPORT_ONLY',implementation=pin(__file__),
            metric_calls=0,statistics_calls=0,training_gate_opened=False)
        (PREPARATION/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
        progress('RESULT v22/combined report entry point prepared; compile verified, actual rendering waits for the complete committed audit/analysis.')
        checkpoint('v22 prepare final Phase R report renderer',
            'Monitor original extension-score-3-1/2; audit and analyze only when all twenty collections are complete. Continue new blend-comparison preparation.', [PREPARATION])
        return
    value, initial, codec, paths = validate()
    output = COMBINED/'report'
    assert not output.exists() and not REPORT.exists(), 'Preserve original report; reconcile before retry'
    progress('PRE-STEP v22/combined Phase R final report: authority=v22 R.3; duplicate check=committed 100-source complete audit/analysis, original supplements and absent report; account=none/quota=0 GPU. Render existing values only, separate train/test support.')
    output.mkdir(exist_ok=False)
    intent = output/'intent.json'
    intent.write_text(json.dumps(dict(utc=utc(),inputs=[pin(p) for p in paths],metric_calls=0,statistics_calls=0),indent=2)+'\n')
    checkpoint('v22 bind final Phase R report', 'Render the sole committed report intent from sealed values.', [intent])
    figure(value,output/'chain.svg')
    with REPORT.open('x') as stream:
        stream.write(text_report(value,initial,codec,paths))
    receipt = dict(utc=utc(),status='COMPLETE_SEALED_RESULT_REPORT',inputs=[pin(p) for p in paths],
        report=pin(REPORT),figure=pin(output/'chain.svg'),decision_branch=value['decision_branch'],metric_calls=0,statistics_calls=0)
    (output/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    for doc in ('docs/v21/REPORT_v21.md','docs/v22/RECONCILE_v22.md'):
        with Path(doc).open('a') as stream:
            stream.write('\n## '+utc()+' — single registered Phase R extension closed\n\n'
                'All 100 official-train sources passed the complete-support audit and unchanged registered analysis. '
                'Recorded branch: **'+value['decision_branch']+'**. Final report `'+str(REPORT)+'`, SHA256 `'+sha(REPORT)+'`. '
                'Original forty-source sensitivity/codec supplements and descriptive train/test cohorts stay separate. '
                'No fresh-test score, duplicate metric or F0 result is implied.\n')
    extras = [output,REPORT,'docs/v21/REPORT_v21.md','docs/v22/RECONCILE_v22.md']
    if value['decision_branch'] != 'CODEC_G2_ALLOWED':
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — decoder training parked after registered extension\n\n'
                '- Item: FGD/DFT F0 branch '+value['decision_branch']+'.\n- Evidence: `'+str(paths[0])+'`, SHA256 `'+sha(paths[0])+'`.\n'
                '- Attempts: one registered extension, zero training attempts.\n'
                '- Next alternative: sealed validity, research, M1 and fixed blend comparison; no additional extension.\n'
                '- User decision: any later proposal outside the current branch; no gate waiver is inferred.\n')
        extras.append('docs/v21/BLOCKED.md')
    progress('RESULT v22/Phase R final report complete: branch='+value['decision_branch']+'; evidence='+str(output/'receipt.json')+'; no metrics or statistical replay.')
    checkpoint('v22 report final registered Phase R extension',
        'Apply the recorded Phase R branch; bind F0 prerequisites only if CODEC_G2_ALLOWED, otherwise park both arms and continue independent work.',extras)
    print(json.dumps(dict(status=receipt['status'],branch=value['decision_branch'],report=str(REPORT))),flush=True)


if __name__ == '__main__':
    main()
