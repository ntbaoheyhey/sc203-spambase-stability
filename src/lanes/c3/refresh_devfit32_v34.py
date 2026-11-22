"""Merge available private component results on Kaggle and refresh the public-facing CSVs."""
import io
import json
import math
import sys
from pathlib import Path


def read_prior_clap(root, bindings, members, split_lock):
    vectors = {}
    for ref, group in bindings.items():
        slug = ref.split('/')[1]
        path, = (p for p in root.rglob(group['path']) if slug in p.parts)
        body = json.loads(path.read_text())
        assert body['status']=='COMPLETE' and body['split_lock_sha256']==split_lock
        rows = {(r['row_id'],r.get('arm','C')):r for r in body['rows']}
        for key,arm,original_key,digest in group['bindings']:
            row = rows[original_key,arm]
            assert row['source_id']==members[key]['source_id'] and row['score_support']==[0,1320960]
            assert row['clap_recipe'].startswith('C1_music_audioset_epoch15;')
            if arm == 'C':
                pin, vector = row['clean_pin'], row['embedding']
            else:
                pin, vector = row['audio_pins'][arm], row['clap_embedding']
            assert pin['sha256']==digest and len(vector)==512 and all(map(math.isfinite,vector))
            vectors[key,arm] = vector
    return vectors


def apply_pcm_aliases(aliases, scores, embeddings):
    for (key, arm), original in aliases.items():
        source = scores.get((key, original), {})
        if source:
            destination = scores.setdefault((key, arm), {})
            for metric, value in source.items():
                destination.setdefault(metric, value)
        if (key, original) in embeddings:
            embeddings.setdefault((key, arm), embeddings[key, original])


def main(spec,out):
    source_root=Path.cwd()/'c3_analysis'
    source_root.mkdir(exist_ok=True);sys.path.insert(0,str(source_root))
    for name,code in spec.pop('analysis_files').items():
        if Path(name).name!=name or not name.endswith('.py'):raise ValueError('Unexpected module name')
        (source_root/name).write_text(code)
    if spec.get('frozen_vocal_pair'):
        from frozen_vocal_controls_v35 import pair_target
        pair_target(spec['frozen_vocal_pair'],Path.cwd().parent/'input',out)
        return
    if spec.get('frozen_e3_stems_k4') or spec.get('ablation_stems_k4') or spec.get('vocal_mix_sources_k4'):
        from frozen_vocal_controls_v35 import verify_e3_stems
        verify_e3_stems(spec,Path.cwd().parent/'input',out)
        return
    if spec.get('frozen_e3_k4'):
        from frozen_operating_k4_v35 import verify_e3_reference
        verify_e3_reference(spec,Path.cwd().parent/'input',out)
        return
    if spec.get('frozen_ablation_k4'):
        from frozen_operating_k4_v35 import verify_ablation_references
        verify_ablation_references(spec,Path.cwd().parent/'input',out)
        return
    if spec.get('ablation_attributes_k4'):
        from frozen_operating_k4_v35 import verify_ablation_attributes
        verify_ablation_attributes(spec,Path.cwd().parent/'input',out)
        return
    if spec.get('ablation_vocal_strata'):
        from ablation_vocal_strata_v35 import summarize
        summarize(spec,Path.cwd().parent/'input',out)
        return
    if spec.get('baseline_quality_k4'):
        from baseline_quality_k4_v35 import verify_baseline_quality
        verify_baseline_quality(spec,Path.cwd().parent/'input',out)
        return
    if spec.get('blend_k4',{}).get('published') or spec.get('vocal_blend_k4') or spec.get('frozen_scalar_k4'):
        from blend_k4_v34 import verify
        out.mkdir(exist_ok=True)
        verify(spec,Path.cwd().parent/'input',out)
        return
    repeat_values, aliases = {}, {}
    members=spec['rows'];scores={(k,a):v for k,a,v in spec['data']}
    for key,arm,value in spec.get('e3_visqol',[]):
        saved = scores.setdefault((key,arm),{}).setdefault('visqol',value)
        if saved != value:
            raise ValueError('Conflicting transported ViSQOL for '+key+' '+arm)
    root=Path.cwd().parent/'input'
    embeddings=read_prior_clap(root, spec.get('prior_clap', {}), members, spec['lock'])
    for ref in spec['batches']:
        if ref in spec.get('transported_scores',{}):
            source = io.StringIO(spec['transported_scores'][ref])
            status = {}
        else:
            slug=ref.split('/')[1]
            matches=[p for p in root.rglob('batch_v34/scores.jsonl') if slug in p.parts]
            if len(matches)!=1:raise ValueError('Missing or ambiguous batch '+ref)
            status_path=matches[0].parent/'result.json'
            status=json.loads(status_path.read_text()) if status_path.is_file() else {}
            expected_plan = spec.get('expected_batch_plans', {}).get(ref)
            if expected_plan and status.get('plan_id') != expected_plan:
                raise ValueError('Component plan differs from the frozen run for '+ref)
            source=matches[0].open()
        seen=set()
        if status:
            assert status['split_lock']==spec['lock'] and status['status'] in ('COMPLETE','PARTIAL')
            for key,arm,original in status.get('pcm_aliases', []):
                assert key in members and arm != original and original.startswith('IAD_SONIC_w')
                if aliases.setdefault((key,arm),original) != original:
                    raise ValueError('Conflicting identical-PCM reference for '+key+' '+arm)
        plan_id=status.get('plan_id')
        with source as f:
            for line in f:
                r=json.loads(line);k=r['row_id'];a=r['arm'];component=r['component']
                if plan_id is None:plan_id=r['plan_id']
                assert k in members and r['source_id']==members[k]['source_id'] and r['plan_id']==plan_id
                if (k,a,component) in seen:raise ValueError('Duplicate component within batch')
                seen.add((k,a,component))
                if component=='clap' and spec.get('visqol_adjustment_k4'):
                    continue
                for metric,val in r['values'].items():
                    if val is None:continue
                    if a == 'C3_REPEAT_S':
                        if metric in ('mel_ssim','mmsnr','kl','lsd','pq'):
                            repeat_values[k,metric] = val
                        continue
                    if metric=='clap':
                        assert len(val)==512 and all(map(math.isfinite,val));embeddings[k,a]=val
                    else:
                        assert math.isfinite(val);scores.setdefault((k,a),{}).setdefault(metric,val)
        if status.get('status')=='COMPLETE':
            assert len(seen)==status['complete']==status['requested']
        else:
            print('Partial batch',ref,len(seen),'persisted components',flush=True)
    apply_pcm_aliases(aliases, scores, embeddings)
    if spec.get('visqol_adjustment_k4'):
        from frozen_operating_k4_v35 import verify_visqol_adjustment
        verify_visqol_adjustment(spec,scores,out)
        return
    from devfit32_tables_v34 import main as tables
    from e0_focus_v34 import main as e0, blend_grid, practical_families
    from devfit32_fad_v34 import summarize as fad
    from fad_cutoff_diagnostic import point
    from matched_power_v34 import main as power
    from type_margin_v34 import main as margins
    if spec.get('matched_spectral'):
        from matched_spectral_v35 import summarize as spectral
        spectral(spec,scores,out)
        if spec['matched_spectral']['only']:
            return
    if spec.get('frozen_vocal_controls'):
        from frozen_vocal_controls_v35 import summarize
        summarize(spec,scores,out)
        return
    if spec.get('operating_points_only'):
        from operating_points_v35 import summarize
        summarize(spec,scores,embeddings,out,aliases)
        if spec.get('frozen_quality_k4'):
            from frozen_operating_k4_v35 import verify_quality
            verify_quality(spec['frozen_quality_k4'],members,scores,embeddings,out)
        return
    if spec.get('focus_sources_only'):
        from e0_focus_v34 import population, write
        from e3_comparisons_v34 import focus_source_rows
        _,_,focus = population(members)
        out.mkdir(exist_ok=True)
        write(out/'focus_source_arm_metric.csv',focus_source_rows(members,scores,focus,blend_grid(spec)))
        return
    if 'label_counts' in spec:
        from dft0_pq_power_v34 import summarize as profile_power
        profile_power(spec,scores,out)
        return
    spec['data']=[[k,a,v] for (k,a),v in scores.items()]
    if spec.get('full_design_check'):
        from frozen_power_k4_v35 import verify_design_power
        verify_design_power(spec,spec['full_design_check'],members,scores,blend_grid(spec),out,vectors=embeddings)
        return
    if spec.get('frozen_power'):
        from joint_power_v34 import summarize as joint_power
        out.mkdir(exist_ok=True)
        joint_power(spec,embeddings,out)
        return
    if spec.get('matched_null_only'):
        from joint_power_v34 import calibrate_matched_null
        calibrate_matched_null(spec, out)
        return
    if spec.get('grid_points') == 16 and 'baseline' in spec:
        grid = blend_grid(spec)
        spec['baseline'] = [a for a in spec['baseline'] if a not in grid] + grid
        spec['expected'] = list(dict.fromkeys(spec['baseline']+spec['expected']))
    if spec.get('focus_eq_only') or spec.get('include_focus_eq'):
        from focus_eq_v34 import summarize as focus_eq
        focus_eq(spec,scores,embeddings,out)
        if spec.get('focus_eq_only'):
            return
    if spec.get('run_pq_support'):
        from pq_support_v34 import summarize as pq_support
        pq_support(spec,out,include_covariance=spec.get('only_pq_support',False))
        if spec.get('only_pq_support'):
            return
    if spec.get('run_e3') or spec.get('only_tables'):
        families = {'IAD_SONIC'} | practical_families(arm for _,arm in scores.keys() | aliases.keys() | embeddings.keys())
        grid = [f'{family}_w{w:04d}' for family in sorted(families) for w in (0,250,500,750,1000)]
        spec['expected'] = list(dict.fromkeys([*spec['expected'], *grid]))
    def run_fad():
        prior = []
        for ref in spec.get('prior_fad', []):
            slug = ref.split('/')[1]
            path, = (p for p in root.rglob('devfit32/fad_draws.npz') if slug in p.parts)
            prior.append(path)
        expected = [a for a in spec['expected'] if a.startswith('IAD') and not a.startswith('IAD_ORACLE')]
        return fad(embeddings,members,out,point,expected,prior_draws=prior,keep_draws=True)
    if spec.get('only_fad'):
        run_fad()
        return
    if spec.get('ablation_contrasts'):
        from e0_focus_v34 import operating_grid
        from e3_comparisons_v34 import ABLATIONS, summarize as compare_arms
        from operating_points_v35 import export_round_two_inputs
        if not practical_families(arm for _,arm in scores).intersection(ABLATIONS):
            raise ValueError('The supplied batches contain no scored round-two ablation')
        out.mkdir(exist_ok=True)
        if spec.get('ablation_types_only'):
            compare_arms(spec,out,target_arms=[spec['ablation_types_only']])
            return
        export_round_two_inputs(members,scores,aliases,out)
        compare_arms(spec,out,target_arms=operating_grid(spec))
        if spec.get('run_fad'):
            tables(spec,out)
            panel_fad = run_fad()
            if spec.get('ablation_fad_k4'):
                from frozen_operating_k4_v35 import verify_ablation_fad
                verify_ablation_fad(spec['ablation_fad_k4'],members,embeddings,panel_fad,out)
        return
    tables(spec,out)
    if spec.get('only_tables'):
        return
    if spec.get('round_two_profile'):
        from e0_focus_v34 import operating_grid
        from e3_comparisons_v34 import summarize as compare_arms
        from frozen_operating_k4_v35 import verify_quality
        from operating_points_v35 import summarize as operating_points
        compare_arms(spec,out,target_arms=operating_grid(spec))
        operating_points(spec,scores,embeddings,out,aliases,panel_fad=run_fad())
        verify_quality(spec['frozen_quality_k4'],members,scores,embeddings,out)
        return
    e0(spec,out)
    power(spec,out)
    margins(spec,out)
    if spec.get('scalar_guard_power'):
        from joint_power_v34 import scalar_guard_power
        scalar_guard_power(spec,scores,out)
    if repeat_values:
        from devfit32_tables_v34 import stats, write_csv
        from collections import defaultdict
        noise_rows = []
        for metric in ('mel_ssim','mmsnr','kl','lsd','pq'):
            paired = defaultdict(list)
            for (key, name), val in repeat_values.items():
                original = scores.get((key,'S'),{}).get(metric)
                if name == metric and original is not None:
                    paired[members[key]['source_id']].append(val-original)
            out_row = stats(paired)
            diffs = [v for group in paired.values() for v in group]
            noise_rows.append(dict(metric=metric,**out_row,
                                   max_abs=max(map(abs,diffs)) if diffs else None,
                                   identical=sum(v==0 for v in diffs)))
        write_csv(out/'repeat_noise_32.csv',noise_rows)
    if spec.get('run_e3'):
        from e3_comparisons_v34 import summarize as observed_e3
        observed_e3(spec,out)
        if spec.get('export_blend_crossings'):
            from joint_controls_v34 import summarize as joint_controls
            joint_controls(spec,out)
        if spec.get('blend_k4'):
            from blend_k4_v34 import verify
            verify(spec,root,out)
    if spec.get('run_fad'):
        run_fad()
    if spec.get('run_joint_power'):
        from joint_power_v34 import summarize as joint_power
        joint_power(spec,embeddings,out)
