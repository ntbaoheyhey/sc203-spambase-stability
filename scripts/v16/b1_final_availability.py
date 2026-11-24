"""Preserve known lost calls as unavailable final candidates, without retries.

Only a newly launched, diagnosed final-stage continuation may install this
adapter. Neither the active runner nor any numerical implementation is edited.
"""
import copy
from dataclasses import asdict
import hashlib
import json
from pathlib import Path


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
        ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def load_diagnoses():
    from common import OUT, artifact, read
    root = OUT/'validation-final-availability-audit'
    result = read(root/'result.json')
    if result['status'] != 'VERIFIED_FUTURE_FINALIZATION_BLOCKER':
        raise RuntimeError('A verified original availability diagnosis is required')
    diagnoses = result['diagnoses']
    pins = [artifact(root/'result.json'), artifact(root/'intent.json')]
    pins += read(root/'intent.json')['sources']
    def verify():
        if any(artifact(p['path']) != p for p in pins):
            raise RuntimeError('Availability diagnosis or original implementation changed')
        for item in diagnoses:
            if any(artifact(item[k]['path']) != item[k] for k in ('intent','render')):
                raise RuntimeError('Historical lost-call evidence changed')
            parent = Path(item['intent']['path']).parent
            if (parent/'result.json').exists() or (parent/'complete.json').exists():
                raise RuntimeError('Lost-call state changed; require fresh diagnosis')
    verify()
    return copy.deepcopy(diagnoses), verify, pins


def availability_runner(base, diagnoses, verify):
    """Classify only exact known requests, only inside the final comparison."""
    from b1_val_runner import TrialUnavailable
    known = copy.deepcopy(diagnoses)
    if len(known) != 2 or {d['slot_id'] for d in known} != {0,4}:
        raise ValueError('Exactly the two original diagnosed failed slots are supported')
    if any(d['branch'] not in ('B1-0','B1-C') or
           dict(d['config'], transfer=d['branch']) != d['specification']['config']
           for d in known):
        raise ValueError('Diagnosis must retain the exact resolved candidate recipe')

    class FinalAvailability(base):
        _checking_final_availability = False

        def final_comparison(self):
            verify()
            self._checking_final_availability = True
            try:
                return super().final_comparison()
            finally:
                self._checking_final_availability = False

        def _all_scores(self, config):
            if self._checking_final_availability:
                verify()
                rows = {r['sample_id']:r for r in self.rows}
                for item in known:
                    resolved = dict(asdict(config), transfer=item['branch'])
                    if resolved != item['specification']['config']:
                        continue
                    sid = item['sample_id']
                    if sid not in rows or sid not in self.pins:
                        raise RuntimeError('Known unavailable source absent from final validation')
                    spec = dict(inputs={b:self.pins[sid][b] for b in ('X','V','S')},
                        branch=item['branch'], config=resolved, runtime=digest(self.runtime))
                    if (spec != item['specification'] or
                        self.pins[sid]['C'] != item['request']['clean'] or
                        rows[sid]['attributes'] != item['request']['attributes']):
                        raise RuntimeError('Unavailable request no longer matches original validation')
                    raise TrialUnavailable('KNOWN_AMBIGUOUS_METRIC_NOT_REPEATED; original slot '
                        +str(item['slot_id'])+'; intent sha256 '+item['intent']['sha256'])
            return super()._all_scores(config)

    return FinalAvailability
