"""C1-186 row-ID eligibility for analysis of the immutable C1-171 execution grid."""
ANALYSIS_SHA = '34339c5182903b701170f47dd0e2216e2a56cdaad34bab813b2a2552638f1b5d'
EXCLUDED_TRACKS = frozenset(('1808180','1879672','1948933','2137220'))
EXCLUDED_ROWS = frozenset(f'{sid}_deg{n}' for sid in EXCLUDED_TRACKS for n in range(1,8))


def describe(rows, credits):
    tracks = {r['source_id'] for r in rows}
    counts = dict(tracks=len(tracks), variants=len(rows))
    if credits is not None:
        known = {sid for sid in tracks if credits[sid]['credited_artist']}
        counts.update(credit_known_tracks=len(known),
                      credit_known_variants=sum(r['source_id'] in known for r in rows),
                      distinct_credits=len({credits[sid]['credited_artist'] for sid in known}),
                      missing_credit_tracks=len(tracks-known))
    return counts


class AnalysisPopulation:
    def __init__(self, roster, eligible_ids=None):
        self.execution = {}
        for row in roster:
            key = row['row_id']
            if (key in self.execution or row['design_role']!='held_out_for_design'
                    or row['inner_split']!='val' or not key.startswith(row['source_id']+'_deg')):
                raise ValueError('Unexpected or duplicate registered VAL row')
            self.execution[key] = row
        expected = self.execution.keys() - EXCLUDED_ROWS
        if eligible_ids is not None:
            ids = list(eligible_ids)
            if set(ids)!=expected or len(ids)!=len(expected):
                raise ValueError('Analysis row IDs differ from the C1-186 release')
        self.ids = expected
        self.rows = [row for key,row in self.execution.items() if key in self.ids]

    def includes(self, key, source_id=None):
        row = self.execution.get(key)
        if row is None:
            raise ValueError('Unknown or mismatched VAL measurement')
        if key not in self.ids:
            return False
        if source_id is not None and source_id!=row['source_id']:
            raise ValueError('Unknown or mismatched VAL measurement')
        return True

    def select(self, records):
        return [r for r in records if self.includes(r['row_id'],r['source_id'])]

    def coverage(self, credits):
        result = {}
        for name,rows in [('execution',list(self.execution.values())),('eligible',self.rows)]:
            focus = [r for r in rows if r['focus_union']]
            result[name] = dict(evaluation=describe(rows,credits), focus_vocal=describe(focus,credits),
                                vocal=describe([r for r in focus if r['vocal_label']=='vocal'],credits))
        return result
