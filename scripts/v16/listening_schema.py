"""Validate and normalize the v16 listening extension; no audio or scoring.

Unknown/not-present supplementary ratings stay null. Training and previously
heard exploratory items remain separate from the 24-source main analysis.
"""
import math
import re
from uuid import UUID


PARTICIPANT_FIELDS = {
    'anonymous_id', 'consent', 'headphones', 'hearing', 'experience', 'playback_error'
}
SUPPLEMENTARY = ('voice_artifacts', 'transient_sharpness')
STATUSES = {'rated', 'not_present', 'cannot_judge'}
CONDITIONS = {
    'HiddenReference', 'LowAnchor', 'Copy', 'SonicMaster',
    'FixedBlend', 'Loudness_DSP', 'B1-0'
}


def finite_number(value, minimum=0, maximum=None):
    return (not isinstance(value, bool) and isinstance(value, (int, float))
            and math.isfinite(value) and value >= minimum
            and (maximum is None or value <= maximum))


def validate_contract(contract):
    """The private mapping defines exact block rosters and blind stimulus IDs."""
    if contract.get('version') != 16 or not isinstance(contract.get('trials'), list):
        raise ValueError('A v16 private trial contract is required')
    trials = {}
    main_sources = set()
    for row in contract['trials']:
        tid = row.get('trial_id', '')
        if not re.fullmatch(r't[0-9a-f]{16}', tid) or tid in trials:
            raise ValueError('Duplicate or invalid contract trial')
        if row.get('block') not in {'training', 'block1', 'block2', 'exploratory'}:
            raise ValueError('Unknown contract block')
        expected_role = ('main' if row['block'] in {'block1', 'block2'}
                         else row['block'])
        if row.get('role') != expected_role or not str(row.get('source_id', '')):
            raise ValueError('Missing or inconsistent contract identity')
        required_split = 'test' if expected_role == 'exploratory' else 'train'
        if row.get('official_split') != required_split:
            raise ValueError('Wrong official split for listening block')
        mapping = row.get('conditions', {})
        if (not isinstance(mapping, dict) or mapping.get('reference') != 'HiddenReference'
                or len(set(mapping.values())) != len(mapping)
                or not set(mapping.values()) <= CONDITIONS
                or not {'HiddenReference', 'LowAnchor', 'Copy', 'SonicMaster', 'B1-0'}
                <= set(mapping.values())):
            raise ValueError('Missing or duplicate condition in private mapping')
        if set(mapping) != {'reference', *[f'C{i}' for i in range(1, len(mapping))]}:
            raise ValueError('Nonconsecutive blind condition codes')
        if expected_role == 'main':
            if row['source_id'] in main_sources:
                raise ValueError('Main analysis requires distinct sources')
            main_sources.add(row['source_id'])
        trials[tid] = row
    if not trials:
        raise ValueError('Empty contract')
    return trials


def validate_session(session, contract, *, synthetic=False):
    trials = validate_contract(contract)
    if not isinstance(session, dict):
        raise ValueError('Session must be an object')
    match = re.fullmatch(r'sc203_v16_(training|block[12]|exploratory)_(vi|en)',
                         str(session.get('testId', '')))
    if not match:
        raise ValueError('Unknown v16 experiment')
    block, language = match.groups()
    try:
        uid = UUID(session.get('uuid', ''))
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError('Invalid session UUID') from exc
    if str(uid) != session['uuid'].lower():
        raise ValueError('Noncanonical UUID')
    if session.get('synthetic', False) is not synthetic:
        raise ValueError('Synthetic and human sessions must stay separate')
    participant = session.get('participant', {})
    if not isinstance(participant, dict):
        raise ValueError('Invalid participant object')
    names, values = participant.get('name'), participant.get('response')
    if (not isinstance(names, list) or not isinstance(values, list)
            or len(names) != len(values) or len(names) != len(PARTICIPANT_FIELDS)
            or not all(isinstance(n, str) for n in names)
            or set(names) != PARTICIPANT_FIELDS):
        raise ValueError('Participant fields must match the anonymous schema')
    meta = dict(zip(names, values))
    if not re.fullmatch(r'P[0-9]{3}', str(meta['anonymous_id'])):
        raise ValueError('Assigned P001-style code required')
    if meta['consent'] != 'yes' or meta['headphones'] != 'yes':
        raise ValueError('Consent and headphone confirmation required')
    for name in ['hearing', 'experience']:
        if meta[name] not in ['none', 'some', 'prefer_not']:
            raise ValueError('Invalid background response')
    if meta['playback_error'] not in ['yes', 'no']:
        raise ValueError('Invalid playback response')
    roster = {tid for tid, row in trials.items() if row['block'] == block}
    supplied = session.get('trials')
    if not isinstance(supplied, list) or not supplied or len(supplied) != len(roster):
        raise ValueError('Incomplete or wrong block roster')
    seen = set()
    for trial in supplied:
        if not isinstance(trial, dict):
            raise ValueError('Invalid trial')
        tid = trial.get('id')
        if trial.get('type') != 'mushra' or tid not in roster or tid in seen:
            raise ValueError('Unknown, duplicate or wrong-block trial')
        seen.add(tid)
        responses = trial.get('responses')
        expected = set(trials[tid]['conditions'])
        if not isinstance(responses, list) or len(responses) != len(expected):
            raise ValueError('Incomplete condition roster')
        seen_conditions = set()
        for response in responses:
            if not isinstance(response, dict):
                raise ValueError('Invalid response')
            stimulus = response.get('stimulus')
            if stimulus not in expected or stimulus in seen_conditions:
                raise ValueError('Unknown or duplicate condition')
            seen_conditions.add(stimulus)
            if not finite_number(response.get('score'), maximum=100):
                raise ValueError('Overall score must be a finite number in [0,100]')
            if not finite_number(response.get('time')):
                raise ValueError('Elapsed time must be a nonnegative number')
            if response.get('comment') not in (None, ''):
                raise ValueError('Free-text comments are not collected')
            extra = response.get('supplementary')
            if not isinstance(extra, dict) or set(extra) != set(SUPPLEMENTARY):
                raise ValueError('Both supplementary questions are required')
            for name in SUPPLEMENTARY:
                item = extra[name]
                if not isinstance(item, dict) or set(item) != {'status', 'score'}:
                    raise ValueError('Malformed supplementary response')
                if item['status'] not in STATUSES:
                    raise ValueError('Unknown supplementary status')
                if item['status'] == 'rated':
                    if not finite_number(item['score'], maximum=100):
                        raise ValueError('A rated answer needs a score in [0,100]')
                elif item['score'] is not None:
                    raise ValueError('Not-present/unjudgeable scores must be null')
    return dict(meta, block=block, language=language)


def normalize(sessions, contract, *, synthetic=False):
    """Return long-form observations with no screening or silent omissions."""
    trials = validate_contract(contract)
    rows, seen_sessions, seen_observations = [], set(), set()
    for session in sessions:
        meta = validate_session(session, contract, synthetic=synthetic)
        session_key = (session['testId'], session['uuid'])
        if session_key in seen_sessions:
            raise ValueError('Duplicate saved session')
        seen_sessions.add(session_key)
        for trial in session['trials']:
            info = trials[trial['id']]
            for response in trial['responses']:
                condition = info['conditions'][response['stimulus']]
                obs_key = (meta['anonymous_id'], trial['id'], condition)
                if obs_key in seen_observations:
                    raise ValueError('Duplicate listener/trial/condition across sessions')
                seen_observations.add(obs_key)
                common = dict(anonymous_id=meta['anonymous_id'],
                    trial_id=trial['id'], source_id=info['source_id'],
                    condition=condition, role=info['role'], block=info['block'],
                    official_split=info['official_split'], language=meta['language'],
                    elapsed_ms=response['time'], playback_error=meta['playback_error'],
                    synthetic=synthetic)
                rows.append(dict(common, endpoint='overall', status='rated',
                                 score=response['score'], higher_is_better=True))
                for name in SUPPLEMENTARY:
                    rows.append(dict(common, endpoint=name,
                        **response['supplementary'][name],
                        higher_is_better=name == 'transient_sharpness'))
    return rows
