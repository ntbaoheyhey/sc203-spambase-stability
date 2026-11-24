"""Verify exact reviewed figure bytes for publication, without rerendering."""
from common import *


def main():
    ctx = launch('validation-figure-publication', __file__, device='metadata-only',
        parameters=dict(new_metric_calls=0, new_gpu_hours=0, rerendered=False))
    dest = OUT/'validation-figure-publication'
    dest.mkdir()
    review_path = OUT/'completed-validation-report/review.json'
    review = read(review_path)
    pins = review['reviewed_outputs']
    put(dest/'intent.json', dict(utc=now(), review=artifact(review_path),
        outputs=pins, attributes=artifact('.gitattributes'), parameters=ctx['parameters']))
    assert review['status'] == 'PASS'
    assert all(artifact(pin['path']) == pin for pin in pins)
    svg = 'docs/v16/figures/validation_importance.svg'
    attributes = subprocess.check_output(
        ['git', 'check-attr', 'text', 'whitespace', '--', svg], text=True).splitlines()
    assert attributes == [svg+': text: unset', svg+': whitespace: unset']
    put(dest/'result.json', dict(utc=now(), status='PASS',
        original_review=artifact(review_path), unchanged_outputs=pins,
        git_attributes=attributes, publication_pending=True,
        scope='Original Matplotlib SVG preserved byte for byte; narrow path attribute only',
        new_metric_calls=0, new_gpu_hours=0, active_processes_changed=False))
    record(ctx, 'v16_validation_figure_publication',
        [dest/'intent.json', dest/'result.json'], status='PASS')
    print(json.dumps(read(dest/'result.json')))


if __name__ == '__main__':
    main()
