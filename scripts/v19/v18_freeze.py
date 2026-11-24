"""Read-only compatibility view of the committed v18 C* freeze.

No freeze, scientific implementation, choice, normalizer or gate is modified.
The legacy selected entry points receive their required field names through a
derived in-memory view. Additional analysis sources must match the freeze commit.
"""
import copy
import hashlib
import importlib.metadata
from pathlib import Path
import subprocess
from common import OUT, artifact, read, stop
from metadata import committed, bare
from b1_official_controller import digest
from b1_official_plan import require_execution_plan

FREEZE = Path('FROZEN_SELECTION_v18.json')
FREEZE_COMMIT = '29e881eb'
CONFIG_SHA = 'd796ac1c9d9e8fffd5047c2659dbe971bffee06eb2ba26aecc62c1dedb8e22fe'
ANALYSIS = ('b1_selected_analysis', 'b1_selected_contract', 'b1_selected_aggregates',
    'b1_selected_statistics', 'b1_selected_rules', 'b1_selected_report',
    'b1_selected_group_cache', 'b1_selected_parallel')


class V18Freeze:
    def __init__(self):
        stop()
        self.document = read(FREEZE)
        self.registration = committed(FREEZE)
        self.pin = bare(self.registration)
        self.commit = self.registration['commit']
        frozen_bytes = subprocess.check_output(['git', 'show', FREEZE_COMMIT + ':' + str(FREEZE)])
        assert FREEZE.read_bytes() == frozen_bytes
        v = self.document
        assert v['scientific_label'] == 'EXPLORATORY' and v['schema'] == 18
        assert digest(v['config']) == v['config_sha256'] == CONFIG_SHA
        assert v['selected_test_passes'] == 1 and not v['selected_test_scored']
        assert not v['test_dependent_selection']
        self.plan = require_execution_plan('fixed_test')
        self.rows = self.plan['rows']
        assert self.plan['identity_sha256'] == v['test_plan_identity']
        assert len(self.rows) == 1400 and len({r['source_id'] for r in self.rows}) == 200
        assert not set(v['selection_sources']) & {r['source_id'] for r in self.rows}
        assert self.plan['support_frames'] == v['common_support_frames'] == 1320960
        self.registrations = [self.registration] + [v[k] for k in (
            'preregistration', 'selection_report', 'retention_result', 'selection_result',
            'importance_result', 'validation_binding', 'validation_runtime',
            'continuation', 'completion_recovery')]
        for pin in self.registrations:
            assert committed(pin['path']) == pin
        selection = read(v['selection_result']['path'])
        retention = read(v['retention_result']['path'])
        chosen = retention['chosen']
        for key in ('config', 'routes', 'denominators', 'selection_sources'):
            assert chosen[key] == v[key]
        assert selection['counts'] == v['validation_counts'] == retention['counts']
        assert selection['evaluated'] == 147 and selection['unavailable'] == 3
        assert retention['test_plan_identity'] == v['test_plan_identity']
        assert retention['new_metrics'] == retention['new_trials'] == 0
        assert not retention['selected_test_scored'] and len(retention['retained']) == 72
        for row in retention['retained']:
            assert artifact(row['receipt']['path']) == row['receipt']
            saved = read(row['receipt']['path'])
            for key in ('original_render', 'audio', 'floats'):
                assert artifact(saved[key]['path']) == saved[key]
            fp = read(saved['floats']['path'])
            assert artifact(fp['archive']['path']) == fp['archive']
        env = read(OUT / 'local-only/b1-official-validation/execution/binding.json')
        assert {k:env[k] for k in ('runtime', 'packages', 'model')} == v['environment']
        assert {n:importlib.metadata.version(n) for n in env['packages']} == env['packages']
        self.canonical = committed(OUT / 'canonical-runtime-audit-v2/runtime.json')
        canonical = read(self.canonical['path'])
        assert canonical['pq'] == env['model']
        for pin in (canonical['pq']['checkpoint'], canonical['pq']['wheel']):
            assert artifact(pin['path']) == pin
        self.additional = []
        for name in ANALYSIS:
            path = 'scripts/v16/' + name + '.py'
            pin = bare(committed(path))
            before = subprocess.check_output(['git', 'show', FREEZE_COMMIT + ':' + path])
            assert hashlib.sha256(before).hexdigest() == pin['sha256']
            if pin not in v['implementations']:
                self.additional.append(pin)
        self.pins = [self.pin, bare(self.canonical), *v['implementations'], *self.additional,
                     *self.plan['manifests'], *[bare(p) for p in self.registrations]]
        # This is only a legacy API view; the original frozen bytes stay intact.
        self.value = copy.deepcopy(v)
        self.value.update(canonical_runtime=bare(self.canonical), support_frames=v['common_support_frames'],
            test_manifest_sha256=digest(self.rows), implementations=[*v['implementations'], *self.additional])
        self.verify()

    def verify(self):
        stop()
        from b1_authorized_protocol import require_execution_gates
        require_execution_gates()
        assert all(artifact(p['path']) == bare(p) for p in self.pins), 'Frozen source or evidence differs'
        assert committed(FREEZE) == self.registration


def install():
    import b1_official_freeze as legacy
    legacy.FREEZE = FREEZE
    legacy.OfficialFreeze = V18Freeze
