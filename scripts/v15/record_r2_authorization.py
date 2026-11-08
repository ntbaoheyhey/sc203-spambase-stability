"""Preserve explicit user approval and a prospective amendment, never infer consent."""
from common import *

ctx = launch('r2-authorization', 'scripts/v15/record_r2_authorization.py', device='local-record')
dest = OUT/'r2-authorization'
dest.mkdir(exist_ok=False)
put(dest/'user-approval.json', {
    'recorded_utc':now(),
    'user_message_verbatim':'AGREED cho cả S1_CREATE_ONE_MORE_ATTEMPT và MPS_FLOAT32_POSITIONAL_EMBEDDING',
    'source':'Direct user reply to the pending authorization question in this chat; not inferred from continue',
    'user_message_exact_timestamp_available':False,
    'permissions':{'s1_create_one_more_attempt':True,'mps_float32_positional_embedding':True},
    'prior_gate':artifact(OUT/'run-gate-20261107T234821Z.json'),
    'amendment':artifact(DOCS/'PREREG_v15_R2_AUTHORIZED.md'),
    'maximum_additional_s1_create_calls':1,
    's2_verify_403_retry_authorized':False,
    'metric_threshold_changes_authorized':False,
    'gpu_submissions':0,'new_inference':False})
record(ctx,'v15_r2_explicit_authorization',[dest/'user-approval.json',DOCS/'PREREG_v15_R2_AUTHORIZED.md'])
print(str(dest/'user-approval.json'))
