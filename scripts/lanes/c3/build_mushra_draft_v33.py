"""Expand bilingual review layouts only; never read CONFIRM or write ratings."""
from collections import Counter
import hashlib
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / 'docs/lanes/c3/mushra'
UPSTREAM = '8c353f738aa88fa9dee0dc1aa7d18d2a06441cb5'


def page(item_id, language):
    asset = 'configs/sc203_p3_DRAFT/assets/REPLACE_' + item_id
    return dict(type='mushra', id=item_id,
                name='Chất lượng âm thanh' if language == 'vi' else 'Audio quality',
                content='So sánh từng phiên bản với bản tham chiếu.' if language == 'vi' else
                'Compare every version with the reference.',
                showWaveform=False, enableLooping=True, strict=True,
                reference=asset + '_C.wav', createAnchor35=True, createAnchor70=True,
                randomize=True, showConditionNames=False, switchBack=False,
                stimuli={f'condition_{letter}': asset + '_' + name + '.wav'
                         for letter, name in zip('abcd', ['X', 'S', 'BASELINE', 'IAD'])})


def instructions(language):
    text = (DOCS / f'INSTRUCTIONS_{language}.md').read_text()
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip() and not p.startswith('#')]
    return ''.join('<p>' + html.escape(p) + '</p>' for p in paragraphs)


def build(language):
    vi = language == 'vi'
    pages = [dict(type='generic', id='draft_notice', name='Bản nháp' if vi else 'Draft',
                  content='Chỉ duyệt cấu hình. Chưa có audio, freeze hoặc người tham gia.' if vi else
                  'Configuration review only. No audio, system freeze or participants.'),
             dict(type='generic', id='instructions', name='Hướng dẫn' if vi else 'Instructions',
                  content=instructions(language)),
             dict(type='consent', id='consent', name='Đồng ý tham gia' if vi else 'Consent', mustConsent=True,
                  content='REPLACE_WITH_APPROVED_CONSENT_STORAGE_RETENTION_WITHDRAWAL_AND_CONTACT'),
             dict(type='volume', id='volume', name='Âm lượng thoải mái' if vi else 'Comfortable volume',
                  stimulus='configs/sc203_p3_DRAFT/assets/REPLACE_practice_01_C.wav', defaultVolume=.5,
                  content='Chỉnh âm lượng thoải mái và giữ nguyên.' if vi else
                  'Set a comfortable volume, then keep it fixed.'),
             page('practice_01', language), page('practice_02', language),
             dict(type='generic', id='main_start', name='Bắt đầu' if vi else 'Start',
                  content='Phần chính thức gồm hai nhóm bài, có nghỉ giữa hai nhóm.' if vi else
                  'The main test has two blocks with a break between them.')]
    slots = []
    groups = ['EQ', 'Dynamics', 'Amplitude', 'Reverb', 'Stereo']
    for block in [1, 2]:
        trial_pages = []
        for group in groups:
            for vocal in ['vocal', 'non_vocal']:
                item_id = f'item_{len(slots) + 1:02d}'
                slots.append(dict(item_id=item_id, block=block, anchor_group=group, vocal_stratum=vocal,
                                  source_id=None, row_id=None, crop_start_frame=None, audio_assets=None))
                trial_pages.append(page(item_id, language))
        pages.append(['random', *trial_pages])
        if block == 1:
            pages.append(dict(type='generic', id='break', name='Nghỉ' if vi else 'Break',
                              content='Hãy nghỉ trước khi tiếp tục.' if vi else 'Take a break before continuing.'))
    # The pinned FinishPage sends results regardless of documented writeResults.
    # A generic endpoint is intentional: no sender or questionnaire in a draft.
    pages.append(dict(type='generic', id='review_done', name='Duyệt xong' if vi else 'Review complete',
                      content='Bản nháp không gửi hoặc lưu rating.' if vi else
                      'This draft does not send or store ratings.'))
    config = dict(testname='SC203 music quality study — DRAFT',
                  testId='sc203_p3_' + language + '_DRAFT_DO_NOT_RUN', language='en',
                  bufferSize=4096, stopOnErrors=True, showButtonPreviousPage=False, pages=pages)
    return config, slots


def validate(config, slots):
    flat = [p for block in config['pages'] for p in (block[1:] if isinstance(block, list) else [block])]
    assert len({p['id'] for p in flat}) == len(flat)
    assert not any(p['type'] == 'finish' for p in flat) and 'remoteService' not in config
    trials = [p for p in flat if p['type'] == 'mushra']
    assert len(trials) == 22 and len(slots) == 20
    assert Counter(slot['block'] for slot in slots) == {1: 10, 2: 10}
    assert all(count == 2 for count in Counter((s['anchor_group'], s['vocal_stratum']) for s in slots).values())
    for trial in trials:
        assert len(trial['stimuli']) == 4 and all('REPLACE_' in path for path in trial['stimuli'].values())
        assert trial['reference'] not in trial['stimuli'].values()
        assert trial['strict'] and trial['createAnchor35'] and trial['createAnchor70']
        assert trial['randomize'] and not trial['showConditionNames'] and not trial['switchBack']


def main():
    hashes = {}
    for language in ['vi', 'en']:
        config, slots = build(language)
        validate(config, slots)
        path = DOCS / ('draft_' + language + '.yaml')
        # JSON is a YAML subset accepted by webMUSHRA's YAML loader. Keep this
        # formatter dependency-free in C1's read-only metadata environment.
        raw = json.dumps(config, ensure_ascii=False, indent=2) + '\n'
        assert json.loads(raw) == config
        path.write_text(raw)
        hashes[str(path.relative_to(ROOT))] = hashlib.sha256(raw.encode()).hexdigest()
    receipt = dict(status='DRAFT_METADATA_VALIDATED', upstream_commit=UPSTREAM, configuration_hashes=hashes,
                   serialization='JSON subset of YAML; JSON round-trip and metadata checks',
                   slots=slots, practice_ids=['practice_01', 'practice_02'], randomization='Within each ten-item block and within each trial',
                   hidden_reference='Pinned upstream automatically inserts the exact reference object',
                   candidates=4, rated_conditions_with_hidden_reference_and_anchors=7,
                   scientific_sampling_performed=False, confirm_opened=False, audio_downloaded=False,
                   browser_or_audio_qa=False, participants_recruited=False, result_sender_present=False,
                   global_widget_language='en; all study instructions and page content separately en/vi',
                   pending=['C1 P3 freeze and CONFIRM release', 'sample-size/analysis lock', 'consent/storage/retention details',
                            'Kaggle crop/anchor/audio QA', 'human browser/audio QA', 'private collection endpoint and export test'])
    path = ROOT / 'outputs/lanes/c3/provenance/mushra_draft_layout_v33.json'
    path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(dict(status=receipt['status'], files=list(hashes), main_slots=len(slots), practice_pages=2,
                          confirm_opened=False, result_sender_present=False)))


if __name__ == '__main__':
    main()
