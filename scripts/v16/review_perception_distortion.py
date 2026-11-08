"""Preserve a selective primary-source audit; no scores or gate changes."""
from common import *


def main():
    ctx = launch('perception-distortion-review', __file__, device='document-audit',
        parameters=dict(official_audio_reads=0, metric_calls=0, new_gpu_hours=0,
                        reading='SELECTIVE_PRIMARY_SOURCE', scientific_gates_changed=False))
    dest = OUT/'perception-distortion-review'
    dest.mkdir()
    related = Path('paper/v16/RELATED_WORK.md')
    review = Path('paper/v16/review.json')
    previous = read(review)
    assert previous['status'] == 'PASS'
    for pin in previous['sections']:
        assert sha(pin['path']) == pin['sha256']
    for p in (related, review):
        (dest/('previous-'+p.name)).write_bytes(p.read_bytes())
    sources = [OUT/'local-only/literature'/('1711.06077.'+ext) for ext in ('pdf','txt')]
    images = [OUT/'local-only/perception-distortion-visual'/('page-'+n+'.png') for n in ('05','06')]
    text = sources[1].read_text()
    assert 'arXiv:1711.06077v4' in text and '25 Oct 2020' in text
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        source_pins=[artifact(p) for p in sources+images],
        previous_paper_review=artifact(dest/'previous-review.json')))
    note = '''# Perception-distortion source audit and reporting limits

Verified against Yochai Blau and Tomer Michaeli, *The Perception-Distortion
Tradeoff*, arXiv:1711.06077v4, 25 October 2020, the extended version of the
CVPR 2018 paper. Primary source: https://arxiv.org/abs/1711.06077v4.

Reading scope: abstract, sections 1-5 and section 6 through Definitions 4-5
and the evaluation setup; Appendix E (proof of Theorem 2) and Appendix F
(proof of Theorem 3). Pages 5 and 6 were also visually inspected, including
Figures 5-6 and theorem statements. This is a **selective** reading of the
extended version. Unread experimental details, other appendices and reference
entries are not certified as read. It remains a reused source and adds zero
to the original fifteen-new-source count. Section/theorem numbers below refer
to v4, not an assertion about the pagination of the 2018 proceedings.

## What the theorem supports

Equation 10 minimizes a divergence between the clean and reconstructed output
distributions over all conditional estimators, under an expected-distortion
constraint. Theorem 2 says this optimum is non-increasing as the allowable
distortion grows. Convexity additionally requires the divergence to be convex
in its second argument. Monotonicity follows from nested feasible sets; it
does not state that every measured pair of algorithms trades one score for
the other. Simultaneous improvements remain possible away from the optimum.

Appendix E, Equation 43 mixes **conditional distributions**: randomly choose
which estimator supplies an output. It does not average two output waveforms.
Consequently the theorem neither guarantees that B1-alpha waveform blending
traces a convex metric curve nor makes a straight line between plotted methods
an achievable performance curve. Each alpha candidate requires its own
rendered-audio evaluation, selected only on official validation.

Theorem 3's factor-two MSE bound uses posterior sampling and a squared-error
distortion. It is not a numerical bound on mel-SSIM, Audiobox PQ, FAD, or the
SonicMaster codec, and provides no value for the project's allowed PQ drop.

## Application to SC203

Audiobox PQ is a learned per-clip quality estimate, not the exact distribution
divergence in Equation 10. Mel-SSIM is a task-specific full-reference proxy.
Neither these two scores nor FAD establish that the plotted methods reach a
population optimum. Section 6's dominance/admissibility is relative to the
compared algorithms and the chosen metrics. A finite sample adds uncertainty.

The mel-SSIM/PQ figure must be described as an empirical metric comparison.
If nondominated points are marked, label them "nondominated among evaluated
methods (point estimates)". Any connecting line is a visual guide only.
Include every preregistered method and comparator; show source-bootstrap
uncertainty and separately evaluate all seven locked win criteria. A method
passing the allowed PQ noninferiority margin can still have lower PQ, so a
protocol win is not automatically strict two-axis Pareto dominance.

Report flagged/unflagged timing strata only as diagnostics under any explicitly
approved amendment; no stratum selection is authorized by this theoretical
audit. A fidelity gain with PQ loss would be an observed metric tradeoff, not
proof that B1 maps the optimal perception-distortion frontier. Listening and
the edit-specific guard remain necessary checks of different properties.

Original Step0/parity gates, all success thresholds, original D1 bytes and
all prior failures remain unchanged. No official audio or metric was read.
Evidence: `outputs/v16_20261108T162135Z/perception-distortion-review/result.json`.
'''
    note_path = DOCS/'PERCEPTION_DISTORTION_SCOPE.md'
    note_path.write_text(note)
    old = related.read_text()
    original = 'The foundational Blau–Michaeli result [9] concerns expected distortion and output distributions; it does not identify the frontier of a finite mel-SSIM/PQ scatter plot. That source is reused from an earlier selective review and is not counted as a new full-text reading.'
    replacement = 'The foundational Blau–Michaeli result [9, extended-version §4 and Appendix E] concerns the optimum over conditional estimators under an expected-distortion constraint. Its convexity proof mixes estimator distributions, not output waveforms. It therefore neither identifies the frontier of a finite mel-SSIM/PQ scatter plot nor guarantees a convex curve for waveform blending. Simultaneous metric improvements remain possible away from the optimum. Audiobox PQ is a learned quality proxy rather than the theorem\'s exact distribution divergence. This selectively reread source is not counted as a new full-text reading.'
    assert old.count(original) == 1
    new = old.replace(original,replacement)
    oldref = '9. Y. Blau, T. Michaeli. *The Perception-Distortion Tradeoff*. CVPR 2018, pp.6228–6237. [arXiv:1711.06077](https://arxiv.org/abs/1711.06077). Prior selective reading, full-reading status UNVERIFIED; metadata verified in v16.'
    newref = '9. Y. Blau, T. Michaeli. *The Perception-Distortion Tradeoff*. CVPR 2018, pp.6228–6237; inspected extended version [arXiv:1711.06077v4](https://arxiv.org/abs/1711.06077v4), 25 Oct 2020. Selective reading of §§1–5, §6 evaluation definitions/setup and Appendices E–F; pages 5–6 visually inspected. Full-reading status remains UNVERIFIED; reused, not counted new. Detailed claim review: `docs/v16/PERCEPTION_DISTORTION_SCOPE.md`.'
    assert new.count(oldref) == 1
    related.write_text(new.replace(oldref,newref))
    manual = [
        'Version/date and extended-version status verified on PDF page1.',
        'Equation10 optimizes a distribution divergence under an expected-distortion bound.',
        'Theorem2 monotonicity follows from feasible-set inclusion; convexity requires a convex divergence.',
        'AppendixE Equation43 is a stochastic mixture of estimators, not arithmetic waveform blending.',
        'Theorem3 factor2 is specific to squared error and posterior sampling; no PQ or SSIM bound follows.',
        'Section6 dominance is relative to compared methods; no claim of an identified population frontier.',
        'Primary visual inspection of pages5and6 agrees with extracted equations and figures.',
        'Scope explicitly selective, v4 extended edition, reused source; original full-text count unchanged.',
        'Source16 precedent and all unrelated paragraphs retained; no B1 efficacy or gate change.'
    ]
    result = dict(utc=now(),status='PASS',reviewer='authoring agent; primary-source claim review',
        previous_review=artifact(dest/'previous-review.json'),
        previous_related=artifact(dest/'previous-RELATED_WORK.md'),
        primary_url='https://arxiv.org/abs/1711.06077v4',
        sources=[artifact(p) for p in sources],visual_pages=[artifact(p) for p in images],
        reading_status='SELECTIVE_PRIMARY_SOURCE',new_sources_counted=0,
        manual_review=manual,scope_note=artifact(note_path),
        sections=[dict(**artifact(p['path']),status='PASS',review_basis=(
            'source9 selective primary audit; source16 and other paragraphs retained' if p['path']==str(related)
            else 'unchanged from preserved prior PASS')) for p in previous['sections']],
        methods_scored=False,gates_changed=False,new_gpu_hours=0)
    put(dest/'result.json',result)
    temp=review.with_name('review.next.json')
    put(temp,result); os.replace(temp,review)
    record(ctx,'v16_perception_distortion_review',
        [dest/'intent.json',dest/'result.json',dest/'previous-review.json',
         dest/'previous-RELATED_WORK.md',note_path],status='PASS')
    print(json.dumps(dict(status='PASS',selective_source_review=True,
        paper_review=artifact(review),new_metric_calls=0)))


if __name__=='__main__':
    main()
