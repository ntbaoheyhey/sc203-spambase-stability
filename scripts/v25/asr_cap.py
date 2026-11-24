"""Read the pinned short-form Whisper tensor output, after EOS removal."""
import copy


def capped_postprocessed(ids, max_new_tokens=256):
    if max_new_tokens!=256 or not isinstance(ids,list) or not all(type(i) is int for i in ids):
        raise ValueError('Unsupported ASR output contract')
    # Single short-form, no timestamps: decoder prefix and EOS are removed.
    # Special tokens/prefixes indicate another API branch and must fail closed.
    if len(ids)>max_new_tokens or any(i<0 or i>=50257 for i in ids):
        raise ValueError('Expected postprocessed multilingual Whisper text IDs')
    return len(ids)==max_new_tokens


def correct_record(original):
    from intelligibility import transcript_scores
    row=copy.deepcopy(original)
    for role in ['reference','candidate']:
        row[role]['truncated']=capped_postprocessed(row[role]['token_ids'])
    scores=transcript_scores(row['reference']['text'],row['candidate']['text'])
    if row['reference']['truncated'] or row['candidate']['truncated']:
        scores.update(cer=None,wer=None,reason='generation_token_cap')
    row['asr']=scores
    row['scores']['cer']=scores['cer']
    return row
