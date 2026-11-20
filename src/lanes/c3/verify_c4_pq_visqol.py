"""Independent raw PQ/ViSQOL on the same two fixed C4 TRAIN fixtures."""


def run_c4_pq_visqol(payload):
    assert Path.cwd().parts[:3]==('/','kaggle','working'),'Kaggle only'
    root=(Path.cwd()/'c3-c4-pq-visqol-env').resolve();root.mkdir()
    out=Path('c3-c4-pq-visqol');out.mkdir()
    os.environ['CUDA_VISIBLE_DEVICES']=''
    os.environ['TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD']='1'
    binary,model,weights,receipt=environment(payload,root)
    import numpy as np
    import soundfile as sf
    import torch
    from audiobox_aesthetics.infer import initialize_predictor
    torch.set_num_threads(2)
    predictor=initialize_predictor(str(weights))
    assert predictor.device.type=='cpu'
    predictor.model.float();predictor.model.precision=torch.float32
    predictor.model.enable_autocast=False
    assert importlib.metadata.version('audiobox-aesthetics')=='0.0.4'
    receipt.update(python=platform.python_version(),device='cpu',dtype='float32',
        versions={name:importlib.metadata.version(name) for name in ['numpy','scipy','soundfile','torch','torchaudio','audiobox-aesthetics','librosa','soxr']},
        c1_c4_modules_imported=False,independent_metric_installation=True)
    (out/'environment.json').write_text(json.dumps(receipt,indent=2)+'\n')
    rows=[];waveforms=[]
    for fixture in payload['fixtures']:
        waves={}
        for arm,pin in fixture['waves'].items():
            path=find_waveform(pin);wave,sr=sf.read(path,dtype='float32',always_2d=True)
            assert sr==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
            waves[arm]=wave;waveforms.append(dict(source_id=fixture['source_id'],arm=arm,sha256=sha(path)))
        for expected in fixture['rows']:
            support=expected['support'];arm=expected['arm'];region=expected['region']
            assert not expected['aligned'] and support['lag_samples']==0 and not support['gain_match']
            reference=waves['C'][support['reference_start']:support['reference_stop']]
            candidate=waves[arm][support['candidate_start']:support['candidate_stop']]
            assert reference.shape==candidate.shape and len(reference)==support['frames']
            folder=root/(fixture['source_id']+'-'+arm+'-'+region);folder.mkdir()
            pq_file=folder/'candidate-float.wav';sf.write(pq_file,candidate,44100,subtype='FLOAT')
            pq=float(predictor.forward([dict(path=str(pq_file))])[0]['PQ'])
            visqol,crops=score_visqol(reference,candidate,44100,binary,model,folder,region=='whole')
            rows.append(dict(source_id=fixture['source_id'],arm=arm,region=region,aligned=False,support=support,
                comparisons={k:c4_comparison(v,expected[k],k) for k,v in [('pq',pq),('visqol',visqol)]},visqol_crops=crops))
            (out/'partial.json').write_text(json.dumps(rows,indent=2,allow_nan=False)+'\n')
            print(json.dumps(dict(source_id=fixture['source_id'],arm=arm,region=region)),flush=True)
    assert len(rows)==30
    result=dict(status='COMPLETE_C3_C4_PQ_VISQOL',compute_location='Kaggle',rows=rows,waveform_proofs=waveforms,
        environment=receipt,c1_merged_pin=payload['c1_merged_pin'],c4_pin=payload['c4_pin'],
        independent_metric_installation=True,c1_c4_modules_imported=False,aligned_verified=False,
        scope='Raw PQ/ViSQOL on30 fixed C4 rows; no full harness/FAD/vocal/FREEZE/confirm certification',
        discrepancy_policy='Third minimal Kaggle calculation before numerical FINDING; locked relative tolerance unchanged')
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
