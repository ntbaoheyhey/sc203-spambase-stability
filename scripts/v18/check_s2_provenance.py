"""Audit request metadata across fixed test after the committed selection lock."""
import io
import json
from pathlib import Path
import unittest
from common import OUT, artifact, now, read, stop
from close_validation import committed
from b1_collected_evidence import digest, EvidenceReader, verify_metric_input
from test_s2_provenance import ProvenanceTests


if __name__ == '__main__':
    stop()
    committed('FROZEN_SELECTION_v18.json')
    committed('docs/v16/PREREG_v18_CSTAR.md')
    dest = OUT/'v18/s2-diagnosis/provenance-controls.json'
    assert not dest.exists()
    log = io.StringIO()
    tests = unittest.TextTestRunner(stream=log, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(ProvenanceTests))
    assert tests.wasSuccessful(), log.getvalue()
    root = OUT/'local-only/b1-official-fixed'
    scorer = read(root/'scores/binding.json')
    rows = read(root/'renders/binding.json')['manifest']
    reader = EvidenceReader()
    aliases, invocations = [], 0
    for row in rows:
        sid = row['sample_id']
        sample = read(root/'scores/samples'/(digest(sid)+'.json'))
        render = read(root/'renders/samples'/(digest(sid)+'.json'))
        clean = render['branches']['clean']['audio']
        for receipt in sample['receipts']:
            branch = receipt['branch']
            audio = render['branches'][branch]['audio']
            kinds = ('embedding',) if branch == 'clean' else ('scalar','supplementary','embedding')
            for kind in kinds:
                pin = receipt[kind]
                result = reader.document(pin)
                family = 'scalar_pq' if kind == 'scalar' else kind
                ref = None if kind == 'embedding' else clean
                request = dict(kind=family, audio_sha256=audio['sha256'],
                    clean_sha256=None if ref is None else ref['sha256'],
                    attributes=row['attributes'] if kind == 'scalar' else [], runtime_sha256=digest(scorer))
                path = root/'scores'/family/digest(request)/'result.json'
                assert pin['path'] == str(path) and result['request'] == request
                seal = reader.document(artifact(path.with_name('complete.json')))
                assert seal == dict(result_sha256=pin['sha256'])
                invocations += 1
                if result['audio'] != audio or result['clean'] != ref:
                    verify_metric_input(reader, result['audio'], audio)
                    verify_metric_input(reader, result['clean'], ref)
                    aliases.append(dict(sample_id=sid, branch=branch, kind=kind,
                        metric_receipt=pin, recorded_audio=result['audio'], expected_audio=audio,
                        recorded_clean=result['clean'], expected_clean=ref,
                        both_files_hash_verified=True, request_and_seal_unchanged=True))
    assert len(rows) == 1400 and invocations == 39200 and len(aliases) == 3
    assert {a['sample_id'] for a in aliases} == {'1825567_deg4'}
    assert {a['branch'] for a in aliases} == {'vae'}
    result = dict(utc=now(), status='PASS', tests=tests.testsRun,
        generated_test_output=log.getvalue(), samples=len(rows), invocation_references=invocations,
        original_strict_path_failures=len(aliases), aliases=aliases,
        sources=[artifact(p) for p in ('scripts/v16/b1_collected_evidence.py',
            'scripts/v18/test_s2_provenance.py','scripts/v18/check_s2_provenance.py')],
        original_scorer=artifact('scripts/v16/b1_streaming_scores.py'),
        table=artifact(root/'campaign/tables.json'),
        no_metric_values_exposed=True, new_metric_calls=0, new_model_calls=0, new_gpu_hours=0)
    with dest.open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    print(json.dumps({k:result[k] for k in ('status','tests','samples','invocation_references','original_strict_path_failures')}))
