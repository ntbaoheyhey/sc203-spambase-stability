"""Generate a Vietnamese working manuscript from existing pinned evidence only."""
from common import *
import csv

DEST = Path('paper/v15/draft-v1')
TEMPLATE = Path('paper/v15/draft_vi.template.md')


def main():
    ctx = launch('paper-draft-v1', 'scripts/v15/build_paper_draft.py', device='local-report')
    guard = mutex('paper-draft')
    DEST.mkdir(parents=True, exist_ok=False)
    inputs, bindings = {}, []

    def source(path):
        path = Path(path)
        inputs[str(path)] = artifact(path)
        return path

    def table_rows(path):
        with source(path).open() as stream:
            return list(csv.DictReader(stream))

    def js(path):
        return read(source(path))

    def value(path, selector, field, fmt='.4f'):
        rows = table_rows(path)
        found = [(i, r) for i, r in enumerate(rows) if all(r[k] == v for k, v in selector.items())]
        assert len(found) == 1, (path, selector)
        i, row = found[0]
        raw = row[field]
        display = str(int(raw)) if fmt == 'd' else format(float(raw), fmt)
        bindings.append({'source': str(path), 'kind': 'csv', 'selector': selector,
                         'row_index': i, 'field': field, 'raw': raw, 'format': fmt, 'display': display})
        return display

    def fact(path, pointer, fmt=None):
        raw = js(path)
        for key in pointer:
            raw = raw[key]
        display = str(raw) if fmt is None else format(raw, fmt)
        bindings.append({'source': str(path), 'kind': 'json', 'pointer': pointer,
                         'raw': raw, 'format': fmt, 'display': display})
        return display

    def md(headers, rows):
        return '\n'.join(['| ' + ' | '.join(headers) + ' |',
                          '| ' + ' | '.join(['---'] * len(headers)) + ' |',
                          *['| ' + ' | '.join(row) + ' |' for row in rows]])

    stats = OUT / 'statistics-second-t4-complete'
    clap = OUT / 'clap-v2/statistics'
    result = js(stats / 'result.json')
    assert result['sources'] == 64 and not result['test_scored']
    assert all(not passed for references in result['details']['locked_improvement_gate_descriptive'].values()
               for passed in references.values())
    metrics = ['mel_ssim', 'mr_stft', 'lsd', 'si_sdr', 'pq']
    labels = ['mel-SSIM ↑', 'MR-STFT ↓', 'LSD ↓', 'SI-SDR ↑', 'PQ ↑']
    methods = ['Copy', 'SonicMaster', 'Loudness_DSP', 'Apollo_T4']
    rows = []
    for method in methods:
        cells = [method.replace('_T4', ' (T4)').replace('Loudness_DSP', 'DSP')]
        cells += [value(stats/'summary.csv', {'method':method, 'metric':m}, 'mean') for m in metrics]
        cells.append(value(clap/'summary.csv', {'method':method}, 'cpu_v2_fad') if method in methods[:2]
                     else value(stats/'summary.csv', {'method':method, 'metric':'fad_clap_v2'}, 'mean'))
        rows.append(cells)
    scores_table = md(['Hệ thống', *labels, 'FAD v2 ↓'], rows)
    rows = []
    for m, label in zip(metrics, labels):
        sel = {'method':'Apollo_T4', 'metric':m}
        cells = [label, value(stats/'noop.csv', sel, 'copy_wins', 'd') + '/64',
                 value(stats/'noop.csv', sel, 'copy_favorable_delta', '+.4f'),
                 '[' + value(stats/'noop.csv', sel, 'ci_low', '+.4f') + ', ' + value(stats/'noop.csv', sel, 'ci_high', '+.4f') + ']']
        rows.append(cells)
    apollo_table = md(['Metric', 'Copy thắng', 'Chênh thuận Copy', 'CI 95%'], rows)
    rows = []
    for row in table_rows(clap/'summary.csv'):
        sel = {'method':row['method']}
        rows.append([row['method'], value(clap/'summary.csv', sel, 'cpu_v2_fad', '.6f'),
                     '[' + value(clap/'summary.csv', sel, 'ci_low', '.6f') + ', ' + value(clap/'summary.csv', sel, 'ci_high', '.6f') + ']',
                     value(clap/'summary.csv', sel, 't4_v1_fad_flagged', '.6f')])
    fad_table = md(['Hệ thống', 'CPU v2 ↓', 'CI 95%', 'T4 v1 (FAIL)'], rows)
    rows = []
    for method in ['K4','K8','K16']:
        cells = [method]
        for metric in ['mel_ssim','mr_stft','pq']:
            sel = {'method':method,'metric':metric,'baseline':'per_source_best'}
            cells.append(value(OUT/'statistics-band/summary.csv',sel,'favorable_headroom','+.4f') + ' [' +
                         value(OUT/'statistics-band/summary.csv',sel,'ci_low','+.4f') + ', ' +
                         value(OUT/'statistics-band/summary.csv',sel,'ci_high','+.4f') + ']')
        rows.append(cells)
    oracle_table = md(['Oracle', 'mel-SSIM', 'MR-STFT', 'PQ'], rows)
    values = {'scores_table':scores_table,'apollo_table':apollo_table,'fad_table':fad_table,'oracle_table':oracle_table,
              'sources':fact(stats/'result.json',['sources']), 'bootstrap':fact(stats/'result.json',['bootstrap']),
              'apollo_mel_wins':value(stats/'noop.csv',{'method':'Apollo_T4','metric':'mel_ssim'},'copy_wins','d'),
              'embedding_error':fact(clap/'result.json',['max_embedding_error'],'.3e'),
              'fad_error':fact(clap/'result.json',['max_independent_fad_error'],'.3e'),
              'independent_sources':fact(stats/'result.json',['details','independent_fad_checks',0,'sources']),
              'f1_count':fact(OUT/'statistics-f1/result.json',['details','configurations'])}
    for key, field in [('listening_main','main_sources'),('listening_training','training_sources'),
                       ('listening_conditions','conditions'),('listening_audio','audio_files'),('human_responses','human_responses')]:
        values[key] = fact(OUT/'listening/delivery-qa.json',[field])
    text = source(TEMPLATE).read_text()
    for key, display in values.items():
        assert '{{'+key+'}}' in text, key
        text = text.replace('{{'+key+'}}', display)
    assert '{{' not in text and '}}' not in text
    assert js(clap/'result.json')['ranking_changed'] is False
    # Verify every full-text source cited in this manuscript against its local receipt.
    literature = []
    for name in ['2409.08514','2602.23958','cadenza2026','fad-adaptation','2507.06917','2410.17589','torch-numerical']:
        receipt = js(OUT/'literature/fulltext'/(name+'.json'))
        assert receipt['http_status'] == 200 and receipt['status'] == 'fulltext_retrieved'
        assert sha(receipt['local_text']) == receipt['text_sha256']
        literature.append({'id':name,'url':receipt['url'],'text_sha256':receipt['text_sha256']})
    for path in ['docs/v11/PREREG_v11.md','docs/v12/PREREG_v12.md','docs/v15/PREREG_v15.md',
                 'outputs/v11_20261107T134644Z/split-final.json','docs/v15/REPRODUCTION_REPORT.md']:
        source(path)
    with (DEST/'manuscript_vi.md').open('x') as stream:
        stream.write(text)
    put(DEST/'evidence.json',{'utc':now(),'status':'draft_generated','inputs':list(inputs.values()),
        'numeric_bindings':bindings,'references':literature,'manuscript':artifact(DEST/'manuscript_vi.md'),
        'new_inference':False,'new_metric_computation':False,'test_scored':False,'human_data':False,
        'scope':'Exploratory reused validation only; not Final Z or a submission-ready paper'})
    record(ctx,'v15_paper_draft_v1',[DEST/'manuscript_vi.md',DEST/'evidence.json'])
    print(json.dumps({'draft':str(DEST/'manuscript_vi.md'),'bindings':len(bindings),'inputs':len(inputs)}))


if __name__ == '__main__':
    main()
