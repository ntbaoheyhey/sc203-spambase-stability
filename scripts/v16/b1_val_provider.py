"""One-to-one official validation provider with per-file execution lineage."""
import copy
import math
from pathlib import Path
from dataclasses import asdict

from common import artifact, read, stop
from b1_frozen_test import atomic_json
from b1_val_memory import MemorySelection
from b1_val_score_cache import hash_value, validate_bundle
from b1_selection_cv import BRANCHES
from b1_val_trial_journal import canonical
from b1_val_protocol import verify_rows, require_plan, verify_sources


class BudgetMemorySelection(MemorySelection):
    def __init__(self, *args, budget, **kwargs):
        self.budget = budget
        super().__init__(*args, **kwargs)

    def write(self, path, value):
        self.budget.before_write('validation', path, len(canonical(value))+1)
        return super().write(path, value)

    def retain(self, directory, sid, branch, config):
        raw = 16*self.support + 128
        upper = raw + math.ceil(raw/16383)*5 + 65536 + 4*self.support + 65536
        self.budget.before_write('validation', Path(directory)/'audio-allocation', upper)
        result = super().retain(directory, sid, branch, config)
        self.budget.audit()
        return result


class OfficialProvider:
    def __init__(self, engine, *, directory, budget, sources):
        self.engine, self.budget, self.sources = engine, budget, sources
        plan = require_plan()
        verify_rows(engine.rows, engine.input_pins, complete=True)
        self.rows, self.pins = copy.deepcopy(engine.rows), copy.deepcopy(engine.input_pins)
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.binding = dict(scope='official_val', rows=self.rows,
            raw_execution_sha256=hash_value(engine.binding), implementation=artifact(__file__),
            aliases_allowed=False, original_manifest_identity=plan['identity_sha256'],
            sources=sources)
        path = self.directory/'binding.json'
        budget.before_write('validation', path, len(canonical(self.binding))+1)
        atomic_json(path, self.binding)
        self.calls = []

    def __call__(self, rows, config, pins, runtime):
        stop()
        verify_sources(self.sources)
        verify_rows(rows, pins)
        self.engine.verify()
        if read(self.directory/'binding.json') != self.binding or runtime != self.engine.runtime:
            raise RuntimeError('Official provider binding/runtime changed')
        bundle = dict(schema=1, scope='official_val', manifest_sha256=hash_value(rows),
            config=asdict(config), input_pins=copy.deepcopy(pins), runtime=copy.deepcopy(runtime),
            scores={b:{} for b in BRANCHES}, receipts={b:{} for b in BRANCHES})
        executions = []
        for row in rows:
            verify_sources(self.sources)
            sid = row['sample_id']
            for branch in BRANCHES:
                values, rendered, metric, called = self.engine.evaluate(row, branch, config)
                cfg = (dict(baseline=branch) if branch in ('X','S') else
                    dict(config=asdict(config), resolved_variant=branch))
                rp = dict(config_sha256=hash_value(cfg),
                    transform_inputs_sha256=hash_value({b:pins[sid][b] for b in ('X','V','S')}),
                    runtime_sha256=hash_value(runtime), pcm_sha256=rendered['pcm_sha256'])
                mp = dict(render_receipt_sha256=hash_value(rp), audio_pcm_sha256=rp['pcm_sha256'],
                    clean_input_sha256=pins[sid]['C'], runtime_sha256=hash_value(runtime),
                    score_sha256=hash_value(values))
                bundle['scores'][branch][sid] = copy.deepcopy(values)
                bundle['receipts'][branch][sid] = dict(render=rp, metric=mp)
                executions.append(dict(sample_id=sid, branch=branch, metric=artifact(metric),
                    render_sha256=hash_value(rendered), metric_called=called))
        validate_bundle(bundle, rows=rows, config=config, input_pins=pins, runtime=runtime,
            scope='official_val')
        lineage = dict(binding_sha256=hash_value(self.binding), bundle_sha256=hash_value(bundle),
            executions=[{k:v for k,v in r.items() if k!='metric_called'} for r in executions],
            original_source_identities=True, aliases_allowed=False, external_parity_verified=False)
        path = self.directory/(hash_value(bundle)+'.json')
        self.budget.before_write('validation', path, len(canonical(lineage))+1)
        atomic_json(path, lineage)
        self.calls.append(dict(sources=sorted({r['source_id'] for r in rows}),
            config=asdict(config), new_metrics=sum(r['metric_called'] for r in executions)))
        self.budget.audit()
        return bundle
