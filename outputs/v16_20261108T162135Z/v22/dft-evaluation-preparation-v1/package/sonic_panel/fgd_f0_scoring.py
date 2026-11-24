"""Prospective F0 CPU scoring from original rendered bytes and sealed Cv."""
from collections import Counter
import json
import math
from pathlib import Path
import shutil

from sonic_panel.fgd_contracts import pinned_json, sha256_file
from sonic_panel.fgd_f0_assets import contained, locate
from sonic_panel.fgd_f0_bindings import verify_f0_evaluation_bindings
from sonic_panel.fgd_f0_gates import ARMS, CONTRACT


def require(condition, message):
    if not condition:
        raise ValueError(message)


def write(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def verify_collection(owner, names):
    collection = pinned_json(owner['collection'])
    require(collection['status'] == 'COMPLETE' and collection['files'], 'Complete original collection required')
    pins = collection['files']
    identities = {(pin['path'], pin['sha256']) for pin in pins}
    require(len(identities) == len(pins) == len({pin['path'] for pin in pins}), 'Duplicate collected path')
    for pin in pins:
        require(sha256_file(pin['path']) == pin['sha256'], 'Collected evidence changed')
    for name in names:
        require((owner[name]['path'],owner[name]['sha256']) in identities, 'Binding absent from original collection')
    return {name:pinned_json(owner[name]) for name in names}, identities


def verified_cache_root(owner):
    """Audit every actual seal, not only the summary's claimed request count."""
    from audit_metric_cache import snapshot
    data, identities = verify_collection(owner, ('result','run_lock','metric_audit'))
    result, audit = data['result'], data['metric_audit']
    require(result['metric_audit_sha256'] == owner['metric_audit']['sha256'], 'Metric audit binding changed')
    require(audit['status'] == 'PASS' and audit['pending_intents'] == 0
            and audit['changed_imported_results'] == 0, 'Metric audit is incomplete')
    root = Path(owner['result']['path']).parent.parent
    seals = snapshot(root)
    require(len(seals) == audit['sealed_requests'] == audit['imported_requests']+audit['new_requests'],
            'Actual metric seal count differs from audit')
    new = audit['new_request_results']
    require(len(new) == audit['new_requests'] and all(seals.get(k)==v for k,v in new.items()),
            'Actual new metric seals differ from audit')
    for key in seals:
        for name in ('intent.json','result.json','complete.json'):
            path = root/key/name
            require((str(path),sha256_file(path)) in identities, 'Actual metric seal absent from collection')
    return root, seals, data


def import_verified_cache(owner, destination=Path('.')):
    """Copy only verified JSON seals; conflicts are preserved and refused."""
    root, seals, data = verified_cache_root(owner)
    for key in seals:
        folder = Path(destination)/key
        folder.mkdir(parents=True, exist_ok=True)
        for name in ('intent.json','result.json','complete.json'):
            source, target = root/key/name, folder/name
            if target.exists():
                require(sha256_file(target)==sha256_file(source), 'Conflicting imported metric evidence')
            else:
                with source.open('rb') as incoming, target.open('xb') as outgoing:
                    shutil.copyfileobj(incoming,outgoing)
    return seals, data


def verify_render_owners(spec, input_root, verified):
    selected = {row['id']:row for row in spec['rows']}
    require(len(selected)==len(spec['rows']), 'Duplicate scoring sample')
    expected_clean = {row['source_id']:row for row in verified['clean_rows']}
    rendered = {}
    for owner in spec['render_owners']:
        data, identities = verify_collection(owner, ('result','run_lock'))
        result, lock = data['result'], data['run_lock']
        require(result['status']=='COMPLETE_F0_ORACLE_RENDER_PENDING_SCORE'
                and result['official_split']=='train' and result['role']=='fgd-dev'
                and result['selection'] is False and result['fresh_test_accessed'] is False
                and result['metric_calls']==result['training_steps']==0, 'Invalid original render owner')
        for field,key in [('manifest_sha256','manifest'),('checkpoint_sha256','checkpoint'),
                          ('evaluation_spec_sha256','evaluation_spec'),('sigma_receipt_sha256','sigma_receipt'),
                          ('phase_r_analysis_sha256','phase_r_analysis')]:
            require(result[field]==lock['spec'][key]['sha256']==spec[key]['sha256'], 'Render binding differs: '+field)
        require(result['metric_binding']==lock['metric_binding']==verified['metric_binding'],
                'Render and original Cv metric runtimes differ')
        rows={row['sample_id']:row for row in result['rows']}
        counts=Counter(row['source_id'] for row in result['rows'])
        require(len(rows)==len(result['rows'])==result['samples'] and len(counts)==result['sources']
                and set(counts.values())=={7}, 'Render owner lacks complete unique sources')
        subset=set(selected)&set(rows)
        require(subset and not subset&set(rendered), 'Missing or overlapping render ownership')
        mounted=locate(input_root,'fgd-f0-rendered/result.json',owner['result']['sha256'])
        require(sha256_file(mounted.parent/'run-lock.json')==owner['run_lock']['sha256'], 'Mounted render lock changed')
        for sample in sorted(subset):
            row,meta=rows[sample],selected[sample]
            require(row['source_id']==meta['source_id'] and row['official_split']=='train'
                    and row['role']=='fgd-dev' and row['prompt']==meta['prompt']
                    and row['attributes']==meta['specifics'], 'Rendered source/prompt/labels differ')
            require(row['clean_sha256']==expected_clean[meta['source_id']]['clean_sha256'], 'Inherited clean reference changed')
            pairing=row['pairing']
            require(pairing['sample_id']==sample and pairing['prompt']==meta['prompt']
                    and pairing['shared_perturbed_latent'] is True and pairing['noise_rms_matched_to_X'] is True
                    and pairing['training_target']=='C' and pairing['checkpoint_selected_on_dev'] is False
                    and type(pairing['w0_bit_exact']) is bool, 'Rendered pairing contract changed')
            original_row=Path(owner['result']['path']).parent/sample/'result.json'
            require((str(original_row),sha256_file(original_row)) in identities
                    and json.loads(original_row.read_text())==row, 'Original render row absent or changed')
            mounted_row=contained(mounted.parent,sample)/'result.json'
            require(sha256_file(mounted_row)==sha256_file(original_row), 'Mounted render row changed')
            require(set(row['waves'])==set(ARMS), 'Missing/extra rendered arm')
            clean=contained(mounted.parent,row['clean_path'])
            require(sha256_file(clean)==row['clean_sha256'], 'Mounted clean bytes changed')
            paths={}
            for arm,pin in row['waves'].items():
                path=contained(mounted.parent,pin['path'])
                require(sha256_file(path)==pin['sha256'] and pin['sample_rate']==44100
                        and pin['subtype']=='PCM_16', 'Mounted rendered bytes or format changed')
                paths[arm]=path
            rendered[sample]=dict(row=row,clean=clean,paths=paths)
    require(set(rendered)==set(selected), 'Missing rendered scoring support')
    return rendered


def score_sample(engine, extra, record):
    """Request only three rendered arms; never request the inherited Cv metric."""
    row=record['row']
    require(sha256_file(record['clean'])==row['clean_sha256'], 'Clean bytes changed before scoring')
    scores={}
    for arm in ARMS:
        require(not Path('STOP').exists(), 'Root STOP')
        path=record['paths'][arm]
        require(sha256_file(path)==row['waves'][arm]['sha256'], 'Rendered bytes changed before scoring')
        cheap=engine.score(path,record['clean'],row['attributes'],'cheap')
        visqol=extra.visqol(path,record['clean'])
        values={'ssim':cheap['ssim'],'visqol':visqol['value']}
        require(all(type(value) in (int,float) and math.isfinite(value) for value in values.values()),
                'Nonfinite F0 metric observation')
        scores[arm]=values
    pairing=row['pairing']
    return dict(sample_id=row['sample_id'],source_id=row['source_id'],official_split='train',role='fgd-dev',
        attributes=row['attributes'],prompt=row['prompt'],clean_sha256=row['clean_sha256'],scores=scores,
        training_target='C',checkpoint_selected_on_dev=False,shared_perturbed_latent=True,
        noise_rms_matched_to_X=True,w0_bit_exact=pairing['w0_bit_exact'],render_pairing=pairing)


def main(spec,input_root='/kaggle/input',output='fgd-f0-scored'):
    verified=verify_f0_evaluation_bindings(spec)
    require(spec.get('render_owners') and spec.get('source_hashes')
            and 'prior_f0_score_owners' in spec and spec.get('runtime_bootstrap')
            and spec.get('execution_feasibility'), 'F0 scoring execution bindings missing')
    require(not Path(output).exists(), 'Existing score evidence must not be replayed')
    require(spec.get('gpu') is False, 'Pinned F0 scoring is CPU only')
    for path,digest in spec['source_hashes'].items():
        require(sha256_file(path)==digest, 'Scoring source bytes changed')
    bootstrap=pinned_json(spec['runtime_bootstrap'])
    feasibility=pinned_json(spec['execution_feasibility'])
    require(bootstrap['status']=='PASS_SYNTHETIC_F0_SCORING_CONTRACTS'
            and bootstrap['source_hashes']==spec['source_hashes'], 'Pinned scoring runtime contracts absent/stale')
    require(feasibility['status']=='PASS_CPU_F0_SCORING' and feasibility['samples']==len(spec['rows'])
            and 0<feasibility['projected_session_seconds']<=feasibility['session_limit_seconds']<=43200
            and feasibility['gpu_hours']==0, 'Complete-session CPU scoring feasibility absent')
    rendered=verify_render_owners(spec,input_root,verified)
    output=Path(output);output.mkdir(exist_ok=False)
    lock=dict(contract=CONTRACT,checkpoint_selected_on_dev=False,metric_binding=verified['metric_binding'],
        source_hashes=spec['source_hashes'],render_owners=spec['render_owners'],baseline_owners=spec['baseline_owners'])
    for field,key in [('manifest_sha256','manifest'),('checkpoint_sha256','checkpoint'),
                      ('evaluation_spec_sha256','evaluation_spec'),('sigma_receipt_sha256','sigma_receipt'),
                      ('phase_r_analysis_sha256','phase_r_analysis')]:
        lock[field]=spec[key]['sha256']
    write(output/'run-lock.json',lock)
    records=[]
    try:
        for owner in spec['baseline_owners']:
            import_verified_cache(owner)
        for owner in spec['prior_f0_score_owners']:
            root,seals,data=verified_cache_root(owner)
            previous=data['result']
            require(previous['status']=='COMPLETE_F0_ORACLE_DEV'
                    and previous['official_split']=='train' and previous['selection'] is False,
                    'Invalid previous F0 metric owner')
            require(not {row['sample_id'] for row in previous['rows']}&set(rendered),
                    'Source partition already has a completed F0 metric owner')
            for field in ('manifest_sha256','checkpoint_sha256','evaluation_spec_sha256','sigma_receipt_sha256',
                          'phase_r_analysis_sha256','metric_binding'):
                require(previous[field]==lock[field], 'Previous F0 owner uses different bindings')
            import_verified_cache(owner)
        from audit_metric_cache import snapshot,closeout
        from metric_runtime import Metrics
        from ablation_metrics import Extras
        imported=snapshot()
        engine=Metrics(spec,learned=False)
        require(engine.binding==verified['metric_binding'], 'Actual metric runtime differs from inherited Cv')
        extra=Extras(engine,spec)
        for sample,record in sorted(rendered.items()):
            require(not Path('STOP').exists(), 'Root STOP')
            folder=output/sample;folder.mkdir(exist_ok=False)
            result=score_sample(engine,extra,record)
            write(folder/'result.json',result)
            records.append(result)
        audit=closeout(imported)
        write(output/'metric-audit.json',audit)
        result=dict(lock,status='COMPLETE_F0_ORACLE_DEV',rows=records,clean_rows=verified['clean_rows'],
            samples=len(records),sources=len({row['source_id'] for row in records}),
            official_split='train',role='fgd-dev',selection=False,fresh_test_accessed=False,
            metric_audit_sha256=sha256_file(output/'metric-audit.json'),
            clean_metric_calls=0,new_inference_calls=0,training_steps=0,gpu_hours=0)
        write(output/'result.json',result)
        return result
    except Exception as exc:
        write(output/'failure.json',dict(status='PARTIAL_SCORE_PRESERVED_NO_REPLAY',
            error_type=type(exc).__name__,completed_samples=len(records)))
        raise
