"""Kaggle-only tests for supplemental PQ identity and collision handling."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from sonic_panel.blend_request_plan import build_plan
from sonic_panel.f0_pq_ownership import build_supplement, execute_pq, pq_request
from test_blend_request_plan import fixture, h


def inputs():
    args = fixture()
    plan = build_plan(*args)
    batches = []
    for arm, label in [('FGD', 'oracle'), ('DFT', 'dft')]:
        rows = []
        for meta in args[0]['rows']:
            rows.append(dict(sample_id=meta['id'], source_id=meta['source_id'],
                attributes=meta['specifics'], role='fgd-dev', official_split='train',
                waves={label: dict(path=meta['id'] + '/' + label + '.wav',
                    sha256=h(arm + meta['id']), subtype='PCM_16', sample_rate=44100)}))
        batches.append(dict(arm=arm, owner=arm.lower() + '-pq', metric_binding=args[5], rows=rows))
    return args[0], batches, plan, {}


class Planning(unittest.TestCase):
    def test_complete_unique_and_order_independent(self):
        args = inputs()
        result = build_supplement(*args)
        self.assertEqual(len(result['requests']), 896)
        self.assertEqual(len({r['key'] for r in result['requests']}), 896)
        other = copy.deepcopy(args)
        other[1].reverse()
        for batch in other[1]:
            batch['rows'].reverse()
        self.assertEqual(result, build_supplement(*other))
        self.assertEqual(args, inputs())

    def test_existing_blend_and_cross_arm_aliases(self):
        args = inputs()
        existing = pq_request(args[1][0]['rows'][0]['waves']['oracle']['sha256'], args[2]['runtime'])
        args[3][existing['key']] = h('sealed')
        blend = next(e for e in args[2]['requests'] if e['request'].get('kind') == 'pq')
        args[1][0]['rows'][1]['waves']['oracle']['sha256'] = blend['request']['audio']
        args[1][1]['rows'][2]['waves']['dft']['sha256'] = args[1][0]['rows'][2]['waves']['oracle']['sha256']
        result = build_supplement(*args)
        by_key = {r['key']: r for r in result['requests']}
        self.assertEqual(by_key[existing['key']]['disposition'], 'REUSE_ORIGINAL_SEAL')
        self.assertEqual(by_key[blend['key']]['disposition'], 'REUSE_PLANNED_BLEND')
        self.assertEqual(len(result['requests']), 895)
        aliases = [r for r in result['requests'] if len(r['uses']) == 2]
        self.assertEqual(len(aliases), 1)
        self.assertEqual(aliases[0]['disposition'], 'SINGLE_NEW_F0_PQ_OWNER')

    def test_missing_duplicate_test_runtime_and_path_refused(self):
        for change in ['missing', 'duplicate', 'test', 'runtime', 'path']:
            args = inputs()
            if change == 'missing': args[1][0]['rows'].pop()
            elif change == 'duplicate': args[1][0]['rows'].append(args[1][0]['rows'][0])
            elif change == 'test': args[0]['rows'][0]['official_split'] = 'test'
            elif change == 'runtime': args[1][0]['metric_binding'] = h('changed')
            else: args[1][0]['rows'][0]['waves']['oracle']['path'] = '../wave.wav'
            with self.assertRaises(ValueError):
                build_supplement(*args)

    def test_conflicting_original_and_blend_owner_refused(self):
        args = inputs()
        entry = next(e for e in args[2]['requests'] if e['request'].get('kind') == 'pq')
        args[1][0]['rows'][0]['waves']['oracle']['sha256'] = entry['request']['audio']
        args[3][entry['key']] = h('original')
        with self.assertRaises(ValueError):
            build_supplement(*args)


class Execution(unittest.TestCase):
    def prepare(self, root):
        render = root / 'render'
        render.mkdir()
        wave = render / 'original.wav'
        wave.write_bytes(b'synthetic original bytes')
        runtime = h('runtime')
        item = pq_request(hashlib.sha256(wave.read_bytes()).hexdigest(), runtime)
        use = dict(owner='fgd-pq', path='original.wav', audio_sha256=item['request']['audio'])
        entry = dict(**item, disposition='SINGLE_NEW_F0_PQ_OWNER', owner='fgd-pq', locator=use, uses=[use])
        calls = []

        class Fake:
            binding = runtime
            def score(self, path, clean, attrs, kind):
                calls.append((path, clean, attrs, kind))
                folder = root / entry['key']
                folder.mkdir(parents=True)
                (folder / 'intent.json').write_text(json.dumps(entry['request']))
                result = folder / 'result.json'
                result.write_text(json.dumps(dict(request=entry['request'], value=7.0)))
                (folder / 'complete.json').write_text(json.dumps(dict(
                    result_sha256=hashlib.sha256(result.read_bytes()).hexdigest())))
        return render, entry, Fake(), calls

    def test_only_pq_with_original_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            render, entry, engine, calls = self.prepare(root)
            value = execute_pq(entry, 'fgd-pq', render, engine, root)
            self.assertEqual(value['key'], entry['key'])
            self.assertEqual(calls, [(render / 'original.wav', None, [], 'pq')])

    def test_existing_partial_wrong_owner_or_tampered_wave_no_call(self):
        for change in ['reuse', 'partial', 'owner', 'wave', 'request']:
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                render, entry, engine, calls = self.prepare(root)
                if change == 'reuse': entry['disposition'] = 'REUSE_ORIGINAL_SEAL'
                elif change == 'partial': (root / entry['key']).mkdir(parents=True)
                elif change == 'owner': entry['owner'] = 'other'
                elif change == 'wave': (render / 'original.wav').write_bytes(b'changed')
                else: entry['request']['kind'] = 'cheap'
                with self.assertRaises(ValueError):
                    execute_pq(entry, 'fgd-pq', render, engine, root)
                self.assertEqual(calls, [])

    def test_changed_produced_seal_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            render, entry, engine, calls = self.prepare(root)
            original = engine.score
            def corrupt(*args):
                original(*args)
                (root / entry['key'] / 'complete.json').write_text(json.dumps(dict(result_sha256=h('wrong'))))
            engine.score = corrupt
            with self.assertRaises(ValueError):
                execute_pq(entry, 'fgd-pq', render, engine, root)
            self.assertEqual(len(calls), 1)


if __name__ == '__main__':
    unittest.main()
