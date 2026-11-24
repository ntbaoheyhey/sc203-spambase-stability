"""Kaggle-only orchestration contracts with synthetic bytes and fake metrics."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from sonic_panel.blend_request_plan import build_plan, requests_for
from sonic_panel.blend_parallel_score import validate_assignment, execute_one
from test_blend_request_plan import fixture, h


class Assignment(unittest.TestCase):
    def test_complete_assignment_and_reuse_exclusion(self):
        args = fixture()
        row = args[3][0]['rows'][0]
        request = requests_for(row['waves']['1']['sha256'], row['clean_sha256'],
                               row['attributes'], args[5], args[6])['pq']
        args[4][request['key']] = h('original-sealed-value')
        plan = build_plan(*args)
        entries, rows = validate_assignment(plan, args[3][0], 'render-62')
        self.assertEqual(len(entries), 7 * 9 * 3 - 1)
        self.assertNotIn(request['key'], {e['key'] for e in entries})
        self.assertEqual(len(rows), 7)

    def test_changed_owner_runtime_request_or_endpoint_refused(self):
        for change in ('owner', 'runtime', 'request', 'endpoint', 'locator'):
            args = fixture()
            plan = build_plan(*args)
            batch = args[3][0]
            entry = next(e for e in plan['requests'] if e.get('owner') == batch['owner'])
            if change == 'owner':
                batch['owner'] = 'foreign'
            elif change == 'runtime':
                batch['runtime'] = h('changed')
            elif change == 'request':
                entry['request']['audio'] = h('changed')
            elif change == 'endpoint':
                entry['locator']['alpha_index'] = 0
            else:
                entry['locator']['owner'] = 'foreign'
            with self.assertRaises(ValueError):
                validate_assignment(plan, batch, 'render-62')


class Execution(unittest.TestCase):
    def prepare(self, root, kind):
        wave, clean = b'synthetic-wave-bytes', b'synthetic-reference-bytes'
        render = root / 'render'
        (render / 'sample').mkdir(parents=True)
        (render / 'source').mkdir()
        (render / 'sample/alpha-1.wav').write_bytes(wave)
        (render / 'source/C.wav').write_bytes(clean)
        row = dict(sample_id='sample', source_id='source', attributes=['EQ'],
                   clean_sha256=hashlib.sha256(clean).hexdigest(),
                   waves={'1': dict(sha256=hashlib.sha256(wave).hexdigest())})
        item = requests_for(row['waves']['1']['sha256'], row['clean_sha256'], row['attributes'],
                            h('runtime'), {'commit': h('visqol')})[kind]
        entry = dict(**item, disposition='SINGLE_NEW_OWNER',
                     locator=dict(owner='render-owner', sample_id='sample', alpha_index=1, kind=kind))
        calls = []

        class Fake:
            def seal(self):
                folder = root / entry['key']
                folder.mkdir(parents=True)
                (folder / 'intent.json').write_text(json.dumps(entry['request']))
                result = folder / 'result.json'
                result.write_text(json.dumps(dict(request=entry['request'], value={'synthetic': 1})))
                (folder / 'complete.json').write_text(json.dumps(dict(
                    result_sha256=hashlib.sha256(result.read_bytes()).hexdigest())))

            def score(self, audio, reference, attrs, actual_kind):
                calls.append((actual_kind, reference is None, attrs))
                self.seal()

            def visqol(self, audio, reference):
                calls.append(('visqol', False, []))
                self.seal()

        return render, row, entry, Fake(), calls

    def test_each_kind_calls_only_its_assigned_metric(self):
        for kind in ('cheap', 'pq', 'visqol'):
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                render, row, entry, fake, calls = self.prepare(root, kind)
                value = execute_one(entry, row, render, fake, fake, root)
                self.assertEqual(value['key'], entry['key'])
                self.assertEqual(len(calls), 1)
                self.assertEqual(calls[0][0], kind)
                if kind == 'pq':
                    self.assertEqual(calls[0], ('pq', True, []))

    def test_original_seal_and_partial_intent_never_execute(self):
        for prior in ('reuse', 'sealed', 'partial'):
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                render, row, entry, fake, calls = self.prepare(root, 'cheap')
                if prior == 'reuse':
                    entry['disposition'] = 'REUSE_ORIGINAL_SEAL'
                else:
                    cache = root / entry['key']
                    cache.mkdir(parents=True)
                    (cache / 'intent.json').write_text('{}')
                    if prior == 'sealed':
                        (cache / 'result.json').write_text('{}')
                with self.assertRaises(ValueError):
                    execute_one(entry, row, render, fake, fake, root)
                self.assertEqual(calls, [])

    def test_waveform_and_reference_tampering_refused_before_metric(self):
        for name in ('sample/alpha-1.wav', 'source/C.wav'):
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                render, row, entry, fake, calls = self.prepare(root, 'visqol')
                (render / name).write_bytes(b'changed')
                with self.assertRaises(ValueError):
                    execute_one(entry, row, render, fake, fake, root)
                self.assertEqual(calls, [])

    def test_produced_request_and_seal_are_verified(self):
        for change in ('request', 'seal'):
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                render, row, entry, fake, calls = self.prepare(root, 'cheap')
                original = fake.seal
                def corrupt():
                    original()
                    name = 'intent.json' if change == 'request' else 'complete.json'
                    value = {} if change == 'request' else {'result_sha256': h('wrong')}
                    (root / entry['key'] / name).write_text(json.dumps(value))
                fake.seal = corrupt
                with self.assertRaises(ValueError):
                    execute_one(entry, row, render, fake, fake, root)
                self.assertEqual(len(calls), 1)


if __name__ == '__main__':
    unittest.main()
