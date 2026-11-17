"""Window/support contract; numerical helpers execute only inside Kaggle jobs."""
SR=44100
N=1320960
ARMS=('C','X','V','Cv','S')

def windows(n=N):
    regions=[dict(region='whole',kind='whole',start=0,stop=n),
        dict(region='head',kind='target',start=0,stop=round(19.9*SR)),
        dict(region='tail',kind='target',start=20*SR,stop=n),
        dict(region='first_half',kind='edge',start=0,stop=SR//2),
        dict(region='last_half',kind='edge',start=n-SR//2,stop=n)]
    context={}
    for t in range((n+SR-1)//SR):
        start=t*SR;stop=min(n,(t+1)*SR);center=(start+stop)//2
        left=max(0,min(center-5*SR,n-10*SR));key=f'ctx_{left}_{left+10*SR}'
        context[key]=dict(region=key,kind='context10s',start=left,stop=left+10*SR)
        regions.append(dict(region=f'sec_{t:02d}',kind='native1s',start=start,stop=stop,context_id=key))
    seconds=[r for r in regions if r['kind']=='native1s']
    for k,start in enumerate(range(0,n,2048)):
        stop=min(n,start+2048);t=min(len(seconds)-1,((start+stop)//2)//SR)
        regions.append(dict(region=f'block_{k:04d}',kind='block2048',start=start,stop=stop,context_id=seconds[t]['context_id']))
    return regions+list(context.values())

def common_limits(lags,n=N):
    if any(v is None for v in lags):return None
    return max([0]+[-v for v in lags]),min([n]+[n-v for v in lags])

def crop(wave,clean,region,lag=0,limits=(0,N)):
    start=max(region['start'],limits[0]);stop=min(region['stop'],limits[1])
    if stop<=start:return None,None,dict(reason='empty_common_support',frames=0)
    a=wave[start+lag:stop+lag];b=clean[start:stop]
    assert len(a)==len(b)==stop-start
    return a,b,dict(reference_start=start,reference_stop=stop,candidate_start=start+lag,candidate_stop=stop+lag,frames=stop-start,lag_samples=lag,gain_match=False)

def validate_entries(entries,forbidden):
    assert entries and len({r['source_id'] for r in entries})==len(entries)
    for row in entries:
        assert row['official_split']=='train' and row['source_id'] not in forbidden
        assert row['domain'] in ('vocal','no_vocal') and set(row['arms'])==set(ARMS)
        for arm,pin in row['arms'].items():
            assert pin['source_id']==row['source_id'] and len(pin['sha256'])==64
            assert pin['frames']==(1323000 if arm in ('C','X') else N)

def native_status(kind,frames,mel_bins):
    return dict(mel_ssim='pinned' if mel_bins>=7 else 'NA_fewer_than_7_mel_bins',
        kl='pinned' if frames>=2048 else 'NA_alignment_fragment_below_2048',
        pq='NA_block_validity_unestablished' if kind=='block2048' else ('exploratory_short_masked_padding' if frames<3*SR else 'pinned'),
        visqol='NA_below_3s' if frames<3*SR else 'pinned_48k_mono_PCM16',
        clap='NA_block_validity_unestablished' if kind=='block2048' else ('exploratory_short_zero_padding_3x10s' if frames<3*SR else 'pinned_3x10s'))
