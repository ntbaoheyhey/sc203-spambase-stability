"""Metadata-only DEV_FIT request validation, shared by preparer and worker."""
from pathlib import PurePosixPath

IDENTITY_KEYS = ('source_id','row_id','split','inner_split','prompt','types','groups',
                 'vocal_label','clip_start','clip_end','hidden_clipping','metadata_row_sha256')


def validate_pin(pin):
    path=PurePosixPath(pin['path'])
    assert str(path) and not path.is_absolute() and '..' not in path.parts
    for key in ('sha256','pcm_float32_sha256'):
        if key in pin:
            value=pin[key]
            assert isinstance(value,str) and len(value)==64 and set(value)<=set('0123456789abcdef')
    assert 'sha256' in pin


def validate_identity(item,membership):
    assert item['split']=='DEV_FIT' and item['inner_split']=='train'
    approved=membership[item['row_id']]
    for key in IDENTITY_KEYS:
        assert item[key]==approved[key], 'Scoring identity mismatch: '+key


def validate_audio_geometry(arm,pin,*,frames,channels,sample_rate):
    assert channels==2 and sample_rate==44100
    assert frames in {1320960,1323000}
    if arm in {'C','X','S'}:
        assert frames==1323000,'Canonical C/X/S endpoint must remain full length'
    if frames==1320960:
        assert pin.get('frames')==1320960
        assert pin.get('scoring_support')==[0,1320960]
    if 'frames' in pin:assert pin['frames']==frames
    if 'scoring_support' in pin:assert pin['scoring_support']==[0,1320960]


def validate_request(spec,membership):
    assert spec['split']=='DEV_FIT' and spec['profile'] in {'fast','full'}
    assert spec['items'] and len({r['row_id'] for r in spec['items']})==len(spec['items'])
    arms=spec['candidate_arms']
    assert arms and len(arms)==len(set(arms))
    assert all(isinstance(a,str) and a and len(a)<=100 for a in arms)
    for item in spec['items']:
        validate_identity(item,membership)
        assert set(item['arms'])=={'C','X',*arms}
        validate_pin(item['reference_record'])
        for pin in item['arms'].values():validate_pin(pin)
