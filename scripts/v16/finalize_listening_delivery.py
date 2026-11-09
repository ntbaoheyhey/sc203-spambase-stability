"""Seal the reviewed real listening kit, preserving all earlier QA failures."""
from common import *
import traceback


def main():
    ctx = launch('listening-delivery', __file__, parameters=dict(
        real_B1_audio=True, human_sessions=0, quality_metric_calls=0))
    dest = OUT / 'listening-delivery'
    dest.mkdir()
    inputs = [OUT / p for p in (
        'listening-server-queue-repair/manifest.json',
        'listening-real-audio-qa-v2/intent.json',
        'listening-real-audio-qa-v2/result.json',
        'listening-real-browser-qa-v4/intent.json',
        'listening-real-browser-qa-v4/result.json',
        'listening-real-browser-qa-v4/browser-result.json')]
    put(dest / 'intent.json', dict(utc=now(), inputs=[artifact(p) for p in inputs]))
    result = None
    try:
        manifest = read(inputs[0])
        root = Path(manifest['root'])
        audio, browser, checks = [read(inputs[i]) for i in (2, 4, 5)]
        assert audio['status'] == browser['status'] == checks['status'] == 'PASS'
        assert not checks['errors'] and all(r['passed'] for r in checks['checks'])
        assert audio['files'] == 217 and audio['sources'] == 33
        assert audio['max_loudness_spread_lu'] < .005
        assert browser['frontend_backend'] == dict(sessions=8, rows=1302, sources=33, NA_preserved=True)
        assert read(inputs[1])['manifest'] == read(inputs[3])['manifest'] == artifact(inputs[0])
        assert not (root / 'responses').exists()
        for pin in (manifest['private_mapping'], manifest['private_loudness'], *manifest['configs'], *manifest['sources']):
            assert artifact(pin['path']) == pin
        for row in manifest['audio_files']:
            assert sha(root / 'public' / row['file']) == row['sha256']
        images = [OUT / 'listening-real-browser-qa-v4' / (name + '.png')
                  for name in ('training-vi', 'training-en', 'exploratory-vi', 'exploratory-en')]
        visual = dict(utc=now(), status='PASS', reviewer='Codex visual inspection',
            screenshots=[artifact(p) for p in images],
            observations=['All four full-page screenshots reviewed at delivery.',
                          'Vietnamese and English supplementary text readable; no overlapping controls.',
                          'Seven-condition and five-condition layouts retain all answers and navigation.',
                          'Desktop layout only; no mobile-usability or human-listening claim.'],
            human_sessions=0)
        put(dest / 'visual-review.json', visual)
        files = [artifact(p) for p in sorted((root / 'public').rglob('*')) if p.is_file()]
        assert all(not Path(p['path']).is_symlink() for p in files)
        put(dest / 'public-files.json', dict(root=str(root), files=files))
        result = dict(utc=now(), status='PASS', scope='TECHNICAL_DELIVERY_ONLY', root=str(root),
            sources=33, audio_files=217, configs=8,
            max_loudness_spread_lu=audio['max_loudness_spread_lu'], peak_limit_dbfs=-1,
            evidence=[artifact(p) for p in inputs] + [artifact(dest / 'visual-review.json')],
            public_files=artifact(dest / 'public-files.json'),
            private_mapping=manifest['private_mapping'], private_loudness=manifest['private_loudness'],
            server=artifact('scripts/v16/listening_server.py'), schema=artifact('scripts/v16/listening_schema.py'),
            previous_failures_preserved=True, human_sessions=0, subjective_listening_completed=False,
            user_recruits_listeners=True, metric_calls=0, new_gpu_hours=0)
        put(DOCS / 'listening_kit/delivery-qa.json', result)
    except BaseException as exc:
        result = dict(utc=now(), status='FAIL', error=redact(str(exc)), traceback=redact(traceback.format_exc()))
        raise
    finally:
        put(dest / 'result.json', result)
        record(ctx, 'v16_listening_delivery', [dest / 'intent.json', dest / 'result.json'], status=result['status'])
    print(json.dumps({k: v for k, v in result.items() if k not in ('evidence',)}))


if __name__ == '__main__':
    main()
