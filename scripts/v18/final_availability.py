"""Exact third-request availability amendment; no numerical changes or retries."""
import copy
from dataclasses import asdict
from pathlib import Path

from b1_final_availability import availability_runner, digest, load_diagnoses


def load_three():
    from common import OUT, artifact, read
    old, old_verify, old_pins = load_diagnoses()
    state_path = OUT / 'v18/state-check.json'
    state = read(state_path)
    extra = [r for r in state['unresolved_requests'] if not r['known_before_recovery']]
    if len(extra) != 1 or len(extra[0]['matching_slots']) != 1:
        raise RuntimeError('Exactly one additional audited request required')
    item = extra[0]
    slot = item['matching_slots'][0]
    if slot['slot_id'] != 37 or slot['status'] != 'COMPLETE':
        raise RuntimeError('Preserve the completed inner-CV trial')
    intent = read(item['intent']['path'])
    render = read(item['render']['path'])
    third = dict(slot_id=37, sample_id=item['sample_id'], branch=item['branch'],
                 config=slot['config'], intent=item['intent'], render=item['render'],
                 specification=render['specification'], request=intent['request'])
    pins = old_pins + [artifact(state_path),
                      artifact('docs/v16/V18_FINAL_AVAILABILITY_AMENDMENT.md')]

    def verify():
        old_verify()
        if any(artifact(p['path']) != p for p in pins):
            raise RuntimeError('Audited availability evidence or approval changed')
        if any(artifact(third[k]['path']) != third[k] for k in ('intent', 'render')):
            raise RuntimeError('Third lost-request evidence changed')
        parent = Path(third['intent']['path']).parent
        if (parent/'result.json').exists() or (parent/'complete.json').exists():
            raise RuntimeError('Third request no longer has the audited missing-result state')
    verify()
    return old, third, verify, pins


def three_request_runner(base, old, third, verify):
    from b1_val_runner import TrialUnavailable
    item = copy.deepcopy(third)
    if (item['slot_id'] != 37 or item['branch'] not in ('B1-0', 'B1-C')
            or dict(item['config'], transfer=item['branch']) != item['specification']['config']):
        raise ValueError('Only the approved exact third request may be added')
    original = availability_runner(base, old, verify)

    class ThreeRequestAvailability(original):
        def _all_scores(self, config):
            if self._checking_final_availability:
                verify()
                resolved = dict(asdict(config), transfer=item['branch'])
                if resolved == item['specification']['config']:
                    rows = {r['sample_id']: r for r in self.rows}
                    sid = item['sample_id']
                    if sid not in rows or sid not in self.pins:
                        raise RuntimeError('Third unavailable source absent from final validation')
                    spec = dict(inputs={b: self.pins[sid][b] for b in ('X', 'V', 'S')},
                                branch=item['branch'], config=resolved, runtime=digest(self.runtime))
                    if (spec != item['specification'] or self.pins[sid]['C'] != item['request']['clean']
                            or rows[sid]['attributes'] != item['request']['attributes']):
                        raise RuntimeError('Third unavailable request identity changed')
                    raise TrialUnavailable('APPROVED_V18_USER_STOP_METRIC_NOT_REPEATED; original slot 37; '
                                           'intent sha256 ' + item['intent']['sha256'])
            return super()._all_scores(config)

    return ThreeRequestAvailability
