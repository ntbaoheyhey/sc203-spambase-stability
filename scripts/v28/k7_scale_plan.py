"""Metadata routing for K7's frozen pilot choice; no waveform or metric work."""


def scale_plan(cohort, gate, part):
    assert cohort['item'] == 'k7' and type(part) is int and part in range(3)
    ids = cohort['source_ids']
    assert len(ids) == len(set(ids)) == 64 and ids[:16] == cohort['pilot_source_ids']
    assert gate['n_sources'] == 16 and gate['source_ids'] == ids[:16]
    assert gate['next_action'] == 'SCALE_TO_64' and not gate['confirmatory_WIN']
    decision = gate['decision']
    assert decision['next_action'] == 'SCALE_TO_64' and decision['raw']
    assert not decision['confirmatory_WIN'] and decision['confirmation_sources'] == ids[8:16]
    if gate['item'] == 'k7':
        assert gate['status'] == 'COMPLETE_K7_PILOT_AGGREGATE'
        assert decision['selection_sources'] == ids[:8] and decision['baseline'] == 'L10'
        assert decision['chosen_on_selection'] in ['E10', 'L5', 'L15', 'N10']
        lane, baseline, chosen = 'waveform', 'L10', decision['chosen_on_selection']
    else:
        assert gate['item'] == 'k7b' and gate['status'] == 'COMPLETE_K7_LATENT_PILOT_AGGREGATE'
        assert decision['first8_sources'] == ids[:8] and decision['variant_selection'] is False
        assert decision['baseline'] == 'W_grid' and decision['primary'] == 'L_grid'
        lane, baseline, chosen = 'latent', 'W_grid', 'L_grid'
    selected = ids[16+16*part:32+16*part]
    assert len(selected) == 16 and not set(selected).intersection(ids[:16])
    rows = [r for r in cohort['long_proxy_rows'] if r['source_id'] in selected]
    assert len(rows) == 48 and len({r['id'] for r in rows}) == 48
    assert all(r['official_split'] == 'train' for r in rows)
    assert all(len([r for r in rows if r['source_id'] == sid]) == 3 for sid in selected)
    return dict(item=gate['item'], lane=lane, part=part, source_ids=selected,
                baseline=baseline, chosen=chosen, arms=[baseline, chosen],
                selection_source_ids=ids[:8], confirmation_source_ids=ids[8:],
                target='blend_mean', support_frames=3966960, natural_contiguous_90s=False)
