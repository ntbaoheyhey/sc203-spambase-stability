"""Independent author-recipe Mel-SSIM/KL on C4's fixed TRAIN fixtures.

The numerical function is written from the original author's public recipe and
library documentation; C1/C4 implementation modules are not imported.
"""


def independent_mel_scores(reference,candidate):
    import librosa
    import numpy as np
    from skimage.metrics import structural_similarity
    pictures=[]
    for wave in [reference,candidate]:
        mono=np.asarray(wave,dtype=np.float32).mean(axis=1)
        mel=librosa.feature.melspectrogram(y=mono,sr=44100,n_fft=2048,hop_length=512,
            n_mels=128,power=2.,win_length=2048,window='hann',center=True,pad_mode='constant',
            fmin=0.,fmax=22050.,htk=False,norm='slaney')
        pictures.append(librosa.power_to_db(mel,ref=np.max,amin=1e-10,top_db=80.))
    a,b=pictures
    assert a.shape==b.shape
    distributions=[]
    for picture in pictures:
        profile=picture.mean(axis=1)
        distributions.append(profile/(profile.sum()+1e-10))
    # The pinned C1/C4 profile calls the author's directional function with
    # candidate first and clean second. Disclosed after independent source push.
    q,p=distributions
    kl=float(np.sum(p*np.log((p+1e-10)/(q+1e-10))))
    normalized=[(x-x.min())/(x.max()-x.min()+1e-8) for x in pictures]
    similarity=float(structural_similarity(*normalized,data_range=1.,win_size=7,
        gaussian_weights=False,use_sample_covariance=True,K1=.01,K2=.03))
    assert np.isfinite([kl,similarity]).all()
    return dict(kl=kl,mel_ssim=similarity)


def c4_comparison(value,expected,metric):
    import numpy as np
    assert np.isfinite([value,expected]).all()
    difference=abs(value-expected)
    c3_bound=1e-9*max(abs(value),abs(expected))
    absolute={'pq':1e-5,'visqol':1e-5,'mel_ssim':1e-6,'kl':1e-7}[metric]
    # Preserve the C3 strict relative criterion and report C4's technical bound
    # independently. The latter does not replace the C3 status or any gate.
    return dict(recomputed=value,expected=expected,absolute_difference=difference,
        c3_relative_bound=c3_bound,status='MATCH_INDEPENDENT' if difference<=c3_bound else 'MISMATCH',
        c4_absolute_tolerance=absolute,c4_relative_tolerance=1e-6,
        c4_absolute_pass=difference<=absolute,c4_relative_pass=difference<=1e-6*abs(expected),
        c4_combined_bound_pass=difference<=absolute+1e-6*abs(expected),
        c2_extra_kl_1e8_pass=(difference<=1e-8 if metric=='kl' else None))


def run_c4_scalar(payload):
    assert Path.cwd().parts[:3]==('/','kaggle','working'),'Kaggle only'
    import numpy as np
    import soundfile as sf
    assert np.__version__=='2.1.3'
    root=(Path.cwd()/'c3-c4-independent').resolve();root.mkdir(exist_ok=True)
    wheels=[download(p['url'],root/p['filename'],p['sha256']) for p in payload['scalar_wheels']]
    command([sys.executable,'-m','pip','install','--no-deps','--no-index','--force-reinstall',*wheels])
    assert importlib.metadata.version('librosa')=='0.11.0'
    assert importlib.metadata.version('scikit-image')=='0.25.2'
    rows=[];waveforms=[]
    for fixture in payload['fixtures']:
        waves={}
        for arm,pin in fixture['waves'].items():
            path=find_waveform(pin);wave,sr=sf.read(path,dtype='float32',always_2d=True)
            assert sr==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
            waves[arm]=wave;waveforms.append(dict(source_id=fixture['source_id'],arm=arm,sha256=sha(path)))
        for expected in fixture['rows']:
            support=expected['support'];arm=expected['arm']
            assert not expected['aligned'] and support['lag_samples']==0 and not support['gain_match']
            reference=waves['C'][support['reference_start']:support['reference_stop']]
            candidate=waves[arm][support['candidate_start']:support['candidate_stop']]
            assert reference.shape==candidate.shape and len(reference)==support['frames']
            got=independent_mel_scores(reference,candidate)
            rows.append(dict(source_id=fixture['source_id'],arm=arm,region=expected['region'],
                support=support,aligned=False,comparisons={k:c4_comparison(v,expected[k],k) for k,v in got.items()}))
    assert len(rows)==30
    result=dict(status='COMPLETE_C3_C4_ORIGINAL_RECIPE_CHECK',compute_location='Kaggle',
        c1_merged_pin=payload['c1_merged_pin'],c4_pin=payload['c4_pin'],
        original_author_metric=payload['original_author_metric'],rows=rows,waveform_proofs=waveforms,
        versions={k:importlib.metadata.version(k) for k in ['numpy','scipy','librosa','scikit-image','soundfile']},
        c1_c4_modules_imported=False,aligned_verified=False,scope='Raw Mel-SSIM/KL only;30 fixed rows',
        kl_direction='candidate_to_clean',transport_read_after_independent_commit='9f4b2fac2478c7f96c023398ed6b84f56b30e3ce',
        limitations=['Metric recipe uses the original author source; discrepancies require transport diagnosis and third calculation',
                    'No FAD/PQ/ViSQOL/vocal/full harness or baseline FREEZE/confirm certification'])
    out=Path('c3-c4-scalar');out.mkdir(exist_ok=True)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(status=result['status'],rows=len(rows))),flush=True)
