import ast, copy, csv, hashlib, io, json, tempfile, time, unittest
from pathlib import Path
from full40_checkpoint import digest, inspect, key, normalize_registry, expected_keys
from ear_full40_resume import load_resume, retained_matches, merge_records
from full40_resume_package import rewrite_worker
from registry import import_manifest, read_registry


class Full40ResumeTests(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads(Path('full40-resume-fixture.json').read_text())
        self.resume = self.spec['resume']; self.origin = self.resume['origin']
        self.files = self.resume['files']

    def rehash(self, name):
        self.resume['file_hashes'][name] = digest(self.files[name].encode())

    def incoming(self):
        rows = list(csv.DictReader(io.StringIO(self.files['RUN_REGISTRY.csv'])))
        return {r['run_id']: r for r in rows}

    def load(self):
        with tempfile.TemporaryDirectory() as tmp:
            return load_resume(self.spec, Path(tmp))

    def test_exact_retained_bytes_and_completed_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            records, index, completed, timings = load_resume(self.spec, Path(tmp))
            self.assertEqual((len(records), len(index), len(completed)), (733, 733, 9))
            self.assertEqual((Path(tmp)/'records.jsonl').read_bytes(), self.files['records.jsonl'].encode())
            self.assertTrue(all(t['wall_s'] is None for t in timings))

    def test_partial_source_shard(self):
        self.spec['source_ids'] = self.origin['source_ids'][9:16]
        rows, _, completed, _ = self.load()
        self.assertEqual(len(rows), 67); self.assertFalse(completed)
        self.assertEqual({r['source_id'] for r in rows}, {'1295558'})

    def test_empty_retained_shard_is_allowed(self):
        self.spec['source_ids'] = self.origin['source_ids'][16:22]
        rows, _, completed, _ = self.load()
        self.assertEqual(rows, []); self.assertFalse(completed)

    def test_changed_file_hash_rejected(self):
        self.files['records.jsonl'] += ' '
        with self.assertRaises(AssertionError): self.load()

    def test_changed_contract_rejected(self):
        for name in ['code', 'cohort_sha256', 'assets_sha256', 'protocol_sha256', 'cohort_kind', 'visqol']:
            with self.subTest(name=name):
                before = self.spec.get(name); self.spec[name] = 'changed'
                with self.assertRaises(AssertionError): self.load()
                self.spec[name] = before

    def test_changed_helper_hash_rejected(self):
        self.spec['source_hashes']['ear_validation.py'] = 'changed'
        with self.assertRaises(AssertionError): self.load()

    def test_duplicate_or_truncated_rows_rejected(self):
        original = self.files['records.jsonl']
        for body in [original + original.splitlines()[0]+'\n', original[:-1]]:
            self.files['records.jsonl'] = body; self.rehash('records.jsonl')
            with self.assertRaises(AssertionError): self.load()

    def test_wrong_checkpoint_count_rejected(self):
        cp = json.loads(self.files['checkpoint.json']); cp['n_records'] -= 1
        self.files['checkpoint.json'] = json.dumps(cp); self.rehash('checkpoint.json')
        with self.assertRaises(AssertionError): self.load()

    def test_invalid_domain_or_slot_rejected(self):
        original = self.files['records.jsonl']; rows = [json.loads(s) for s in original.splitlines()]
        for name, value in [('source_id', 'outside'), ('candidate_slot', 'invalid'), ('substrate', 'outside')]:
            changed = copy.deepcopy(rows); changed[0][name] = value
            self.files['records.jsonl'] = ''.join(json.dumps(r)+'\n' for r in changed); self.rehash('records.jsonl')
            with self.assertRaises(AssertionError): self.load()

    def test_slot_frames_transport_unchanged(self):
        row = json.loads(self.files['records.jsonl'].splitlines()[0]); original = copy.deepcopy(row)
        self.assertTrue(retained_matches(row, row['candidate_slot'], row['common_frames'], row['transport']))
        for slot, frames, transport in [('bad', row['common_frames'], row['transport']),
                (row['candidate_slot'], row['common_frames']-1, row['transport']),
                (row['candidate_slot'], row['common_frames'], {'changed': True})]:
            with self.assertRaises(AssertionError): retained_matches(row, slot, frames, transport)
        self.assertEqual(row, original)

    def test_canonical_registry_preserves_ids_and_raw_bytes(self):
        before = copy.deepcopy(self.files); incoming = self.incoming()
        canonical = normalize_registry(self.origin, incoming, self.files, self.resume['file_hashes'])
        self.assertEqual(set(canonical), set(incoming)); self.assertEqual(len(canonical), 734)
        self.assertTrue(all(r['gpu_h'] == '0' for r in canonical.values()))
        for rid in incoming:
            self.assertEqual(canonical[rid]['date_utc'], incoming[rid]['date_utc'])
            self.assertEqual(canonical[rid]['wall_s'], incoming[rid]['wall_s'])
        self.assertEqual(self.files, before)

    def test_orphan_record_rejected_without_dropping_evidence(self):
        incoming = self.incoming(); incoming.pop(next(k for k, r in incoming.items() if r['split'] == 'train'))
        before = copy.deepcopy(self.files)
        with self.assertRaises(AssertionError): normalize_registry(self.origin, incoming, self.files, self.resume['file_hashes'])
        self.assertEqual(self.files, before)

    def test_frozen_worker_hash_and_measurement_ast(self):
        frozen = Path('frozen-ear-worker.txt').read_text(); patched = rewrite_worker(frozen)
        extract = lambda src: next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef) and n.name == 'measure')
        self.assertEqual(ast.dump(extract(frozen)), ast.dump(extract(patched)))
        with self.assertRaises(AssertionError): rewrite_worker(frozen+'\n')

    def test_all_generic_codes_keep_complete_identity_sets(self):
        for code in [f'E{i}' for i in range(2, 10)]:
            self.assertEqual(len(expected_keys('123', code, {})), 66)

    def test_existing_order_is_not_measured_again(self):
        source = rewrite_worker(Path('frozen-ear-worker.txt').read_text())
        node = next(n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef) and n.name == 'pair')
        retained = json.loads(self.files['records.jsonl'].splitlines()[0])
        calls = []; records = [copy.deepcopy(retained)]; writes = []; registry_calls = []
        def measure(*args):
            calls.append(args); return {'dsp': 0., 'quality': 0.}, {'stub': True}
        class Wave:
            def __len__(self): return retained['common_frames']
        scope = dict(hashlib=hashlib, time=time, reused={key(retained): retained}, measurement_key=key,
            retained_matches=retained_matches, measure=measure, records=records,
            write=lambda name, row: writes.append((name, row)), append_run=lambda *args: registry_calls.append(args),
            out=Path('unused'), spec=self.spec, cfg=None, code=self.spec['code'])
        exec(compile(ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[])), '<pair-under-test>', 'exec'), scope)
        scope['pair'](retained['source_id'], retained['substrate'], retained['case'], Wave(), Wave(),
            retained['injection_code'], retained['level'], retained['transport'])
        self.assertEqual((len(calls), len(writes), len(registry_calls)), (1, 1, 1))
        self.assertEqual(records[0], retained); self.assertEqual(len({key(r) for r in records}), 2)

    def test_completed_source_skipped_before_wave_reads(self):
        tree = ast.parse(rewrite_worker(Path('frozen-ear-worker.txt').read_text()))
        loop = next(n for n in ast.walk(tree) if isinstance(n, ast.For) and isinstance(n.target, ast.Name) and n.target.id == 'item')
        self.assertIsInstance(loop.body[0], ast.If)
        loop.body = [loop.body[0], ast.parse('visited.append(item["source_id"])').body[0]]
        scope = dict(items=[{'source_id': sid} for sid in self.origin['source_ids']],
            completed=set(json.loads(self.files['checkpoint.json'])['completed_sources']), visited=[])
        exec(compile(ast.fix_missing_locations(ast.Module(body=[loop], type_ignores=[])), '<skip-under-test>', 'exec'), scope)
        self.assertEqual(scope['visited'], self.origin['source_ids'][9:])

    def test_missing_or_overlapping_shard_union_rejected(self):
        missing = self.origin['source_ids'][9:]
        for groups in [[missing[:-1]], [missing, missing[:1]]]:
            with self.assertRaises(AssertionError): merge_records(self.resume, [[] for _ in groups], groups)

    def test_registry_import_is_idempotent_and_terminal_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); folder = root/'origin'; folder.mkdir()
            manifest = copy.deepcopy(self.origin); manifest['outputs'] = []
            for name, body in self.files.items():
                p = folder/'collected/ear-pair'/name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(body)
                manifest['outputs'].append(dict(path=str(p), bytes=p.stat().st_size, sha256=digest(p.read_bytes())))
            # The original job identity is required even when using a temporary root.
            target_folder = root/self.origin['job']; folder.rename(target_folder)
            for entry in manifest['outputs']:
                entry['path'] = str(target_folder/'collected/ear-pair'/Path(entry['path']).name)
            path = target_folder/'manifest.json'; path.write_text(json.dumps(manifest))
            (target_folder/'kernel-metadata.json').write_text(json.dumps(dict(id=manifest['kernel_ref'], enable_gpu=False)))
            target = root/'registry.csv'
            one = import_manifest(path, target, allow_full40_checkpoint=True)
            two = import_manifest(path, target, allow_full40_checkpoint=True)
            self.assertEqual((one['imported'], two['imported'], two['already_present']), (734, 0, 734))
            self.assertEqual(len(read_registry(target)), 734)
            self.assertEqual(json.loads(path.read_text())['status'], 'CANCEL_ACKNOWLEDGED')
            manifest['status'] = 'COMPLETE'; path.write_text(json.dumps(manifest))
            with self.assertRaises(ValueError): import_manifest(path, target, allow_full40_checkpoint=True)


if __name__ == '__main__': unittest.main()
