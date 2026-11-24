"""Check retained delivery evidence without scoring or declaring Final Z."""
from common import *
import argparse


def nested_pins(value):
    if isinstance(value, dict):
        if isinstance(value.get('path'), str) and re.fullmatch(r'[a-f0-9]{64}', str(value.get('sha256', ''))):
            yield dict(path=value['path'], sha256=value['sha256'])
        for child in value.values():
            yield from nested_pins(child)
    elif isinstance(value, list):
        for child in value:
            yield from nested_pins(child)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--label', required=True)
    args = parser.parse_args()
    if not re.fullmatch(r'[a-z0-9-]+', args.label):
        raise ValueError('Portable unique label required')
    ctx = launch('delivery-evidence-' + args.label, __file__, device='hash-audit',
        parameters=dict(new_metric_calls=0, new_gpu_hours=0, final_z=False,
            reads_partial_B1_scores=False, official_audio_decoded=False))
    dest = OUT / ('delivery-evidence-' + args.label)
    dest.mkdir()
    evidence_map = DOCS / 'REQUIREMENT_EVIDENCE_MAP.md'
    roots = [OUT/'research-final/result.json', DOCS/'listening_kit/delivery-qa.json',
        Path('paper/v16/review.json'), OUT/'ta-addendum-d1-v2/review-v3.json',
        OUT/'listening-delivery/public-files.json', OUT/'d1-push-verified.json']
    put(dest/'intent.json', dict(utc=now(), sources=[artifact(p) for p in roots],
        evidence_map=artifact(evidence_map), parameters=ctx['parameters']))
    checks = []
    # These existing explicit manifests cover delivered readings/UI/audio/paper/D1.
    # Do not traverse model or live score caches or infer new scientific approval.
    for root in roots:
        failures = []
        pins = list(nested_pins(read(root)))
        for pin in pins:
            p = Path(pin['path'])
            if p.is_absolute() or '..' in p.parts or p.is_symlink():
                failures.append(dict(path=pin['path'], reason='NONPORTABLE_OR_SYMLINK'))
            elif not p.is_file():
                failures.append(dict(path=pin['path'], reason='MISSING'))
            elif sha(p) != pin['sha256']:
                failures.append(dict(path=pin['path'], reason='HASH_MISMATCH'))
        checks.append(dict(manifest=artifact(root), pinned_files_checked=len(pins),
            hash_status='PASS' if not failures else 'FAIL', failures=failures))
    text = evidence_map.read_text()
    paths = sorted(set(re.findall(r'`((?:docs|outputs|scripts|paper)/[^`]+)`', text)))
    references = [dict(path=name, exists=Path(name).exists(),
        kind='file' if Path(name).is_file() else 'directory' if Path(name).is_dir() else 'missing')
        for name in paths]
    rows = re.findall(r'^\| (A\d+) \| ([^|]+) \|', text, re.M)
    if [name for name, _ in rows] != ['A'+str(i) for i in range(1, 21)]:
        raise RuntimeError('The evidence map must retain every acceptance item')
    commits = subprocess.check_output(['git', 'log', '--reverse', '--format=%H\t%cI',
        '--', 'docs/v16/HANDOFF_v16.md'], text=True).splitlines()
    chronology = [dict(commit=line.split('\t')[0], utc=line.split('\t')[1]) for line in commits]
    gaps = [dict(previous=a['commit'], next=b['commit'],
        seconds=(dt.datetime.fromisoformat(b['utc'])-dt.datetime.fromisoformat(a['utc'])).total_seconds())
        for a, b in zip(chronology, chronology[1:])]
    raw = REGISTRY.read_bytes()
    prefix = raw[:raw.rfind(b'\n')+1]
    registry_rows = [json.loads(line) for line in prefix.splitlines() if line.strip()]
    prior = subprocess.check_output(['git', 'show', 'HEAD:'+str(REGISTRY)])
    registry = dict(complete_rows=len(registry_rows), trailing_partial_bytes=len(raw)-len(prefix),
        head_is_prefix=raw.startswith(prior),
        unique_run_ids=len({r['run_id'] for r in registry_rows})==len(registry_rows),
        complete_prefix_bytes=len(prefix), complete_prefix_sha256=hashlib.sha256(prefix).hexdigest())
    result = dict(utc=now(), status='PASS' if all(c['hash_status']=='PASS' for c in checks)
        and all(r['exists'] for r in references) and registry['head_is_prefix'] and registry['unique_run_ids'] else 'FAIL',
        scope='Retained evidence hash/existence audit only, not acceptance or scientific review',
        checks=checks, requirement_references=references,
        map_labels={name:label.strip() for name,label in rows},
        cadence=dict(commits=len(chronology), last_commit=chronology[-1],
            maximum_committed_gap_seconds=max(g['seconds'] for g in gaps),
            gaps_over_60_minutes=[g for g in gaps if g['seconds']>3600],
            gaps_over_75_minutes=[g for g in gaps if g['seconds']>4500]),
        registry=registry, final_acceptance_created=False, final_report_created=False,
        new_metric_calls=0, new_gpu_hours=0, no_source_modified=True,
        limitations=['Hash agreement does not independently repeat or approve the original analysis.',
            'An existing evidence-map reference does not prove its associated criterion PASS.',
            'Cadence uses committed semantic handoff times; an interim activity file is not a handoff.',
            'Live B1 score caches are not read. Final scientific verification still requires complete results.'])
    put(dest/'result.json', result)
    record(ctx, 'v16_delivery_evidence_' + args.label.replace('-', '_'),
        [dest/'intent.json', dest/'result.json'], status=result['status'])
    print(json.dumps(dict(utc=result['utc'], status=result['status'],
        pinned_files_checked=sum(c['pinned_files_checked'] for c in checks),
        failures=[f for c in checks for f in c['failures']],
        missing_references=[r for r in references if not r['exists']],
        cadence=result['cadence'], registry=registry, final_z=False)))


if __name__ == '__main__':
    main()
