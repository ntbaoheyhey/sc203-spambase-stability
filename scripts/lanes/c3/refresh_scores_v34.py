"""Refresh tables after a group of completed private multi-source scoring batches."""
import argparse
import csv
import json
from pathlib import Path
from kaggle_v34 import program,submit,collect,TABLES
from run_focus_v34 import FOCUS_PIN, inputs,TABLES as FOCUS_TABLES
from devfit32_inputs_v34 import E3_VISQOL_REF, OUT, cohort, e3_visqol_rows, prior_reference_clap
from recover_blend_scalars_v34 import REF as BLEND_RECOVERY, TARGET as BLEND_SCALARS

ROUND_TWO_QUALITY = 'cementtttt/sc203-c3-v34-hc1-prompt-vocal-quality32-r1'
E3_PQ_FAST = 'vanthinhh/sc203-c3-v34-e3-pq-fast32-r2'
OPERATING_CONTROLS = (E3_PQ_FAST,'vanthinhh/sc203-c3-v34-dft0-pq-fast32-r1',
                      'vanthinhh/sc203-c3-v34-blend32-r1',BLEND_RECOVERY,
                      'vanthinhh/sc203-c3-v34-post-mid-pq-fast32-r1')
QUALITY_CONTROLS = ('cementtttt/sc203-c3-v34-e3-reference-clap32-r1','cementtttt/sc203-c3-v34-blend32-extras-resume-r1',
                    'vanthinhh/sc203-c3-v34-dft0-post-mid-extras32-resume-r1')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=('submit','collect'));p.add_argument('owner');p.add_argument('name')
    p.add_argument('--batch',action='append',default=[]);p.add_argument('--fad',action='store_true');p.add_argument('--noise-controls',action='store_true');p.add_argument('--joint-power',action='store_true');p.add_argument('--e3',action='store_true')
    p.add_argument('--prior-reference-clap',action='store_true',help='Mount the original E2 reference vectors for FAD')
    p.add_argument('--fad-only',action='store_true',help='Calculate only the panel FAD table and private draws')
    p.add_argument('--prior-fad',action='append',default=[],help='Reuse private panel draws for identical inputs')
    p.add_argument('--pq-support',action='store_true',help='Include same-cohort endpoint and full-grid PQ support counts')
    p.add_argument('--pq-support-only',action='store_true',help='Produce only E0 PQ support and available practical FOCUS covariance')
    p.add_argument('--tables-only', action='store_true', help='Refresh the four core scalar tables after component collection')
    p.add_argument('--blend-k4', action='store_true', help='Also check the full matched blend from original variant records for the paper')
    p.add_argument('--vocal-blend-k4', action='store_true', help='Check C1-134 on 17 vocal sources from original distance and PQ records')
    p.add_argument('--mix-vocal-joint-k4',action='store_true',help='Recompute C1-141 from paired original mix and stem records')
    p.add_argument('--frozen-scalar-k4',action='store_true',help='Check the C2-147 frozen arm against its published PQ/fast tables')
    p.add_argument('--frozen-power-k4',action='store_true',help='Recompute the five E0 design bounds selected for the progress report')
    p.add_argument('--frozen-quality-k4',action='store_true',help='Also recompute the two C2-147 quality guards from variant measurements')
    p.add_argument('--frozen-vocal-controls',action='store_true',
                   help='Compute the matched blend stem reference at C2-147 whole-mix PQ on the vocal panel')
    p.add_argument('--matched-lsd-visqol',action='store_true',
                   help='Report signed LSD and ViSQOL contrasts at C2-147 mix PQ, independently per metric. May accompany a round-two profile or ablation.')
    p.add_argument('--frozen-joint-power',metavar='QUALITY_BATCH',action='append',
                   help='Run the full E0 design for C2-147. Repeat for separate same-plan quality checkpoints.')
    p.add_argument('--full-design-k4-from',metavar='POWER_REF',
                   help='With --frozen-joint-power, independently check the reported design counts using raw observations')
    p.add_argument('--frozen-scalar-power',action='store_true',
                   help='Estimate four-fidelity power and its intersection with the six measured NI tests for C2-147')
    p.add_argument('--blend-k4-w0250-from', help='Only check w=0.25 against the published paired table and all its mean crossings')
    p.add_argument('--grid-points', choices=(11,16), type=int, help='Use the original 11 knots or the frozen 16 knots')
    p.add_argument('--blend-crossings', action='store_true', help='Export every mean-curve alpha solution and retain every draw on Kaggle')
    p.add_argument('--dft0-covariance', action='store_true', help='Report both PQ variances, their covariance and the paired E3-DFT0 SD')
    p.add_argument('--scalar-guard-power', action='store_true', help='Bound full-rule power with the available FOCUS noninferiority tests')
    p.add_argument('--matched-null-only', action='store_true', help='Calibrate the matched PQ tests on the uniform FOCUS source distribution')
    p.add_argument('--e0-candidate-family', help='Use this delivered arm family for E0 power, PQ support and covariance (default IAD_SONIC)')
    p.add_argument('--focus-sources-only', action='store_true', help='Refresh the masked per-source PQ and fidelity table')
    p.add_argument('--operating-points-only',action='store_true',help='Evaluate C2-141 on the locked FOCUS population')
    p.add_argument('--operating-panel',action='append',choices=('FOCUS_union','DEV_FIT32','vocal_panel'),
                   help='Repeat to include descriptive whole-mix contrasts on additional DEV_FIT panels')
    p.add_argument('--round-two-inputs',action='store_true',help='Include source means and original xband variants for C2')
    p.add_argument('--ablation-batch',metavar='BATCH',action='append',
                   help='Compare prompt-vocal with available ablations. Repeat for additional batches. Add --fad for the quality profile.')
    p.add_argument('--ablation-types-only',action='store_true',
                   help='Export the twelve C2-163 matched contrasts using the two completed PQ/fast ablation batches.')
    p.add_argument('--ablation-fad-k4',action='store_true',
                   help='Independently check the frozen same-weight FAD contrasts on the three DEV_FIT panels.')
    p.add_argument('--round-two-profile',metavar='QUALITY_BATCH',action='append',
                   help='Complete C2-144 across panels, types and groups with the frozen quality K4. Repeat for separate quality checkpoints.')
    p.add_argument('--pq-profile-only', action='store_true', help='Project marginal E3-DFT0 PQ power on represented label profiles')
    p.add_argument('--frozen-pq-profile', action='store_true',
                   help='Project the C2-147 PQ contrast using the C1-148 label counts. May accompany --matched-lsd-visqol.')
    p.add_argument('--focus-eq-only', action='store_true', help='Summarize the single dark/xband DeepAFx panel, including paired FAD')
    p.add_argument('--include-focus-eq', action='store_true', help='Include the dark/xband DeepAFx tables with the regular tables')
    args=p.parse_args()
    if args.full_design_k4_from and not args.frozen_joint_power:
        p.error('--full-design-k4-from requires the original quality batches with --frozen-joint-power')
    spectral_only=args.matched_lsd_visqol and not (args.ablation_batch or args.round_two_profile or args.frozen_pq_profile)
    if args.frozen_pq_profile:
        allowed = {'action','owner','name','frozen_pq_profile','matched_lsd_visqol'}
        if any(value for key,value in vars(args).items() if key not in allowed):
            p.error('--frozen-pq-profile uses the frozen C2-147 arm and fixed DFT0')
        if args.matched_lsd_visqol:
            args.grid_points = 16
            args.batch = list(OPERATING_CONTROLS)
    if spectral_only:
        if any(value for key,value in vars(args).items() if key not in {'action','owner','name','matched_lsd_visqol'}):
            p.error('--matched-lsd-visqol alone uses the published C2-147 PQ and fast batches')
        args.grid_points=16
        args.batch=list(OPERATING_CONTROLS)
    if args.frozen_vocal_controls:
        if any(value for key,value in vars(args).items() if key not in {'action','owner','name','frozen_vocal_controls'}):
            p.error('--frozen-vocal-controls uses C2-147 and the locked 16-knot blend')
        args.grid_points = 16
        args.batch = list(OPERATING_CONTROLS)
    if args.ablation_types_only and (not args.ablation_batch or args.fad or args.matched_lsd_visqol):
        p.error('--ablation-types-only requires PQ/fast --ablation-batch inputs')
    if args.ablation_fad_k4 and not (args.ablation_batch and args.fad):
        p.error('--ablation-fad-k4 requires --ablation-batch and --fad')
    if args.ablation_batch:
        allowed = {'action','owner','name','ablation_batch','ablation_types_only','fad',
                   'prior_fad','matched_lsd_visqol','ablation_fad_k4'}
        if any(value for key,value in vars(args).items() if key not in allowed):
            p.error('--ablation-batch uses the published prompt-vocal reference and the locked controls')
        args.grid_points = 16
        controls = (E3_PQ_FAST,) if args.ablation_types_only else OPERATING_CONTROLS
        args.batch = list(dict.fromkeys([*controls,*args.ablation_batch]))
        if args.fad:
            args.e3 = args.prior_reference_clap = True
            args.prior_fad = args.prior_fad or ['vanthinhh/sc203-c3-v34-allarms-full32-r1']
            args.batch.extend(QUALITY_CONTROLS)
    delivered_quality = args.round_two_profile or args.frozen_joint_power
    quality_batches = list(dict.fromkeys([ROUND_TWO_QUALITY,*delivered_quality])) if delivered_quality else []
    if args.round_two_profile:
        if any(value for key,value in vars(args).items() if key not in {'action','owner','name','round_two_profile','matched_lsd_visqol'}):
            p.error('--round-two-profile uses the C2-144 request, C2-147 freeze and published baseline batches')
        args.e3 = args.fad = args.prior_reference_clap = True
        args.grid_points = 16
        args.prior_fad = ['vanthinhh/sc203-c3-v34-allarms-full32-r1']
        args.batch = ['vanthinhh/sc203-c3-v34-e3-pq-fast32-r2','vanthinhh/sc203-c3-v34-blend32-r1',BLEND_RECOVERY,
                      'vanthinhh/sc203-c3-v34-post-mid-pq-fast32-r1',*QUALITY_CONTROLS,*quality_batches]
    if args.frozen_joint_power or args.frozen_scalar_power:
        mode = 'frozen_joint_power' if args.frozen_joint_power else 'frozen_scalar_power'
        if any(value for key,value in vars(args).items() if key not in {'action','owner','name',mode,'full_design_k4_from'}):
            p.error('Frozen power modes use the C2-147 freeze and the locked 16-knot design')
        args.joint_power = True
        args.batch = ['vanthinhh/sc203-c3-v34-blend32-r1', BLEND_RECOVERY,
                      'vanthinhh/sc203-c3-v34-post-mid-pq-fast32-r1']
        if args.frozen_joint_power:
            args.prior_reference_clap = True
            args.batch.extend(['cementtttt/sc203-c3-v34-e3-reference-clap32-r1',*quality_batches])
    frozen_check = args.frozen_scalar_k4 or args.frozen_power_k4
    if frozen_check:
        mode='frozen_power_k4' if args.frozen_power_k4 else 'frozen_scalar_k4'
        if any(value for key,value in vars(args).items() if key not in {'action','owner','name',mode}):
            p.error('The frozen K4 uses the released C2-147 arm and original component batches')
        args.grid_points, args.blend_k4 = 16, True
        args.batch = ['vanthinhh/sc203-c3-v34-blend32-r1',BLEND_RECOVERY,'vanthinhh/sc203-c3-v34-post-mid-pq-fast32-r1']
    if args.mix_vocal_joint_k4:
        if any(value for name,value in vars(args).items()
               if name not in {'action','owner','name','mix_vocal_joint_k4'}):
            p.error('--mix-vocal-joint-k4 uses the frozen E3, DFT0 and 16-knot blend inputs')
        args.vocal_blend_k4 = True
        if args.action=='submit':
            args.batch = ['vanthinhh/sc203-c3-v34-blend32-r1',BLEND_RECOVERY,'vanthinhh/sc203-c3-v34-post-mid-pq-fast32-r1']
    if args.frozen_quality_k4 and not (args.operating_points_only and args.prior_reference_clap):
        p.error('--frozen-quality-k4 requires operating tables and the original reference CLAP vectors')
    if (args.round_two_inputs or args.operating_panel) and not args.operating_points_only:
        p.error('--round-two-inputs and --operating-panel accompany the C2-141 operating-point tables')
    if args.operating_points_only:
        supported = {'action','owner','name','batch','operating_points_only','e0_candidate_family',
                     'grid_points','prior_reference_clap','round_two_inputs','operating_panel','frozen_quality_k4'}
        if any(value for flag,value in vars(args).items() if flag not in supported):
            p.error('--operating-points-only produces only operating points, crossings and guards')
        if not args.e0_candidate_family or args.grid_points == 11:
            p.error('C2-141 requires a named candidate family and the frozen 16-knot grid')
        args.grid_points = 16
        args.operating_panel = list(dict.fromkeys(args.operating_panel or ['FOCUS_union']))
        if args.prior_reference_clap and 'FOCUS_union' not in args.operating_panel:
            p.error('The operating FAD guard is defined on FOCUS_union')
        if args.action == 'submit':
            args.batch = list(dict.fromkeys([*OPERATING_CONTROLS,*args.batch]))
    if args.vocal_blend_k4:
        if args.grid_points==11 or args.blend_k4_w0250_from:
            p.error('The vocal K4 uses the frozen 16-knot blend')
        args.grid_points=16
        args.blend_k4=True
    if args.include_focus_eq and any((args.focus_eq_only, args.tables_only, args.fad_only, args.pq_support_only,
            args.focus_sources_only, args.pq_profile_only, args.matched_null_only, args.blend_k4_w0250_from)):
        p.error('--include-focus-eq belongs to a regular table refresh')
    if args.blend_k4_w0250_from:
        args.blend_k4 = True
    if args.focus_sources_only and any((args.e3,args.fad,args.noise_controls,args.joint_power,args.blend_crossings,
            args.blend_k4,args.scalar_guard_power,args.dft0_covariance,args.pq_support,args.pq_support_only,
            args.tables_only,args.fad_only,args.pq_profile_only,args.focus_eq_only)):
        p.error('--focus-sources-only produces the FOCUS source table')
    if args.scalar_guard_power and any((args.tables_only,args.fad_only,args.pq_profile_only,args.pq_support_only,args.focus_eq_only)):
        p.error('--scalar-guard-power is part of a regular scalar refresh')
    if args.matched_null_only and any((args.e3,args.fad,args.joint_power,args.blend_k4,args.blend_crossings,
            args.noise_controls,args.pq_support,args.pq_support_only,args.dft0_covariance,args.scalar_guard_power,
            args.tables_only,args.fad_only,args.pq_profile_only,args.focus_eq_only,args.focus_sources_only)):
        p.error('--matched-null-only produces the matched null calibration table')
    if (args.joint_power or args.matched_null_only) and args.grid_points == 11:
        p.error('C1-113 requires the frozen 16-point grid for full-rule power')
    if args.grid_points is None:
        args.grid_points = 16 if args.joint_power or args.matched_null_only else 11
    e3_original = 'vanthinhh/sc203-c3-v34-e3-pq-fast32-r2'
    if args.blend_k4:
        args.e3 = args.pq_support = True
        if args.action == 'submit' and not frozen_check and e3_original not in args.batch:
            args.batch.append(e3_original)
    if args.blend_crossings:
        args.e3 = args.pq_support = True
    if args.dft0_covariance:
        args.e3 = True
    if args.pq_profile_only and any((args.fad,args.fad_only,args.joint_power,args.noise_controls,args.pq_support,
                                     args.pq_support_only,args.e3,args.tables_only,args.focus_eq_only)):
        p.error('--pq-profile-only produces the two marginal DFT0 PQ planning tables')
    if args.tables_only and any((args.fad,args.fad_only,args.joint_power,args.noise_controls,args.pq_support,args.pq_support_only,args.e3)):
        p.error('--tables-only produces the source, arm, baseline-type and baseline-spread tables')
    if args.focus_eq_only and any((args.fad,args.fad_only,args.joint_power,args.noise_controls,args.pq_support,args.pq_support_only,args.e3,args.tables_only)):
        p.error('--focus-eq-only produces the three DeepAFx panel tables')
    if args.pq_support_only:
        if args.fad or args.fad_only or args.joint_power or args.noise_controls or args.e3:
            p.error('--pq-support-only emits the two E0 tables')
        args.pq_support = True
    if args.fad_only and args.pq_support:
        p.error('Use a scalar refresh to include endpoint PQ support')
    if args.fad_only:
        if args.joint_power or args.noise_controls:
            p.error('--fad-only calculates FAD without scalar or joint-power tables')
        args.fad = True
    if args.prior_fad and not args.fad:
        p.error('--prior-fad requires FAD')
    if args.action=='collect':
        outputs=TABLES|FOCUS_TABLES|{'iad_by_type_private.csv','matched_power.csv','type_precision.csv','focus_type_margins.csv'}
        if args.fad:outputs.add('fad32.csv')
        if args.joint_power:outputs.add('joint_power.csv')
        if args.e3:outputs.update(('e3_paired.csv','e3_type_errors.csv'))
        if args.noise_controls:outputs.add('repeat_noise_32.csv')
        if args.pq_support:outputs.add('e3_pq_support.csv')
        if args.blend_k4:outputs.add('e3_blend_k4.csv')
        if args.blend_crossings:
            outputs.update(('e3_blend_crossings.csv','focus_source_arm_metric.csv',
                            'e3_joint_controls.csv','e3_joint_control_crossings.csv'))
        if args.dft0_covariance:outputs.add('e3_dft0_pq_covariance.csv')
        if args.scalar_guard_power:outputs.add('e0_scalar_guard_power.csv')
        if args.focus_sources_only:outputs={'focus_source_arm_metric.csv'}
        if args.pq_support_only:outputs={'e3_pq_support.csv','e3_focus_covariance.csv'}
        if args.tables_only:
            outputs = TABLES
        eq_tables = {'focus_eq_summary.csv','focus_eq_sources.csv','focus_eq_fad.csv'}
        if args.focus_eq_only:outputs = eq_tables
        if args.include_focus_eq:outputs.update(eq_tables)
        if args.pq_profile_only or args.frozen_pq_profile:
            outputs = {'dft0_pq_profiles.csv','dft0_pq_power.csv'}
        if args.blend_k4_w0250_from:outputs={'e3_blend_k4.csv'}
        if args.vocal_blend_k4:outputs={'vocal_blend_k4.csv'}
        if args.mix_vocal_joint_k4:outputs={'mix_vocal_joint_k4.csv'}
        if args.frozen_scalar_k4:outputs={'frozen_operating_k4.csv','frozen_guard_k4.csv'}
        if args.frozen_power_k4:outputs={'frozen_design_power_k4.csv'}
        if args.frozen_vocal_controls:outputs={'frozen_vocal_controls.csv'}
        if args.ablation_batch:
            outputs={'round_two_source_arm_metric.csv','round_two_xband_variants.csv','e3_paired.csv','e3_type_errors.csv'}
            if args.ablation_types_only:
                outputs={'ablation_matched_types.csv'}
            if args.fad:
                outputs.update(('fad32.csv','source_arm_metric.csv','arm_summary.csv','iad_by_type_private.csv'))
            if args.ablation_fad_k4:
                outputs.add('frozen_ablation_fad_k4.csv')
        if args.frozen_joint_power or args.frozen_scalar_power:
            outputs={'frozen_scalar_power.csv' if args.frozen_scalar_power else 'joint_power.csv',
                     'frozen_focus_covariance.csv','frozen_trial_covariance.csv'}
        if args.matched_null_only:outputs={'matched_null_calibration.csv'}
        if args.fad_only:
            outputs = {'fad32.csv'}
        if args.operating_points_only:
            outputs = {'operating_points.csv','operating_crossings.csv'}
            if 'FOCUS_union' in args.operating_panel:
                outputs.add('operating_guards.csv')
            if args.round_two_inputs:
                outputs.update(('round_two_source_arm_metric.csv','round_two_xband_variants.csv'))
            if args.frozen_quality_k4:
                outputs.add('frozen_quality_k4.csv')
        if args.round_two_profile:
            outputs={'arm_summary.csv','source_arm_metric.csv','iad_by_type_private.csv','e3_paired.csv','e3_type_errors.csv',
                     'fad32.csv','round_two_source_arm_metric.csv','round_two_xband_variants.csv','operating_points.csv',
                     'operating_crossings.csv','operating_guards.csv','frozen_quality_k4.csv'}
        if args.matched_lsd_visqol:
            outputs={'matched_lsd_visqol.csv'} if spectral_only else outputs | {'matched_lsd_visqol.csv'}
        power_table = 'frozen_scalar_power.csv' if args.frozen_scalar_power else 'joint_power.csv'
        if args.full_design_k4_from:
            power_table='frozen_full_design_k4.csv'
            outputs={power_table}
        optional = outputs - {power_table} if args.joint_power else set()
        if args.ablation_fad_k4:
            # The mixed-quality worker writes the source and spectral tables before starting FAD.
            optional = outputs
        collect(args.owner, args.name, outputs, 'devfit32', OUT/'devfit32_v34'/args.name,
                include_failed=args.joint_power or args.ablation_fad_k4, optional_on_failure=optional)
    else:
        if not args.batch and not (OUT/'devfit32_v34/sc203-c3-v34-reference32-r1/scores.jsonl').is_file():
            raise ValueError('Provide a completed batch or the saved reference scalar checkpoint')
        if args.fad_only or args.blend_k4_w0250_from or args.vocal_blend_k4 or frozen_check or args.ablation_types_only:
            lock, rows = cohort()
            spec = dict(lock=lock, rows=rows, data=[], expected=[])
            if args.ablation_types_only:
                spec['focus_pin'] = FOCUS_PIN
        else:
            spec = inputs()
            original = OUT/'devfit32_v34'/E3_VISQOL_REF.split('/')[1]
            if (original/'scores.jsonl').is_file():
                with (original/'scores.jsonl').open() as stream:
                    spec['e3_visqol'] = e3_visqol_rows(stream,json.loads((original/'result.json').read_text()),
                                                       spec['rows'],spec['lock'])
        if args.frozen_joint_power or args.frozen_scalar_power or args.frozen_quality_k4 or args.round_two_profile or args.ablation_batch or args.frozen_vocal_controls or spectral_only or args.frozen_pq_profile:
            from run_scalar_k4_v34 import frozen_round_two_plan
            plan = frozen_round_two_plan(spec['lock'])
            frozen = dict(arm=plan['arm'], weight=plan['weight'], checkpoint_sha256=plan['checkpoint'],
                          freeze_commit=plan['freeze_commit'])
            family = plan['arm'].rsplit('_w',1)[0]
            if args.matched_lsd_visqol:
                spec['matched_spectral']=dict(arm=plan['arm'],freeze_commit=plan['freeze_commit'],only=spectral_only)
            if args.ablation_batch or args.frozen_vocal_controls or spectral_only or args.frozen_pq_profile:
                if args.frozen_pq_profile:
                    spec['frozen_pq_profile'] = frozen
                    args.batch.append(plan['fixed'])
                args.batch = list(dict.fromkeys([plan['batch'],*args.batch]))
                spec['expected_batch_plans'] = {plan['batch']:plan['plan_id']}
                if args.frozen_vocal_controls:
                    from run_scalar_k4_v34 import frozen_blend_stem_inputs
                    spec['frozen_vocal_controls'] = frozen_blend_stem_inputs(spec['rows'],spec['lock'],plan)
                elif args.ablation_batch:
                    spec['ablation_contrasts'] = True
                    if args.ablation_types_only:
                        spec['ablation_types_only'] = plan['arm']
                    if args.ablation_fad_k4:
                        spec['ablation_fad_k4'] = dict(frozen,split_lock=spec['lock'])
                args.e0_candidate_family = family
            elif args.frozen_joint_power or args.frozen_scalar_power or args.round_two_profile:
                type_margins={v['label']:v['margin'] for v in plan['limits'].values() if 'label' in v}
                spec['expected_batch_plans'] = {plan['batch']:plan['plan_id']}
                if quality_batches:
                    manifest = json.loads((OUT/'devfit32_v34'/ROUND_TWO_QUALITY.split('/')[1]/'result.json').read_text())
                    assert manifest['split_lock']==spec['lock'] and manifest['plan_id']
                    spec['expected_batch_plans'].update(dict.fromkeys(quality_batches,manifest['plan_id']))
                args.e0_candidate_family = family
                args.batch.extend([plan['batch'],plan['fixed']])
                if args.round_two_profile:
                    spec.update(round_two_profile=True,round_two_inputs=True,frozen_quality_k4=frozen,type_margins=type_margins,
                                operating_panels=['FOCUS_union','DEV_FIT32','vocal_panel'])
                else:
                    spec['scalar_power_only'] = args.frozen_scalar_power
                    spec['frozen_power'] = dict(frozen,type_margins=type_margins)
                    if args.full_design_k4_from:
                        from run_scalar_k4_v34 import reported_full_design
                        spec['full_design_check']={k:plan[k] for k in ('arm','limits','freeze_commit','checkpoint','weight')}
                        spec['frozen_power_k4']=reported_full_design(plan,spec['lock'],args.full_design_k4_from)
                    elif args.frozen_joint_power:
                        from run_scalar_k4_v34 import published_scalar_power
                        spec['published_scalar_power'] = published_scalar_power(plan,spec['lock'])
            else:
                if args.e0_candidate_family != family:
                    p.error('The quality K4 must use the family in the C2-147 freeze')
                spec['frozen_quality_k4'] = frozen
        spec.update(batches=args.batch,run_fad=args.fad,only_fad=args.fad_only,prior_fad=args.prior_fad,
                    run_joint_power=args.joint_power,run_e3=args.e3,
                    run_pq_support=args.pq_support,only_pq_support=args.pq_support_only,only_tables=args.tables_only)
        spec['focus_eq_only'] = args.focus_eq_only
        spec['include_focus_eq'] = args.include_focus_eq
        spec['grid_points'] = args.grid_points
        spec['export_blend_crossings'] = args.blend_crossings
        spec['dft0_covariance'] = args.dft0_covariance
        spec['scalar_guard_power'] = args.scalar_guard_power
        spec['matched_null_only'] = args.matched_null_only
        if args.operating_points_only:
            spec['operating_points_only'] = True
            spec['operating_panels'] = args.operating_panel
            spec['round_two_inputs'] = args.round_two_inputs
            path = OUT/'devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/focus_type_margins.csv'
            with path.open() as stream:
                spec['type_margins'] = {r['type']:float(r['ni_margin']) for r in csv.DictReader(stream)}
        if args.e0_candidate_family:
            spec['e0_candidate_family'] = args.e0_candidate_family
        spec['focus_sources_only'] = args.focus_sources_only
        if args.pq_profile_only or args.frozen_pq_profile:
            with (OUT/'devfit32_v34/e0_label_profile_support.csv').open() as f:
                spec['label_counts'] = list(csv.DictReader(f))
        transported = {}
        if BLEND_RECOVERY in args.batch and BLEND_SCALARS.is_file():
            transported[BLEND_RECOVERY] = BLEND_SCALARS.read_text()
        spec['transported_scores'] = transported
        kernels = list(dict.fromkeys(ref for ref in [*args.batch,*args.prior_fad] if ref not in transported))
        if args.prior_reference_clap:
            if not (args.fad or args.joint_power or args.focus_eq_only or args.include_focus_eq or args.operating_points_only):
                p.error('--prior-reference-clap is used with --fad or --joint-power')
            spec['prior_clap'] = prior_reference_clap()
            kernels.extend(spec['prior_clap'])
        names=('devfit32_tables_v34','e0_focus_v34','devfit32_fad_v34','fad_cutoff_diagnostic','matched_power_v34','type_margin_v34','joint_power_v34','e3_comparisons_v34')
        if args.full_design_k4_from:
            names+=('frozen_power_k4_v35','frozen_operating_k4_v35','blend_k4_v34','iad_s_k4_v34','scalar_k4_v34','fad_k4_v34')
        if args.matched_lsd_visqol:names+=('matched_spectral_v35','iad_s_k4_v34')
        if args.frozen_vocal_controls:
            names+=('frozen_vocal_controls_v35','blend_k4_v34','iad_s_k4_v34','scalar_k4_v34')
        if args.operating_points_only or args.round_two_profile or args.ablation_batch:names+=('operating_points_v35',)
        if args.frozen_quality_k4 or args.round_two_profile or args.ablation_fad_k4:
            names+=('frozen_operating_k4_v35','fad_k4_v34','blend_k4_v34','iad_s_k4_v34','scalar_k4_v34')
        if args.pq_support:names+=('pq_support_v34',)
        if args.focus_eq_only or args.include_focus_eq:names+=('focus_eq_v34',)
        if args.pq_profile_only or args.frozen_pq_profile:names+=('dft0_pq_power_v34',)
        if args.blend_crossings:names+=('joint_controls_v34',)
        if args.blend_k4:
            from run_scalar_k4_v34 import original_blend_grid
            s_metrics = ()
            if frozen_check:
                from run_scalar_k4_v34 import frozen_round_two_plan
                plan = frozen_round_two_plan(spec['lock'])
                spec['frozen_scalar_k4'] = plan
                s_metrics = set(plan['limits'])-{'pq'}
                kernels.extend((plan['batch'],plan['fixed']))
                names+=('frozen_operating_k4_v35',)
                if args.frozen_power_k4:
                    from run_scalar_k4_v34 import reported_frozen_design
                    spec['frozen_power_k4']=reported_frozen_design(plan,spec['lock'])
                    names+=('frozen_power_k4_v35',)
            spec['blend_k4'] = dict(e3=e3_original, grid=original_blend_grid(spec['rows'],spec['lock'],s_metrics),
                                    blend_batches=[ref for ref in args.batch if ref != e3_original])
            if args.vocal_blend_k4:
                from run_scalar_k4_v34 import original_matched_vocal
                spec['vocal_blend_k4']=original_matched_vocal(spec['rows'],spec['lock'])
                if args.mix_vocal_joint_k4:
                    from run_scalar_k4_v34 import published_mix_stem_margins
                    dft0 = 'vanthinhh/sc203-c3-v34-dft0-pq-fast32-r1'
                    spec['mix_vocal_joint_k4'] = dict(dft0=dft0, reported=published_mix_stem_margins())
                    kernels.append(dft0)
            if args.blend_k4_w0250_from:
                spec['blend_k4'].update(published=args.blend_k4_w0250_from,selected_arm='IAD_SONIC_w0250')
                kernels.append(args.blend_k4_w0250_from)
            names+=('blend_k4_v34','iad_s_k4_v34','scalar_k4_v34')
        spec['analysis_files']={n+'.py':Path('src/lanes/c3',n+'.py').read_text() for n in names}
        submit(args.owner,args.name,program(Path('src/lanes/c3/refresh_devfit32_v34.py'),spec,'devfit32'),
               kernels=kernels,timeout=43200 if args.joint_power and not args.frozen_scalar_power else (32400 if args.fad else
                       (10800 if args.operating_points_only and args.prior_reference_clap else 1800)))
