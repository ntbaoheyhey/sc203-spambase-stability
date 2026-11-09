"""Resolve two documented research revisions without rewriting historical pins."""
from common import *
import difflib


def committed_bytes(commit, path):
    return subprocess.check_output(['git', 'show', commit + ':' + str(path)])


def main():
    ctx = launch('research-document-lineage', __file__, device='metadata-audit',
        parameters=dict(new_metric_calls=0, new_gpu_hours=0, new_full_text_readings=0,
            changes_active_sources=False, changes_historical_receipts=False))
    dest = OUT / 'research-document-lineage'
    dest.mkdir()
    original_path = OUT / 'research-final/result.json'
    correction_path = OUT / 'research-final/bibliography-correction.json'
    previous_audit = OUT / 'delivery-evidence-final-z-preparation/result.json'
    original, correction = read(original_path), read(correction_path)
    research_commit = subprocess.check_output(['git', 'rev-parse', 'f71e0f59'], text=True).strip()
    supplement_commit = subprocess.check_output(['git', 'rev-parse', '44501bf5'], text=True).strip()
    source_paths = [original_path, correction_path, previous_audit,
        OUT / 'checkpoint-listening-ui/result.json',
        OUT / 'geometry-literature-supplement/result.json',
        DOCS / 'LIT_REVIEW_v16_SUPPLEMENT.md',
        DOCS / 'LIT_REVIEW_v16.md', DOCS / 'NOVELTY_AND_DIRECTION_DECISION.md']
    put(dest / 'intent.json', dict(utc=now(), sources=[artifact(p) for p in source_paths],
        research_commit=research_commit, supplement_commit=supplement_commit,
        parameters=ctx['parameters']))
    for p in source_paths:
        if p == previous_audit:
            continue  # Previous local audit is preserved and published with this diagnosis.
        assert p.read_bytes() == committed_bytes('HEAD', p), str(p)
    subprocess.run(['git', 'merge-base', '--is-ancestor', research_commit, supplement_commit], check=True)
    subprocess.run(['git', 'merge-base', '--is-ancestor', supplement_commit, 'HEAD'], check=True)

    unchanged = [pin for row in original['sources'] for pin in (row['text'], row['pdf'])]
    unchanged += original['prior_reviews'] + [original['notes']]
    for pin in unchanged:
        assert artifact(pin['path']) == pin, pin['path']
    assert len(unchanged) == 34
    assert original['new_count'] == 15 and original['recent_first_preprint_count'] == 11
    assert {g for row in original['sources'] for g in row['groups']} == set('abcdef')

    review_pin, decision_pin = original['review'], original['decision']
    review_path, decision_path = Path(review_pin['path']), Path(decision_pin['path'])
    assert review_pin['sha256'] == 'da17044f5d815314fed9cd6625a610ed5466daacae88b8425b0a10b367a1307f'
    assert correction['review_sha256'] == sha(review_path)
    assert correction['authors'] == ['Yochai Blau', 'Tomer Michaeli']
    assert correction['reading_count_changed'] is False
    assert review_path.read_bytes() == committed_bytes(research_commit, review_path)
    snapshot_audit = read(OUT / 'checkpoint-listening-ui/result.json')
    mapped = [r for r in snapshot_audit['documented_mutable_document_revisions']
              if r['original_reference'] == review_pin]
    assert len(mapped) == 1 and mapped[0]['original_registry_line_retained']
    assert artifact(mapped[0]['current_snapshot']['path']) == mapped[0]['current_snapshot']
    assert mapped[0]['current_snapshot']['sha256'] == sha(review_path)
    assert dt.datetime.fromisoformat(original['utc']) < dt.datetime.fromisoformat(correction['utc'])

    old_decision = committed_bytes(research_commit, decision_path)
    assert hashlib.sha256(old_decision).hexdigest() == decision_pin['sha256']
    assert decision_path.read_bytes() == committed_bytes(supplement_commit, decision_path)
    old_lines = old_decision.decode().splitlines(keepends=True)
    new_lines = decision_path.read_text().splitlines(keepends=True)
    edits = [r for r in difflib.SequenceMatcher(None, old_lines, new_lines).get_opcodes() if r[0] != 'equal']
    assert len(edits) == 2 and all(r[0] == 'insert' for r in edits), edits
    additions = [''.join(new_lines[j1:j2]) for _, _, _, j1, j2 in edits]
    assert additions[0].startswith('| G global latent mean shift |')
    assert additions[1].startswith('\n## Additional precedent read after the original decision\n')
    assert '14/21' in additions[1] and 'original recommendation are retained' in additions[1]
    with (dest / 'original-decision.md').open('xb') as stream:
        stream.write(old_decision)
    with (dest / 'decision-additions.diff').open('x') as stream:
        stream.writelines(difflib.unified_diff(old_lines, new_lines,
            fromfile='research-commit/decision.md', tofile='supplement-commit/decision.md'))

    failed = read(previous_audit)
    failures = [r for row in failed['checks'] for r in row['failures']]
    assert failed['status'] == 'FAIL'
    assert sorted((r['path'], r['reason']) for r in failures) == sorted([
        (str(review_path), 'HASH_MISMATCH'), (str(decision_path), 'HASH_MISMATCH')])
    for p, pin in zip(source_paths, read(dest / 'intent.json')['sources']):
        assert artifact(p) == pin, 'Evidence changed during audit'
    revisions = [
        dict(original=review_pin, current=artifact(review_path),
            reason='Recorded bibliography correction before the reading-gate commit',
            evidence=[artifact(correction_path), mapped[0]['current_snapshot']],
            historical_bytes_recovered=False,
            limitation='Original pre-correction review bytes are not recovered by this audit; the recorded correction and later snapshot are verified.'),
        dict(original=decision_pin, current=artifact(decision_path),
            reason='Two additive latent-arithmetic literature passages at the supplement commit',
            evidence=[artifact(dest / 'original-decision.md'), artifact(dest / 'decision-additions.diff'),
                artifact(OUT / 'geometry-literature-supplement/result.json'),
                artifact(DOCS / 'LIT_REVIEW_v16_SUPPLEMENT.md')],
            historical_bytes_recovered=True)]
    result = dict(utc=now(), status='PASS_DOCUMENTED_REVISIONS',
        scope='Historical document lineage; not a new reading, changed gate or B1 result',
        original=artifact(original_path), original_failed_audit=artifact(previous_audit),
        unchanged_pins_checked=34, new_source_count_unchanged=15, recent_count_unchanged=11,
        revisions=revisions, research_commit=research_commit, supplement_commit=supplement_commit,
        scientific_direction_score='14/21 FAIL, unchanged',
        current_documents_unchanged=True, historical_receipts_unchanged=True,
        new_metric_calls=0, new_gpu_hours=0)
    put(dest / 'result.json', result)
    record(ctx, 'v16_research_document_lineage',
        [dest / 'intent.json', dest / 'result.json', dest / 'original-decision.md',
         dest / 'decision-additions.diff'], status=result['status'])
    print(json.dumps({k: v for k, v in result.items() if k != 'revisions'}))


if __name__ == '__main__':
    main()
