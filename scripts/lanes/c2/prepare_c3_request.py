"""Pin C3's actual preparer field without changing frozen renderer sources."""
import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SCORER_PIN = 'aa1b21ce3106d75e6d771af9cf671dc9d2008ecc'


def prepare(original):
    request = json.loads(original)
    if (request['api'] != 'c3-v33-devfit-v1.1' or request['split'] != 'DEV_FIT'
            or request['gate_eligible'] is not False or request['profile'] != 'fast'
            or request['scorer_commit'] != SCORER_PIN):
        raise ValueError('Expected the frozen exploratory fast scoring request')
    if request.get('requested_harness_commit', SCORER_PIN) != SCORER_PIN:
        raise ValueError('Conflicting evaluator pin')
    request['requested_harness_commit'] = SCORER_PIN
    request['source_render_request_sha256'] = hashlib.sha256(original).hexdigest()
    return request


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('job_folder')
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    from verify_iad_render import verify
    proof = verify(args.job_folder)
    folder = (ROOT/args.job_folder).resolve()
    raw = (folder/'collected/iad-render/scoring_request.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == proof['scoring_request_sha256']
    request = prepare(raw)
    destination = (ROOT/args.output).resolve()
    assert destination.is_relative_to(ROOT/'outputs/lanes/c2/requests')
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('x') as stream:
        stream.write(json.dumps(request, indent=2)+'\n')
    print(json.dumps(dict(path=str(destination.relative_to(ROOT)),
        sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),
        source_request_sha256=proof['scoring_request_sha256'],
        requested_harness_commit=SCORER_PIN, profile='fast')))
