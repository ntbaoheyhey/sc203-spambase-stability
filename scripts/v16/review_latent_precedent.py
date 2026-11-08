"""Review the added primary-source comparison; preserve the earlier paper review."""
from common import *
import difflib
from html.parser import HTMLParser


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields = {}

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == 'meta' and values.get('name','').startswith('citation_'):
            self.fields.setdefault(values['name'],[]).append(values.get('content',''))


def main():
    ctx = launch('paper-latent-precedent-review', __file__, device='document-audit',
        parameters=dict(new_metric_calls=0, official_audio_reads=0, new_gpu_hours=0,
                        scope='Primary-source claim review; no scientific gate change'))
    dest = OUT/'paper-latent-precedent-review'
    previous = read(dest/'previous-review.json')
    source = read(OUT/'geometry-literature-supplement/result.json')
    sections = [Path('paper/v16')/n for n in ('METHOD_B1.md','FIDELITY_BUDGET.md','RELATED_WORK.md')]
    put(dest/'intent.json', dict(utc=now(), previous_review=artifact(dest/'previous-review.json'),
        previous_related=artifact(dest/'previous-RELATED_WORK.md'),
        sections=[artifact(p) for p in sections], source_receipt=artifact(OUT/'geometry-literature-supplement/result.json'),
        scope=ctx['parameters']))
    checks = []
    def check(name, condition):
        checks.append(dict(name=name, passed=bool(condition)))
        if not condition:
            raise AssertionError(name)
    check('previous_review_pass',previous['status']=='PASS')
    for p in sections[:2]:
        pin = next(r for r in previous['sections'] if r['path']==str(p))
        check('unchanged_'+p.stem,sha(p)==pin['sha256'])
    old = (dest/'previous-RELATED_WORK.md').read_text()
    current = sections[2].read_text()
    old_pin = next(r for r in previous['sections'] if r['path']==str(sections[2]))
    check('previous_related_matches_review',sha(dest/'previous-RELATED_WORK.md')==old_pin['sha256'])
    differences = list(difflib.ndiff(old.splitlines(),current.splitlines()))
    check('all_previous_reviewed_text_retained',not any(r.startswith('- ') for r in differences))
    for pin in source['source_files']:
        check('primary_source_hash_'+Path(pin['path']).name,sha(pin['path'])==pin['sha256'])
    parser=Metadata()
    parser.feed(Path(source['source_files'][0]['path']).read_text())
    check('primary_authors',parser.fields['citation_author']==[
        'Koops, Hendrik Vincent','Tan, Hao Hao','Quinton, Elio'])
    check('primary_date',parser.fields['citation_date']==['2026/08/04'])
    check('primary_title',parser.fields['citation_title']==[
        'On the Geometry of Music Bandwidth Extension in Latent Spaces of Audio Codecs'])
    check('full_text_reading_disclosed',source['reading']=='FULL_TEXT_READ' and not source['visual_figures_read'])
    check('citation_and_scope', 'arxiv.org/abs/2608.03721' in current and
        'figure images not visually inspected' in current and
        'Only the original SonicMaster' in current)
    check('no_broad_win_claim', 'not a proven advantage' in current and
        'does not remove the cost of producing' in current and
        'T is still fitted' in current)
    manual = [
        'Primary metadata confirms exact authors, title, date and stated ISMIR acceptance.',
        'Section3.1 says clean/degraded training splits estimate a displacement; no generative model training.',
        'Section3.2 defines a global mean latent difference from up to8192paired1.5second chunks and adds it before decoding.',
        'B1 construction checked against existing registered X/S/V waveform-STFT formulas, with SonicMaster inference cost retained.',
        'Other datasets and BWE result rows are literature context only; no numerical superiority or SC203 use claimed.',
        'No first-invention conclusion inferred from the construction difference; current14/21rubric and closed gates remain.',
        'Original15citations and all previously reviewed text remain; extra source does not silently change the original reading-gate count.'
    ]
    result = dict(utc=now(),status='PASS',scope=ctx['parameters']['scope'],checks=checks,
        reviewer='authoring agent; primary-source review, not independent external review',
        previous_review=artifact(dest/'previous-review.json'),
        previous_related=artifact(dest/'previous-RELATED_WORK.md'),
        source_receipt=artifact(OUT/'geometry-literature-supplement/result.json'),
        primary_source_files=source['source_files'],manual_review=manual,
        sections=[dict(**artifact(p),status='PASS',review_basis=(
            'unchanged bytes from the preserved earlier PASS' if p!=sections[2] else
            'preserved original text plus newly reviewed source16')) for p in sections],
        methods_scored=False,gates_changed=False,new_gpu_hours=0)
    put(dest/'result.json',result)
    review=Path('paper/v16/review.json')
    check('current_review_still_original',sha(review)==sha(dest/'previous-review.json'))
    temporary=review.with_name('review.next.json')
    put(temporary,result)
    os.replace(temporary,review)
    record(ctx,'v16_paper_latent_precedent_review',[dest/'intent.json',dest/'result.json',
        dest/'previous-review.json',dest/'previous-RELATED_WORK.md',sections[2]],status='PASS')
    print(json.dumps(dict(status='PASS',checks=len(checks),new_metric_calls=0,
        source16='2608.03721v1',paper_review=artifact(review))))


if __name__=='__main__':
    main()
