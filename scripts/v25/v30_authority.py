"""Metadata admission for a preregistered TRAIN-only v30 study."""
import hashlib
import json
from pathlib import Path
import subprocess


def allowed(manifest):
    if manifest.get('study') == 'H4':
        prereg = Path('docs/v30/prereg/H4.md'); cohort = Path('outputs/v30/cohorts/h4_train16.json')
        ids = json.loads(cohort.read_text())['source_ids']
        parts = {'hoangan269/sc203-v30-h4-infer-r2':('inference',ids),
                 'hoangan269/sc203-v30-h4-aggregate-r1':('aggregate',ids)}
        parts.update({f'hoangan269/sc203-v30-h4-score-p{p}-r1':('scoring',ids[4*p:4*(p+1)]) for p in range(4)})
        expected = parts.get(manifest.get('kernel_ref'))
        if (expected is None or manifest.get('account') != 'hoangan269'
            or (manifest.get('phase'),manifest.get('source_ids')) != expected
            or manifest.get('model') != 'sonicmaster'
            or manifest.get('data_scope') != 'h4_reused_train16_30s'
            or manifest.get('new_test_compute') is not False
            or manifest.get('v30_authority') != str(prereg)): return False
        for path in [prereg,cohort,Path('docs/v30/REQUEST_v30.md'),Path('docs/v30/H4_QUOTA_REMEDY.md')]:
            result = subprocess.run(['git','show','HEAD:'+str(path)],capture_output=True)
            if result.returncode or result.stdout != path.read_bytes(): return False
        return (manifest.get('prereg_sha256') == hashlib.sha256(prereg.read_bytes()).hexdigest()
                and manifest.get('cohort_sha256') == hashlib.sha256(cohort.read_bytes()).hexdigest())
    if manifest.get('study') == 'H3' and manifest.get('phase') == 'summary':
        prereg = Path('docs/v30/prereg/H3.md')
        cohort = Path('outputs/v30/cohorts/h3_train16.json')
        if (manifest.get('kernel_ref') != 'hoangan269/sc203-v30-h3-summary-r1'
            or manifest.get('account') != 'hoangan269'
            or manifest.get('source_ids') != json.loads(cohort.read_text())['source_ids']
            or manifest.get('data_scope') != 'h3_existing_scalar_receipts'
            or manifest.get('new_test_compute') is not False
            or manifest.get('v30_authority') != str(prereg)): return False
        for path in [prereg,cohort,Path('docs/v30/REQUEST_v30.md')]:
            result = subprocess.run(['git','show','HEAD:'+str(path)],capture_output=True)
            if result.returncode or result.stdout != path.read_bytes(): return False
        return (manifest.get('prereg_sha256') == hashlib.sha256(prereg.read_bytes()).hexdigest()
                and manifest.get('cohort_sha256') == hashlib.sha256(cohort.read_bytes()).hexdigest())
    if manifest.get('study') == 'H3':
        prereg = Path('docs/v30/prereg/H3.md')
        cohort = Path('outputs/v30/cohorts/h3_train16.json')
        if not prereg.is_file() or not cohort.is_file(): return False
        ids = json.loads(cohort.read_text())['source_ids']
        owners = {'audiosr':'mnhcutephoomaique','resemble':'gianghuongtruong','apollo':'khanhvyk'}
        parts = {'gianghuongtruong/sc203-v30-h3-environment-r1':('resemble','environment',[])}
        for model, owner in owners.items():
            parts[owner+'/sc203-v30-h3-'+model+'-infer-r1'] = (model,'inference',ids)
            parts[owner+'/sc203-v30-h3-'+model+'-aggregate-r1'] = (model,'aggregate',ids)
            for part in range(4):
                parts[f'{owner}/sc203-v30-h3-{model}-score-p{part}-r1'] = (model,'scoring',ids[4*part:4*(part+1)])
        expected = parts.get(manifest.get('kernel_ref'))
        if (expected is None or manifest.get('account') != owners[expected[0]]
            or (manifest.get('model'),manifest.get('phase'),manifest.get('source_ids')) != expected
            or manifest.get('new_test_compute') is not False
            or manifest.get('v30_authority') != str(prereg)
            or manifest.get('data_scope') != ('no_audio_environment' if expected[1]=='environment'
                                              else 'h3_reused_train16_28s')): return False
        for path in [prereg,cohort,Path('docs/v30/REQUEST_v30.md')]:
            result = subprocess.run(['git','show','HEAD:'+str(path)],capture_output=True)
            if result.returncode or result.stdout != path.read_bytes(): return False
        return (manifest.get('prereg_sha256') == hashlib.sha256(prereg.read_bytes()).hexdigest()
                and manifest.get('cohort_sha256') == hashlib.sha256(cohort.read_bytes()).hexdigest())
    if manifest.get('study') == 'H7':
        prereg = Path('docs/v30/prereg/H7.md')
        cohort = Path('outputs/v26/cohorts/k1plus_train64.json')
        ids = json.loads(cohort.read_text())['source_ids']
        parts = {'hoangan269/sc203-v30-h7-environment-r1': ('environment', []),
                 'hoangan269/sc203-v30-h7-environment-r2': ('environment', []),
                 'hoangan269/sc203-v30-h7-aggregate-r1': ('aggregate', ids)}
        parts.update({f'hoangan269/sc203-v30-h7-score-p{p}-r1':('scoring',ids[16*p:16*(p+1)]) for p in range(4)})
        expected = parts.get(manifest.get('kernel_ref'))
        if (expected is None or manifest.get('account') != 'hoangan269'
            or (manifest.get('phase'),manifest.get('source_ids')) != expected
            or manifest.get('new_test_compute') is not False
            or manifest.get('v30_authority') != str(prereg)
            or manifest.get('data_scope') != ('pinned_metric_environment_no_audio' if expected[0]=='environment'
                                              else 'train64_existing_outputs_secondary')): return False
        for path in [prereg,cohort,Path('docs/v30/REQUEST_v30.md')]:
            result = subprocess.run(['git','show','HEAD:'+str(path)],capture_output=True)
            if result.returncode or result.stdout != path.read_bytes(): return False
        return (manifest.get('prereg_sha256') == hashlib.sha256(prereg.read_bytes()).hexdigest()
                and manifest.get('cohort_sha256') == hashlib.sha256(cohort.read_bytes()).hexdigest())
    if manifest.get('study') == 'H5':
        prereg = Path('docs/v30/prereg/H5.md')
        if (manifest.get('kernel_ref') != 'hoangan269/sc203-v30-h5-holm-r1'
            or manifest.get('account') != 'hoangan269'
            or manifest.get('phase') != 'secondary_analysis'
            or manifest.get('data_scope') != 'existing_k_train_scalar_receipts'
            or manifest.get('source_ids') != []
            or manifest.get('new_test_compute') is not False
            or manifest.get('v30_authority') != str(prereg)): return False
        for path in [prereg, Path('docs/v30/REQUEST_v30.md')]:
            result = subprocess.run(['git', 'show', 'HEAD:' + str(path)], capture_output=True)
            if result.returncode or result.stdout != path.read_bytes(): return False
        return manifest.get('prereg_sha256') == hashlib.sha256(prereg.read_bytes()).hexdigest()
    if manifest.get('study') == 'H2':
        prereg = Path('docs/v30/prereg/H2.md')
        if (manifest.get('new_test_compute') is not False
            or manifest.get('v30_authority') != str(prereg)): return False
        if manifest.get('phase') == 'geometry':
            if (manifest.get('kernel_ref') != 'hoangan269/sc203-v30-h2-geometry-r1'
                or manifest.get('data_scope') != 'external_duration_metadata'
                or manifest.get('source_ids') != []): return False
        elif manifest.get('phase') in ['inference', 'scoring', 'aggregate']:
            cohort = Path('outputs/v26/cohorts/k1plus_train64.json')
            ids = json.loads(cohort.read_text())['source_ids'][:16]
            if manifest['phase'] == 'inference':
                parts = {f'aajayagh/sc203-v30-h2-length-infer-p{p}-r1': ids[8*p:8*(p+1)] for p in range(2)}
            elif manifest['phase'] == 'scoring':
                parts = {f'aajayagh/sc203-v30-h2-length-score-l{label}-p{p}-r1': ids[4*p:4*(p+1)]
                    for label in ['10', '20', '20p1', '25', '29p9', '30'] for p in range(4)}
            else:
                parts = {'aajayagh/sc203-v30-h2-length-aggregate-r1': ids}
            if (manifest.get('account') != 'aajayagh'
                or manifest.get('data_scope') != 'train16_length_grid'
                or manifest.get('kernel_ref') not in parts
                or manifest.get('source_ids') != parts[manifest['kernel_ref']]
                or manifest.get('cohort_sha256') != hashlib.sha256(cohort.read_bytes()).hexdigest()): return False
            committed = subprocess.run(['git','show','HEAD:'+str(cohort)],capture_output=True)
            if committed.returncode or committed.stdout != cohort.read_bytes(): return False
        else: return False
        for path in [prereg, Path('docs/v30/REQUEST_v30.md')]:
            result = subprocess.run(['git', 'show', 'HEAD:' + str(path)], capture_output=True)
            if result.returncode or result.stdout != path.read_bytes(): return False
        return manifest.get('prereg_sha256') == hashlib.sha256(prereg.read_bytes()).hexdigest()
    if manifest.get('study') != 'H1' or manifest.get('new_test_compute') is not False:
        return False
    if manifest.get('v30_authority') != 'docs/v30/prereg/H1.md':
        return False
    if manifest.get('phase') not in ['inference', 'scoring', 'aggregate', 'bundle']:
        return False
    prereg = Path('docs/v30/prereg/H1.md')
    cohort = Path('outputs/v26/cohorts/k1plus_train64.json')
    request = Path('docs/v30/REQUEST_v30.md')
    for path in [prereg, cohort, request]:
        if not path.is_file(): return False
        result = subprocess.run(['git', 'show', 'HEAD:' + str(path)], capture_output=True)
        if result.returncode or result.stdout != path.read_bytes(): return False
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    ids = json.loads(cohort.read_text())['source_ids']; actual = manifest.get('source_ids', [])
    return (manifest.get('prereg_sha256') == digest(prereg)
        and manifest.get('cohort_sha256') == digest(cohort)
        and len(ids) == len(set(ids)) == 64 and bool(actual)
        and len(actual) == len(set(actual)) and set(actual).issubset(ids)
        and manifest.get('account') == 'aajayagh')
