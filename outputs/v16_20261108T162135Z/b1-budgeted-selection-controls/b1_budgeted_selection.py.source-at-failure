"""Connect the unchanged memory scorer to source CV under a study disk budget."""
import copy
import math
import pickle
from dataclasses import asdict
from pathlib import Path

from common import artifact, read, stop
from b1_frozen_test import atomic_json
from b1_memory_selection import MemorySelection
from b1_score_cache import hash_value, validate_bundle
from b1_selection_cv import BRANCHES
from b1_selection_runner import SelectionRunner
from b1_trial_journal import TrialJournal, canonical, digest


class BudgetMemorySelection(MemorySelection):
    def __init__(self, *args, budget, **kwargs):
        self.budget = budget
        super().__init__(*args, **kwargs)

    def write(self, path, value):
        self.budget.before_write('validation', path, len(canonical(value))+1)
        return super().write(path, value)

    def retain(self, directory, sid, branch, config):
        # The called archive writer also checks its exact deflate worst-case bound.
        # Charge all audio writes before entering that atomic retention operation.
        raw = 16*self.support + 128
        upper = raw + math.ceil(raw/16383)*5 + 65536 + 4*self.support + 65536
        self.budget.before_write('validation', Path(directory)/'audio-allocation', upper)
        result = super().retain(directory, sid, branch, config)
        self.budget.audit()
        return result


class BudgetJournal(TrialJournal):
    def __init__(self, *args, budget, **kwargs):
        self.budget = budget
        super().__init__(*args, **kwargs)

    def _save(self, kind, details):
        raw = pickle.dumps(self.state, protocol=pickle.HIGHEST_PROTOCOL)
        self.budget.before_write('validation', self.directory/('state-'+digest(raw)+'.pickle'), len(raw))
        existing = self.path.stat().st_size if self.path.exists() else 0
        # Event includes spec, details, timestamp, two hashes and snapshot name.
        bound = existing + len(canonical(details)) + len(canonical(self.spec)) + 4096
        self.budget.before_write('validation', self.path, bound)
        return super()._save(kind, details)


class BudgetSelectionRunner(SelectionRunner):
    def __init__(self, *args, budget, **kwargs):
        self.budget = budget
        super().__init__(*args, journal_factory=lambda *a, **kw: BudgetJournal(*a, budget=budget, **kw), **kwargs)

    def _put(self, value):
        raw = canonical(value)+b'\n'
        self.budget.before_write('validation', self.artifacts/(digest(raw)+'.json'), len(raw))
        return super()._put(value)

    def _write_index(self, name, value):
        self.budget.before_write('validation', self.directory/name, 4096)
        return super()._write_index(name, value)


class MemoryProvider:
    def __init__(self, engine, *, rows, identities, directory, budget):
        """Explicit fixture aliases exercise source folds, never independent samples.

        Real-data execution is deliberately unavailable. An official provider must
        use one-to-one source IDs from the verified manifest after gate approval.
        """
        self.engine, self.budget = engine, budget
        self.rows = copy.deepcopy(rows)
        self.identities = copy.deepcopy(identities)
        self.canonical = {r['sample_id']: r for r in engine.rows}
        if (set(identities) != {r['sample_id'] for r in rows} or
                not set(identities.values()) <= set(self.canonical) or
                any(r['official_split'] != 'synthetic' or
                    not r['sample_id'].startswith('synthetic-') or
                    not r['source_id'].startswith('synthetic-') for r in rows)):
            raise ValueError('Only explicitly mapped generated fixture identities allowed')
        for row in rows:
            if row['attributes'] != self.canonical[identities[row['sample_id']]]['attributes']:
                raise ValueError('Fixture aliases must preserve requested metric attributes')
        self.pins = {r['sample_id']: copy.deepcopy(engine.input_pins[identities[r['sample_id']]]) for r in rows}
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.binding = dict(scope='synthetic', rows=rows, identities=identities,
            raw_execution_sha256=hash_value(engine.binding),
            implementation=artifact(__file__), independent_sources=False)
        path = self.directory/'binding.json'
        self.budget.before_write('validation', path, len(canonical(self.binding))+1)
        atomic_json(path, self.binding)
        self.calls = []

    def __call__(self, rows, config, pins, runtime):
        stop()
        self.engine.verify()
        if read(self.directory/'binding.json') != self.binding or artifact(__file__) != self.binding['implementation']:
            raise RuntimeError('Provider binding or source changed')
        expected = {r['sample_id']: r for r in self.rows}
        if (not rows or len({r['sample_id'] for r in rows}) != len(rows) or
                any(r != expected.get(r['sample_id']) for r in rows)):
            raise ValueError('Unknown or changed scoped validation row')
        ids = [r['sample_id'] for r in rows]
        if pins != {sid: self.pins[sid] for sid in ids} or runtime != self.engine.runtime:
            raise RuntimeError('Provider input/runtime expectation changed')
        bundle = dict(schema=1, scope='synthetic', manifest_sha256=hash_value(rows),
            config=asdict(config), input_pins=copy.deepcopy(pins), runtime=copy.deepcopy(runtime),
            scores={b: {} for b in BRANCHES}, receipts={b: {} for b in BRANCHES})
        executions = []
        for row in rows:
            sid = row['sample_id']
            original = self.canonical[self.identities[sid]]
            for branch in BRANCHES:
                values, rendered, metric, called = self.engine.evaluate(original, branch, config)
                cfg = dict(baseline=branch) if branch in ('X', 'S') else dict(config=asdict(config), resolved_variant=branch)
                rp = dict(config_sha256=hash_value(cfg),
                    transform_inputs_sha256=hash_value({b: pins[sid][b] for b in ('X', 'V', 'S')}),
                    runtime_sha256=hash_value(runtime), pcm_sha256=rendered['pcm_sha256'])
                mp = dict(render_receipt_sha256=hash_value(rp), audio_pcm_sha256=rp['pcm_sha256'],
                    clean_input_sha256=pins[sid]['C'], runtime_sha256=hash_value(runtime), score_sha256=hash_value(values))
                bundle['scores'][branch][sid] = copy.deepcopy(values)
                bundle['receipts'][branch][sid] = dict(render=rp, metric=mp)
                executions.append(dict(sample_id=sid, generated_identity=original['sample_id'],
                    branch=branch, metric=artifact(metric), render_sha256=hash_value(rendered), metric_called=called))
        validate_bundle(bundle, rows=rows, config=config, input_pins=pins, runtime=runtime, scope='synthetic')
        lineage = dict(binding_sha256=hash_value(self.binding), bundle_sha256=hash_value(bundle),
            executions=[{k: v for k, v in row.items() if k != 'metric_called'} for row in executions],
            independent_sources=False, external_parity_verified=False)
        path = self.directory/(hash_value(bundle)+'.json')
        self.budget.before_write('validation', path, len(canonical(lineage))+1)
        atomic_json(path, lineage)
        self.calls.append(dict(sources=sorted({r['source_id'] for r in rows}),
                               config=asdict(config), new_metrics=sum(r['metric_called'] for r in executions)))
        self.budget.audit()
        return bundle
