"""Kaggle-only synthetic integrity tests; no real audio or metrics."""
import copy
import hashlib
import json
import unittest

from sonic_panel.blend_request_plan import build_plan, assigned_requests, requests_for, validate_render_reservation


def h(value):
    return hashlib.sha256(str(value).encode()).hexdigest()


def fixture():
    rows, jobs, batches = [], [], []
    runtime, vi = h('runtime'), {'commit': h('visqol')}
    for source in range(64):
        ids = []
        rendered = []
        for variant in range(7):
            sample = str(source) + '_deg' + str(variant)
            ids.append(sample)
            row = dict(id=sample, source_id=str(source), role='fgd-dev', official_split='train', specifics=['EQ'])
            rows.append(row)
            rendered.append(dict(sample_id=sample, source_id=str(source), role='fgd-dev', official_split='train',
                attributes=['EQ'], clean_sha256=h('clean-' + str(source)), waves={str(i):
                dict(alpha_index=i, sha256=h(sample + '-' + str(i)), arithmetic='float64 decoded original PCM16',
                     export='PCM_16', clipped_samples=0) for i in range(1, 10)}))
        jobs.append(dict(name='old-' + str(source), sample_ids=ids))
        if source >= 62:
            batches.append(dict(owner='render-' + str(source), status='COMPLETE_UNSCORED_BLEND_RENDER',
                                runtime=runtime, visqol=vi, rows=rendered))
    return [dict(role='fgd-dev', sources=64, rows=rows),
            dict(dispatch='SERIAL_AFTER_ALL_PREDECESSORS_COLLECTED', jobs=jobs),
            [j['name'] for j in jobs[:62]], batches, {}, runtime, vi]


class Planning(unittest.TestCase):
    def test_reserved_suffix_exact_whole_sources(self):
        args = fixture()
        reservation = dict(status='RESERVED_UNSUBMITTED_BLEND_SUFFIX', retained_owners=args[2],
                           render_jobs=[dict(name=b['owner'], sample_ids=[r['sample_id'] for r in b['rows']])
                                        for b in args[3]])
        selected = validate_render_reservation(args[0], args[1], reservation, 'render-62')
        self.assertEqual(len(selected), 7)
        self.assertEqual({r['source_id'] for r in selected.values()}, {'62'})
        for change in ['missing', 'retained', 'duplicate', 'split', 'unknown']:
            broken = copy.deepcopy(reservation)
            owner = 'render-62'
            if change == 'missing': broken['render_jobs'].pop()
            elif change == 'retained': broken['render_jobs'][0]['sample_ids'][0] = '0_deg0'
            elif change == 'duplicate': broken['render_jobs'].append(copy.deepcopy(broken['render_jobs'][0]))
            elif change == 'unknown': owner = 'absent'
            else:
                a, b = broken['render_jobs']
                a['sample_ids'][0], b['sample_ids'][0] = b['sample_ids'][0], a['sample_ids'][0]
            with self.assertRaises(ValueError):
                validate_render_reservation(args[0], args[1], broken, owner)

    def test_unique_complete_and_order_invariant(self):
        args = fixture()
        plan = build_plan(*args)
        shuffled = copy.deepcopy(args)
        shuffled[3].reverse()
        for batch in shuffled[3]:
            batch['rows'].reverse()
        self.assertEqual(plan, build_plan(*shuffled))
        self.assertEqual(plan['samples'], 14)
        tasks = [r for owner in plan['render_owners'] for r in assigned_requests(plan, owner)]
        self.assertEqual(len(tasks), 14 * 9 * 3)
        self.assertEqual(len({r['key'] for r in tasks}), len(tasks))
        self.assertEqual(args, fixture())

    def test_cross_source_same_audio_pq_only_one_owner(self):
        args = fixture()
        left, right = [b['rows'][0] for b in args[3]]
        right['waves']['1']['sha256'] = left['waves']['1']['sha256']
        plan = build_plan(*args)
        entries = [r for r in plan['requests'] if len(r['uses']) == 2]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]['request']['kind'], 'pq')
        self.assertEqual(entries[0]['owner'], 'render-62')
        self.assertNotEqual(left['clean_sha256'], right['clean_sha256'])

    def test_existing_seal_and_all_metric_aliases_reused(self):
        args = fixture()
        left, right = [b['rows'][0] for b in args[3]]
        right['clean_sha256'] = left['clean_sha256']
        right['waves']['1']['sha256'] = left['waves']['1']['sha256']
        reqs = requests_for(left['waves']['1']['sha256'], left['clean_sha256'], ['EQ'], args[5], args[6])
        args[4] = {r['key']: h('sealed-' + k) for k, r in reqs.items()}
        plan = build_plan(*args)
        reused = [r for r in plan['requests'] if r['disposition'] == 'REUSE_ORIGINAL_SEAL']
        self.assertEqual(len(reused), 3)
        self.assertTrue(all(len(r['uses']) == 2 for r in reused))
        owned = {r['key'] for o in plan['render_owners'] for r in assigned_requests(plan, o)}
        self.assertFalse(owned.intersection(args[4]))

    def test_request_format_exact(self):
        a, c, rt, vi = h('a'), h('c'), h('r'), {'commit': h('v')}
        result = requests_for(a, c, ['EQ', 'volume'], rt, vi)
        request = dict(audio=a, clean=c, attributes=['EQ', 'volume'], kind='cheap', runtime=rt)
        self.assertEqual(result['cheap'], dict(request=request, key='metrics/' +
                         hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()))
        self.assertEqual(result['pq']['request']['clean'], None)
        self.assertEqual(result['pq']['request']['attributes'], [])
        self.assertEqual(result['visqol']['request']['sample_rate'], 48000)

    def test_missing_or_duplicate_source_refused(self):
        for change in ['missing', 'duplicate', 'split']:
            args = fixture()
            if change == 'missing':
                args[3].pop()
            elif change == 'duplicate':
                args[3][1]['rows'][0] = copy.deepcopy(args[3][0]['rows'][0])
            else:
                args[3][0]['rows'][0], args[3][1]['rows'][0] = args[3][1]['rows'][0], args[3][0]['rows'][0]
            with self.assertRaises(ValueError):
                build_plan(*args)

    def test_retained_prefix_and_official_split_refused(self):
        for change in ['prefix', 'retained', 'test']:
            args = fixture()
            if change == 'prefix':
                args[2].reverse()
            elif change == 'retained':
                args[3][0]['rows'][0]['sample_id'] = '0_deg0'
            else:
                args[0]['rows'][0]['official_split'] = 'test'
            with self.assertRaises(ValueError):
                build_plan(*args)

    def test_runtime_export_grid_and_hash_refused(self):
        for change in ['runtime', 'export', 'grid', 'hash', 'seal', 'alpha']:
            args = fixture()
            row = args[3][0]['rows'][0]
            if change == 'runtime':
                args[3][0]['runtime'] = h('changed')
            elif change == 'export':
                row['waves']['1']['export'] = 'FLOAT'
            elif change == 'grid':
                row['waves']['0'] = row['waves'].pop('1')
            elif change == 'hash':
                row['waves']['1']['sha256'] = 'bad'
            elif change == 'seal':
                args[4]['wrong/' + h('key')] = h('value')
            else:
                row['waves']['1']['alpha_index'] = True
            with self.assertRaises(ValueError):
                build_plan(*args)


if __name__ == '__main__':
    unittest.main()
