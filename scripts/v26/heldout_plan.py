"""Metadata-only routing of a locked pilot choice onto 48 untouched sources."""
BASELINES = {'k2':'hard', 'k3':'B645', 'k5':'U10', 'k6':'zero_g1'}
VARIANTS = {'k2':['peak','L1','L5'], 'k3':['Z646','R646'], 'k5':['T10','R10'],
            'k6':['input_g1','input_g2','self_g1','self_g2']}


def scale_plan(cohort, gate, part):
    item=cohort['item'];assert item in BASELINES and part in range(3)
    ids=cohort['source_ids'];assert len(ids)==len(set(ids))==64
    assert ids[:16]==cohort['pilot_source_ids']
    assert [r['source_id'] for r in cohort['rows']]==ids
    expected='SCALE_SELECTED_REFERENCE_TO_64' if item=='k6' else 'SCALE_TO_64'
    assert gate['status']==('COMPLETE_BOUNDARY_PILOT_AGGREGATE' if item in ['k2','k3'] else 'COMPLETE_FRESH_PILOT_AGGREGATE')
    assert gate['item']==item and gate['n_sources']==16 and gate['next_action']==expected
    decision=gate['decision'];assert decision['next_action']==expected and decision['raw']
    assert decision['selection_sources']==ids[:8] and decision['confirmation_sources']==ids[8:16]
    assert decision['baseline']==BASELINES[item] and decision['chosen_on_selection'] in VARIANTS[item]
    assert not decision['confirmatory_WIN']
    if item=='k6':assert decision['phase']=='deployable-pilot' and not decision['oracle_in_selection']
    selected=ids[16+16*part:32+16*part]
    assert len(selected)==16 and not set(selected).intersection(ids[:16])
    return dict(item=item,part=part,source_ids=selected,selection_source_ids=ids[:8],
        confirmation_source_ids=ids[8:],baseline=BASELINES[item],chosen=decision['chosen_on_selection'],
        arms=[BASELINES[item],decision['chosen_on_selection']],next_action=expected,
        target='last3' if item=='k3' else 'whole',decision_support='full' if item=='k3' else 'common')
